"""Run notebook-08 group cross-validation and held-out evaluation locally.

Aggregate output only: no URL, raw duplicate rows, vocabulary, scores or model.
Common and unique vocabularies use unlabeled train data from both sources,
which is target-domain adaptation rather than strict source-only generalization.
"""
import argparse
from dataclasses import asdict
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.nlp_cross_dataset import (NLPOptions,cross_validate_nlp,nlp_cv_summary,
    fit_nlp_models,select_nlp_thresholds,evaluate_nlp,extract_duplicate_subsets)

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True)
    parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--folds',type=int,default=3)
    parser.add_argument('--max-chars',type=int,default=256)
    parser.add_argument('--max-features',type=int,default=10000)
    parser.add_argument('--min-df',type=int,default=2)
    args=parser.parse_args()
    if args.output.exists(): raise FileExistsError('Refusing to overwrite report')
    datasets={
      'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label',
           'label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
      'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label',
           'label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    opts=NLPOptions(seed=42,folds=args.folds,max_chars=args.max_chars,
                    max_features=args.max_features,min_df=args.min_df)
    start=time.monotonic()
    print('Audit and domain split...',flush=True)
    rows,audit=audit_csvs(datasets,seed=opts.seed,invalid_url_policy='drop')
    print('Accepted rows by source:',audit['included_rows'],flush=True)
    print('Group CV on train only...',flush=True)
    folds,feature_folds=cross_validate_nlp(rows,opts)
    summary_df=nlp_cv_summary(folds)
    summary=summary_df.astype(object).where(pd.notna(summary_df),None).to_dict(orient='records')
    print('CV complete. Fit on all train, threshold on validation...',flush=True)
    train=[r for r in rows if r['partition']=='train']
    val=[r for r in rows if r['partition']=='validation']
    test=[r for r in rows if r['partition']=='test']
    models,features,training,_=fit_nlp_models(train,opts)
    thresholds,selection=select_nlp_thresholds(val,models,opts)
    print('All models fixed; evaluate 14 test cells...',flush=True)
    results=evaluate_nlp(test,models,thresholds,opts)
    _,duplicates=extract_duplicate_subsets(rows)
    report={'scope':'exploratory real-data CV and test; prior test results already observed',
            'source_files_sha256':{'A':A_HASH,'B':B_HASH},'options':asdict(opts),
            'dependencies':{n:version(n) for n in ('numpy','pandas','scikit-learn','tldextract')},
            'audit':audit,'cv_fold_results':folds,'cv_summary':summary,'cv_feature_counts':feature_folds,
            'final_feature_counts':features,'training_summary':training,'validation_selections':selection,
            'test_results':results,'duplicate_summary':duplicates,
            'runtime_seconds':round(time.monotonic()-start,2),
            'note':'Full source train/test; GroupKFold train-only; shared/unique vocabulary uses both unlabeled train sources.'}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
    args.output.chmod(0o600)
    print('Completed aggregate report:',args.output,flush=True)
    print('Runtime seconds:',report['runtime_seconds'],flush=True)


if __name__=='__main__': main()
