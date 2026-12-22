"""Exploratory URL-only ablations. Development rows only; no test evaluator.

Audit must see URL strings (not labels) for all partitions to enforce grouping
and root-normalized key isolation. Invalid URLs cannot be partitioned. No
per-row URL, group, model or score is returned in public output. In-memory
checks are not a security boundary or an independent test-lock.
"""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from importlib.metadata import version
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
    confusion_matrix, f1_score, precision_recall_curve, precision_score,
    recall_score, roc_auc_score, roc_curve)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .data_audit import file_sha256
from .full_pipeline import Options, _feature, _threshold
from .url_groups import parse_url, partition_for_group, verify_global_partitions

VIEWS = ('V0', 'V1', 'V2', 'V3')
MODELS = ('RF', 'LinearSVC')
SOURCES = ('A', 'B')
DEV_PARTS = ('train', 'validation')
MIN_SUBGROUP_ROWS = 30
MIN_SUBGROUP_GROUPS = 5
CURVE_GRID = (0., .001, .005, .01, .02, .05, .1, .2, .4, .6, .8, 1.)
HOST_FEATURES = ('host_length', 'digits', 'letters', 'dot', 'hyphen',
                 'underscore', 'percent', 'at', 'entropy')


def normalize_root(url):
    """Insert a slash at an empty HTTP(S) root without rewriting other bytes.

    This is a modeling view, not a change to an observed label or URL identity.
    It does not handle other schemes, IP literals or malformed URLs. parse_url
    applies the project parser and PSL policy offline; errors never print URL.
    """
    parse_url(url)
    parsed = urlsplit(url)
    if parsed.path:
        return url
    match = re.match(r'^https?://[^/?#]+', url, re.IGNORECASE)
    if not match:
        raise ValueError('Unsupported root URL; input omitted')
    return url[:match.end()] + '/' + url[match.end():]


def _entropy(text):
    n = len(text)
    return -sum((v/n) * math.log2(v/n) for v in Counter(text).values()) if n else 0.0


def host_features(url):
    host = urlsplit(url).hostname
    if not host:
        raise ValueError('Missing URL hostname; input omitted')
    return [len(host), sum(c.isdigit() for c in host), sum(c.isalpha() for c in host),
            *(host.count(c) for c in ('.', '-', '_', '%', '@')), _entropy(host)]


def extract_view(url, view):
    if view == 'V0':
        return _feature(url)
    if view == 'V1':
        feature = _feature(url)
        return feature[:15] + feature[16:]
    if view == 'V2':
        return host_features(url)
    if view == 'V3':
        return _feature(normalize_root(url))
    raise ValueError('Unknown view')


