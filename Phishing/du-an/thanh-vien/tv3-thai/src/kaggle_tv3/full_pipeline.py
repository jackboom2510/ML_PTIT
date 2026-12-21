"""Single-session URL-only baseline. No network, persistence, or manual gates.

Audit and group split occur before training; no test scores are computed until
all six models and thresholds are frozen in memory. This is an experiment
baseline, not a hardened test-access control or a paper reproduction.
"""
from collections import Counter
from dataclasses import dataclass
from urllib.parse import urlsplit
import math
import random
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
    confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .data_audit import audit_csvs
from .url_groups import verify_global_partitions


@dataclass(frozen=True)
class Options:
    seed: int = 42
    trees: int = 150
    cnn_epochs: int = 6
    cnn_patience: int = 2
    batch_size: int = 256
    max_url_length: int = 256
    min_validation_negatives: int = 100
    min_validation_negative_groups: int = 30
    max_validation_fpr: float = 0.01
    use_gpu: bool = True
    invalid_url_policy: str = 'drop'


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


def _select(rows, source, part):
    return [r for r in rows if r['source'] == source and r['partition'] == part]


def _xy(rows):
    return np.asarray([_feature(r['url']) for r in rows], dtype=np.float32), np.array([r['label'] for r in rows], dtype=np.int64)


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


class _TokenDataset(Dataset):
    def __init__(self, rows, length): self.rows, self.length = rows, length
    def __len__(self): return len(self.rows)
    def __getitem__(self, index):
        row = self.rows[index]
        text = row['url'][:self.length]
        token = torch.zeros(self.length, dtype=torch.long)
        # Fixed vocabulary defined before seeing data: printable ASCII, else UNK.
        encoded = [ord(c) - 30 if 32 <= ord(c) <= 126 else 1 for c in text]
        if encoded: token[:len(encoded)] = torch.tensor(encoded)
        return token, min(len(text), self.length), row['label']


class CharCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(97, 32, padding_idx=0)
        self.conv = nn.Conv1d(32, 64, kernel_size=3)
        self.drop = nn.Dropout(0.2)
        self.head = nn.Linear(64, 1)

    def forward(self, tokens, lengths):
        x = torch.relu(self.conv(self.embedding(tokens).transpose(1, 2)))
        valid = (lengths - 2).clamp(min=1, max=x.shape[2])
        mask = torch.arange(x.shape[2], device=x.device)[None, :] < valid[:, None]
        x = x.masked_fill(~mask[:, None, :], float('-inf')).max(dim=2).values
        return self.head(self.drop(x)).squeeze(-1)


def _loader(rows, length, batch, shuffle, seed):
    gen = torch.Generator().manual_seed(seed)
    return DataLoader(_TokenDataset(rows, length), batch_size=batch, shuffle=shuffle,
                      num_workers=0, generator=gen)


def _cnn_scores(model, rows, length, opts, device):
    model.eval(); output = []
    with torch.no_grad():
        for tokens, lengths, _ in _loader(rows, length, opts.batch_size, False, opts.seed):
            output.extend(model(tokens.to(device), lengths.to(device)).cpu().tolist())
    return np.asarray(output, dtype=np.float64)


def _train_cnn(train, val, opts, device):
    # Length chosen only from source training data and bounded in advance.
    length = max(3, min(opts.max_url_length, int(np.ceil(np.quantile([len(r['url']) for r in train], .95)))))
    model = CharCNN().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss_fn = nn.BCEWithLogitsLoss()
    best_loss, best_state, best_epoch, stale = float('inf'), None, 0, 0
    for epoch in range(opts.cnn_epochs):
        model.train()
        for tokens, lengths, labels in _loader(train, length, opts.batch_size, True, opts.seed + epoch):
            optimizer.zero_grad()
            logits = model(tokens.to(device), lengths.to(device))
            loss = loss_fn(logits, labels.to(device=device, dtype=torch.float32))
            loss.backward(); optimizer.step()
        model.eval(); loss_sum = 0.0; total = 0
        with torch.no_grad():
            for tokens, lengths, labels in _loader(val, length, opts.batch_size, False, opts.seed):
                logits = model(tokens.to(device), lengths.to(device))
                loss_sum += float(loss_fn(logits, labels.to(device=device, dtype=torch.float32))) * len(labels)
                total += len(labels)
        mean = loss_sum / total
        if mean < best_loss:
            best_loss, best_epoch, stale = mean, epoch + 1, 0
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
        else:
            stale += 1
            if stale >= opts.cnn_patience: break
    model.load_state_dict(best_state); model.eval()
    return model, length, best_epoch, best_loss


