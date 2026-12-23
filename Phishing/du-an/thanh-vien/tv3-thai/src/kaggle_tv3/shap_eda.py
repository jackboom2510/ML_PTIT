"""Aggregate-only train EDA and SHAP explanations of frozen V0 models."""
from collections import defaultdict
import numpy as np
import shap
from sklearn.metrics import f1_score, recall_score
from .baseline_core import _feature
from .baseline_tuning import BASELINE, make_estimator, scores, _fit
from .url_groups import verify_global_partitions

FEATURES = ('url_length','host_length','path_length','query_length','digits','letters',
            'dot','hyphen','underscore','slash','question','equal','ampersand',
            'percent','at','https','entropy')
GROUPS = {'Độ dài URL':[0], 'Hostname':[1], 'Path':[2], 'Query':[3],
          'Chữ số và chữ cái':[4,5], 'Dấu ký tự':list(range(6,15)),
          'Scheme HTTPS':[15], 'Entropy':[16]}


def validate_groups():
    flat = [i for xs in GROUPS.values() for i in xs]
    if sorted(flat) != list(range(len(FEATURES))):
        raise ValueError('Feature groups must be a non-overlapping partition')


def train_eda(x, y, source):
    output=[]
    for label in (0,1):
        block=x[y==label]
        if not len(block): raise ValueError('Both labels required')
        for i,name in enumerate(FEATURES):
            q1,med,q3=np.quantile(block[:,i],[.25,.5,.75])
            output.append({'source':source,'label':label,'feature':name,'rows':len(block),
                           'q1':float(q1),'median':float(med),'q3':float(q3),
                           'nonzero_rate':float(np.mean(block[:,i]!=0))})
    return output


def pick_validation(y, *, each=100, seed=2026):
    rng=np.random.default_rng(seed)
    idx=[]
    for label in (0,1):
        pool=np.flatnonzero(y==label)
        if len(pool)<each: raise ValueError('Insufficient validation rows per class')
        idx.extend(rng.choice(pool,size=each,replace=False).tolist())
    return np.asarray(idx,dtype=np.int64)


def summarize(phi, y, groups):
    validate_groups()
    phi=np.asarray(phi,dtype=float)
    if phi.shape != (len(y),len(FEATURES)) or not np.isfinite(phi).all():
        raise ValueError('Unexpected SHAP feature shape or non-finite values')
    result=[]
    for label in (0,1):
        pos=y==label
        if not pos.any(): raise ValueError('Both classes required')
        a=phi[pos]
        features=[{'feature':name,'mean_absolute_shap':float(np.abs(a[:,i]).mean()),
                   'mean_signed_shap':float(a[:,i].mean())} for i,name in enumerate(FEATURES)]
        grouped=[]
        for name,idx in GROUPS.items():
            v=a[:,idx].sum(axis=1)
            grouped.append({'group':name,'mean_absolute_shap':float(np.abs(v).mean()),
                            'mean_signed_shap':float(v.mean())})
        result.append({'label':label,'rows':int(pos.sum()),'groups':len(set(groups[pos])),
                       'features':features,'feature_groups':grouped})
    return result


