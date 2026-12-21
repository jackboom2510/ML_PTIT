"""Offline-only configuration validation, no network and no dataset content reads."""
from pathlib import Path
import hashlib
import json

SOURCES = ('A', 'B')
DATASET_ROOT = Path('/kaggle/input')
OUTPUT_ROOT = Path('/kaggle/working')


def _resolve_within(path, root):
    resolved = Path(path).resolve()
    root = Path(root).resolve()
    if resolved == root or not resolved.is_relative_to(root):
        raise ValueError(f'Expected a path below {root}')
    return resolved


def load_config(path):
    with open(path, encoding='utf-8') as f:
        config = json.load(f)
    validate_config(config)
    return config


def validate_config(config):
    if set(config.get('datasets', {})) != set(SOURCES):
        raise ValueError('Configure exactly A and B')
    for source in SOURCES:
        item = config['datasets'][source]
        if not isinstance(item.get('path'), str):
            raise ValueError(f'{source}: path must be a string')
        if item['path']:
            # A can be a read-only mounted input or a derived UCI CSV created
            # in Kaggle working/. B must remain a mounted input.
            resolved = Path(item['path']).resolve()
            roots = (DATASET_ROOT, OUTPUT_ROOT) if source == 'A' else (DATASET_ROOT,)
            if not any(resolved != root.resolve() and resolved.is_relative_to(root.resolve()) for root in roots):
                raise ValueError(f'{source}: path outside allowed Kaggle directories')
        if not isinstance(item.get('url_column'), str) or not isinstance(item.get('label_column'), str):
            raise ValueError(f'{source}: column names must be strings')
        mapping = item.get('label_map', {})
        if mapping and (len(mapping) != 2 or any(type(v) is not int for v in mapping.values()) or set(mapping.values()) != {0, 1}):
            raise ValueError(f'{source}: label_map must map exactly two string values to integers 0 and 1')
    _resolve_within(config['output_dir'], OUTPUT_ROOT)
    if type(config.get('approval_confirmed')) is not bool:
        raise ValueError('approval_confirmed must be boolean')


def preflight(config):
    """Check inputs/dependencies only; do not load dataset, create output or start training."""
    import importlib.util
    import platform
    validate_config(config)
    sources = {}
    for source in SOURCES:
        item = config['datasets'][source]
        p = item['path']
        sources[source] = {
            'path_configured': bool(p),
            'file_exists': bool(p and Path(p).is_file()),
            'columns_configured': bool(item['url_column'] and item['label_column']),
            'label_map_configured': bool(item['label_map']),
        }
    return {'python': platform.python_version(), 'kaggle_runtime': Path('/kaggle').is_dir(),
            'libraries': {name: importlib.util.find_spec(name) is not None
                          for name in ('pandas', 'numpy', 'sklearn', 'torch', 'tldextract', 'ucimlrepo')},
            'approval_confirmed': config['approval_confirmed'], 'sources': sources}


def require_approved(config):
    validate_config(config)
    if not config['approval_confirmed']:
        raise PermissionError('G0/G1/G2 chưa được xác nhận; không đọc dữ liệu hoặc train.')
    for source, state in preflight(config)['sources'].items():
        if not all(state.values()):
            raise ValueError(f'{source}: cần điền đường dẫn, cột, mapping và gắn file.')


def config_fingerprint(config):
    """Track configuration identity, not approval or code/data integrity."""
    raw = json.dumps(config, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()