def audit_development_csvs(datasets, seed=42):
    """Read URL for global audit, but never access labels for test/invalid rows.

    `datasets` metadata has path, url_column, label_column, label_map and
    expected_sha256. Test/invalid labels are intentionally not checked. Conflicts
    detected between development rows on original keys abort; normalized-key
    conflicts are counted and block V3 at fit time.
    Returned raw development rows stay private to caller.
    """
    if version('tldextract') != '5.3.0':
        raise ValueError('Expected tldextract==5.3.0 offline PSL')
    if set(datasets) != set(SOURCES):
        raise ValueError('Exactly sources A/B are required')
    rows, counts = [], Counter()
    key_parts, normalized_parts = {}, {}
    key_labels, normalized_labels = {}, {}
    normalized_conflict_keys = set()
    # These sets let us measure distinct original keys that merge under V3.
    normalized_origins = defaultdict(set)
    input_hashes = {}
    for source in SOURCES:
        spec = datasets[source]
        path = Path(spec['path'])
        expected = spec.get('expected_sha256', '')
        if len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
            raise ValueError(f'{source}: invalid expected hash')
        actual = file_sha256(path)
        if actual != expected:
            raise ValueError(f'{source}: input SHA-256 mismatch')
        input_hashes[source] = actual
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream)
            header = next(reader, None)
            columns = (spec['url_column'], spec['label_column'])
            if not header or len(header) != len(set(header)) or columns[0] == columns[1] or any(c not in header for c in columns):
                raise ValueError(f'{source}: invalid input schema')
            url_idx, label_idx = (header.index(c) for c in columns)
            for row in reader:
                counts[(source, 'input')] += 1
                if len(row) != len(header):
                    raise ValueError(f'{source}: invalid row schema; input omitted')
                try:
                    raw = row[url_idx]
                    key, group = parse_url(raw)
                except ValueError:
                    counts[(source, 'unsupported')] += 1
                    continue  # do not inspect label on unpartitionable rows
                part = partition_for_group(group, seed)
                normalized_key, normalized_group = parse_url(normalize_root(raw))
                if normalized_group != group:
                    raise ValueError('Root normalization changed grouping')
                for mapping, check_key in ((key_parts, key), (normalized_parts, normalized_key)):
                    if check_key in mapping and mapping[check_key] != part:
                        raise ValueError('A URL key crosses partitions; input omitted')
                    mapping[check_key] = part
                normalized_origins[normalized_key].add(key)
                if part == 'test':
                    counts[(source, 'test_excluded')] += 1
                    continue  # Crucially row[label_idx] is not accessed on test
                raw_label = row[label_idx]
                if raw_label not in spec['label_map']:
                    raise ValueError(f'{source}: unknown development label; input omitted')
                label = spec['label_map'][raw_label]
                if type(label) is not int or label not in (0, 1):
                    raise ValueError(f'{source}: invalid label mapping')
                if key in key_labels and key_labels[key] != label:
                    raise ValueError('Conflicting development labels for original key')
                key_labels[key] = label
                if normalized_key in normalized_labels and normalized_labels[normalized_key] != label:
                    normalized_conflict_keys.add(normalized_key)
                else:
                    normalized_labels[normalized_key] = label
                rows.append({'source': source, 'url': raw, 'url_key': key,
                             'group': group, 'partition': part, 'label': label})
                counts[(source, part, label)] += 1
        if file_sha256(path) != actual:
            raise ValueError(f'{source}: input changed during audit')
    validate_development_rows(rows)
    summary = {
        'input_sha256': input_hashes,
        'input_rows': {s: counts[(s, 'input')] for s in SOURCES},
        'unsupported_url_rows_unpartitionable': {s: counts[(s, 'unsupported')] for s in SOURCES},
        'test_rows_excluded_without_reading_labels': {s: counts[(s, 'test_excluded')] for s in SOURCES},
        'dev_class_counts': {s: {p: {str(y): counts[(s, p, y)] for y in (0, 1)} for p in DEV_PARTS} for s in SOURCES},
        'root_normalized_keys_with_multiple_original_keys_all_partitions': sum(len(v) > 1 for v in normalized_origins.values()),
        'root_normalized_development_label_conflicts_detected': bool(normalized_conflict_keys),
        'root_normalized_development_conflict_key_count': len(normalized_conflict_keys) if len(normalized_conflict_keys) >= MIN_SUBGROUP_ROWS else ('suppressed_below_30' if normalized_conflict_keys else 0),
        'seed': seed,
        'policy': 'offline PSL; global domain partition; test and unsupported labels not inspected; original development label conflicts reject; V3 blocked on normalized label conflicts; duplicates retained',
        'caveat': 'full URL strings used only for global audit, including test; no test label or test feature/score used',
    }
    return rows, summary


def validate_development_rows(rows):
    if not rows:
        raise ValueError('Empty development rows')
    for row in rows:
        if row.get('source') not in SOURCES or row.get('partition') not in DEV_PARTS:
            raise ValueError('Only A/B train and validation rows allowed; test forbidden')
        if type(row.get('label')) is not int or row['label'] not in (0, 1):
            raise ValueError('Development labels must be 0/1 integers')
    verify_global_partitions(rows)
    for source in SOURCES:
        for part in DEV_PARTS:
            if {r['label'] for r in rows if r['source'] == source and r['partition'] == part} != {0, 1}:
                raise ValueError(f'{source}/{part} requires both classes')


def _matrix(rows, view):
    return np.asarray([extract_view(r['url'], view) for r in rows], dtype=np.float32)


def _scores(model, name, x):
    return model.predict_proba(x)[:, 1] if name == 'RF' else model.decision_function(x)


