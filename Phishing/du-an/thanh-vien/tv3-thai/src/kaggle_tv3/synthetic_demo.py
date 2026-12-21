"""SELF-CONTAINED SYNTHETIC DEMO ONLY -- never reads real datasets or artifacts.

All examples are generated under the reserved .example TLD. Group labels,
thresholds, tiny models and evaluation are for integration testing only. This is
NOT the project split, a research result, a final test lock or approval system.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from urllib.parse import urlsplit
import numpy as np
import torch
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import average_precision_score, confusion_matrix, f1_score
from torch import nn

SOURCE_IDS = ('A', 'B')
PAD, UNK = 0, 1
CHARS = ''.join(chr(n) for n in range(32, 127))
VOCAB = {c: i + 2 for i, c in enumerate(CHARS)}


@dataclass(frozen=True)
class Sample:
    source: str
    url: str
    label: int
    group: str
    split: str


def make_fixtures():
    """48 groups, both classes per group, shared sources; all domain names fictitious."""
    rows = []
    for i in range(48):
        split = 'train' if i < 32 else ('validation' if i < 40 else 'test')
        group = f'synthetic-{i}.example'
        for source in SOURCE_IDS:
            for label in (0, 1):
                path = 'demo-safe' if label == 0 else 'demo-alert-123'
                rows.append(Sample(source, f'https://{group}/{source}/{path}', label, group, split))
    return rows


def verify_split(rows):
    by_group = defaultdict(set)
    for row in rows:
        if row.source not in SOURCE_IDS or row.split not in ('train', 'validation', 'test'):
            raise ValueError('Unknown source or split')
        by_group[row.group].add(row.split)
    if any(len(splits) != 1 for splits in by_group.values()):
        raise ValueError('Domain group leaked across partitions')
    for source in SOURCE_IDS:
        for split in ('train', 'validation', 'test'):
            if {r.label for r in rows if r.source == source and r.split == split} != {0, 1}:
                raise ValueError('Synthetic cohort must contain both classes')
    return True


def lexical(url):
    parsed = urlsplit(url)
    return np.array([len(url), len(parsed.path), sum(c.isdigit() for c in url),
                     url.count('-'), url.count('.'), url.count('/'), url.count('?'),
                     len(parsed.hostname or '')], dtype=np.float32)


def encode(urls, max_length):
    result = np.zeros((len(urls), max_length), dtype=np.int64)
    lengths = np.zeros(len(urls), dtype=np.int64)
    for i, text in enumerate(urls):
        chars = text[:max_length]
        lengths[i] = len(chars)
        result[i, :len(chars)] = [VOCAB.get(c, UNK) for c in chars]
    return torch.tensor(result), torch.tensor(lengths)


class DemoCNN(nn.Module):
    """Valid-window convolution; empty/short sequences use one padded window."""
    def __init__(self, kernel=3):
        super().__init__()
        self.kernel = kernel
        self.embedding = nn.Embedding(len(VOCAB) + 2, 8, padding_idx=PAD)
        self.conv = nn.Conv1d(8, 8, kernel_size=kernel)
        self.head = nn.Linear(8, 1)

    def forward(self, tokens, lengths):
        if tokens.shape[1] < self.kernel:
            raise ValueError('Input width must be at least kernel size')
        activations = torch.relu(self.conv(self.embedding(tokens).transpose(1, 2)))
        valid = torch.clamp(lengths - self.kernel + 1, min=1)
        positions = torch.arange(activations.shape[2], device=tokens.device)
        mask = positions[None, :] < valid[:, None]
        pooled = activations.masked_fill(~mask[:, None, :], float('-inf')).max(dim=2).values
        return self.head(pooled).squeeze(-1)


def _select(rows, source, split):
    return [r for r in rows if r.source == source and r.split == split]


def _threshold(y, score, fallback):
    # Demo only: deliberately too little validation data for a real FPR claim.
    # Use the registered fallback rather than pretending to estimate FPR=1%.
    return fallback


def _fit_demo_cnn(train, val):
    torch.manual_seed(42)
    model = DemoCNN()
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_fn = nn.BCEWithLogitsLoss()
    tx, tl = encode([r.url for r in train], 64)
    ty = torch.tensor([r.label for r in train], dtype=torch.float32)
    vx, vl = encode([r.url for r in val], 64)
    vy = torch.tensor([r.label for r in val], dtype=torch.float32)
    # Training and early stopping are exclusively on synthetic train/validation.
    best = None
    best_loss = float('inf')
    stale = 0
    for _ in range(12):
        model.train(); opt.zero_grad()
        loss = loss_fn(model(tx, tl), ty); loss.backward(); opt.step()
        model.eval()
        with torch.no_grad(): current = float(loss_fn(model(vx, vl), vy))
        if current < best_loss:
            best_loss = current
            best = {k: v.detach().clone() for k, v in model.state_dict().items()}
            stale = 0
        else:
            stale += 1
            if stale >= 3: break
    model.load_state_dict(best); model.eval()
    return model


def dry_run():
    """Return only aggregate demo counts; never opens files or requests network."""
    torch.set_num_threads(1)
    rows = make_fixtures()
    verify_split(rows)
    models = {}
    # Lock all 6 candidate models on train+validation before test is selected.
    for source in SOURCE_IDS:
        train = _select(rows, source, 'train')
        val = _select(rows, source, 'validation')
        X = np.stack([lexical(r.url) for r in train]); y = [r.label for r in train]
        vx = np.stack([lexical(r.url) for r in val]); vy = [r.label for r in val]
        rf = RandomForestClassifier(n_estimators=10, random_state=42, n_jobs=1).fit(X, y)
        svm = make_pipeline(StandardScaler(), SVC(kernel='linear', random_state=42)).fit(X, y)
        rf_threshold = _threshold(vy, rf.predict_proba(vx)[:, 1], 0.5)
        svm_threshold = _threshold(vy, svm.decision_function(vx), 0.0)
        cnn = _fit_demo_cnn(train, val)
        models[source] = {'RF': (rf, rf_threshold), 'SVM': (svm, svm_threshold), 'CNN': (cnn, 0.5)}
    results = []
    for source in SOURCE_IDS:
        for name, (model, threshold) in models[source].items():
            for target in SOURCE_IDS:
                test = _select(rows, target, 'test')
                y = np.array([r.label for r in test]); x = np.stack([lexical(r.url) for r in test])
                if name == 'RF': score = model.predict_proba(x)[:, 1]
                elif name == 'SVM': score = model.decision_function(x)
                else:
                    tokens, lengths = encode([r.url for r in test], 64)
                    with torch.no_grad(): score = torch.sigmoid(model(tokens, lengths)).numpy()
                pred = (score >= threshold).astype(int)
                tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0,1]).ravel().tolist()
                results.append({'model':name, 'source':source, 'target':target,
                    'f1':float(f1_score(y,pred)), 'ap':float(average_precision_score(y,score)),
                    'tn':tn, 'fp':fp, 'fn':fn, 'tp':tp, 'threshold':threshold})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--synthetic-only', action='store_true', required=True)
    parser.parse_args()
    results = dry_run()
    print('SYNTHETIC ONLY — integration demo, NOT a research result or approved test')
    print(f'Completed {len(results)} synthetic cells across {len(SOURCE_IDS)} sources and 3 models.')
    print('Final evaluation, dataset audit, group review and real-data gate: NOT IMPLEMENTED.')


if __name__ == '__main__': main()
