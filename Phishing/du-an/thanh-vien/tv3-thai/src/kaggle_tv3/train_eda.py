"""Train-only aggregate URL EDA; never show URLs or domain names.

This module does not request network access, inspect HTML, or touch validation
or test row contents. Plot and summary outputs can still be sensitive in small
cohorts; keep notebook output private and review before sharing.
"""
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np
import matplotlib.pyplot as plt

# Fixed beforehand; values at the last edge are included in the last bin.
_LENGTH_BINS = np.array([0, 32, 64, 96, 128, 192, 256, 384, 512, 768, 1024, np.inf])
_LENGTH_LABELS = ['0–31', '32–63', '64–95', '96–127', '128–191', '192–255',
                  '256–383', '384–511', '512–767', '768–1023', '1024+']
_GROUP_BINS = np.array([1, 2, 5, 10, 25, 50, 100, 500, 1000, np.inf])
_GROUP_LABELS = ['1', '2–4', '5–9', '10–24', '25–49', '50–99', '100–499', '500–999', '1000+']


def summarize_train_eda(manifest):
    """Return fixed-bin summaries of accepted train rows only, no identifiers.

    Counts describe the complete accepted train cohort before the scratch
    notebook's sampling. Duplicates are retained, consistent with audit policy.
    Never read URL, group or label from non-train records.
    """
    cohorts = {s: {k: {'lengths': [], 'https': 0} for k in ('0', '1')} for s in ('A', 'B')}
    group_counts = {s: Counter() for s in ('A', 'B')}
    unique_keys = {s: set() for s in ('A', 'B')}
    for row in manifest:
        if row.get('partition') != 'train':
            continue
        source = row.get('source')
        label = row.get('label')
        if source not in ('A', 'B') or type(label) is not int or label not in (0, 1):
            raise ValueError('Unexpected train source or label')
        url, group, key = row.get('url'), row.get('group'), row.get('url_key')
        if not isinstance(url, str) or not url or not isinstance(group, str) or not group or not isinstance(key, str) or not key:
            raise ValueError('Incomplete train manifest')
        cohort = cohorts[source][str(label)]
        cohort['lengths'].append(len(url))
        cohort['https'] += int(urlsplit(url).scheme.lower() == 'https')
        group_counts[source][group] += 1
        unique_keys[source].add(key)
    result = {'scope': 'accepted_train_only_before_scratch_sampling', 'length_bin_labels': list(_LENGTH_LABELS),
              'group_size_bin_labels': list(_GROUP_LABELS), 'sources': {}}
    for source in ('A', 'B'):
        by_label = {}
        for label in ('0', '1'):
            cohort = cohorts[source][label]
            lengths = np.asarray(cohort['lengths'], dtype=np.int64)
            if not len(lengths):
                raise ValueError(f'{source}/train must contain both classes')
            hist = np.histogram(lengths, bins=_LENGTH_BINS)[0]
            q = np.quantile(lengths, [.25, .50, .75, .95, .99])
            by_label[label] = {'rows': int(len(lengths)), 'https_rows': int(cohort['https']),
                               'https_share': float(cohort['https'] / len(lengths)),
                               'length_min': int(lengths.min()), 'length_max': int(lengths.max()),
                               'length_quantiles': {name: float(value) for name, value in zip(('p25', 'p50', 'p75', 'p95', 'p99'), q)},
                               'length_bin_counts': [int(v) for v in hist]}
        sizes = np.asarray(list(group_counts[source].values()), dtype=np.int64)
        counts = np.histogram(sizes, bins=_GROUP_BINS)[0]
        total = sum(by_label[label]['rows'] for label in ('0', '1'))
        result['sources'][source] = {
            'rows': total, 'classes': by_label,
            'unique_groups': int(len(sizes)),
            'unique_canonical_urls': int(len(unique_keys[source])),
            'duplicate_rows': int(total - len(unique_keys[source])),
            'group_size_bin_counts': [int(v) for v in counts],
        }
    return result


def plot_train_eda(summary, output_dir=None, *, show=True):
    """Create train-only aggregate plots; save PNGs only in a private location."""
    if summary.get('scope') != 'accepted_train_only_before_scratch_sampling':
        raise ValueError('Expected train-only EDA summary')
    if output_dir is not None:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    files = []

    def finish(fig, name):
        fig.tight_layout()
        if output_dir is not None:
            path = output_dir / name
            if path.exists():
                raise FileExistsError('EDA plot exists; use a fresh output directory')
            fig.savefig(path, dpi=160, bbox_inches='tight')
            files.append(str(path))
        if show:
            plt.show()
        plt.close(fig)

    sources, labels = ('A', 'B'), ('0', '1')
    palette = {'0': '#3a86a7', '1': '#e58c45'}
    fig, ax = plt.subplots(figsize=(7, 4))
    positions = np.arange(2); width = 0.34
    for i, label in enumerate(labels):
        heights = [summary['sources'][s]['classes'][label]['rows'] for s in sources]
        ax.bar(positions + (i-.5)*width, heights, width, color=palette[label],
               label='Benign (0)' if label == '0' else 'Phishing (1)')
    ax.set(xticks=positions, xticklabels=sources, xlabel='Nguồn', ylabel='Số dòng',
           title='Phân bố nhãn — train đã audit')
    ax.legend()
    finish(fig, 'eda_01_train_labels.png')

    fig, axes = plt.subplots(1, 2, figsize=(13, 4), sharey=True)
    bins = summary['length_bin_labels']; positions = np.arange(len(bins))
    for ax, source in zip(axes, sources):
        for label in labels:
            item = summary['sources'][source]['classes'][label]
            pct = np.asarray(item['length_bin_counts'], dtype=float) * 100 / item['rows']
            ax.plot(positions, pct, marker='o', color=palette[label],
                    label='Benign (0)' if label == '0' else 'Phishing (1)')
        ax.set(xticks=positions, xticklabels=bins, xlabel='Độ dài URL (ký tự)',
               ylabel='% trong lớp', title=f'{source} — phân bố độ dài train')
        ax.tick_params(axis='x', labelrotation=45, labelsize=7)
        ax.legend(fontsize=8)
    finish(fig, 'eda_02_train_url_length.png')

    fig, axes = plt.subplots(1, 2, figsize=(13, 4), sharey=True)
    bins = summary['group_size_bin_labels']; positions = np.arange(len(bins))
    for ax, source in zip(axes, sources):
        counts = summary['sources'][source]['group_size_bin_counts']
        ax.bar(positions, counts, color='#628b57')
        ax.set(xticks=positions, xticklabels=bins, xlabel='Số URL / nhóm domain',
               ylabel='Số nhóm (symlog)', title=f'{source} — kích thước nhóm train', yscale='symlog')
        ax.tick_params(axis='x', labelrotation=45, labelsize=8)
    finish(fig, 'eda_03_train_group_sizes.png')

    fig, ax = plt.subplots(figsize=(7, 4))
    positions = np.arange(2)
    for i, label in enumerate(labels):
        pct = [100 * summary['sources'][s]['classes'][label]['https_share'] for s in sources]
        ax.bar(positions + (i-.5)*width, pct, width, color=palette[label],
               label='Benign (0)' if label == '0' else 'Phishing (1)')
    ax.set(xticks=positions, xticklabels=sources, ylim=(0, 100), xlabel='Nguồn',
           ylabel='% URL dùng HTTPS', title='Tỷ lệ HTTPS — train theo lớp')
    ax.legend()
    finish(fig, 'eda_04_train_https_share.png')
    return files
