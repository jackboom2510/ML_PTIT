"""Contracts for the next implementation phase; deliberately fail closed.

Do not call these placeholders evidence of a data audit, training, or evaluation.
The locked run protocol must be reviewed and implemented before execution.
"""
from .setup import require_approved


def audit_and_split(config):
    """Return protected manifest for A and B after verified global domain grouping.

    TODO: read only URL/label; validate mapping, label conflicts and URL/domain
    overlap; use a pinned offline Public Suffix List; group globally before split;
    ensure two labels per source/partition or fail. Never display/store raw URLs
    in public output. Persist a versioned private manifest and aggregate summary.
    """
    require_approved(config)
    raise NotImplementedError('Audit, adapter, overlap and global group split need implementation and review.')


def train_classical(config, manifest):
    """RF/SVM per source: fit lexical extractor/imputer/scaler on train only.

    TODO: validate manifest; bounded selection by source validation; register
    model config, preprocessing, validation threshold and artifact fingerprints;
    fail on test access and return locked references, not predictions on test.
    """
    require_approved(config)
    raise NotImplementedError('RF/SVM training, validation and locking not implemented.')


def train_cnn(config, manifest):
    """Train source-specific char CNN with train-only vocabulary and length.

    TODO: PAD/UNK, padding-safe Conv1D/pooling, train-only vocabulary and length,
    validation early stopping and threshold, checkpoint and fingerprints. Verify
    unknown characters and padding with synthetic tests; no target access.
    """
    require_approved(config)
    raise NotImplementedError('CNN tokenizer, padding, training and locking not implemented.')


def evaluate_locked(config, manifest, locked_models):
    """Evaluate locked RF/SVM/CNN: A→A, A→B, B→A, B→B only.

    TODO: validate independent lock artifacts and review, common test cohorts,
    group overlap, and fixed threshold; record counts and metrics. Never tune
    from test. Outputs aggregate only and require privacy review before sharing.
    """
    require_approved(config)
    raise NotImplementedError('Test lock validation and 2×2 evaluator not implemented.')
