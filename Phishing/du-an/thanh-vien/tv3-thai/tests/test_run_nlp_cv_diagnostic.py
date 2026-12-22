"""Synthetic, offline tests of the aggregate-only NLP CV runner."""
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
    import pandas
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.data_audit import audit_csvs
    import test_nlp_cross_dataset
    spec=importlib.util.spec_from_file_location('run_nlp_cv_diagnostic',ROOT/'scripts/run_nlp_cv_diagnostic.py')
    run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)


@unittest.skipUnless(DEPS,'NLP test dependencies missing')
class RunNLPCVTest(unittest.TestCase):
    def test_end_to_end_aggregate_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network forbidden')):
            cfg=test_nlp_cross_dataset.synthetic_inputs(tmp);rows,audit=audit_csvs(cfg)
            path=Path(tmp)/'result.json'
            argv=['run','--phiusiil',cfg['A']['path'],'--url-phish',cfg['B']['path'],
                  '--output',str(path),'--folds','3','--min-df','1','--max-features','100']
            stream=io.StringIO()
            with patch.object(run,'audit_csvs',return_value=(rows,audit)),patch.object(sys,'argv',argv),contextlib.redirect_stdout(stream):
                run.main()
            report=json.loads(path.read_text(encoding='utf8'))
            self.assertEqual(len(report['cv_fold_results']),42)
            self.assertEqual(len(report['test_results']),14)
            self.assertEqual(len(report['cv_summary']),14)
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            self.assertNotIn('cvfixture-',json.dumps(report));self.assertNotIn('cvfixture-',stream.getvalue())
            with patch.object(sys,'argv',argv),self.assertRaises(FileExistsError):run.main()

if __name__=='__main__': unittest.main()
