"""Offline synthetic tests for aggregate-only cross-domain diagnosis."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import numpy
    import torch
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.data_audit import audit_csvs
    import test_full_pipeline
    spec=importlib.util.spec_from_file_location('diagnose_cross_domain',ROOT/'scripts/diagnose_cross_domain.py')
    diagnostic=importlib.util.module_from_spec(spec);spec.loader.exec_module(diagnostic)


@unittest.skipUnless(DEPS,'Synthetic diagnostics dependencies missing')
class DiagnosticsTest(unittest.TestCase):
    def test_slash_counterfactual_matches_expected_flips(self):
        class Fake:
            def predict_proba(self,x):
                p=(x[:,2]>0).astype(float)
                return numpy.column_stack((1-p,p))
            def decision_function(self,x): return (x[:,2]>0).astype(float)
        fake=Fake()
        models={('A',name):{'model':fake,'threshold':.5,'length':16}
                for name in ('RF','LinearSVC','CharCNN')}
        rows=[{'source':'A','partition':'validation','url':'https://a.example.com','label':0},
              {'source':'B','partition':'validation','url':'https://b.example.com/','label':0}]
        def fake_cnn(model,data,length,opts,device):
            return numpy.asarray([float(row['url'].endswith('/')) for row in data])
        with patch.object(diagnostic,'_cnn_scores',side_effect=fake_cnn):
            out=diagnostic.slash_counterfactual(rows,models,diagnostic.Options(), 'cpu')
        self.assertEqual(len(out),6)
        self.assertTrue(all(item['flipped_to_positive']==1 for item in out if item['target']=='A'))
        self.assertTrue(all(item['flipped_to_negative']==1 for item in out if item['target']=='B'))

    def test_full_synthetic_run_writes_aggregates_only(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network prohibited')):
            cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp)
            rows,audit=audit_csvs(cfg)
            path=Path(tmp)/'aggregate.json'
            argv=['diagnose','--phiusiil',cfg['A']['path'],'--url-phish',cfg['B']['path'],
                  '--output',str(path),'--trees','2','--cnn-epochs','1','--threads','1']
            stream=io.StringIO()
            with patch.object(diagnostic,'audit_csvs',return_value=(rows,audit)),patch.object(sys,'argv',argv),contextlib.redirect_stdout(stream):
                diagnostic.main()
            report=json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(len(report['results']),12)
            self.assertEqual(len(report['score_diagnostics']),48)
            self.assertEqual(len(report['lexical_summary']),12)
            self.assertEqual(len(report['lexical_model_importance']),68)
            self.assertEqual(len(report['slash_counterfactual']),6)
            self.assertTrue(all(x['rows']==0 and x['positive_before'] is None for x in report['slash_counterfactual']))
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            self.assertNotIn('fixture-',json.dumps(report))
            self.assertNotIn('fixture-',stream.getvalue())
            row=report['score_diagnostics'][0]
            groups=row['path_subgroups']
            self.assertEqual(groups['has_path']['rows']+groups['empty_path']['rows'],row['rows'])
            with patch.object(sys,'argv',argv),self.assertRaises(FileExistsError):diagnostic.main()

if __name__=='__main__': unittest.main()
