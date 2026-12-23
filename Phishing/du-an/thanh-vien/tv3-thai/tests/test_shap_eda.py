import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from kaggle_tv3.shap_eda import (FEATURES, GROUPS, explain, pick_validation,
                                  summarize, train_eda, validate_groups)


def test_group_partition():
    validate_groups()
    assert len(FEATURES)==17 and sum(map(len,GROUPS.values()))==17


def test_stratified_sampling_is_deterministic_and_disjoint():
    y=np.tile([0,1],150)
    a=pick_validation(y,each=40);b=pick_validation(y,each=40)
    assert np.array_equal(a,b) and len(set(a))==80
    assert np.bincount(y[a]).tolist()==[40,40]
    with pytest.raises(ValueError):pick_validation(y,each=151)


def test_group_sum_before_abs():
    phi=np.zeros((4,17));phi[:,4]=1;phi[:,5]=-1
    groups=np.array(['a','b','c','d']);y=np.array([0,0,1,1])
    summaries=summarize(phi,y,groups)
    for s in summaries:
        g=next(x for x in s['feature_groups'] if x['group']=='Chữ số và chữ cái')
        assert g['mean_absolute_shap']==0
        assert next(x for x in s['features'] if x['feature']=='digits')['mean_absolute_shap']==1


def test_eda_quantiles():
    x=np.zeros((4,17));x[:,0]=[1,3,5,7];y=np.array([0,0,1,1])
    rows=train_eda(x,y,'A'); f=next(x for x in rows if x['feature']=='url_length' and x['label']==0)
    assert (f['median'],f['q1'],f['q3'],f['nonzero_rate'])==(2,1.5,2.5,1)


def test_both_explainers_add_up_and_use_class_one():
    rng=np.random.default_rng(17); x=rng.normal(size=(350,17)).astype('float32')
    y=(x[:,0]+0.6*x[:,1]>0).astype(int)
    rf=RandomForestClassifier(n_estimators=5,max_depth=3,random_state=42).fit(x,y)
    svc=make_pipeline(StandardScaler(),LinearSVC(random_state=42)).fit(x,y)
    for model,name in ((rf,'RF'),(svc,'LinearSVC')):
        phi,base,error,bg=explain(model,name,x,x[:12])
        score=model.predict_proba(x[:12])[:,1] if name=='RF' else model.decision_function(x[:12])
        np.testing.assert_allclose(base+phi.sum(axis=1),score,atol=1e-5)
        assert error<1e-5
        assert bg['sample_rows']==(None if name=='RF' else 256)
