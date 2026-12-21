"""Build aggregate-only 2x2 metric tables from already-evaluated test results."""
from pathlib import Path
import pandas as pd


def comparison_tables(results):
    """Return detailed, 2x2 F1, and transfer-gap tables; never model selection."""
    if not results: raise ValueError('No results')
    needed = {'model','source','target','support','tn','fp','fn','tp','threshold',
              'precision','recall','f1','fpr','balanced_accuracy','average_precision','roc_auc'}
    if any(not needed.issubset(r) for r in results): raise ValueError('Incomplete metric row')
    frame = pd.DataFrame([{k:r[k] for k in needed} for r in results])
    if frame.duplicated(['model','source','target']).any(): raise ValueError('Duplicate result cell')
    if not frame['source'].isin(['A','B']).all() or not frame['target'].isin(['A','B']).all():
        raise ValueError('Expected A/B source and target')
    counts = frame[['tn','fp','fn','tp','support']]
    if counts.isna().any().any() or (counts<0).any().any() or not ((frame.tn+frame.fp+frame.fn+frame.tp)==frame.support).all():
        raise ValueError('Invalid confusion-matrix support')
    expected={(m,s,t) for m in frame.model.unique() for s in ('A','B') for t in ('A','B')}
    if set(zip(frame.model,frame.source,frame.target)) != expected:
        raise ValueError('Each model needs all four source/target cells')
    frame['direction']=frame['source']+'→'+frame['target']
    frame['accuracy']=(frame.tp+frame.tn)/frame.support.replace(0,float('nan'))
    frame['fnr']=frame.fn/(frame.fn+frame.tp).replace(0,float('nan'))
    frame['prevalence']=(frame.tp+frame.fn)/frame.support.replace(0,float('nan'))
    columns=['model','source','target','direction','support','tn','fp','fn','tp','prevalence',
             'accuracy','precision','recall','f1','fpr','fnr','balanced_accuracy',
             'average_precision','roc_auc','threshold']
    detail=frame[columns].sort_values(['model','source','target']).reset_index(drop=True)
    wide=frame.pivot(index='model',columns='direction',values='f1').reindex(columns=['A→A','A→B','B→A','B→B']).reset_index()
    gap=wide.copy()
    gap['A→B − A→A']=gap['A→B']-gap['A→A']
    gap['B→A − B→B']=gap['B→A']-gap['B→B']
    gap=gap[['model','A→B − A→A','B→A − B→B']]
    return detail,wide,gap


def save_comparison_tables(results, output_dir):
    """Write new CSV files to an existing private output directory."""
    output_dir=Path(output_dir)
    if not output_dir.is_dir(): raise FileNotFoundError('Output directory must exist')
    tables=comparison_tables(results)
    names=('metrics_comparison_detail.csv','metrics_f1_2x2.csv','metrics_transfer_gap.csv')
    paths=[output_dir/name for name in names]
    if any(path.exists() for path in paths): raise FileExistsError('Comparison tables already exist')
    for table,path in zip(tables,paths): table.to_csv(path,index=False,mode='x')
    return tables,[str(path) for path in paths]
