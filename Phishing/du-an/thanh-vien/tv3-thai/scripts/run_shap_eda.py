"""Run protocol SHAP/EDA on exact datasets; save only aggregate JSON."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.shap_eda import run

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True)
    parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--threads',type=int,default=2)
    args=parser.parse_args()
    if args.output.exists(): raise FileExistsError('Output already exists')
    datasets={'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label',
                   'label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
              'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label',
                   'label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    start=time.monotonic(); print('Audit exact datasets...',flush=True)
    rows,audit=audit_csvs(datasets,seed=42,invalid_url_policy='drop')
    tuning=json.loads((ROOT/'ghi-chu/KET-QUA-KIEM-DINH-SIEU-THAM-SO.json').read_text())
    for key in ('input_sha256','input_rows','excluded_unsupported_urls','class_counts','cross_source_groups','cross_source_canonical_urls'):
        if audit[key]!=tuning['audit'][key]:raise ValueError(f'Audit mismatch: {key}')
    print('Audit matched. Fit and explain frozen source models...',flush=True)
    result=run(rows,tuning,each=100,threads=args.threads,progress=lambda m:print(m,flush=True))
    result.update({'scope':'exploratory; test A/B observed previously; explanations use validation only',
                   'protocol':'PROTOCOL-SHAP-VA-EDA-DAC-TRUNG.md','audit':audit,
                   'versions':{'python':platform.python_version(),**{p:version(p) for p in ('numpy','scikit-learn','shap','tldextract')}},
                   'runtime_seconds':round(time.monotonic()-start,2),
                   'privacy':'Aggregates only; no URL, domain, row scores or trained models.'})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
    print('Done: aggregate output only.',flush=True)

if __name__=='__main__':main()
