"""Draw the baseline F1 figure from the aggregate historical results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
source = HERE.parents[2] / 'du-an/thanh-vien/tv3-thai/ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json'
results = json.loads(source.read_text(encoding='utf-8'))['results']
by_key = {(r['source'], r['target'], r['model']): r for r in results}
assert len(by_key) == 12
models = ('RF', 'LinearSVC', 'CharCNN')
combinations = (('A', 'A'), ('A', 'B'), ('B', 'A'), ('B', 'B'))
colors = ('#0072B2', '#56B4E9', '#D55E00', '#E69F00')
fig, ax = plt.subplots(figsize=(9, 5.6), layout='constrained')
x = np.arange(3)
width = .19
for i, ((source, target), color) in enumerate(zip(combinations, colors)):
    vals = [100 * by_key[source, target, model]['f1'] for model in models]
    bars = ax.bar(x + (i-1.5)*width, vals, width, color=color,
                  label=f'{source} → {target}', edgecolor='white')
    ax.bar_label(bars, labels=[f'{v:.1f}' for v in vals], padding=3, fontsize=8)
ax.set_xticks(x, models)
ax.set_ylim(0, 110)
ax.set_ylabel('F1 lớp phishing (%)')
ax.set_title('F1 baseline gốc trên test cùng nguồn và chéo nguồn', pad=32)
ax.legend(ncol=4, loc='lower center', bbox_to_anchor=(.5, 1.0), frameon=False)
ax.grid(axis='y', alpha=.22)
ax.set_axisbelow(True)
fig.savefig(HERE/'f1-baseline-tong-hop.png', dpi=180, facecolor='white')