def _arrays(rows):
    return np.asarray([r['label'] for r in rows], dtype=np.int64)


def fit_development(rows, *, seed=42, trees=150, threads=2, views=VIEWS):
    """Fit all requested source models before cross-validation evaluation."""
    validate_development_rows(rows)
    views = tuple(views)
    if not views or len(set(views)) != len(views) or 'V0' not in views or any(v not in VIEWS for v in views):
        raise ValueError('Views must include V0 and be a unique known subset')
    if 'V3' in views:
        normalized_labels = {}
        for row in rows:
            key,_ = parse_url(normalize_root(row['url']))
            if key in normalized_labels and normalized_labels[key] != row['label']:
                raise ValueError('V3 blocked: root-normalized development label conflict')
            normalized_labels[key] = row['label']
    if trees < 1 or threads < 1:
        raise ValueError('trees and threads must be positive')
    opts = Options(seed=seed, trees=trees, min_validation_negatives=100,
                   min_validation_negative_groups=30, max_validation_fpr=.01,
                   use_gpu=False)
    by_part = {(s,p): [r for r in rows if r['source']==s and r['partition']==p]
               for s in SOURCES for p in DEV_PARTS}
    # Matrices and models remain in memory; no target-validation labels are used
    # to fit the other source's model or threshold.
    matrices = {(view,s,p): _matrix(by_part[(s,p)],view) for view in views for s in SOURCES for p in DEV_PARTS}
    fitted = {}
    for view in views:
        for source in SOURCES:
            train, val = by_part[(source,'train')], by_part[(source,'validation')]
            x, y = matrices[(view,source,'train')], _arrays(train)
            vx = matrices[(view,source,'validation')]
            for name in MODELS:
                model = (RandomForestClassifier(n_estimators=trees, n_jobs=threads, random_state=seed)
                         if name == 'RF' else make_pipeline(StandardScaler(),
                              LinearSVC(random_state=seed, max_iter=10000)))
                model.fit(x,y)
                threshold, method = _threshold(val,_scores(model,name,vx),.5 if name=='RF' else 0.,opts)
                fitted[(view,name,source)] = {'model':model,'threshold':threshold,'threshold_method':method}
    return fitted, by_part, matrices


def _counts_metrics(y, pred):
    tn,fp,fn,tp = confusion_matrix(y,pred,labels=[0,1]).ravel().tolist()
    return {'tn':tn,'fp':fp,'fn':fn,'tp':tp,
            'fpr': fp/(fp+tn) if fp+tn else None,
            'precision':float(precision_score(y,pred,zero_division=0)),
            'recall':float(recall_score(y,pred,zero_division=0)),
            'f1':float(f1_score(y,pred,zero_division=0))}


def _safe_group(mask, rows):
    return int(mask.sum()) >= MIN_SUBGROUP_ROWS and len({rows[i]['group'] for i in np.flatnonzero(mask)}) >= MIN_SUBGROUP_GROUPS


def _curves(y, score):
    fpr,tpr,_ = roc_curve(y,score,drop_intermediate=False)
    precision,recall,_ = precision_recall_curve(y,score)
    # Fixed grids (not individual sample thresholds). PR is the max-precision
    # envelope for recall >= requested level, not scikit-learn average precision.
    roc = [{'fpr_cap':g,'max_recall':float(np.max(tpr[fpr<=g]))} for g in CURVE_GRID]
    pr = [{'min_recall':g,'max_precision':float(np.max(precision[recall>=g]))} for g in CURVE_GRID]
    return roc,pr


def _summarize(y, score, rows, threshold):
    pred=score>=threshold
    group_count = {str(label):len({r['group'] for r in rows if r['label']==label}) for label in (0,1)}
    if any(not _safe_group(y==label,rows) for label in (0,1)):
        return {'status':'suppressed_insufficient_class_support_or_groups'}
    out={'status':'ok','support':len(y),'class_counts':{str(label):int((y==label).sum()) for label in (0,1)},
         'class_group_counts':group_count, **_counts_metrics(y,pred),
         'balanced_accuracy':float(balanced_accuracy_score(y,pred)),
         'average_precision':float(average_precision_score(y,score)),
         'roc_auc':float(roc_auc_score(y,score)),
         'standardized_partial_roc_auc_fpr_001':float(roc_auc_score(y,score,max_fpr=.01)),
         'score_quantiles_by_class':{str(label):[float(x) for x in np.quantile(score[y==label],[.05,.5,.95])] for label in (0,1)}}
    out['roc_grid'],out['precision_recall_envelope_grid'] = _curves(y,score)
    out['oracle_recall_at_fpr_001'] = next(r['max_recall'] for r in out['roc_grid'] if r['fpr_cap']==.01)
    out['oracle_note']='Descriptive curve from these labeled validation rows, not source-selected threshold and not independent test.'
    return out


