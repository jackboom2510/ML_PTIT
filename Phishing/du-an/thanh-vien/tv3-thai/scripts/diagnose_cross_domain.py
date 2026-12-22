"""Run an aggregate-only URL cross-domain diagnostic on approved local CSVs.

No URL or per-row predictions, model or learned vocabulary are written. This
is an exploratory post-hoc analysis; do not select parameters on test metrics.
CSV fingerprints are fixed to the two project datasets. Uses the same audit,
global domain split, source-validation threshold and baseline as notebook 05.
"""
import argparse
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit, urlunsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import torch
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.full_pipeline import Options, fit_models, evaluate_models, _select, _xy, _cnn_scores

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'
FEATURES=('url_length','host_length','path_length','query_length','digits','letters',
          'dot','hyphen','underscore','slash','question','equal','ampersand','percent','at','https','entropy')


def summarize_lexical(rows):
    """Per-source/partition/class rates; only fixed URL structural flags."""
    output=[]
    for source in ('A','B'):
        for part in ('train','validation','test'):
            for label in (0,1):
                subset=[r for r in rows if r['source']==source and r['partition']==part and r['label']==label]
                cnt=Counter(); lengths=[]; paths=[]
                for row in subset:
                    text=row['url']; url=urlsplit(text); path=url.path
                    cnt['has_any_path']+=bool(path)
                    cnt['has_non_root_path']+=bool(path and path!='/')
                    cnt['root_slash_only']+=path=='/'
                    cnt['has_query']+=bool(url.query)
                    cnt['https']+=url.scheme.lower()=='https'
                    cnt['length_over_256']+=len(text)>256
                    lengths.append(len(text)); paths.append(len(path))
                n=len(subset)
                if not n: raise ValueError('Both classes required in every partition')
                output.append({'source':source,'partition':part,'label':label,'rows':n,
                    'groups':len({r['group'] for r in subset}),
                    **{k+'_rate':float(cnt[k]/n) for k in ('has_any_path','has_non_root_path',
                         'root_slash_only','has_query','https','length_over_256')},
                    'url_length_median':float(np.median(lengths)),
                    'path_length_median':float(np.median(paths))})
    return output


def lexical_importance(models):
    """Baseline numerical models: RF impurity, SVM standardized coefficients."""
    output=[]
    for source in ('A','B'):
        forest=models[(source,'RF')]['model']
        svm=models[(source,'LinearSVC')]['model'].named_steps['linearsvc']
        for model,kind,values in [('RF','impurity_importance',forest.feature_importances_),
                                  ('LinearSVC','standardized_linear_coefficient',svm.coef_[0])]:
            for name,value in zip(FEATURES,values):
                output.append({'source':source,'model':model,'measure':kind,'feature':name,'value':float(value)})
    return output


def score_diagnostics(rows,models,opts,device):
    """Aggregate scores and prediction rates only, by group; never per-row data."""
    output=[]
    for (source,name),ref in sorted(models.items()):
        for target in ('A','B'):
            for part in ('validation','test'):
                subset=_select(rows,target,part); x,y=_xy(subset)
                if name=='RF': scores=ref['model'].predict_proba(x)[:,1]
                elif name=='LinearSVC': scores=ref['model'].decision_function(x)
                else: scores=_cnn_scores(ref['model'],subset,ref['length'],opts,torch.device(device))
                threshold=ref['threshold']; predicted=(scores>=threshold)
                path=np.fromiter((bool(urlsplit(r['url']).path) for r in subset),dtype=bool,count=len(subset))
                for label in (0,1):
                    mask=(y==label); group=scores[mask]
                    item={'source':source,'model':name,'target':target,'partition':part,'label':label,
                          'rows':int(mask.sum()),'threshold':float(threshold),
                          'positive_prediction_rate':float(predicted[mask].mean()),
                          'score_p05':float(np.quantile(group,.05)), 'score_median':float(np.quantile(group,.5)),
                          'score_p95':float(np.quantile(group,.95)),'path_subgroups':{}}
                    for has_path in (False,True):
                        m=mask & (path==has_path); count=int(m.sum())
                        item['path_subgroups']['has_path' if has_path else 'empty_path']={
                            'rows':count,'predicted_positive':int(predicted[m].sum()),
                            'positive_prediction_rate':float(predicted[m].mean()) if count else None}
                    output.append(item)
            print(f'Diagnostics complete: {source}/{name} → {target}',flush=True)
    return output


