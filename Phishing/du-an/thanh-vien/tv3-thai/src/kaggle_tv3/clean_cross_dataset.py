"""Cross-source integrity filter and source-artifact ablation.

The input manifest is sensitive and remains in memory. This deliberately does
not change the historical baseline. Group-level exclusions use both sources'
metadata ONLY for integrity auditing, never to fit or pick a model. The
representation deliberately removes source path/query and masks hostname
identities, but remaining structural features can still reveal the source.
"""
from collections import Counter, defaultdict
from urllib.parse import urlsplit
from .url_groups import verify_global_partitions


def source_reduced_url(raw):
    """Replace hostname letters/digits with category symbols; remove other URL parts.

    Uses IDNA ASCII; preserves hostname length, dots and hyphen positions. Port,
    scheme, path, query and fragment do not enter model input. This is a
    deliberately lossy experimental representation, not a safe URL to visit.
    """
    parsed = urlsplit(raw)
    if parsed.scheme.lower() not in ('http', 'https') or not parsed.hostname:
        raise ValueError('Expected pre-audited HTTP(S) URL')
    try:
        host = parsed.hostname.rstrip('.').encode('idna').decode('ascii').lower()
    except UnicodeError as exc:
        raise ValueError('Invalid hostname') from exc
    masked = ''.join('a' if 'a' <= c <= 'z' else '0' if '0' <= c <= '9'
                     else c if c in '.-' else '?' for c in host)
    if not masked or '?' in masked:
        raise ValueError('Expected pre-audited hostname')
    return 'http://' + masked


def clean_manifest(rows):
    """Remove cross-source groups and within-source canonical duplicates.

    A canonical conflict is an error, not a label-voting operation. In each
    source retain the lexicographically smallest raw URL for a canonical key,
    deterministically, without looking at the model or any metric. Returned
    records still contain sensitive originals; never persist them. The split
    of each surviving group is inherited from the original global split.
    """
    if not rows:
        raise ValueError('Empty manifest')
    verify_global_partitions(rows)
    group_sources = defaultdict(set)
    labels = {}
    for r in rows:
        if r['source'] not in ('A', 'B') or r['label'] not in (0, 1):
            raise ValueError('Unexpected source or label')
        if r['url_key'] in labels and labels[r['url_key']] != r['label']:
            raise ValueError('Conflicting labels for canonical URL')
        labels[r['url_key']] = r['label']
        group_sources[r['group']].add(r['source'])
    shared = {group for group, sources in group_sources.items() if len(sources) > 1}
    kept = {}
    excluded_shared = Counter()
    duplicates = Counter()
    for r in rows:
        if r['group'] in shared:
            excluded_shared[(r['source'], r['partition'], r['label'])] += 1
            continue
        key = (r['source'], r['url_key'])
        if key in kept:
            old = kept[key]
            if old['group'] != r['group'] or old['partition'] != r['partition']:
                raise ValueError('Inconsistent canonical identity')
            duplicates[(r['source'], r['partition'], r['label'])] += 1
            if r['url'] < old['url']:
                kept[key] = r
        else:
            kept[key] = r
    result = [dict(kept[k]) for k in sorted(kept)]
    verify_global_partitions(result)
    counts = Counter((r['source'], r['partition'], r['label']) for r in result)
    for s in ('A', 'B'):
        for p in ('train', 'validation', 'test'):
            if any(not counts[(s, p, y)] for y in (0, 1)):
                raise ValueError(f'{s}/{p}: both classes must survive cleaning')
    def table(counter):
        return {s: {p: {str(y): counter[(s, p, y)] for y in (0, 1)}
                    for p in ('train', 'validation', 'test')} for s in ('A', 'B')}
    audit = {'shared_group_count': len(shared), 'removed_shared_group_rows': table(excluded_shared),
             'removed_within_source_duplicates': table(duplicates), 'retained_class_counts': table(counts),
             'remaining_cross_source_groups': len({r['group'] for r in result if r['source']=='A'} &
                                                  {r['group'] for r in result if r['source']=='B'}),
             'policy': 'drop all domains present in both sources; then retain one canonical URL per source',
             'split': 'inherit original global domain split, no repartition'}
    return result, audit


def reduced_manifest(rows):
    """Copy records, replacing model input only; preserve grouping/audit keys."""
    return [dict(r, url=source_reduced_url(r['url'])) for r in rows]