def explain(model, name, train_x, eval_x, *, seed=2027):
    if name=='RF':
        explainer=shap.TreeExplainer(model,feature_perturbation='tree_path_dependent',model_output='raw')
        raw=np.asarray(explainer.shap_values(eval_x,check_additivity=True))
        expected=np.asarray(explainer.expected_value)
        if raw.shape != (len(eval_x), len(FEATURES),2) or expected.shape != (2,):
            raise ValueError('Unexpected RF SHAP output; refuse to infer class axis')
        phi=raw[:,:,1]; base=float(expected[1]); score=model.predict_proba(eval_x)[:,1]
        background={'method':'tree_path_dependent_train_tree_node_weights','sample_rows':None}
    elif name=='LinearSVC':
        scaler=model.named_steps['standardscaler']; clf=model.named_steps['linearsvc']
        rng=np.random.default_rng(seed)
        if len(train_x)<256: raise ValueError('Insufficient source-train background')
        # Preserve sklearn's float32 scaling, then promote to float64 before
        # SHAP arithmetic to avoid cancellation error in large-margin rows.
        background_x=np.asarray(scaler.transform(train_x[rng.choice(len(train_x),256,replace=False)]),dtype=np.float64)
        evaluation_x=np.asarray(scaler.transform(eval_x),dtype=np.float64)
        masker=shap.maskers.Independent(background_x,max_samples=256)
        explainer=shap.LinearExplainer(clf,masker=masker)
        phi=np.asarray(explainer.shap_values(evaluation_x))
        base=float(np.asarray(explainer.expected_value).item())
        score=model.decision_function(eval_x)
        background={'method':'independent_train_sample','sample_rows':256,'seed':seed}
    else: raise ValueError('Only RF and LinearSVC are in scope')
    error=float(np.max(np.abs(base+phi.sum(axis=1)-score)))
    if error>1e-5: raise AssertionError(f'SHAP additivity check failed: {error}')
    return phi,base,error,background


def run(rows, tuning, *, each=100, threads=2, progress=lambda _message:None):
    validate_groups();verify_global_partitions(rows)
    if each<1: raise ValueError('Each-class sample must be positive')
    parts={(s,p):[r for r in rows if r['source']==s and r['partition']==p]
           for s in ('A','B') for p in ('train','validation')}
    def matrix(rs):
        return np.asarray([_feature(r['url']) for r in rs],dtype=np.float32),np.array([r['label'] for r in rs],dtype=int)
    mats={key:matrix(value) for key,value in parts.items()}
    eda=[]
    for s in ('A','B'):
        eda.extend(train_eda(*mats[s,'train'],s))
    indices={s:pick_validation(mats[s,'validation'][1],each=each,seed=2026) for s in ('A','B')}
    samples={s:(mats[s,'validation'][0][indices[s]],mats[s,'validation'][1][indices[s]],
                np.asarray([r['group'] for r in parts[s,'validation']])[indices[s]]) for s in ('A','B')}
    results=[]
    for source in ('A','B'):
        train_x,train_y=mats[source,'train']
        for name in ('RF','LinearSVC'):
            chosen=next(r['selected_params'] for r in tuning['selection'] if r['source']==source and r['model']==name)
            for variant,params in (('baseline',BASELINE[name]),('tuned',chosen)):
                progress(f'Fit source={source}, model={name}, variant={variant}')
                model=make_estimator(name,params,threads=threads)
                fit_seconds,warning=_fit(model,train_x,train_y)
                if warning:raise RuntimeError('Final fit did not converge')
                ref=next(r for r in tuning['fit_and_threshold'] if r['source']==source and r['model']==name and r['variant']==variant)
                val_x,val_y=mats[source,'validation']; val_score=scores(model,name,val_x)
                pred=val_score>=ref['threshold']
                original=next(r for r in tuning['results'] if r['source']==source and r['target']==source and r['model']==name and r['variant']==variant and r['partition']=='validation')
                if abs(float(f1_score(val_y,pred,zero_division=0))-original['f1'])>1e-10 or abs(float(recall_score(val_y,pred))-original['recall'])>1e-10:
                    raise AssertionError('Model differs from stored validation reference')
                for target in ('A','B'):
                    sx,sy,sg=samples[target]
                    progress(f'SHAP source={source}, target={target}, model={name}, variant={variant}')
                    phi,base,error,bg=explain(model,name,train_x,sx)
                    results.append({'source':source,'target':target,'partition':'validation','model':name,'variant':variant,
                                    'params':params,'source_validation_reference_checked':True,'score': 'predict_proba_class_1' if name=='RF' else 'decision_function',
                                    'expected_value':base,'background':bg,'max_additivity_error':error,
                                    'fit_seconds':round(fit_seconds,3),'class_summaries':summarize(phi,sy,sg)})
    return {'eda_train':eda,'shap':results,'sampling':{'evaluation_partition':'validation','source_target_cohort_same':True,
            'sampling_unit':'row','seed':2026,'each_class':each,'balanced_artificially':True}}