def _subgroups(y, score, rows, threshold):
    paths=np.asarray([('empty' if not urlsplit(r['url']).path else 'root' if urlsplit(r['url']).path=='/' else 'nonroot') for r in rows])
    schemes=np.asarray([urlsplit(r['url']).scheme.lower() for r in rows])
    result=[]
    for attr,values,levels in (('path',paths,('empty','root','nonroot')),('scheme',schemes,('http','https'))):
        for label in (0,1):
            for level in levels:
                mask=(y==label)&(values==level)
                if not _safe_group(mask,rows):
                    result.append({'attribute':attr,'value':level,'label':label,'status':'suppressed'})
                    continue
                result.append({'attribute':attr,'value':level,'label':label,'status':'ok',
                    'rows':int(mask.sum()), 'groups':len({rows[i]['group'] for i in np.flatnonzero(mask)}),
                    'predicted_positive':int((score[mask]>=threshold).sum()),
                    'positive_prediction_rate':float((score[mask]>=threshold).mean())})
    return result


def _root_invariance(model, name, rows):
    original=[]; changed=[]
    for row in rows:
        raw=row['url']; p=urlsplit(raw)
        if '?' in raw or '#' in raw or p.path not in ('','/'):
            continue
        if not p.path:
            alternate=normalize_root(raw)
        else:
            match=re.match(r'^https?://[^/?#]+',raw,re.IGNORECASE)
            if not match or raw[match.end():] != '/':
                continue
            alternate=raw[:match.end()]
        original.append(row)
        changed.append(dict(row,url=alternate))
    result=[]
    for label in (0,1):
        mask=np.asarray([r['label']==label for r in original],dtype=bool)
        if not _safe_group(mask,original):
            result.append({'label':label,'status':'suppressed'})
            continue
        before=_matrix(original,'V3')[mask]; after=_matrix(changed,'V3')[mask]
        before_scores=_scores(model,name,before);after_scores=_scores(model,name,after)
        result.append({'label':label,'status':'ok','rows':int(mask.sum()),
            'groups':len({original[i]['group'] for i in np.flatnonzero(mask)}),
            'changed_feature_vectors':int(np.any(before!=after,axis=1).sum()),
            'max_absolute_score_difference':float(np.max(np.abs(before_scores-after_scores))),
            'note':'V3 root normalization representation invariance; altered URL label/content not verified.'})
    return result


