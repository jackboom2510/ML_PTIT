"""URL text cross-dataset experiments; no network and no token/score exports.

Common and source-specific n-grams are corpus-set membership, not the XAI
reference's mapped precomputed columns. Their discovery uses unlabeled train
URLs from BOTH sources: unsupervised target-domain adaptation, not strict
source-only generalization. Fold discovery never touches its held-out groups.
"""
from collections import Counter
from dataclasses import dataclass
import csv
import os
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.model_selection import GroupKFold
from sklearn.svm import LinearSVC
from sklearn.metrics import average_precision_score, roc_auc_score
from .url_groups import verify_global_partitions


@dataclass(frozen=True)
class NLPOptions:
    seed: int = 42
    folds: int = 3
    max_chars: int = 256
    max_features: int = 10000
    min_df: int = 2
    svm_max_iter: int = 10000
    max_validation_fpr: float = .01
    min_validation_negatives: int = 100
    min_validation_negative_groups: int = 30


def _check_opts(opts):
    if min(opts.max_chars,opts.max_features,opts.min_df,opts.svm_max_iter) < 1 or opts.folds < 2:
        raise ValueError('Invalid NLP options')
    if not 0 <= opts.max_validation_fpr <= 1 or min(opts.min_validation_negatives,opts.min_validation_negative_groups)<1:
        raise ValueError('Invalid threshold options')


def _texts(rows,opts): return [r['url'][:opts.max_chars] for r in rows]
def _by(rows,source): return [r for r in rows if r['source']==source]
def _labels(rows): return np.asarray([r['label'] for r in rows],dtype=np.int64)


def extract_duplicate_subsets(rows):
    """Return private in-memory cross-source and within-source duplicate rows.

    Canonical keys follow audit parse_url (not fuzzy matching). Cross-source is
    presence in both sources; within-source means at least two rows for one key.
    No deduplication or label resolution is performed; output may contain URLs.
    """
    verify_global_partitions(rows)
    counts=Counter((r['source'],r['url_key']) for r in rows)
    shared={key for source,key in counts if source=='A' and ('B',key) in counts}
    result={'cross_source': [r for r in rows if r['url_key'] in shared],
            'within_source': [r for r in rows if counts[(r['source'],r['url_key'])]>1]}
    summary={'canonical_shared_keys':len(shared),
             'cross_source_rows':{s:sum(r['source']==s for r in result['cross_source']) for s in ('A','B')},
             'within_source_duplicate_keys':{s:sum(src==s and n>1 for (src,_),n in counts.items()) for s in ('A','B')},
             'within_source_rows':{s:sum(r['source']==s for r in result['within_source']) for s in ('A','B')},
             'scope':'all accepted partitions; audit only; contains future test rows; never use to select features or models'}
    return result,summary


def export_duplicate_subsets(subsets,output_dir):
    """Write sensitive URL rows privately, never print contents. Existing files fail."""
    output_dir=Path(output_dir)
    if not output_dir.is_dir(): raise FileNotFoundError('Private output directory required')
    paths=[output_dir/'SENSITIVE_cross_source_duplicate_rows.csv',output_dir/'SENSITIVE_within_source_duplicate_rows.csv']
    if any(p.exists() for p in paths): raise FileExistsError('Duplicate export exists')
    for name,path in zip(('cross_source','within_source'),paths):
        fd=os.open(str(path),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f); writer.writerow(['source','partition','label','url'])
            for r in subsets[name]: writer.writerow([r['source'],r['partition'],r['label'],r['url']])
    return [str(p) for p in paths]


def discover_feature_sets(train,opts=NLPOptions()):
    """Find capped per-source char 3-5 gram sets on supplied TRAIN ONLY.

    Membership is top-K corpus vocabulary after min_df, not all possible grams.
    Returns sensitive sets in memory and aggregate counts (never emit tokens).
    """
    _check_opts(opts)
    if any(r.get('partition') != 'train' for r in train):
        raise ValueError('Vocabulary discovery requires train rows only')
    vocabs={}
    for source in ('A','B'):
        subset=_by(train,source)
        if not subset: raise ValueError('Both source training sets required')
        if len(subset)<opts.min_df:
            vocabs[source]=set(); continue
        vec=CountVectorizer(analyzer='char',ngram_range=(3,5),lowercase=False,
                            max_features=opts.max_features,min_df=opts.min_df,dtype=np.float32)
        try: vec.fit(_texts(subset,opts))
        except ValueError as e:
            if 'vocabulary' in str(e).lower() or 'no terms' in str(e).lower() or 'after pruning' in str(e).lower():
                vocabs[source]=set(); continue
            raise
        vocabs[source]=set(vec.vocabulary_)
    common=vocabs['A'] & vocabs['B']
    feature_sets={'A_full':vocabs['A'],'B_full':vocabs['B'],'common':common,
                  'A_unique':vocabs['A']-vocabs['B'],'B_unique':vocabs['B']-vocabs['A']}
    stats={name:len(features) for name,features in feature_sets.items()}
    stats['scope']='unlabeled A/B training texts only; top-K character 3-5 grams; truncation and min_df apply'
    return feature_sets,stats


