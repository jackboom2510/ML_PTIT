"""Two-source quality overview and advanced train-only descriptive EDA.

Raw overview is explicitly all-row dataset quality, including the future test
cohort. It is NOT for choosing models, features, thresholds or a split. Advanced
lexical analysis is strictly train-only. All outputs are aggregates; URLs,
domain names and column values never leave memory. No network/DNS/HTML.
"""
from collections import Counter, defaultdict
from importlib.metadata import version
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit
import csv
import math
import numpy as np
import matplotlib.pyplot as plt

from .data_audit import file_sha256
from .url_groups import parse_url


def _invalid_url_kind(raw):
    """Classify rejected URLs without returning or printing their contents."""
    if not isinstance(raw, str) or not raw or not raw.strip(): return 'missing_url'
    if raw != raw.strip(): return 'surrounding_whitespace'
    if any(ord(c) < 32 or ord(c) == 127 for c in raw): return 'control_character'
    try:
        parts = urlsplit(raw)
        if not parts.scheme: return 'missing_scheme'
        if parts.scheme.lower() not in ('http', 'https'): return 'unsupported_scheme'
        if not parts.netloc or not parts.hostname: return 'missing_host'
        if parts.username is not None or parts.password is not None: return 'credentials_in_authority'
        _ = parts.port
        try: ip_address(parts.hostname.rstrip('.'))
        except ValueError: pass
        else: return 'ip_host'
    except (ValueError, UnicodeError):
        return 'invalid_authority_or_port'
    return 'invalid_or_unregistrable_host'


def inspect_raw_sources(datasets):
    """Hash-verify and profile both CSVs without exposing raw fields.

    Missing tokens are blank, whitespace-only, NA, N/A, null, none or nan
    (case-insensitive). Column missingness is recorded by 1-based index rather
    than name to avoid leaking an unexpected value in a malformed header.
    URL overlap uses the canonicalization in parse_url and excludes unsupported
    URLs. Missing/unknown labels are counted, never echoed. Does not change or
    drop rows and does not relax the subsequent fail-closed audit.
    """
    if version('tldextract') != '5.3.0': raise ValueError('Requires tldextract==5.3.0')
    if set(datasets) != {'A', 'B'}: raise ValueError('Exactly sources A and B required')
    digests = {}
    for source in ('A', 'B'):
        item = datasets[source]; expected = item.get('expected_sha256', '')
        mapping = item.get('label_map', {})
        if not isinstance(expected, str) or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
            raise ValueError(f'{source}: expected SHA-256 required')
        if len(mapping) != 2 or any(type(v) is not int for v in mapping.values()) or set(mapping.values()) != {0, 1}:
            raise ValueError(f'{source}: invalid label mapping')
        digest = file_sha256(item['path'])
        if digest != expected: raise ValueError(f'{source}: input SHA-256 mismatch')
        digests[source] = digest

    urls = {s: set() for s in ('A', 'B')}; groups = {s: set() for s in ('A', 'B')}
    url_labels = {s: defaultdict(set) for s in ('A', 'B')}
    group_labels = {s: defaultdict(set) for s in ('A', 'B')}
    result = {'scope': 'all_raw_rows_quality_only_includes_future_test',
              'missing_definition': 'blank or case-insensitive NA/N/A/null/none/nan',
              'canonicalization': 'offline parse_url; unsupported URLs excluded from overlap',
              'sources': {}}
    missing_tokens = {'', 'na', 'n/a', 'null', 'none', 'nan'}
    for source in ('A', 'B'):
        item = datasets[source]; reasons = Counter(); labels = Counter(); missing = []
        malformed = 0; total = 0; valid = 0; duplicate_rows = 0
        with Path(item['path']).open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f); names = reader.fieldnames
            cols = (item['url_column'], item['label_column'])
            if not names or len(names) != len(set(names)) or any(not c or c not in names for c in cols) or cols[0] == cols[1]:
                raise ValueError(f'{source}: input column schema mismatch')
            missing = [0] * len(names)
            for row in reader:
                total += 1
                if row.get(None) is not None or any(row.get(name) is None for name in names): malformed += 1
                for i, name in enumerate(names):
                    value = row.get(name)
                    if value is None or value.strip().lower() in missing_tokens: missing[i] += 1
                raw_label = row.get(cols[1]); label = item['label_map'].get(raw_label)
                if label is None: labels['unmapped'] += 1
                else: labels[str(label)] += 1
                raw_url = row.get(cols[0])
                try: key, group = parse_url(raw_url)
                except ValueError:
                    reasons[_invalid_url_kind(raw_url)] += 1
                    continue
                valid += 1
                if key in urls[source]: duplicate_rows += 1
                urls[source].add(key); groups[source].add(group)
                if label is not None:
                    url_labels[source][key].add(label); group_labels[source][group].add(label)
        if file_sha256(item['path']) != digests[source]: raise ValueError(f'{source}: input changed during overview')
        result['sources'][source] = {
            'sha256': digests[source], 'size_bytes': Path(item['path']).stat().st_size,
            'rows': total, 'column_count': len(names),
            'url_column_index_1based': names.index(cols[0])+1,
            'label_column_index_1based': names.index(cols[1])+1,
            'column_missing_counts_1based': [int(n) for n in missing],
            'malformed_row_count': malformed,
            'labels_mapped': {'0': labels['0'], '1': labels['1'], 'unmapped': labels['unmapped']},
            'valid_urls': valid, 'unsupported_urls': int(sum(reasons.values())),
            'unsupported_reason_counts': dict(sorted(reasons.items())),
            'unique_canonical_urls': len(urls[source]), 'duplicate_canonical_url_rows': duplicate_rows,
            'unique_registrable_domains': len(groups[source]),
            'mixed_label_canonical_urls': sum(len(v) > 1 for v in url_labels[source].values()),
            'mixed_label_domain_groups': sum(len(v) > 1 for v in group_labels[source].values()),
        }
    shared_urls = urls['A'] & urls['B']; shared_groups = groups['A'] & groups['B']
    conflict = sum(len(url_labels['A'].get(k, set()) | url_labels['B'].get(k, set())) > 1 for k in shared_urls)
    result['overlap'] = {
        'shared_canonical_urls': len(shared_urls), 'url_only_A': len(urls['A'] - urls['B']),
        'url_only_B': len(urls['B'] - urls['A']),
        'shared_domain_groups': len(shared_groups), 'domain_only_A': len(groups['A'] - groups['B']),
        'domain_only_B': len(groups['B'] - groups['A']),
        'shared_urls_with_conflicting_labels': conflict,
    }
    return result