def paired_domain_bootstrap(rows, y, reference_scores, reference_threshold,
                            candidate_scores, candidate_threshold, *, iterations=200, seed=42):
    """Paired group bootstrap of candidate-minus-V0; no per-row outputs."""
    if iterations < 2:
        raise ValueError('At least two bootstrap iterations are required')
    if len(rows)!=len(y) or len(y)!=len(reference_scores) or len(y)!=len(candidate_scores):
        raise ValueError('Paired arrays must use the same cohort')
    if any(not _safe_group(y==label,rows) for label in (0,1)):
        return {'status':'suppressed_insufficient_class_support_or_groups'}
    groups, inv = np.unique(np.asarray([r['group'] for r in rows]), return_inverse=True)
    rng=np.random.default_rng(seed)
    ref_pred=reference_scores>=reference_threshold
    cand_pred=candidate_scores>=candidate_threshold
    deltas={k:[] for k in ('f1','fpr','recall','roc_auc')}
    for _ in range(iterations):
        multiplicity=np.bincount(rng.integers(0,len(groups),size=len(groups)),minlength=len(groups))
        weight=multiplicity[inv]
        if not np.any(weight[y==0]) or not np.any(weight[y==1]):
            continue
        def metric(pred,score):
            tn=float(weight[(y==0)&~pred].sum());fp=float(weight[(y==0)&pred].sum())
            fn=float(weight[(y==1)&~pred].sum());tp=float(weight[(y==1)&pred].sum())
            return {'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.,
                    'fpr':fp/(fp+tn),'recall':tp/(tp+fn),
                    'roc_auc':float(roc_auc_score(y,score,sample_weight=weight))}
        a=metric(ref_pred,reference_scores);b=metric(cand_pred,candidate_scores)
        for key in deltas:deltas[key].append(b[key]-a[key])
    valid=len(deltas['f1'])
    if valid < max(2,math.ceil(iterations*.9)):
        return {'status':'insufficient_valid_bootstrap_replicates','iterations':iterations,'valid':valid}
    return {'status':'ok','iterations':iterations,'valid':valid,'seed':seed,
            'group_resampling':'registrable domain, with replacement, same groups for both views',
            'interval':'percentile 2.5%–97.5%; candidate minus V0; fixed fitted models and thresholds',
            'delta_intervals':{k:[float(v) for v in np.quantile(values,[.025,.975])] for k,values in deltas.items()},
            'limitations':'conditional target sampling uncertainty only; not train/selection/campaign uncertainty'}


def evaluate_development(fitted, by_part, matrices, *, bootstrap_iterations=200, seed=42):
    """Validation-only aggregated diagnostics. All models must already be fit."""
    views=tuple(v for v in VIEWS if any(k[0]==v for k in fitted))
    required={(v,m,s) for v in views for m in MODELS for s in SOURCES}
    if 'V0' not in views or set(fitted)!=required or set(by_part)!={(s,p) for s in SOURCES for p in DEV_PARTS}:
        raise ValueError('All development models and only train/validation partitions are required')
    validate_development_rows([r for records in by_part.values() for r in records])
    cells=[]; score_cache={}
    for view in views:
        for name in MODELS:
            for source in SOURCES:
                ref=fitted[(view,name,source)]
                for target in SOURCES:
                    rows=by_part[(target,'validation')]
                    y=_arrays(rows)
                    score=_scores(ref['model'],name,matrices[(view,target,'validation')])
                    score_cache[(view,name,source,target)]=score
                    cell={'view':view,'model':name,'source':source,'target':target,'partition':'validation',
                          'threshold':float(ref['threshold']),'threshold_method':ref['threshold_method'],
                          'threshold_selection':source+'-validation',
                          'evaluation_type':'source_validation' if source==target else 'cross_source_labeled_validation_exploratory',
                          **_summarize(y,score,rows,ref['threshold'])}
                    if cell['status']=='ok':cell['subgroups']=_subgroups(y,score,rows,ref['threshold'])
                    if view=='V3':cell['v3_root_invariance']=_root_invariance(ref['model'],name,rows)
                    cells.append(cell)
    comparisons=[]
    for view in (v for v in views if v != 'V0'):
        for name in MODELS:
            for source in SOURCES:
                for target in SOURCES:
                    rows=by_part[(target,'validation')];y=_arrays(rows)
                    result=paired_domain_bootstrap(rows,y,score_cache[('V0',name,source,target)],
                        fitted[('V0',name,source)]['threshold'],score_cache[(view,name,source,target)],
                        fitted[(view,name,source)]['threshold'],iterations=bootstrap_iterations,seed=seed)
                    comparisons.append({'view':view,'baseline':'V0','model':name,'source':source,'target':target,
                                        'partition':'validation','bootstrap':result})
    return {'scope':'exploratory A/B development only; test labels not read or scored; prior test was observed',
            'views':{'V0':'17 original lexical features','V1':'V0 minus HTTPS flag only',
                     'V2':'hostname-only features: '+', '.join(HOST_FEATURES),
                     'V3':'V0 recomputed after empty root path becomes /'},
            'evaluated_views':list(views),
            'cells':cells,'paired_bootstrap':comparisons,
            'privacy':'aggregate only; group slices below 30 rows or 5 domains suppressed',
            'warning':'Do not select on target test; these results do not establish deployment safety or independent generalization.'}
