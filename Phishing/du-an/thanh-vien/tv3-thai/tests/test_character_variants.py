"""Synthetic feature, leakage, and comparison-table tests; no network."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import numpy as np
    import pandas as pd
    import torch
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.character_variants import CharacterOptions, ComponentCharacters, component_character_features, fit_character_models, evaluate_character_models
    from kaggle_tv3.comparison_tables import comparison_tables, save_comparison_tables
    from kaggle_tv3.scratch_characters import ascii_frequency_features, fit_scratch_characters, evaluate_scratch_characters
    from kaggle_tv3.scratch_pipeline import ScratchOptions
    from kaggle_tv3.full_pipeline import Options
    from kaggle_tv3.data_audit import audit_csvs
    import test_full_pipeline


@unittest.skipUnless(DEPS,'Synthetic dependencies missing')
class CharacterVariantsTest(unittest.TestCase):
    def test_component_features_have_fixed_interpretable_counts(self):
        text='https://a.example.com/dir/file?a=1&b=2'
        v=component_character_features(text)
        self.assertEqual(int(v[0]),len(text))
        self.assertEqual(int(v[1]),2)
        self.assertEqual(int(v[-2]),2)  # literal query parameter segments
        self.assertEqual(v[-3],1)       # HTTPS scheme
        self.assertEqual(len(v),ComponentCharacters().transform([text]).shape[1])
        self.assertEqual(ComponentCharacters().transform([]).shape[1],len(v))
        self.assertTrue(np.isfinite(v).all())

    def test_train_only_fit_and_16_test_cells(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network prohibited')):
            cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp)
            rows,_=audit_csvs(cfg)
            for r in rows:
                if r['partition'] in ('validation','test'):
                    r['url'] += 'ZQXonlyHeldout'
            opts=Options(trees=2,cnn_epochs=1,cnn_patience=1,batch_size=8,use_gpu=False)
            char_opts=CharacterOptions(forest_trees=2,max_chars=200,binary_max_features=200,
                tfidf_max_features=200,min_df=1,svm_max_iter=10000)
            models,selection=fit_character_models(rows,opts,char_opts)
            for source in ('A','B'):
                vectorizer=models[(source,'LinearSVC_tfidf_char35')]['model'].steps[0][1]
                self.assertFalse(any('ZQX' in token for token in vectorizer.vocabulary_))
                scaler=models[(source,'LinearSVC_components')]['model'].steps[1][1]
                expected=np.mean([component_character_features(r['url']) for r in rows if r['source']==source and r['partition']=='train'],axis=0)
                np.testing.assert_allclose(scaler.mean_,expected,rtol=1e-6,atol=1e-6)
            results=evaluate_character_models(rows,models)
            tables,paths=save_comparison_tables(results,Path(tmp))
            self.assertEqual(len(results),16)
            self.assertEqual(len(selection),8)
            self.assertEqual(len(tables[0]),16)
            self.assertEqual(len(tables[1]),4)
            self.assertEqual(len(paths),3)
            self.assertTrue(all(Path(p).is_file() for p in paths))
            self.assertNotIn('fixture-',Path(paths[0]).read_text(encoding='utf-8'))
            with self.assertRaises(FileExistsError): save_comparison_tables(results,Path(tmp))

    def test_scratch_variants_and_test_invariance(self):
        a=ascii_frequency_features('a💡a')
        self.assertAlmostEqual(a[ord('a')-32],2/3)
        self.assertAlmostEqual(a[95],1/3)
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network prohibited')):
            rows,_=audit_csvs(test_full_pipeline.FullPipelineTest().build_inputs(tmp))
            opts=ScratchOptions(trees=2,tree_depth=2,tree_min_leaf=1,tree_bins=4,svm_epochs=2)
            models,selection=fit_scratch_characters(rows,opts)
            changed=[dict(r,url=r['url']+'TEST_ONLY' if r['partition']=='test' else r['url']) for r in rows]
            models2,selection2=fit_scratch_characters(changed,opts)
            self.assertEqual(selection,selection2)
            self.assertEqual(len(models),8)
            self.assertEqual(len(evaluate_scratch_characters(rows,models)),16)
            for key in models:
                if key[1].startswith('ScratchSVM'):
                    np.testing.assert_allclose(models[key]['model'].weights,models2[key]['model'].weights)

    def test_library_fit_test_invariance(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network prohibited')):
            rows,_=audit_csvs(test_full_pipeline.FullPipelineTest().build_inputs(tmp))
            opts=Options(trees=2,cnn_epochs=1,cnn_patience=1,batch_size=8,use_gpu=False)
            co=CharacterOptions(forest_trees=2,min_df=1,binary_max_features=200,tfidf_max_features=200)
            m1,s1=fit_character_models(rows,opts,co)
            changed=[dict(r,url=r['url']+'TEST_ONLY' if r['partition']=='test' else r['url']) for r in rows]
            m2,s2=fit_character_models(changed,opts,co)
            self.assertEqual(s1,s2)
            for source in ('A','B'):
                a=m1[(source,'LinearSVC_tfidf_char35')]['model'].steps[0][1]
                b=m2[(source,'LinearSVC_tfidf_char35')]['model'].steps[0][1]
                self.assertEqual(a.vocabulary_,b.vocabulary_)
                np.testing.assert_array_equal(a.idf_,b.idf_)

    def test_comparison_rejects_invalid_or_incomplete(self):
        with self.assertRaises(ValueError): comparison_tables([])
        with self.assertRaises(ValueError): comparison_tables([{'model':'x'}])

    def test_comparison_computes_correct_counts_and_gap(self):
        results=[]
        for src in ('A','B'):
            for tgt in ('A','B'):
                results.append({'model':'fixture','source':src,'target':tgt,'support':10,
                    'tn':4,'fp':1,'fn':2,'tp':3,'threshold':0.,'precision':.75,'recall':.6,
                    'f1':.6666667 if src==tgt else .5,'fpr':.2,'balanced_accuracy':.7,
                    'average_precision':.8,'roc_auc':.9})
        detail,wide,gap=comparison_tables(results)
        self.assertTrue((detail['accuracy']==.7).all())
        self.assertAlmostEqual(float(gap.loc[0,'A→B − A→A']),.5-.6666667)
        broken=[dict(r) for r in results];broken[0]['support']=11
        with self.assertRaisesRegex(ValueError,'support'):comparison_tables(broken)

if __name__=='__main__': unittest.main()
