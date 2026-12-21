"""Build a source-only zip for manual upload as a PRIVATE Kaggle dataset.

Run from anywhere: python Phishing/du-an/thanh-vien/tv3-thai/scripts/package_kaggle.py
The archive contains only an explicit allowlist, never notebooks, data or secrets.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FILES = ('src/kaggle_tv3/__init__.py', 'src/kaggle_tv3/setup.py',
         'src/kaggle_tv3/stages.py', 'src/kaggle_tv3/synthetic_demo.py',
         'src/kaggle_tv3/url_groups.py', 'src/kaggle_tv3/uci_source.py',
         'src/kaggle_tv3/data_audit.py', 'src/kaggle_tv3/full_pipeline.py',
         'src/kaggle_tv3/scratch_pipeline.py', 'src/kaggle_tv3/plotting.py',
         'src/kaggle_tv3/train_eda.py', 'src/kaggle_tv3/overview_eda.py',
         'src/kaggle_tv3/character_features.py', 'src/kaggle_tv3/character_variants.py',
         'src/kaggle_tv3/scratch_characters.py', 'src/kaggle_tv3/comparison_tables.py',
         'src/kaggle_tv3/nlp_cross_dataset.py',
         'configs/kaggle.example.json')


def main():
    # Outside the repository; upload manually only after reviewing the contents.
    output = Path.home() / 'tv3-kaggle-source.zip'
    if output.exists():
        raise FileExistsError(f'{output} exists; move it to a safe location before retrying')
    with ZipFile(output, 'x', ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, name)
    print(f'Wrote {output} (source/config example only; review before uploading).')


if __name__ == '__main__':
    main()
