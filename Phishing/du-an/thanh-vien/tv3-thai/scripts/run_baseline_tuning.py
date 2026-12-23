"""Run the pre-registered baseline tuning protocol; aggregate JSON only."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from kaggle_tv3.baseline_tuning import run
from kaggle_tv3.data_audit import audit_csvs

A_HASH = 'a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
B_HASH = 'd68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phiusiil', type=Path, required=True)
    parser.add_argument('--url-phish', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--threads', type=int, default=2)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Output must be a new file')
    if args.threads < 1:
        raise ValueError('threads must be positive')
    datasets = {
        'A': {'path': str(args.phiusiil), 'url_column': 'URL', 'label_column': 'label',
              'label_map': {'0': 1, '1': 0}, 'expected_sha256': A_HASH},
        'B': {'path': str(args.url_phish), 'url_column': 'url', 'label_column': 'label',
              'label_map': {'0': 0, '1': 1}, 'expected_sha256': B_HASH}}
    start = time.monotonic()
    print('Auditing input fingerprints and global groups...', flush=True)
    rows, audit = audit_csvs(datasets, seed=42, invalid_url_policy='drop')
    old = json.loads((ROOT / 'ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
    for key in ('input_sha256', 'input_rows', 'excluded_unsupported_urls', 'class_counts',
                'cross_source_canonical_urls', 'cross_source_groups'):
        if audit[key] != old['audit'][key]:
            raise ValueError(f'Audit differs from baseline on {key}')
    print('Audit matches original baseline. Starting protocol...', flush=True)
    result = run(rows, threads=args.threads, progress=lambda message: print(message, flush=True))
    result.update({'scope': 'exploratory; original test previously observed; no CNN tuning',
        'protocol': 'PROTOCOL-KIEM-DINH-SIEU-THAM-SO.md', 'audit': audit,
        'options': {'seed': 42, 'folds': 3, 'selection': 'mean held-out AP',
                    'threads': args.threads, 'threshold_max_fpr': 0.01},
        'versions': {'python': platform.python_version(),
                     **{p: version(p) for p in ('numpy', 'scikit-learn', 'tldextract')}},
        'runtime_seconds': round(time.monotonic() - start, 2)})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as out:
        os.chmod(args.output, 0o600)
        json.dump(result, out, ensure_ascii=False, indent=2, allow_nan=False)
        out.write('\n')
    print('Saved aggregate JSON; no raw URLs, domains or row-level scores.', flush=True)


if __name__ == '__main__':
    main()
