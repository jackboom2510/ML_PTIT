"""Fixed, group-wise AP tuning for URL-only RF and LinearSVC baselines.

The full protocol is in PROTOCOL-KIEM-DINH-SIEU-THAM-SO.md. All configuration
selection is on source train folds. All models and thresholds are frozen before
any test results are calculated. Persist aggregate statistics only.
"""
from dataclasses import dataclass
import time
import warnings

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
    confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .baseline_core import _feature, _threshold
from .url_groups import verify_global_partitions

SEED = 42
CANDIDATES = {
    'RF': [dict(max_depth=depth, min_samples_leaf=leaf)
           for depth in (None, 20) for leaf in (1, 5)],
    'LinearSVC': [dict(C=c) for c in (0.01, 0.1, 1.0, 10.0)],
}
BASELINE = {'RF': dict(max_depth=None, min_samples_leaf=1),
            'LinearSVC': dict(C=1.0)}


@dataclass(frozen=True)
class ThresholdOptions:
    min_validation_negatives: int = 100
    min_validation_negative_groups: int = 30
    max_validation_fpr: float = 0.01


def make_estimator(name, params, *, threads=2):
    if name == 'RF':
        return RandomForestClassifier(n_estimators=150, random_state=SEED,
                                      n_jobs=threads, **params)
    if name == 'LinearSVC':
        return make_pipeline(StandardScaler(), LinearSVC(random_state=SEED,
                             max_iter=10000, **params))
    raise ValueError('Unsupported model')


def _fit(model, x, y):
    start = time.monotonic()
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always', ConvergenceWarning)
        model.fit(x, y)
    non_converged = any(issubclass(w.category, ConvergenceWarning) for w in captured)
    return time.monotonic() - start, non_converged


def scores(model, name, x):
    return model.predict_proba(x)[:, 1] if name == 'RF' else model.decision_function(x)


def folds_for(y, groups):
    cv = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    folds = list(cv.split(np.zeros(len(y)), y, groups))
    for train, held in folds:
        if set(groups[train]) & set(groups[held]):
            raise AssertionError('Domain group crosses fold')
        if len(np.unique(y[train])) != 2 or len(np.unique(y[held])) != 2:
            raise ValueError('Both labels required in every fold')
    return folds


def tune(x, y, groups, name, *, threads=2, progress=lambda _message: None):
    folds = folds_for(y, groups)
    descriptions = []
    for train, held in folds:
        descriptions.append({'fit_rows': len(train), 'held_rows': len(held),
            'fit_groups': len(set(groups[train])), 'held_groups': len(set(groups[held])),
            'fit_positive': int(y[train].sum()), 'held_positive': int(y[held].sum())})
    candidates = []
    for index, params in enumerate(CANDIDATES[name]):
        details = []
        for fold_id, (train, held) in enumerate(folds, 1):
            model = make_estimator(name, params, threads=threads)
            duration, non_converged = _fit(model, x[train], y[train])
            ap = float(average_precision_score(y[held], scores(model, name, x[held])))
            details.append({'fold': fold_id, 'average_precision': ap,
                            'fit_seconds': round(duration, 3),
                            'convergence_warning': non_converged})
            progress(f'{name} candidate {index+1}/{len(CANDIDATES[name])}, fold {fold_id}/3, {duration:.1f}s')
        aps = [d['average_precision'] for d in details]
        candidates.append({'params': params, 'folds': details,
                           'mean_ap': float(np.mean(aps)), 'std_ap_population': float(np.std(aps)),
                           'eligible': not any(d['convergence_warning'] for d in details)})
    eligible = [c for c in candidates if c['eligible']]
    if not eligible:
        raise RuntimeError(f'No converged candidate for {name}')
    # max returns first candidate in a tie, the protocol's stated ordering.
    selected = max(eligible, key=lambda c: c['mean_ap'])
    return {'folds': descriptions, 'candidates': candidates, 'selected_params': selected['params'],
            'selected_mean_ap': selected['mean_ap']}


def metrics(y, score, threshold):
    pred = np.asarray(score) >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel().tolist()
    return {'support': len(y), 'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp,
        'fpr': fp / (fp + tn), 'precision': float(precision_score(y, pred, zero_division=0)),
        'recall': float(recall_score(y, pred, zero_division=0)),
        'f1': float(f1_score(y, pred, zero_division=0)),
        'balanced_accuracy': float(balanced_accuracy_score(y, pred)),
        'average_precision': float(average_precision_score(y, score)),
        'roc_auc': float(roc_auc_score(y, score))}


def run(rows, *, threads=2, progress=lambda _message: None):
    if threads < 1:
        raise ValueError('threads must be positive')
    verify_global_partitions(rows)
    parts = {(s, p): [r for r in rows if r['source'] == s and r['partition'] == p]
             for s in ('A', 'B') for p in ('train', 'validation', 'test')}
    for subset in parts.values():
        if {r['label'] for r in subset} != {0, 1}:
            raise ValueError('Both labels required in every partition')
    # Feature generation is deterministic per URL; it learns nothing from data.
    # Test feature matrices/labels are not accessed until selections are frozen.
    def matrix(rs):
        return (np.asarray([_feature(r['url']) for r in rs], dtype=np.float32),
                np.asarray([r['label'] for r in rs], dtype=np.int64))
    train_data = {s: matrix(parts[s, 'train']) for s in ('A', 'B')}
    selection = {}
    for source in ('A', 'B'):
        x, y = train_data[source]
        groups = np.asarray([r['group'] for r in parts[source, 'train']])
        for name in ('RF', 'LinearSVC'):
            progress(f'Select {source}/{name} from source train folds')
            selection[source, name] = tune(x, y, groups, name, threads=threads, progress=progress)
    valid_data = {s: matrix(parts[s, 'validation']) for s in ('A', 'B')}
    frozen = {}
    fit_info = []
    for source in ('A', 'B'):
        x, y = train_data[source]
        vx, _ = valid_data[source]
        for name in ('RF', 'LinearSVC'):
            reused = {}
            for variant, params in (('baseline', BASELINE[name]),
                                     ('tuned', selection[source, name]['selected_params'])):
                key = tuple(sorted(params.items()))
                if key not in reused:
                    model = make_estimator(name, params, threads=threads)
                    duration, non_converged = _fit(model, x, y)
                    if non_converged:
                        raise RuntimeError(f'{source}/{name}/{variant}: final fit did not converge')
                    threshold, method = _threshold(parts[source, 'validation'], scores(model, name, vx),
                                                   .5 if name == 'RF' else 0., ThresholdOptions())
                    reused[key] = (model, threshold, method, duration)
                model, threshold, method, duration = reused[key]
                frozen[source, name, variant] = (model, threshold)
                fit_info.append({'source': source, 'model': name, 'variant': variant, 'params': params,
                                 'fit_seconds': round(duration, 3), 'threshold': threshold,
                                 'threshold_method': method})
                progress(f'Frozen {source}/{name}/{variant}')
    # All decisions above are made without examining test features, labels or metrics.
    test_data = {s: matrix(parts[s, 'test']) for s in ('A', 'B')}
    output = []
    for (source, name, variant), (model, threshold) in frozen.items():
        for part, data in (('validation', valid_data), ('test', test_data)):
            for target in ('A', 'B'):
                x, y = data[target]
                output.append({'source': source, 'target': target, 'model': name,
                               'variant': variant, 'partition': part, 'threshold': threshold,
                               **metrics(y, scores(model, name, x), threshold)})
    return {'selection': [{'source': s, 'model': name, **v}
                          for (s, name), v in selection.items()],
            'fit_and_threshold': fit_info, 'results': output}