_FEATURES = ('url_length', 'host_length', 'path_length', 'query_length',
             'digit_fraction', 'special_fraction', 'entropy', 'dot_count')
_FLAGS = ('https', 'has_query', 'has_digit', 'has_hyphen', 'has_percent', 'has_nonascii')
_LENGTH_EDGES = np.array([0, 32, 64, 96, 128, 192, 256, 384, 512, 768, 1024, np.inf])
_ENTROPY_EDGES = np.array([0, 1, 2, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, np.inf])


def _url_feature_values(url):
    p = urlsplit(url); n = max(1, len(url)); counts = Counter(url)
    entropy = -sum((v/n)*math.log2(v/n) for v in counts.values())
    return [len(url), len(p.hostname or ''), len(p.path), len(p.query),
            sum(c.isdigit() for c in url)/n, sum(not c.isalnum() for c in url)/n,
            entropy, url.count('.')], [int(p.scheme.lower() == 'https'), int(bool(p.query)),
            int(any(c.isdigit() for c in url)), int('-' in url), int('%' in url),
            int(any(ord(c) > 127 for c in url))]


def _js_divergence(a, b):
    """Jensen–Shannon divergence in bits for fixed bins, zero terms omitted."""
    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)
    if not a.sum() or not b.sum(): return None
    a = a/a.sum(); b = b/b.sum(); m = (a+b)/2
    aa = a > 0; bb = b > 0
    return float((np.sum(a[aa]*np.log2(a[aa]/m[aa])) + np.sum(b[bb]*np.log2(b[bb]/m[bb])))/2)


