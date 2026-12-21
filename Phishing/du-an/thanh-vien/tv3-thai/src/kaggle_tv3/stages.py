"""Real-data audit and fail-closed contracts for remaining stages.

Do not call these placeholders evidence of a data audit, training, or evaluation.
The locked run protocol must be reviewed and implemented before execution.
"""
from .setup import require_approved


def audit_and_split(config):
    """Verify inputs and produce private in-memory manifest and aggregate summary.

    Fail closed on hash/schema mismatch, invalid URLs, conflicting labels or
    missing classes. No artifact is written and no test metrics are calculated.
    """
    require_approved(config)
    split = config.get('split_proposal')
    if split != {'train': 0.70, 'validation': 0.15, 'test': 0.15}:
        raise ValueError('Only the documented global 70/15/15 hash policy is implemented')
    from .data_audit import audit_csvs
    return audit_csvs(config['datasets'], seed=config.get('seed', 42))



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
