"""Shared URL-only numerical features and source-validation threshold rule.

Extracted without changes from the original baseline so the tuning experiment
uses exactly the same representation and threshold selection.
"""
from collections import Counter
from urllib.parse import urlsplit
import math
import numpy as np


def _feature(url):
    """Lexical numeric features from the URL only; no content, DNS or request."""
    p = urlsplit(url)
    n = max(len(url), 1)
    counts = Counter(url)
    entropy = -sum((v/n) * math.log2(v/n) for v in counts.values())
    return [len(url), len(p.hostname or ''), len(p.path), len(p.query),
            sum(c.isdigit() for c in url), sum(c.isalpha() for c in url),
            *(url.count(c) for c in ('.', '-', '_', '/', '?', '=', '&', '%', '@')),
            int(p.scheme.lower() == 'https'), entropy]



def _threshold(rows, scores, fallback, opts):
    """Choose validation-only threshold, or recorded fallback if evidence is weak."""
    y = np.asarray([r['label'] for r in rows], dtype=np.int64)
    scores = np.asarray(scores, dtype=np.float64)
    if len(y) != len(scores) or not np.isfinite(scores).all():
        raise ValueError('Invalid validation scores')
    negatives = int((y == 0).sum())
    groups = len({r['group'] for r in rows if r['label'] == 0})
    if negatives < opts.min_validation_negatives or groups < opts.min_validation_negative_groups:
        return float(fallback), 'fallback_insufficient_validation_negatives_or_groups'
    order = np.argsort(-scores, kind='stable')
    y, scores = y[order], scores[order]
    # Examine score boundaries only, keeping ties together; select the highest
    # recall subject to FPR, then the highest threshold for equal recall.
    tp = np.cumsum(y == 1); fp = np.cumsum(y == 0)
    ends = np.r_[np.flatnonzero(scores[:-1] != scores[1:]), len(scores)-1]
    eligible = ends[fp[ends] / negatives <= opts.max_validation_fpr]
    if not len(eligible):
        return float(fallback), 'fallback_no_finite_candidate'
    best = eligible[np.argmax(tp[eligible])]
    return float(scores[best]), 'validation_max_recall_under_fpr'