def _fit_linear(train,features,opts):
    """Source training IDF and SVM only; shared tokens may come from both train sources."""
    if not features or set(_labels(train))!={0,1}: return None
    # Stable order; never publish this mapping or the fitted estimator.
    vocab={token:i for i,token in enumerate(sorted(features))}
    vec=TfidfVectorizer(analyzer='char',ngram_range=(3,5),lowercase=False,
                        vocabulary=vocab,sublinear_tf=True,dtype=np.float32)
    x=vec.fit_transform(_texts(train,opts))
    model=LinearSVC(random_state=opts.seed,max_iter=opts.svm_max_iter).fit(x,_labels(train))
    return vec,model


def _specs():
    return [(s,kind) for s in ('A','B') for kind in ('full','common','unique')] + [('AB','common')]


def fit_nlp_models(train, opts=NLPOptions()):
    """Fit seven specifications; return private models/feature sets and aggregate summaries."""
    features,stats=discover_feature_sets(train,opts)
    models={}; summaries=[]
    for source,kind in _specs():
        subset=train if source=='AB' else _by(train,source)
        feature_key='common' if kind=='common' else source+'_'+kind
        fitted=_fit_linear(subset,features[feature_key],opts)
        models[(source,kind)]=fitted
        summaries.append({'source':source,'representation':kind,'features':len(features[feature_key]),
                          'train_rows':len(subset),'status':'ok' if fitted else 'na_empty_features_or_single_class',
                          'mean_abs_coefficient':float(np.abs(fitted[1].coef_).mean()) if fitted else None})
    return models,stats,summaries,features


def _scores(fitted,rows,opts):
    vec,model=fitted
    return model.decision_function(vec.transform(_texts(rows,opts)))


def _metrics(rows,scores,threshold):
    y=_labels(rows); pred=np.asarray(scores)>=threshold
    tn=int(((y==0)&~pred).sum()); fp=int(((y==0)&pred).sum())
    fn=int(((y==1)&~pred).sum()); tp=int(((y==1)&pred).sum())
    precision=tp/(tp+fp) if tp+fp else 0.; recall=tp/(tp+fn) if tp+fn else None
    fpr=fp/(fp+tn) if fp+tn else None
    return {'support':len(y),'tn':tn,'fp':fp,'fn':fn,'tp':tp,'prevalence':float(y.mean()) if len(y) else None,
            'threshold':float(threshold),'fpr':fpr,'precision':precision if len(y) else None,'recall':recall,
            'f1':2*precision*recall/(precision+recall) if recall is not None and precision+recall else (0. if recall is not None else None),
            'balanced_accuracy':(recall+1-fpr)/2 if recall is not None and fpr is not None else None,
            'average_precision':float(average_precision_score(y,scores)) if set(y)=={0,1} else None,
            'roc_auc':float(roc_auc_score(y,scores)) if set(y)=={0,1} else None}


def _choose_threshold(rows,scores,opts):
    y=_labels(rows); scores=np.asarray(scores); neg=int((y==0).sum())
    groups=len({r['group'] for r in rows if r['label']==0})
    if neg<opts.min_validation_negatives or groups<opts.min_validation_negative_groups:
        return 0.,'fallback_insufficient_validation_negatives_or_groups'
    order=np.argsort(-scores,kind='stable'); y=y[order]; scores=scores[order]
    tp=np.cumsum(y==1); fp=np.cumsum(y==0)
    ends=np.r_[np.flatnonzero(scores[:-1]!=scores[1:]),len(scores)-1]
    eligible=ends[fp[ends]/neg<=opts.max_validation_fpr]
    if not len(eligible): return 0.,'fallback_no_finite_candidate'
    return float(scores[eligible[np.argmax(tp[eligible])]]),'validation_max_recall_under_fpr'


