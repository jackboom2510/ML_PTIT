"""Plot component ablations from aggregate JSON only; no raw dataset needed."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('output_dir',type=Path)
    args=p.parse_args()
    data=json.loads(args.input.read_text(encoding='utf8'))
    cells={(c['view'],c['model'],c['source'],c['target']):c for c in data['cells']}
    views=('V0','V2','H+S','H+P','H+Q')
    charts=[('component-fpr-recall.png',('fpr','recall')),
            ('component-f1-ap.png',('f1','average_precision'))]
    args.output_dir.mkdir(parents=True,exist_ok=True)
    if any((args.output_dir/name).exists() for name,_ in charts):
        raise FileExistsError('Refusing to overwrite an existing figure')
    for name,metrics in charts:
        fig,axes=plt.subplots(2,2,figsize=(13,7.5),sharey=True,layout='constrained')
        for ax,(source,target,model) in zip(axes.flat,[(s,t,m) for s,t in [('A','B'),('B','A')] for m in ('RF','LinearSVC')]):
            x=np.arange(len(views));width=.36
            for i,metric in enumerate(metrics):
                values=[cells[(v,model,source,target)][metric] for v in views]
                bars=ax.bar(x+(i-.5)*width,values,width,label={'fpr':'FPR','recall':'Recall','f1':'F1','average_precision':'AP'}[metric])
                ax.bar_label(bars,fmt='%.3f',fontsize=7,padding=2)
            ax.set_xticks(x,views);ax.set_ylim(0,1.13);ax.grid(axis='y',alpha=.2)
            ax.set_title(f'{source} → {target} · {model}');ax.legend(fontsize=8)
        fig.suptitle('Validation thăm dò — không phải kiểm định độc lập')
        fig.savefig(args.output_dir/name,dpi=160);plt.close(fig)

if __name__=='__main__':main()