def summarize_advanced_train(manifest):
    """Compute per-source/class lexical summaries and A/B shift from train only."""
    vectors = {s: {label: [] for label in ('0','1')} for s in ('A','B')}
    flags = {s: {label: np.zeros(len(_FLAGS), dtype=np.int64) for label in ('0','1')} for s in ('A','B')}
    for row in manifest:
        if row.get('partition') != 'train': continue
        source, label = row.get('source'), row.get('label')
        if source not in ('A','B') or type(label) is not int or label not in (0,1):
            raise ValueError('Invalid train source/label')
        url = row.get('url')
        if not isinstance(url, str) or not url: raise ValueError('Invalid train URL')
        x, f = _url_feature_values(url); key = str(label)
        vectors[source][key].append(x); flags[source][key] += f
    result = {'scope': 'accepted_train_only_before_scratch_sampling', 'features': list(_FEATURES),
              'flag_names': list(_FLAGS), 'sources': {}}
    histograms = {}
    for source in ('A','B'):
        by_class = {}; arrays = []
        for label in ('0','1'):
            arr = np.asarray(vectors[source][label], dtype=float)
            if arr.ndim != 2 or not len(arr): raise ValueError('Both classes required in train')
            arrays.append(arr)
            q = np.quantile(arr, [.25, .50, .75, .95], axis=0)
            stats = {name: {'mean': float(arr[:,i].mean()), 'p25': float(q[0,i]),
                            'median': float(q[1,i]), 'p75': float(q[2,i]), 'p95': float(q[3,i])}
                     for i,name in enumerate(_FEATURES)}
            by_class[label] = {'rows': len(arr), 'feature_stats': stats,
                               'flag_rates': {name: float(flags[source][label][i]/len(arr)) for i,name in enumerate(_FLAGS)}}
            histograms[(source,label,'url_length')] = np.histogram(arr[:,0], bins=_LENGTH_EDGES)[0]
            histograms[(source,label,'entropy')] = np.histogram(arr[:,6], bins=_ENTROPY_EDGES)[0]
        all_rows = np.concatenate(arrays, axis=0)
        for i, name, edges in ((0,'url_length',_LENGTH_EDGES),(6,'entropy',_ENTROPY_EDGES)):
            histograms[(source,'all',name)] = np.histogram(all_rows[:,i], bins=edges)[0]
        centered = all_rows - all_rows.mean(axis=0)
        cov = centered.T @ centered
        scale = np.sqrt(np.diag(cov)); denom = np.outer(scale, scale)
        corr = np.divide(cov, denom, out=np.zeros_like(cov), where=denom>0)
        corr = np.clip(corr, -1, 1)
        matrix = [[None if denom[i,j] == 0 else float(corr[i,j]) for j in range(len(_FEATURES))] for i in range(len(_FEATURES))]
        result['sources'][source] = {'classes': by_class, 'pearson_train_all_rows': matrix}
    result['js_divergence_bits'] = {
        name: {label: _js_divergence(histograms[('A',label,name)], histograms[('B',label,name)])
               for label in ('all','0','1')} for name in ('url_length','entropy')}
    result['notes'] = 'Train-only; duplicates retained; Pearson is descriptive, JS uses fixed bins and is not a significance test.'
    return result


def _plot_writer(output_dir, show):
    if output_dir is not None:
        output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    files = []
    def finish(fig, name, *, tight=True):
        if tight: fig.tight_layout()
        if output_dir is not None:
            path = output_dir/name
            if path.exists(): raise FileExistsError('Use a fresh output directory')
            fig.savefig(path,dpi=160,bbox_inches='tight'); files.append(str(path))
        if show: plt.show()
        plt.close(fig)
    return files, finish