def select_nlp_thresholds(validation,models,opts=NLPOptions()):
    """Validation per source; AB model uses pooled A+B validation."""
    if any(r.get('partition') != 'validation' for r in validation):
        raise ValueError('Threshold selection requires validation rows only')
    result={}; log=[]
    for source,kind in _specs():
        fitted=models[(source,kind)]; subset=validation if source=='AB' else _by(validation,source)
        if fitted is None or not subset or set(_labels(subset))!={0,1}:
            result[(source,kind)]=None
            log.append({'source':source,'representation':kind,'threshold':None,'method':'na_model_or_validation_class'})
        else:
            threshold,method=_choose_threshold(subset,_scores(fitted,subset,opts),opts)
            result[(source,kind)]=threshold
            log.append({'source':source,'representation':kind,'threshold':threshold,'method':method,'validation_rows':len(subset)})
    return result,log


def evaluate_nlp(rows,models,thresholds,opts=NLPOptions(),fold=None):
    results=[]
    for source,kind in _specs():
        model=models[(source,kind)]; threshold=thresholds[(source,kind)]
        for target in ('A','B'):
            subset=_by(rows,target)
            entry={'fold':fold,'source':source,'representation':kind,'target':target,
                   'status':'ok' if model is not None and threshold is not None and subset else 'na_model_threshold_or_target'}
            if entry['status']=='ok':
                vectorizer,classifier=model
                matrix=vectorizer.transform(_texts(subset,opts))
                entry.update(_metrics(subset,classifier.decision_function(matrix),threshold))
                active=matrix.getnnz(axis=1)
                entry.update(nonempty_document_fraction=float((active>0).mean()),
                             mean_active_ngrams_per_document=float(active.mean()))
            else:
                entry.update({k:None for k in ('support','tn','fp','fn','tp','prevalence','threshold','fpr','precision','recall','f1','balanced_accuracy','average_precision','roc_auc','nonempty_document_fraction','mean_active_ngrams_per_document')})
                entry['support']=len(subset)
            results.append(entry)
    return results


def cross_validate_nlp(rows,opts=NLPOptions()):
    """GroupKFold on original TRAIN only, 0 decision threshold, no test access.

    Fit discovery, source-specific IDF and classifiers anew in each fold; models
    with absent classes/features produce explicit NA rather than a fabricated 0.
    No hyperparameter or threshold is selected using fold scores.
    """
    _check_opts(opts); verify_global_partitions(rows)
    train=[r for r in rows if r['partition']=='train']
    groups=np.asarray([r['group'] for r in train]); y=_labels(train)
    if len(set(groups))<opts.folds: raise ValueError('Not enough train groups for CV')
    fold_results=[]; feature_summary=[]
    for fold,(tr,va) in enumerate(GroupKFold(n_splits=opts.folds).split(np.zeros(len(train)),y,groups),1):
        fit=[train[int(i)] for i in tr]; held=[train[int(i)] for i in va]
        if set(groups[tr]) & set(groups[va]): raise AssertionError('Group leakage')
        # No URL or group names included in result.
        if not _by(fit,'A') or not _by(fit,'B'):
            raise ValueError('A source has no fold training rows; reduce folds')
        models,stats,_,_=fit_nlp_models(fit,opts)
        feature_summary.append({'fold':fold,**stats,'train_groups':len(set(groups[tr])),
                                'heldout_groups':len(set(groups[va]))})
        thresholds={key:(0. if model is not None else None) for key,model in models.items()}
        fold_results.extend(evaluate_nlp(held,models,thresholds,opts,fold))
    return fold_results,feature_summary


def nlp_cv_summary(fold_results):
    """Macro mean/std of available folds, clearly reporting missing fold count."""
    df=pd.DataFrame(fold_results)
    cols=['f1','fpr','precision','recall','balanced_accuracy','average_precision','roc_auc',
          'nonempty_document_fraction','mean_active_ngrams_per_document']
    group=df.groupby(['source','representation','target'],sort=True,dropna=False)
    rows=[]
    for (source,rep,target),frame in group:
        row={'source':source,'representation':rep,'target':target,'folds_total':len(frame),
             'folds_model_ok':int((frame.status=='ok').sum())}
        for col in cols:
            vals=frame[col].dropna().astype(float)
            row[col+'_folds']=len(vals);row[col+'_mean']=float(vals.mean()) if len(vals) else None
            row[col+'_std']=float(vals.std(ddof=1)) if len(vals)>1 else None
        rows.append(row)
    return pd.DataFrame(rows)


