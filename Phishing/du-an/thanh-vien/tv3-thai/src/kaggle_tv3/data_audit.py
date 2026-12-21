"""URL-only audit and global domain partitioning; never contacts URLs.

Manifest contains raw URLs. Keep it in memory or a protected private location;
this module does not persist it. A/B input hashes and schema are verified before
processing. No training, threshold selection or test evaluation occurs here.
"""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
from importlib.metadata import version

from .url_groups import parse_url, partition_for_group, verify_global_partitions


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def audit_csvs(datasets, seed=42, *, invalid_url_policy='reject'):
    """Return (private manifest, aggregate summary), or fail closed.

    Every source must provide its expected input SHA-256, URL column, label
    column and raw-label mapping. Reject unknown/missing labels, malformed URLs,
    conflicting labels for the same canonical URL, or single-class partitions.
    Identical duplicates are retained and counted. Input integrity is rechecked
    after parsing. With invalid_url_policy="drop", unsupported URLs are excluded
    and counted; labels and conflicts always fail closed. All URLs for a
    registrable domain share one global partition.
    """
    if version('tldextract') != '5.3.0':
        raise ValueError('Audit requires offline PSL snapshot in tldextract==5.3.0')
    if invalid_url_policy not in ('reject', 'drop'):
        raise ValueError('Unknown invalid URL policy')
    if set(datasets) != {'A', 'B'}:
        raise ValueError('Exactly sources A and B are required')
    rows, counts = [], Counter()
    labels_by_url = {}
    raw_groups, raw_urls = defaultdict(set), defaultdict(set)
    input_hashes = {}
    for source in ('A', 'B'):
        item = datasets[source]
        path = Path(item['path'])
        expected = item.get('expected_sha256', '')
        if len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
            raise ValueError(f'{source}: expected SHA-256 is required')
        actual = file_sha256(path)
        if actual != expected:
            raise ValueError(f'{source}: input SHA-256 mismatch')
        input_hashes[source] = actual
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            names = reader.fieldnames
            columns = (item['url_column'], item['label_column'])
            if not names or len(names) != len(set(names)) or any(not x or x not in names for x in columns) or columns[0] == columns[1]:
                raise ValueError(f'{source}: input column schema mismatch')
            for row in reader:
                counts[(source, 'input')] += 1
                raw_url = row.get(columns[0])
                raw_label = row.get(columns[1])
                if raw_label not in item['label_map']:
                    raise ValueError(f'{source}: unknown or missing label; no rows printed')
                label = item['label_map'][raw_label]
                if type(label) is not int or label not in (0, 1):
                    raise ValueError(f'{source}: invalid label mapping')
                try:
                    key, group = parse_url(raw_url)
                except ValueError:
                    counts[(source, 'unsupported_url')] += 1
                    if invalid_url_policy == 'reject':
                        raise ValueError(f'{source}: invalid/unsupported URL; policy review required, no rows printed') from None
                    continue
                if key in labels_by_url and labels_by_url[key] != label:
                    raise ValueError('Conflicting labels for canonical URL; review required, no rows printed')
                labels_by_url[key] = label
                part = partition_for_group(group, seed)
                rows.append({'source': source, 'url': raw_url, 'url_key': key,
                             'group': group, 'partition': part, 'label': label})
                counts[(source, part, label)] += 1
                raw_urls[key].add(source)
                raw_groups[group].add(source)
        if file_sha256(path) != actual:
            raise ValueError(f'{source}: input changed during audit')
    verify_global_partitions(rows)
    for source in ('A', 'B'):
        for part in ('train', 'validation', 'test'):
            if any(counts[(source, part, label)] == 0 for label in (0, 1)):
                raise ValueError(f'{source}/{part}: both classes are required')
    summary = {
        'input_sha256': input_hashes,
        'input_rows': {s: counts[(s, 'input')] for s in ('A', 'B')},
        'excluded_unsupported_urls': {s: counts[(s, 'unsupported_url')] for s in ('A', 'B')},
        'included_rows': {s: counts[(s, 'input')] - counts[(s, 'unsupported_url')] for s in ('A', 'B')},
        'class_counts': {s: {p: {str(label): counts[(s, p, label)] for label in (0, 1)}
                             for p in ('train', 'validation', 'test')} for s in ('A', 'B')},
        'unique_canonical_urls': len(raw_urls),
        'unique_groups': len(raw_groups),
        'cross_source_canonical_urls': sum(len(sources) == 2 for sources in raw_urls.values()),
        'cross_source_groups': sum(len(sources) == 2 for sources in raw_groups.values()),
        'duplicate_rows_global': len(rows) - len(raw_urls),
        'seed': seed,
        'policy': 'global registrable-domain hash 70/15/15; offline PSL; duplicates retained; label conflicts rejected',
        'invalid_url_policy': invalid_url_policy,
    }
    return rows, summary
