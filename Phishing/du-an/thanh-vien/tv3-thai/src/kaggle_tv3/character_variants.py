"""Pre-registered URL-only character representations for A/B comparisons.

The reference notebook compares precomputed feature columns; component-level
counts here are inspired by the named features, not a reproduction. Character
n-grams are separate baselines. Never visit URLs, inspect HTML or output learned
vocabulary: its tokens can contain sensitive strings.
"""
from dataclasses import dataclass
from urllib.parse import urlsplit
import math
from collections import Counter
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .full_pipeline import Options, _select, _threshold, _validate_manifest
from .character_features import component_character_features, _COMPONENTS, _SYMBOLS


@dataclass(frozen=True)
class CharacterOptions:
    seed: int = 42
    forest_trees: int = 150
    max_chars: int = 256
    binary_max_features: int = 8192
    tfidf_max_features: int = 40000
    min_df: int = 2
    svm_max_iter: int = 10000




class ComponentCharacters(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        urls = list(X)
        if not urls: return np.empty((0, len(_COMPONENTS)*(7+len(_SYMBOLS))+3), dtype=np.float32)
        return np.stack([component_character_features(url) for url in urls])


def _urls(rows, limit=None):
    return [r['url'] if limit is None else r['url'][:limit] for r in rows]


def fit_character_models(rows, opts=Options(), char_opts=CharacterOptions()):
    """Fit 4 models per source; vocabulary/IDF/scaler fit on source train only."""
    _validate_manifest(rows)
    if min(char_opts.forest_trees, char_opts.max_chars, char_opts.binary_max_features,
           char_opts.tfidf_max_features, char_opts.min_df, char_opts.svm_max_iter) < 1:
        raise ValueError('Invalid character experiment options')
    models, selections = {}, []
    for source in ('A','B'):
        train, val = _select(rows,source,'train'), _select(rows,source,'validation')
        train_full, val_full = _urls(train), _urls(val)
        train_short, val_short = _urls(train,char_opts.max_chars), _urls(val,char_opts.max_chars)
        y = np.asarray([r['label'] for r in train]); vy = np.asarray([r['label'] for r in val])
        common_svm = dict(random_state=char_opts.seed, max_iter=char_opts.svm_max_iter)
        rf = make_pipeline(ComponentCharacters(), RandomForestClassifier(
            n_estimators=char_opts.forest_trees, random_state=char_opts.seed, n_jobs=-1))
        svm = make_pipeline(ComponentCharacters(), StandardScaler(), LinearSVC(**common_svm))
        binary = make_pipeline(CountVectorizer(analyzer='char', ngram_range=(1,2), binary=True,
            lowercase=False, max_features=char_opts.binary_max_features, min_df=char_opts.min_df,
            dtype=np.float32), LinearSVC(**common_svm))
        tfidf = make_pipeline(TfidfVectorizer(analyzer='char', ngram_range=(3,5), lowercase=False,
            max_features=char_opts.tfidf_max_features, min_df=char_opts.min_df,
            sublinear_tf=True, dtype=np.float32), LinearSVC(**common_svm))
        specs = [('RF_components',rf,train_full,val_full,.5,False),
                 ('LinearSVC_components',svm,train_full,val_full,0.,False),
                 ('LinearSVC_binary_char12',binary,train_short,val_short,0.,True),
                 ('LinearSVC_tfidf_char35',tfidf,train_short,val_short,0.,True)]
        for name,model,train_x,val_x,fallback,truncated in specs:
            model.fit(train_x,y)
            score = model.predict_proba(val_x)[:,1] if name == 'RF_components' else model.decision_function(val_x)
            threshold,method = _threshold(val,score,fallback,opts)
            models[(source,name)] = {'model': model, 'threshold': threshold,
                                     'truncated': truncated, 'max_chars': char_opts.max_chars}
            selections.append({'source':source, 'model':name, 'threshold':threshold,
                'threshold_method':method, 'validation_ap':float(average_precision_score(vy,score)),
                'training_rows':len(train), 'validation_rows':len(val),
                'input_max_chars':char_opts.max_chars if truncated else None})
    return models, selections


def evaluate_character_models(rows, models):
    """Evaluate all already-fitted variants on both test cohorts, no tuning."""
    _validate_manifest(rows)
    names = ('RF_components','LinearSVC_components','LinearSVC_binary_char12','LinearSVC_tfidf_char35')
    required = {(source,name) for source in ('A','B') for name in names}
    if set(models) != required: raise ValueError('All 8 source/variant models required')
    results = []
    for source,name in sorted(required):
        ref=models[(source,name)]
        for target in ('A','B'):
            test=_select(rows,target,'test'); y=np.asarray([r['label'] for r in test])
            data=_urls(test,ref['max_chars'] if ref['truncated'] else None)
            score=ref['model'].predict_proba(data)[:,1] if name=='RF_components' else ref['model'].decision_function(data)
            pred=(score>=ref['threshold']).astype(int)
            tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel().tolist()
            results.append({'model':name,'source':source,'target':target,'support':len(y),
                'tn':tn,'fp':fp,'fn':fn,'tp':tp,'threshold':ref['threshold'],
                'fpr':fp/(fp+tn),'precision':float(precision_score(y,pred,zero_division=0)),
                'recall':float(recall_score(y,pred,zero_division=0)),
                'f1':float(f1_score(y,pred,zero_division=0)),
                'balanced_accuracy':float(balanced_accuracy_score(y,pred)),
                'average_precision':float(average_precision_score(y,score)),
                'roc_auc':float(roc_auc_score(y,score))})
    return results