def slash_counterfactual(rows,models,opts,device):
    """Frozen source-A models on benign validation URLs with/without root slash.

    Only exact root URLs without query/fragment are considered. This syntactic
    perturbation is not assumed label-preserving and is not a deployment rule.
    Original URL strings and individual scores never leave memory.
    """
    output=[]
    for target,action in (('A','append_root_slash'),('B','remove_root_slash')):
        original=[]; altered=[]
        for row in _select(rows,target,'validation'):
            if row['label']!=0: continue
            p=urlsplit(row['url'])
            if p.query or p.fragment or row['url']!=urlunsplit(p): continue
            if action=='append_root_slash' and p.path=='': path='/'
            elif action=='remove_root_slash' and p.path=='/': path=''
            else: continue
            updated=dict(row,url=urlunsplit((p.scheme,p.netloc,path,'','')))
            if updated['url']==row['url']: raise AssertionError('Expected perturbation')
            original.append(row);altered.append(updated)
        for name in ('RF','LinearSVC','CharCNN'):
            ref=models[('A',name)]; n=len(original)
            item={'model':name,'target':target,'partition':'validation','label':0,'action':action,
                  'rows':n,'threshold':float(ref['threshold']),'positive_before':None,'positive_after':None,
                  'flipped_to_positive':None,'flipped_to_negative':None}
            if n:
                if name=='CharCNN':
                    before=_cnn_scores(ref['model'],original,ref['length'],opts,torch.device(device))
                    after=_cnn_scores(ref['model'],altered,ref['length'],opts,torch.device(device))
                else:
                    x,_=_xy(original); changed,_=_xy(altered)
                    if name=='RF':
                        before=ref['model'].predict_proba(x)[:,1];after=ref['model'].predict_proba(changed)[:,1]
                    else:
                        before=ref['model'].decision_function(x);after=ref['model'].decision_function(changed)
                before=before>=ref['threshold'];after=after>=ref['threshold']
                item.update(positive_before=int(before.sum()),positive_after=int(after.sum()),
                            flipped_to_positive=int((~before & after).sum()),
                            flipped_to_negative=int((before & ~after).sum()))
            output.append(item)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True)
    parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True,help='New aggregate-only JSON file')
    parser.add_argument('--trees',type=int,default=150)
    parser.add_argument('--cnn-epochs',type=int,default=1,help='CPU-budget run; notebook baseline uses 6')
    parser.add_argument('--threads',type=int,default=2)
    args=parser.parse_args()
    if args.output.exists(): raise FileExistsError('Refusing to overwrite report')
    if min(args.trees,args.cnn_epochs,args.threads)<1: raise ValueError('Positive compute budget required')
    datasets={
      'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label',
           'label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
      'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label',
           'label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    torch.set_num_threads(args.threads)
    opts=Options(seed=42,trees=args.trees,cnn_epochs=args.cnn_epochs,cnn_patience=2,
                 batch_size=256,max_url_length=256,max_validation_fpr=.01,use_gpu=False)
    started=time.monotonic()
    print('Audit and domain split...',flush=True)
    rows,audit=audit_csvs(datasets,seed=opts.seed,invalid_url_policy='drop')
    print('Accepted rows by source:',audit['included_rows'],flush=True)
    lexical=summarize_lexical(rows)
    print('Fit six baseline models; CNN uses the recorded CPU budget...',flush=True)
    models,selections,device=fit_models(rows,opts)
    print('All models and thresholds fixed; evaluate 12 cells...',flush=True)
    results=evaluate_models(rows,models,opts,device)
    importance=lexical_importance(models)
    diagnostics=score_diagnostics(rows,models,opts,device)
    perturbations=slash_counterfactual(rows,models,opts,device)
    report={'scope':'exploratory real-data analysis, prior test results already observed',
      'source_files_sha256':{'A':A_HASH,'B':B_HASH},'options':asdict(opts),'device':device,
      'dependencies':{name:version(name) for name in ('numpy','pandas','scikit-learn','torch','tldextract')},
      'audit':audit,'lexical_summary':lexical,'validation_selections':selections,'results':results,
      'lexical_model_importance':importance,'score_diagnostics':diagnostics,'slash_counterfactual':perturbations,
      'runtime_seconds':round(time.monotonic()-started,2),
      'notes':['Threshold fixed using source validation; target FPR not guaranteed.',
               'RF impurity and standardized SVM coefficients are descriptive, not causal or directly comparable.',
               'Path subgroups are post-hoc descriptive; metrics from previously viewed test are exploratory.',
               'Slash perturbations are syntactic probes, not verified label-preserving interventions.',
               'CNN CPU budget may differ from original notebook; see options.']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
    args.output.chmod(0o600)
    print('Completed aggregate report:',args.output,flush=True)
    print('Runtime seconds:',report['runtime_seconds'],flush=True)


if __name__=='__main__': main()
