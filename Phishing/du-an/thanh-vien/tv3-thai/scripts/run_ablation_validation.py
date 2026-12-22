"""Run development URL-only ablations; V3 blocked on root-label conflict."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from kaggle_tv3.ablation_dev import audit_development_csvs, fit_development, evaluate_development, VIEWS

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True)
    parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True,help='New aggregate-only JSON; never overwrite')
    parser.add_argument('--trees',type=int,default=150)
    parser.add_argument('--threads',type=int,default=2)
    parser.add_argument('--bootstrap',type=int,default=200)
    args=parser.parse_args()
    if args.output.exists():raise FileExistsError('Refusing to overwrite output')
    if args.trees<1 or args.threads<1 or args.bootstrap<2:raise ValueError('Invalid compute budget')
    datasets={'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label',
                   'label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
              'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label',
                   'label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    start=time.monotonic()
    print('Audit URL grouping; do not inspect test or unsupported labels...',flush=True)
    rows,audit=audit_development_csvs(datasets,seed=42)
    conflict=audit['root_normalized_development_label_conflicts_detected']
    views=VIEWS[:-1] if conflict else VIEWS
    if conflict:print('Root-normalized label conflict: V3 blocked; V0–V2 only.',flush=True)
    print(f'Fit {len(views)*4} source models and source-validation thresholds...',flush=True)
    fitted,by_part,matrices=fit_development(rows,seed=42,trees=args.trees,threads=args.threads,views=views)
    print('All models fixed. Evaluate validation only and paired domain bootstrap...',flush=True)
    out=evaluate_development(fitted,by_part,matrices,bootstrap_iterations=args.bootstrap,seed=42)
    out.update({'audit':audit,'v3_status':'blocked_normalized_development_label_conflict' if conflict else 'evaluated', 'options':{'seed':42,'trees':args.trees,'threads':args.threads,
                'bootstrap_iterations':args.bootstrap,'max_validation_fpr':.01,
                'min_validation_negatives':100,'min_validation_negative_groups':30},
                'dependencies':{p:version(p) for p in ('numpy','scikit-learn','tldextract')},
                'runtime_seconds':round(time.monotonic()-start,2)})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents an accidental overwrite, including a race.
    with args.output.open('x',encoding='utf-8') as f:
        os.chmod(args.output,0o600)
        json.dump(out,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
    print('Aggregate report saved; no URL, domain, model or per-row score exported.',flush=True)

if __name__=='__main__':main()
