"""Character variants for the bounded, educational NumPy scratch pipeline."""
import numpy as np
from .character_features import component_character_features
from .scratch_pipeline import ScratchOptions, ScratchForest, ScratchSVM, _subset, _sample, _threshold, _ranking_metrics
from .url_groups import verify_global_partitions


def ascii_frequency_features(url):
    """Fixed printable ASCII unigram frequencies, plus non-ASCII/control bucket."""
    out=np.zeros(96,dtype=np.float64)
    for ch in url:
        code=ord(ch); out[code-32 if 32<=code<=126 else 95]+=1
    return out/max(len(url),1)


def _character_matrix(rows, representation):
    fn=component_character_features if representation=='components' else ascii_frequency_features
    return np.asarray([fn(r['url']) for r in rows],dtype=np.float64)


def fit_scratch_characters(rows,opts=ScratchOptions()):
    verify_global_partitions(rows)
    for source in ('A','B'):
        for part in ('train','validation','test'):
            if {r['label'] for r in _subset(rows,source,part)}!={0,1}: raise ValueError('Both classes required')
    models={}; selections=[]; rng=np.random.default_rng(opts.seed)
    for source in ('A','B'):
        # Same deterministic sampling algorithm/order as scratch baseline.
        train=_sample(_subset(rows,source,'train'),opts.max_train_rows,rng)
        val=_sample(_subset(rows,source,'validation'),opts.max_validation_rows,rng)
        y=np.asarray([r['label'] for r in train]); vy=np.asarray([r['label'] for r in val])
        for representation in ('components','ascii_frequency'):
            x=_character_matrix(train,representation); vx=_character_matrix(val,representation)
            forest=ScratchForest(opts.trees,opts.tree_depth,opts.tree_min_leaf,opts.tree_bins,opts.seed).fit(x,y)
            svm=ScratchSVM(opts.svm_epochs,opts.svm_batch,opts.svm_learning_rate,opts.svm_regularization,opts.seed).fit(x,y)
            for prefix,model,fallback in [('ScratchRF',forest,.5),('ScratchSVM',svm,0.)]:
                name=prefix+'_'+representation; score=model.predict_scores(vx)
                threshold,method=_threshold(val,score,fallback,opts); ap,_=_ranking_metrics(vy,score)
                models[(source,name)]={'model':model,'threshold':threshold,'representation':representation}
                selections.append({'model':name,'source':source,'threshold':threshold,
                    'threshold_method':method,'validation_ap':ap,'train_rows_used':len(train),
                    'validation_rows_used':len(val)})
    return models,selections


def evaluate_scratch_characters(rows,models):
    verify_global_partitions(rows)
    required={(s,p+'_'+r) for s in ('A','B') for p in ('ScratchRF','ScratchSVM') for r in ('components','ascii_frequency')}
    if set(models)!=required: raise ValueError('All eight models required')
    results=[]
    for source,name in sorted(required):
        ref=models[(source,name)]
        for target in ('A','B'):
            test=_subset(rows,target,'test'); y=np.asarray([r['label'] for r in test])
            if set(y)!={0,1}: raise ValueError('Both test classes required')
            # Batch transform to avoid dense full-test matrix for multiple models.
            score=np.concatenate([ref['model'].predict_scores(_character_matrix(test[i:i+4096],ref['representation']))
                                  for i in range(0,len(test),4096)])
            pred=score>=ref['threshold']
            tn=int(((y==0)&~pred).sum()); fp=int(((y==0)&pred).sum())
            fn=int(((y==1)&~pred).sum()); tp=int(((y==1)&pred).sum())
            precision=tp/(tp+fp) if tp+fp else 0.; recall=tp/(tp+fn)
            f1=2*precision*recall/(precision+recall) if precision+recall else 0.
            ap,auc=_ranking_metrics(y,score)
            results.append({'model':name,'source':source,'target':target,'support':len(y),
                'tn':tn,'fp':fp,'fn':fn,'tp':tp,'threshold':ref['threshold'],'fpr':fp/(fp+tn),
                'precision':precision,'recall':recall,'f1':f1,'balanced_accuracy':(recall+tn/(tn+fp))/2,
                'average_precision':ap,'roc_auc':auc})
    return results
