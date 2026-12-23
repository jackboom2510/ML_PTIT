from types import SimpleNamespace
import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier

from kaggle_tv3 import baseline_tuning as tuning
from kaggle_tv3.baseline_core import _feature, _threshold


def test_feature_matches_baseline_representation():
    assert _feature('https://example.com/a?b=1')[:16] == [25, 11, 2, 3, 1, 17, 1, 0, 0, 3, 1, 1, 0, 0, 0, 1]
    assert len(_feature('http://a.example/')) == 17


def test_threshold_ties_and_fallback():
    opts = SimpleNamespace(min_validation_negatives=2, min_validation_negative_groups=2,
                           max_validation_fpr=0.0)
    rows = [{'label': 0, 'group': 'a'}, {'label': 0, 'group': 'b'},
            {'label': 1, 'group': 'c'}, {'label': 1, 'group': 'd'}]
    threshold, method = _threshold(rows, [0.3, 0.2, 0.9, 0.3], 0.5, opts)
    assert threshold == 0.9 and method == 'validation_max_recall_under_fpr'
    fallback, method = _threshold(rows[:2], [0.1, 0.2], 0.5,
                                  SimpleNamespace(min_validation_negatives=3,
                                    min_validation_negative_groups=2, max_validation_fpr=0.0))
    assert fallback == 0.5 and method.startswith('fallback_')


def test_group_folds_are_disjoint():
    groups = np.repeat(np.array([f'g{i}' for i in range(36)]), 2)
    y = np.tile([0, 1], 36)
    folds = tuning.folds_for(y, groups)
    assert len(folds) == 3
    assert all(not set(groups[a]) & set(groups[b]) for a, b in folds)
    assert sorted(np.concatenate([b for _, b in folds]).tolist()) == list(range(len(y)))


def test_end_to_end_all_models_frozen_before_evaluation(monkeypatch):
    monkeypatch.setitem(tuning.CANDIDATES, 'RF', [tuning.BASELINE['RF']])
    monkeypatch.setitem(tuning.CANDIDATES, 'LinearSVC', [tuning.BASELINE['LinearSVC']])
    original = tuning.make_estimator
    def fast(name, params, *, threads=2):
        return (RandomForestClassifier(n_estimators=4, random_state=42, **params)
                if name == 'RF' else original(name, params, threads=threads))
    monkeypatch.setattr(tuning, 'make_estimator', fast)
    rows = []
    for s in ('A', 'B'):
        for part in ('train', 'validation', 'test'):
            for i in range(48):
                group = f'{s}{part}{i}.example'
                rows.append({'source': s, 'partition': part, 'group': group,
                             'url_key': group, 'label': i % 2,
                             'url': f'https://{group}/' + ('123456789' if i % 2 else 'abc')})
    messages = []
    actual_metrics = tuning.metrics
    def check_frozen(y, score, threshold):
        assert sum(m.startswith('Frozen ') for m in messages) == 8
        return actual_metrics(y, score, threshold)
    monkeypatch.setattr(tuning, 'metrics', check_frozen)
    result = tuning.run(rows, threads=1, progress=messages.append)
    assert len(result['selection']) == 4
    assert len(result['fit_and_threshold']) == 8
    assert len(result['results']) == 32
    assert all(item['support'] == 48 for item in result['results'])
    assert all(len(item['candidates'][0]['folds']) == 3 for item in result['selection'])


def test_no_eligible_candidate_fails_closed(monkeypatch):
    monkeypatch.setitem(tuning.CANDIDATES, 'RF', [tuning.BASELINE['RF']])
    monkeypatch.setattr(tuning, '_fit', lambda *args: (0, True))
    monkeypatch.setattr(tuning, 'scores', lambda model, name, x: np.zeros(len(x)))
    groups = np.repeat(np.array([f'g{i}' for i in range(24)]), 2)
    y = np.tile([0, 1], 24)
    with pytest.raises(RuntimeError, match='No converged candidate'):
        tuning.tune(np.zeros((48, 17)), y, groups, 'RF')
