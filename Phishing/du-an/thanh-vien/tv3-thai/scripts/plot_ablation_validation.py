"""Render exploratory cross-source validation figures from aggregate JSON only."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output_dir', type=Path)
    a = p.parse_args()
    d = json.loads(a.input.read_text(encoding='utf-8'))
    views = d['evaluated_views']
    cells = {(c['view'], c['model'], c['source'], c['target']):c for c in d['cells']}
    a.output_dir.mkdir(parents=True, exist_ok=True)
    outputs = [(a.output_dir/'ablation-fpr-recall.png', ('fpr','recall')),
               (a.output_dir/'ablation-ap-auc.png', ('average_precision','roc_auc'))]
    if any(path.exists() for path, _ in outputs):
        raise FileExistsError('Refusing to overwrite a figure')
    for path, metrics in outputs:
        fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharey=True, layout='constrained')
        for ax, (model, source, target) in zip(axes.flat, [(m,s,t) for s,t in [('A','B'),('B','A')] for m in ('RF','LinearSVC')]):
            x=np.arange(len(views)); w=.34
            for i,metric in enumerate(metrics):
                vals=[cells[(v,model,source,target)][metric] for v in views]
                bars=ax.bar(x+(i-.5)*w,vals,w,label={'fpr':'FPR','recall':'Recall','average_precision':'AP','roc_auc':'ROC-AUC'}[metric])
                ax.bar_label(bars, fmt='%.3f', fontsize=8, padding=2)
            ax.set_title(f'{source} → {target} · {model}')
            ax.set_xticks(x,views);ax.set_ylim(0,1.12);ax.grid(axis='y',alpha=.2);ax.legend(fontsize=8)
        fig.suptitle('Validation thăm dò — không phải test độc lập')
        fig.savefig(path,dpi=160);plt.close(fig)


if __name__ == '__main__':
    main()
