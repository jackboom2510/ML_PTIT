"""Synthetic-only algorithm, gradient and end-to-end tests."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
try:
    import numpy as np
    import sklearn.metrics
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.scratch_pipeline import (ScratchCNN,ScratchForest,ScratchSVM,ScratchOptions,
        _tokenize,_ranking_metrics,fit_scratch_models,evaluate_scratch)
    from kaggle_tv3.data_audit import audit_csvs
    import test_full_pipeline


@unittest.skipUnless(DEPS,'Synthetic test dependencies missing')
class ScratchTest(unittest.TestCase):
    def test_ranking_ties_match_sklearn(self):
        for y,score in [([0,1,1,0],[.3,.8,.3,.1]),([0,1,1,0],[.1,.1,.1,.1])]:
            ap,auc=_ranking_metrics(y,score)
            self.assertAlmostEqual(ap,sklearn.metrics.average_precision_score(y,score))
            self.assertAlmostEqual(auc,sklearn.metrics.roc_auc_score(y,score))

    def test_cnn_manual_gradients(self):
        model=ScratchCNN(seed=3,embed=3,filters=2,kernel=3)
        rows=[{'url':'abcd','label':1},{'url':'zxy','label':0}]
        tokens,lengths=_tokenize(rows,6); y=[1,0]
        _,gradient=model.gradients(tokens,lengths,y)
        for name in ('head', 'conv', 'embedding', 'conv_bias'):
            param=getattr(model,name)
            idx=np.unravel_index(np.argmax(np.abs(gradient[name])),gradient[name].shape)
            self.assertGreater(abs(gradient[name][idx]),1e-8,msg=name)
            old=param[idx]; delta=1e-5
            param[idx]=old+delta; plus=model.gradients(tokens,lengths,y)[0]
            param[idx]=old-delta; minus=model.gradients(tokens,lengths,y)[0];param[idx]=old
            self.assertAlmostEqual(float(gradient[name][idx]),(plus-minus)/(2*delta),places=5,msg=name)

    def test_classical_models_fit_separable_fixture(self):
        x=np.array([[-2.],[-1.],[-.5],[.5],[1.],[2.]])
        y=np.array([0,0,0,1,1,1])
        forest=ScratchForest(n_trees=5,max_depth=3,min_leaf=1,bins=6,seed=10).fit(x,y)
        svm=ScratchSVM(epochs=100,batch=6,lr=.1,seed=10).fit(x,y)
        self.assertGreater(forest.predict_scores(x)[-1],forest.predict_scores(x)[0])
        self.assertTrue(np.array_equal((svm.predict_scores(x)>=0).astype(int),y))

    def test_synthetic_end_to_end_no_network(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network forbidden')):
            cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp);rows,_=audit_csvs(cfg)
            opts=ScratchOptions(trees=2,tree_depth=2,tree_min_leaf=1,tree_bins=4,
                svm_epochs=2,cnn_epochs=1,cnn_batch=4,max_url_length=32)
            models,selection=fit_scratch_models(rows,opts);results=evaluate_scratch(rows,models,opts)
        self.assertEqual(len(selection),6); self.assertEqual(len(results),12)
        self.assertEqual(len({(r['model'],r['source'],r['target']) for r in results}),12)
        self.assertTrue(all(0<=r['f1']<=1 and 0<=r['roc_auc']<=1 for r in results))

    def test_cnn_padding_mask(self):
        model=ScratchCNN(seed=3);rows=[{'url':'a💡bc','label':0}]
        a,al=_tokenize(rows,6);b,bl=_tokenize(rows,11)
        np.testing.assert_allclose(model._forward(a,al)[0],model._forward(b,bl)[0])
        self.assertEqual(a[0,1],1)

if __name__=='__main__': unittest.main()
