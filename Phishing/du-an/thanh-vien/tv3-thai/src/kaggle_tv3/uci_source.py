"""Optional UCI 967 acquisition for a Kaggle runtime with approved Internet access.

This creates a DERIVED URL-and-original-label CSV, never the original UCI CSV.
It does not audit leakage, validate licence for third-party content, train, or
unlock any real-data gate. Files can contain sensitive or malicious URL strings.
"""
from pathlib import Path
import hashlib
import os

WORK_ROOT = Path('/kaggle/working')


def fetch_phiusiil_url_labels(output_path, *, confirm_download=False):
    """Fetch UCI 967 and save only URL and original label to a new private CSV.

    Actual network access is performed by ucimlrepo. The output is restricted to
    Kaggle's working directory; existing files are never replaced. Raw target
    values (0 phishing, 1 legitimate per UCI) are preserved for explicit mapping.
    The returned hash is for the generated CSV, NOT the original UCI download.
    """
    if confirm_download is not True:
        raise PermissionError('Explicit consent is required before network access')
    root = WORK_ROOT.resolve()
    output = Path(output_path).resolve()
    if output == root or not output.is_relative_to(root) or output.suffix.lower() != '.csv':
        raise ValueError('Output must be a CSV file under /kaggle/working')
    if not output.parent.is_dir():
        raise FileNotFoundError('Output parent must already exist')
    if output.exists():
        raise FileExistsError('Output already exists; refusing to overwrite')

    # Import only after consent and path validation. Kaggle must provide or
    # install this dependency through an approved workflow.
    from ucimlrepo import fetch_ucirepo
    import pandas as pd

    dataset = fetch_ucirepo(id=967)
    features, targets = dataset.data.features, dataset.data.targets
    if features is None or targets is None or 'URL' not in features.columns:
        raise ValueError('UCI response lacks the expected URL and target columns')
    if len(features) != len(targets) or len(targets.columns) != 1:
        raise ValueError('UCI feature/target shape does not match expected schema')
    urls = features['URL'].reset_index(drop=True)
    labels = targets.iloc[:, 0].reset_index(drop=True)
    if urls.isna().any() or labels.isna().any() or not labels.isin([0, 1]).all():
        raise ValueError('Unexpected missing URLs or labels; audit needed before export')
    # Preserve source labels. Do not print any rows or the URL column.
    output_frame = pd.DataFrame({'URL': urls, 'label_raw': labels.astype('int64')})
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as stream:
            output_frame.to_csv(stream, index=False)
        digest = hashlib.sha256()
        with output.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    return {
        'source': 'UCI 967',
        'rows': len(output_frame),
        'target_name_from_uci': str(targets.columns[0]),
        'output_columns': ['URL', 'label_raw'],
        'derived_file_sha256': digest.hexdigest(),
        'raw_label_mapping': {'0': 'phishing', '1': 'legitimate'},
    }