def plot_dataset_overview(raw, output_dir=None, *, show=True):
    """Plot all-row data quality, even when the downstream audit will fail."""
    if raw.get('scope') != 'all_raw_rows_quality_only_includes_future_test': raise ValueError('Expected raw overview')
    files, finish = _plot_writer(output_dir, show)
    src = ('A','B'); x = np.arange(2); width = .22
    fig, ax = plt.subplots(figsize=(7,4))
    for i, (key,title,color) in enumerate((('0','Benign','#3a86a7'),('1','Phishing','#e58c45'),('unmapped','Nhãn không map','#888888'))):
        ax.bar(x+(i-1)*width,[raw['sources'][s]['labels_mapped'][key] for s in src],width,label=title,color=color)
    ax.set(xticks=x,xticklabels=src,title='Tất cả dòng gốc: phân bố nhãn (chỉ kiểm chất lượng)',ylabel='Số dòng'); ax.legend()
    finish(fig,'eda_05_raw_label_balance.png')

    fig, ax = plt.subplots(figsize=(7,4)); width=.32
    for i,(key,title,color) in enumerate((('unsupported_urls','URL không hỗ trợ','#d96c53'),('malformed_row_count','Dòng sai số cột','#9370ab'))):
        vals=[100*raw['sources'][s][key]/raw['sources'][s]['rows'] if raw['sources'][s]['rows'] else 0 for s in src]
        ax.bar(x+(i-.5)*width,vals,width,label=title,color=color)
    ax.set(xticks=x,xticklabels=src,title='Tất cả dòng gốc: chỉ báo chất lượng',ylabel='% dòng'); ax.legend(fontsize=8)
    finish(fig,'eda_06_raw_quality.png')

    fig, axes = plt.subplots(1,2,figsize=(10,4))
    for ax, prefix, title in ((axes[0],'url','URL chuẩn hóa'),(axes[1],'domain','Nhóm domain')):
        counts=[raw['overlap'][prefix+'_only_A'],raw['overlap']['shared_canonical_urls' if prefix=='url' else 'shared_domain_groups'],raw['overlap'][prefix+'_only_B']]
        ax.bar(['Chỉ A','Chung','Chỉ B'],counts,color=['#3a86a7','#7c6ab0','#e58c45'])
        ax.set(title=title+' — duy nhất',ylabel='Số lượng')
    finish(fig,'eda_07_raw_overlap.png')

    fig, axes = plt.subplots(1,2,figsize=(12,4))
    for ax,s in zip(axes,src):
        item=raw['sources'][s]; counts=np.asarray(item['column_missing_counts_1based'])
        indexes=np.argsort(-counts,kind='stable')[:min(10,len(counts))]
        percentages=100*counts[indexes]/item['rows'] if item['rows'] else counts[indexes]
        ax.bar([str(i+1) for i in indexes],percentages,color='#8b79a6')
        ax.set(title=f'{s} — tối đa 10 cột thiếu nhiều nhất',xlabel='Chỉ số cột 1-based',ylabel='% thiếu',ylim=(0,100))
    finish(fig,'eda_08_raw_missing_columns.png')

    return files


def plot_advanced_train(train, output_dir=None, *, show=True):
    """Plot lexical feature relationships and source shift on train only."""
    if train.get('scope') != 'accepted_train_only_before_scratch_sampling': raise ValueError('Expected train overview')
    files, finish = _plot_writer(output_dir, show)
    src = ('A', 'B')
    flag_names=train['flag_names']; positions=np.arange(len(flag_names)); fig,axes=plt.subplots(1,2,figsize=(13,4),sharey=True)
    for ax,s in zip(axes,src):
        for i,label in enumerate(('0','1')):
            values=[100*train['sources'][s]['classes'][label]['flag_rates'][name] for name in flag_names]
            ax.bar(positions+(i-.5)*.38,values,.38,label='Benign' if label=='0' else 'Phishing')
        ax.set(xticks=positions,xticklabels=flag_names,ylim=(0,100),ylabel='% trong lớp',title=f'{s} — đặc trưng URL train')
        ax.tick_params(axis='x',labelrotation=35,labelsize=8); ax.legend()
    finish(fig,'eda_09_train_url_indicators.png')

    fig,axes=plt.subplots(1,2,figsize=(12,4),squeeze=False,layout='constrained')
    for ax,s in zip(axes[0],src):
        matrix=np.array([[np.nan if v is None else v for v in row] for row in train['sources'][s]['pearson_train_all_rows']])
        im=ax.imshow(matrix,vmin=-1,vmax=1,cmap='coolwarm')
        ax.set(xticks=range(len(_FEATURES)),xticklabels=_FEATURES,yticks=range(len(_FEATURES)),yticklabels=_FEATURES,title=f'{s} — Pearson train')
        ax.tick_params(axis='x',labelrotation=60,labelsize=7); ax.tick_params(axis='y',labelsize=7)
    fig.colorbar(im,ax=axes.ravel().tolist(),shrink=.8,label='r; ô trống = không xác định')
    finish(fig,'eda_10_train_pearson.png',tight=False)

    fig,ax=plt.subplots(figsize=(8,4)); labels=('all','0','1'); pos=np.arange(3)
    for i,name in enumerate(('url_length','entropy')):
        vals=[train['js_divergence_bits'][name][lab] for lab in labels]
        ax.bar(pos+(i-.5)*.35,[0 if v is None else v for v in vals],.35,label=name)
    ax.set(xticks=pos,xticklabels=['Tổng','Benign','Phishing'],ylim=(0,1),ylabel='Jensen–Shannon divergence (bit)',title='Khác biệt A/B trên train (fixed bins)'); ax.legend()
    finish(fig,'eda_11_train_ab_shift.png')
    return files


def plot_advanced_eda(raw, train, output_dir=None, *, show=True):
    """Convenience wrapper for the independent quality and train plots."""
    return (plot_dataset_overview(raw, output_dir, show=show) +
            plot_advanced_train(train, output_dir, show=show))
