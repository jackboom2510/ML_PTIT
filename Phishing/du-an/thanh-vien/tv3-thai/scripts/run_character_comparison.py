"""Real-data run of fixed URL character models; aggregate-only output.

Uses audit and character variants from notebook 05/06. No persistence of URL,
per-row scores, models, or learned vocabulary. Test was previously observed,
so results are exploratory; do not tune from this report.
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
from kaggle_tv3.character_variants import CharacterOptions, fit_character_models, evaluate_character_models
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.full_pipeline import Options

A_HASH='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil',type=Path,required=True)
    parser.add_argument('--url-phish',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--trees',type=int,default=150)
    parser.add_argument('--max-chars',type=int,default=256)
    parser.add_argument('--binary-features',type=int,default=8192)
    parser.add_argument('--tfidf-features',type=int,default=40000)
    parser.add_argument('--min-df',type=int,default=2)
    args=parser.parse_args()
    if args.output.exists(): raise FileExistsError('Refusing to overwrite report')
    datasets={
      'A':{'path':str(args.phiusiil),'url_column':'URL','label_column':'label',
           'label_map':{'0':1,'1':0},'expected_sha256':A_HASH},
      'B':{'path':str(args.url_phish),'url_column':'url','label_column':'label',
           'label_map':{'0':0,'1':1},'expected_sha256':B_HASH}}
    opts=Options(seed=42,trees=args.trees,max_validation_fpr=.01,use_gpu=False)
    co=CharacterOptions(seed=42,forest_trees=args.trees,max_chars=args.max_chars,
                        binary_max_features=args.binary_features,tfidf_max_features=args.tfidf_features,min_df=args.min_df)
    start=time.monotonic()
    print('Audit and domain split...',flush=True)
    rows,audit=audit_csvs(datasets,seed=opts.seed,invalid_url_policy='drop')
    print('Accepted rows by source:',audit['included_rows'],flush=True)
    print('Fit eight source/character models; threshold from source validation...',flush=True)
    models,selections=fit_character_models(rows,opts,co)
    print('All models fixed; evaluate 16 cells...',flush=True)
    results=evaluate_character_models(rows,models)
    report={'scope':'exploratory real-data experiment; prior test results already observed',
            'source_files_sha256':{'A':A_HASH,'B':B_HASH},'options':asdict(opts),
            'character_options':asdict(co),'dependencies':{n:version(n) for n in ('numpy','pandas','scikit-learn','torch','tldextract')},
            'audit':audit,'validation_selections':selections,'results':results,
            'runtime_seconds':round(time.monotonic()-start,2),
            'note':'Full train/test; source validation thresholds; no target-test tuning; one seed.'}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
    args.output.chmod(0o600)
    print('Completed aggregate report:',args.output,flush=True)
    print('Runtime seconds:',report['runtime_seconds'],flush=True)


if __name__=='__main__': main()
