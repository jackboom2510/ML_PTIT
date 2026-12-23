"""Reproduce original ROC and compare a conservative cross-source filter.

Offline, exploratory, aggregate-only. Never writes URLs, domain identifiers,
per-record features, model checkpoints, prediction scores or ROC thresholds.
Requires exact input hashes. Full test was already observed; these curves are
not independent confirmation and preprocessing is an ablation, not a fix.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (roc_curve,roc_auc_score,average_precision_score,
    confusion_matrix,precision_score,recall_score,f1_score)
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.clean_cross_dataset import clean_manifest,reduced_manifest
from kaggle_tv3.full_pipeline import Options,fit_models,_select,_xy,_cnn_scores

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'
REFERENCE=ROOT/'ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json'
COLORS={'RF':'#0072B2','LinearSVC':'#D55E00','CharCNN':'#009E73'}


def evaluate(rows,models,opts,device,collect_curves=False):
    results=[];curves={}
    for source,name in sorted(models):
        ref=models[source,name]
        for target in ('A','B'):
            subset=_select(rows,target,'test');x,y=_xy(subset)
            if name=='RF':score=ref['model'].predict_proba(x)[:,1]
            elif name=='LinearSVC':score=ref['model'].decision_function(x)
            elif name=='CharCNN':score=_cnn_scores(ref['model'],subset,ref['length'],opts,torch.device(device))
            else:raise ValueError('Unknown model')
            if not np.isfinite(score).all() or len(np.unique(y))!=2:raise ValueError('Invalid test scores or labels')
            pred=(score>=ref['threshold']).astype(int)
            tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel().tolist()
            item={'source':source,'target':target,'model':name,'support':len(y),'threshold':float(ref['threshold']),
                  'tn':tn,'fp':fp,'fn':fn,'tp':tp,'fpr':fp/(fp+tn),
                  'precision':float(precision_score(y,pred,zero_division=0)),
                  'recall':float(recall_score(y,pred,zero_division=0)),
                  'f1':float(f1_score(y,pred,zero_division=0)),
                  'average_precision':float(average_precision_score(y,score)),
                  'roc_auc':float(roc_auc_score(y,score))}
            results.append(item)
            if collect_curves:
                fpr,tpr,_=roc_curve(y,score,drop_intermediate=True)
                curves[source,name,target]=(fpr,tpr,item['roc_auc'])
            print(f'Evaluated {source}/{name} → {target}',flush=True)
    return results,curves


def verify_reference(audit,results,selections,ref):
    for k in ('input_sha256','input_rows','excluded_unsupported_urls','class_counts',
              'cross_source_groups','cross_source_canonical_urls','duplicate_rows_global'):
        if audit[k]!=ref['audit'][k]:raise AssertionError(f'Baseline audit mismatch: {k}')
    bykey={(x['source'],x['model'],x['target']):x for x in ref['results']}
    for r in results:
        old=bykey[(r['source'],r['model'],r['target'])]
        for key in ('support','tn','fp','fn','tp'):
            if r[key]!=old[key]:raise AssertionError(f'Baseline {r["source"]}/{r["model"]}/{r["target"]}: {key} differs')
        for key in ('threshold','f1','fpr','precision','recall','average_precision','roc_auc'):
            if abs(r[key]-old[key])>1e-7:raise AssertionError(f'Baseline {r["source"]}/{r["model"]}/{r["target"]}: {key} differs')
    sel={(v['source'],v['model']):v for v in ref['validation_selections']}
    for r in selections:
        old=sel[r['source'],r['model']]
        if r['threshold_method']!=old['threshold_method'] or abs(r['threshold']-old['threshold'])>1e-7:
            raise AssertionError('Baseline threshold selection mismatch')


def figure(curves,within,path):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
    fig,ax=plt.subplots(figsize=(8.7,6.3),layout='constrained')
    for source,target in ([('A','A'),('B','B')] if within else [('A','B'),('B','A')]):
        for name in ('RF','LinearSVC','CharCNN'):
            fpr,tpr,auc=curves[source,name,target]
            ax.plot(fpr,tpr,color=COLORS[name],ls='-' if source=='A' else '--',lw=1.8,
                    label=f'{name} {source}→{target} · AUC {auc:.4f}')
    ax.plot([0,1],[0,1],':',color='#888888',label='Ngẫu nhiên (AUC 0,5)')
    ax.set(xlim=(0,1),ylim=(0,1.02),xlabel='False Positive Rate — FPR',ylabel='True Positive Rate — Recall',
           title=('Baseline gốc · test cùng nguồn' if within else 'Baseline gốc · test chéo nguồn'))
    ax.legend(loc='lower right',fontsize=8,framealpha=.95);ax.grid(alpha=.22)
    fig.savefig(path,dpi=180,facecolor='white');plt.close(fig)


def collision_summary(rows):
    # Only train metadata: ambiguous representations are expected after masking.
    out={}
    for source in ('A','B'):
        groups=defaultdict(set);counts=Counter()
        for r in rows:
            if r['source']==source and r['partition']=='train':
                groups[r['url']].add(r['label']);counts[r['url']]+=1
        out[source]={'rows':sum(counts.values()),'unique_masked_inputs':len(counts),
                     'ambiguous_masked_inputs':sum(len(y)>1 for y in groups.values()),
                     'rows_in_ambiguous_inputs':sum(counts[k] for k,v in groups.items() if len(v)>1)}
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True);parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True);parser.add_argument('--threads',type=int,default=2)
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    output=args.output_dir/'KET-QUA-TIEN-XU-LY-ROC.json'
    if output.exists():raise FileExistsError('Refusing to overwrite existing results')
    if args.threads!=2:raise ValueError('Two CPU threads required to reproduce baseline')
    datasets={'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label','label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
              'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label','label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    torch.set_num_threads(2);opts=Options(seed=42,trees=150,cnn_epochs=1,cnn_patience=2,batch_size=256,max_url_length=256,max_validation_fpr=.01,use_gpu=False,invalid_url_policy='drop')
    start=time.monotonic();ref=json.loads(REFERENCE.read_text());print('Audit original input...',flush=True)
    rows,audit=audit_csvs(datasets,seed=42,invalid_url_policy='drop')
    clean,clean_audit=clean_manifest(rows);reduced=reduced_manifest(clean)
    print('Clean audit (aggregates):',json.dumps(clean_audit,ensure_ascii=False),flush=True)
    print('Train and freeze original baseline...',flush=True)
    original,original_sel,device=fit_models(rows,opts)
    original_full,curves=evaluate(rows,original,opts,device,True)
    verify_reference(audit,original_full,original_sel,ref)
    print('Original baseline matched saved metrics; draw ROC.',flush=True)
    figure(curves,True,args.output_dir/'roc-baseline-cung-nguon.png')
    figure(curves,False,args.output_dir/'roc-baseline-cheo-nguon.png')
    del curves
    print('Evaluate original baseline on identical cleaned test cohort...',flush=True)
    matched,_=evaluate(clean,original,opts,device)
    del original,rows
    print('Train reduced-source models on deduplicated data...',flush=True)
    new,new_sel,device=fit_models(reduced,opts)
    cleaned,_=evaluate(reduced,new,opts,device)
    report={'scope':'exploratory; historic test seen before the analysis',
      'source_files_sha256':{'A':A_HASH,'B':B_HASH},'options':asdict(opts),
      'dependencies':{n:version(n) for n in ('numpy','pandas','scikit-learn','torch','tldextract')},
      'original_audit':audit,'clean_audit':clean_audit,'train_mask_collision_summary':collision_summary(reduced),
      'original_thresholds':original_sel,'cleaned_thresholds':new_sel,
      'original_full_test':original_full,'original_on_clean_test':matched,'cleaned_on_clean_test':cleaned,
      'notes':['Both test cohorts use original global group split. Filtered all cross-source groups and same-source duplicates, including before evaluation.',
       'Original baseline uses original training data; clean model additionally changes training cohort and removes scheme/port/path/query and host identity.',
       'Both systems are evaluated on same filtered test records, but trained on different cohorts/representations. Changes are not causally attributable to one step.',
       'Source-dependent structural cues remain in masked hostname. No guarantee of removing source signal, avoiding overfit or generalizing.',
       'Cross-source integrity audit uses source/group metadata, not test metric. Actual test was already viewed; final independent test needed.',
       'CNN is one epoch, CPU, no tuning. F1 is positive-class; thresholds chosen on validation only, ROC AUC is threshold-free.'],
      'elapsed_seconds':round(time.monotonic()-start,2)}
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print('Saved aggregate-only results to',output,flush=True)

if __name__=='__main__':main()
