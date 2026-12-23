"""Additional exploratory component ablations, restricted to development rows.

Never serialize rows, scores or fitted objects. Audit and test isolation use
ablation_dev; components are descriptors only, not relabeled URLs.
"""
from urllib.parse import urlsplit

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .ablation_dev import (DEV_PARTS, MODELS, SOURCES, _arrays, _entropy, _scores,
    _subgroups, _summarize, extract_view, host_features, paired_domain_bootstrap,
    validate_development_rows)
from .full_pipeline import Options, _threshold

VIEWS = ('V0', 'V2', 'H+S', 'H+P', 'H+Q')
CANDIDATES = ('H+S', 'H+P', 'H+Q')
BASELINES = ('V0', 'V2')


def component_features(url, view):
    if view in ('V0', 'V2'):
        return extract_view(url, view)
    p = urlsplit(url)
    host = host_features(url)
    if view == 'H+S':
        return host + [int(p.scheme.lower() == 'https')]
    if view == 'H+P':
        path = p.path
        return host + [len(path), path.count('/'), path.count('.'), path.count('-'),
                       sum(c.isdigit() for c in path), sum(c.isalpha() for c in path),
                       path.count('%'), _entropy(path)]
    if view == 'H+Q':
        query = p.query
        return host + [len(query), query.count('&'), query.count('='), query.count('%'),
                       sum(c.isdigit() for c in query), sum(c.isalpha() for c in query),
                       _entropy(query), int(bool(query))]
    raise ValueError('Unknown component view')


def relative_delta(new, old):
    """Fraction-scale metric changes as percentage points and relative percent."""
    return {'percentage_points': float(100 * (new-old)),
            'relative_percent': None if old == 0 else float(100 * (new-old) / old)}


def fit_component_models(rows, *, seed=42, trees=150, threads=2):
    validate_development_rows(rows)
    if trees < 1 or threads < 1:
        raise ValueError('trees and threads must be positive')
    opts = Options(seed=seed, trees=trees, min_validation_negatives=100,
                   min_validation_negative_groups=30, max_validation_fpr=.01,
                   use_gpu=False)
    parts={(s,p):[r for r in rows if r['source']==s and r['partition']==p]
           for s in SOURCES for p in DEV_PARTS}
    matrices={(v,s,p):np.asarray([component_features(r['url'],v) for r in parts[s,p]],dtype=np.float32)
              for v in VIEWS for s in SOURCES for p in DEV_PARTS}
    fitted={}
    for view in VIEWS:
        for source in SOURCES:
            train, val = parts[source,'train'], parts[source,'validation']
            for name in MODELS:
                model=(RandomForestClassifier(n_estimators=trees,n_jobs=threads,random_state=seed)
                       if name=='RF' else make_pipeline(StandardScaler(),LinearSVC(random_state=seed,max_iter=10000)))
                model.fit(matrices[view,source,'train'],_arrays(train))
                threshold,method=_threshold(val,_scores(model,name,matrices[view,source,'validation']),
                                             .5 if name=='RF' else 0.,opts)
                fitted[view,name,source]={'model':model,'threshold':threshold,'threshold_method':method}
    return fitted, parts, matrices


def evaluate_component_models(fitted, parts, matrices, *, bootstrap_iterations=200, seed=42):
    expected={(v,m,s) for v in VIEWS for m in MODELS for s in SOURCES}
    if set(fitted)!=expected or set(parts)!={(s,p) for s in SOURCES for p in DEV_PARTS}:
        raise ValueError('All fitted models and only train/validation are required')
    validate_development_rows([r for records in parts.values() for r in records])
    cells=[]; scores={}; summaries={}
    for view in VIEWS:
        for model in MODELS:
            for source in SOURCES:
                ref=fitted[view,model,source]
                for target in SOURCES:
                    rows=parts[target,'validation']; y=_arrays(rows)
                    score=_scores(ref['model'],model,matrices[view,target,'validation'])
                    scores[view,model,source,target]=score
                    summary=_summarize(y,score,rows,ref['threshold'])
                    cell={'view':view,'model':model,'source':source,'target':target,
                          'partition':'validation','threshold':float(ref['threshold']),
                          'threshold_method':ref['threshold_method'],
                          'threshold_selection':source+'-validation',
                          'evaluation_type':'source_validation' if source==target else 'cross_source_labeled_validation_exploratory',
                          **summary}
                    if summary['status']=='ok':cell['subgroups']=_subgroups(y,score,rows,ref['threshold'])
                    cells.append(cell);summaries[view,model,source,target]=summary
    comparisons=[]
    for view in CANDIDATES:
        for baseline in BASELINES:
            for model in MODELS:
                for source in SOURCES:
                    for target in SOURCES:
                        rows=parts[target,'validation']; y=_arrays(rows)
                        key=(model,source,target)
                        b=summaries[(baseline,*key)]; c=summaries[(view,*key)]
                        if b['status']=='ok' and c['status']=='ok':
                            changes={k:relative_delta(c[k],b[k]) for k in ('fpr','recall','precision','f1','average_precision','roc_auc')}
                        else:
                            changes={}
                        boot=paired_domain_bootstrap(rows,y,scores[(baseline,*key)],fitted[baseline,model,source]['threshold'],
                            scores[(view,*key)],fitted[view,model,source]['threshold'],iterations=bootstrap_iterations,seed=seed)
                        # The shared bootstrap routine describes the reference as V0;
                        # here the actual reference is explicitly named below.
                        if boot.get('status')=='ok':
                            boot['interval']=f'percentile 2.5%–97.5%; {view} minus {baseline}; fixed fitted models and thresholds'
                        comparisons.append({'view':view,'baseline':baseline,'model':model,'source':source,'target':target,
                                            'partition':'validation','changes':changes,'bootstrap':boot})
    return {'scope':'exploratory validation only; test labels not accessed or scored; prior A/B test observed',
            'views':{'V0':'original lexical features','V2':'hostname-only',
                     'H+S':'hostname plus HTTPS flag','H+P':'hostname plus path descriptors',
                     'H+Q':'hostname plus query descriptors'},
            'cells':cells,'paired_comparisons':comparisons,
            'privacy':'aggregate only; subgroup slices below 30 rows or 5 domains suppressed; suppression is not anonymity',
            'warning':'Do not select on target test or interpret as independent deployment validation.'}
