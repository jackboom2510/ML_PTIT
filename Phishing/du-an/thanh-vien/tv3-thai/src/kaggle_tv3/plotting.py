"""Aggregate-only visualizations; no raw URLs, scores, or data are saved."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def plot_report(audit, results, selections=None, output_dir=None, *, show=True):
    """Plot class composition, 2x2 metric grids, and 12 confusion matrices.

    Outputs use aggregates already computed by the experiment. Test charts must
    never be used to tune or select models. Optional output_dir must be private.
    """
    if len(results) != 12:
        raise ValueError('Expected all 12 model/source/target result cells')
    lookup = {(r['model'], r['source'], r['target']): r for r in results}
    models = sorted({r['model'] for r in results})
    if len(models) != 3 or len(lookup) != 12:
        raise ValueError('Expected three models with a 2x2 grid each')
    if output_dir is not None:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    files = []

    def finish(fig, name, *, tight=True):
        if tight:
            fig.tight_layout()
        if output_dir is not None:
            path = output_dir / name
            if path.exists():
                raise FileExistsError('Plot exists; use a fresh output directory')
            fig.savefig(path, dpi=160, bbox_inches='tight')
            files.append(str(path))
        if show: plt.show()
        plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, src in zip(axes, ('A', 'B')):
        parts = ('train', 'validation', 'test')
        benign = [audit['class_counts'][src][p]['0'] for p in parts]
        phishing = [audit['class_counts'][src][p]['1'] for p in parts]
        ax.bar(parts, benign, label='Benign (0)', color='#3a86a7')
        ax.bar(parts, phishing, bottom=benign, label='Phishing (1)', color='#e58c45')
        ax.set(title=f'{src}: lớp theo partition', ylabel='Số dòng')
        ax.legend(fontsize=8)
    finish(fig, '01_split_lop.png')

    for metric, title in (('f1','F1'), ('average_precision','Average precision'), ('fpr','FPR')):
        fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), squeeze=False, layout='constrained')
        for ax, name in zip(axes[0], models):
            grid = np.array([[lookup[(name, s, t)][metric] for t in ('A', 'B')] for s in ('A', 'B')])
            im = ax.imshow(grid, vmin=0, vmax=1, cmap='Blues')
            for i in range(2):
                for j in range(2):
                    ax.text(j, i, f'{grid[i,j]:.3f}', ha='center', va='center',
                            color='white' if grid[i,j] > .55 else 'black')
            ax.set(xticks=[0,1], xticklabels=['A', 'B'], yticks=[0,1], yticklabels=['A','B'],
                   xlabel='Test', ylabel='Train', title=name)
        fig.suptitle(f'{title} — test (không dùng để tuning)')
        fig.colorbar(im, ax=axes.ravel().tolist(), shrink=.8, label=title)
        finish(fig, f'02_{metric}_2x2.png', tight=False)

    for name in models:
        fig, axes = plt.subplots(2, 2, figsize=(8, 7))
        for i, source in enumerate(('A', 'B')):
            for j, target in enumerate(('A', 'B')):
                r = lookup[(name, source, target)]
                grid = np.array([[r['tn'], r['fp']], [r['fn'], r['tp']]])
                ax = axes[i, j]; ax.imshow(grid, cmap='Blues')
                maximum = max(int(grid.max()), 1)
                for x in range(2):
                    for y in range(2):
                        ax.text(y, x, f'{grid[x,y]:,}', ha='center', va='center',
                                color='white' if grid[x,y] / maximum > .55 else 'black')
                ax.set(xticks=[0,1], xticklabels=['benign', 'phishing'],
                       yticks=[0,1], yticklabels=['benign', 'phishing'],
                       xlabel='Dự đoán', ylabel='Thực tế', title=f'{source} → {target}')
        fig.suptitle(f'{name} — confusion matrix (test)')
        finish(fig, f'03_confusion_{name.replace("/", "_")}.png')
    losses = [s for s in (selections or []) if s.get('train_loss_by_epoch')]
    if losses:
        fig, ax = plt.subplots(figsize=(7, 4))
        for selection in losses:
            values = selection['train_loss_by_epoch']
            ax.plot(range(1, len(values) + 1), values, marker='o', label=selection['source'])
        ax.set(title='Scratch CNN — train loss', xlabel='Epoch', ylabel='Binary cross entropy')
        ax.legend(title='Nguồn')
        finish(fig, '04_cnn_train_loss.png')
    return files