def _validate_manifest(rows):
    if not rows: raise ValueError('Empty manifest')
    verify_global_partitions(rows)
    for s in ('A', 'B'):
        for part in ('train', 'validation', 'test'):
            subset = _select(rows, s, part)
            if {r['label'] for r in subset} != {0, 1}:
                raise ValueError(f'{s}/{part}: two classes required')


def fit_models(rows, opts=Options()):
    """Fit all six models and freeze validation-derived thresholds before test."""
    if opts.cnn_epochs < 1 or opts.cnn_patience < 1 or opts.batch_size < 1 or opts.max_url_length < 3:
        raise ValueError('Invalid training options')
    _validate_manifest(rows)
    random.seed(opts.seed); np.random.seed(opts.seed); torch.manual_seed(opts.seed)
    device = torch.device('cuda' if opts.use_gpu and torch.cuda.is_available() else 'cpu')
    models, selections = {}, []
    for source in ('A', 'B'):
        train, val = _select(rows, source, 'train'), _select(rows, source, 'validation')
        x, y = _xy(train); vx, vy = _xy(val)
        rf = RandomForestClassifier(n_estimators=opts.trees, n_jobs=-1, random_state=opts.seed).fit(x, y)
        svm = make_pipeline(StandardScaler(), LinearSVC(random_state=opts.seed, max_iter=10000)).fit(x, y)
        cnn, length, epoch, val_loss = _train_cnn(train, val, opts, device)
        specs = [('RF', rf, rf.predict_proba(vx)[:, 1], .5, None),
                 ('LinearSVC', svm, svm.decision_function(vx), 0., None),
                 ('CharCNN', cnn, _cnn_scores(cnn, val, length, opts, device), 0., length)]
        for name, model, score, fallback, text_length in specs:
            threshold, method = _threshold(val, score, fallback, opts)
            models[(source, name)] = {'model': model, 'threshold': threshold, 'length': text_length}
            item = {'source': source, 'model': name, 'threshold': threshold, 'threshold_method': method,
                    'validation_ap': float(average_precision_score(vy, score))}
            if name == 'CharCNN': item.update(length=length, best_epoch=epoch, validation_loss=val_loss)
            selections.append(item)
    return models, selections, str(device)


def evaluate_models(rows, models, opts=Options(), device='cpu'):
    """Evaluate fixed models on each source's test cohort, no tuning."""
    _validate_manifest(rows)
    required = {(s, n) for s in ('A', 'B') for n in ('RF', 'LinearSVC', 'CharCNN')}
    if set(models) != required: raise ValueError('All six locked-in-memory models required')
    results = []
    for source, name in sorted(required):
        ref = models[(source, name)]
        for target in ('A', 'B'):
            test = _select(rows, target, 'test'); x, y = _xy(test)
            if name == 'RF': score = ref['model'].predict_proba(x)[:, 1]
            elif name == 'LinearSVC': score = ref['model'].decision_function(x)
            else: score = _cnn_scores(ref['model'], test, ref['length'], opts, torch.device(device))
            pred = (score >= ref['threshold']).astype(int)
            tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel().tolist()
            results.append({'model': name, 'source': source, 'target': target, 'support': len(y),
                'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp, 'threshold': ref['threshold'],
                'fpr': fp / (fp + tn), 'precision': float(precision_score(y, pred, zero_division=0)),
                'recall': float(recall_score(y, pred, zero_division=0)),
                'f1': float(f1_score(y, pred, zero_division=0)),
                'balanced_accuracy': float(balanced_accuracy_score(y, pred)),
                'average_precision': float(average_precision_score(y, score)),
                'roc_auc': float(roc_auc_score(y, score))})
    return results


def run_pipeline(datasets, opts=Options()):
    """Audit, train, select on validation, freeze six models, then test 12 cells."""
    rows, summary = audit_csvs(datasets, seed=opts.seed, invalid_url_policy=opts.invalid_url_policy)
    models, selections, device = fit_models(rows, opts)
    results = evaluate_models(rows, models, opts, device)
    # Return aggregates only. Raw rows/models remain private to this session.
    return {'audit': summary, 'validation_selections': selections,
            'results': results, 'device': device,
            'note': 'single-session baseline; fixed models evaluated after validation selection'}