def save_nlp_reports(output_dir,cv_results,feature_folds,cv_summary,test_results,features_final,training_summary,validation_log,duplicate_summary,opts):
    """Aggregate tables only; duplicate URL extracts are a separate explicit API."""
    import json
    from dataclasses import asdict
    directory=Path(output_dir)
    tables={'nlp_cv_folds.csv':pd.DataFrame(cv_results),'nlp_cv_summary.csv':cv_summary,
            'nlp_cv_feature_counts.csv':pd.DataFrame(feature_folds),'nlp_test_2x2_plus_pooled.csv':pd.DataFrame(test_results),
            'nlp_final_training_features.csv':pd.DataFrame(training_summary)}
    paths=[directory/name for name in tables]+[directory/'nlp_protocol_summary.json']
    if not directory.is_dir(): raise FileNotFoundError('Output directory missing')
    if any(p.exists() for p in paths): raise FileExistsError('Report exists')
    for (name,table) in tables.items(): table.to_csv(directory/name,index=False,mode='x')
    report={'options':asdict(opts),'final_feature_counts':features_final,'validation_selection':validation_log,
            'duplicate_counts':duplicate_summary,'limitations':'exploratory; single group split; transductive A/B vocabulary discovery; no persisted model'}
    with paths[-1].open('x',encoding='utf-8') as f: json.dump(report,f,indent=2,ensure_ascii=False,allow_nan=False)
    return [str(p) for p in paths]


def plot_nlp_reports(output_dir,feature_counts,cv_summary,test_results,*,show=True):
    """Aggregate feature-count, group-CV F1 and test coverage figures."""
    import matplotlib.pyplot as plt
    directory=Path(output_dir)
    names=('nlp_feature_membership.png','nlp_cv_mean_f1.png','nlp_test_coverage.png')
    paths=[directory/name for name in names]
    if not directory.is_dir(): raise FileNotFoundError('Output directory missing')
    if any(path.exists() for path in paths): raise FileExistsError('Figure exists')
    fig,ax=plt.subplots(figsize=(7,4))
    ax.bar(['A-only','Common','B-only'],[feature_counts['A_unique'],feature_counts['common'],feature_counts['B_unique']],color=['#3a86a7','#7c6ab0','#e58c45'])
    ax.set(title='Train: character n-gram membership (top-K)',ylabel='Feature count')
    fig.tight_layout();fig.savefig(paths[0],dpi=160,bbox_inches='tight')
    if show: plt.show()
    plt.close(fig)
    data=cv_summary.copy()
    data['experiment']=data['source']+' / '+data['representation']
    grid=data.pivot(index='experiment',columns='target',values='f1_mean').reindex(columns=['A','B'])
    fig,ax=plt.subplots(figsize=(6,5))
    image=ax.imshow(np.ma.masked_invalid(grid.to_numpy(dtype=float)),vmin=0,vmax=1,cmap='viridis',aspect='auto')
    ax.set(xticks=range(2),xticklabels=['A','B'],yticks=range(len(grid)),yticklabels=grid.index,
           xlabel='Held-out domain',title='Group CV: mean F1 at threshold 0')
    for y in range(len(grid)):
        for x in range(2):
            value=grid.iloc[y,x]
            ax.text(x,y,f'{value:.3f}' if pd.notna(value) else 'NA',ha='center',va='center',color='white' if pd.isna(value) or value<.55 else 'black')
    fig.colorbar(image,ax=ax,label='Mean F1');fig.tight_layout();fig.savefig(paths[1],dpi=160,bbox_inches='tight')
    if show: plt.show()
    plt.close(fig)
    table=pd.DataFrame(test_results)
    table['experiment']=table['source']+' / '+table['representation']
    grid=table.pivot(index='experiment',columns='target',values='nonempty_document_fraction').reindex(columns=['A','B'])
    fig,ax=plt.subplots(figsize=(6,5))
    image=ax.imshow(np.ma.masked_invalid(grid.to_numpy(dtype=float)),vmin=0,vmax=1,cmap='Blues',aspect='auto')
    ax.set(xticks=range(2),xticklabels=['A','B'],yticks=range(len(grid)),yticklabels=grid.index,
           xlabel='Test domain',title='Test: fraction of URLs with active n-grams')
    for y in range(len(grid)):
        for x in range(2):
            value=grid.iloc[y,x]
            ax.text(x,y,f'{value:.3f}' if pd.notna(value) else 'NA',ha='center',va='center',color='white' if pd.notna(value) and value>.55 else 'black')
    fig.colorbar(image,ax=ax,label='Fraction');fig.tight_layout();fig.savefig(paths[2],dpi=160,bbox_inches='tight')
    if show: plt.show()
    plt.close(fig)
    return [str(p) for p in paths]
