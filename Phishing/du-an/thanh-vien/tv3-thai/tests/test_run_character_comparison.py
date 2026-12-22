"""Offline synthetic checks for aggregate character comparison runner."""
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
    spec=importlib.util.spec_from_file_location('run_character_comparison',ROOT/'scripts/run_character_comparison.py')
    run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)


@unittest.skipUnless(DEPS,'Synthetic character dependencies missing')
class RunCharacterComparisonTest(unittest.TestCase):
    def test_end_to_end_aggregate_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network forbidden')):
            cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp);rows,audit=audit_csvs(cfg)
            path=Path(tmp)/'result.json'
            argv=['run','--phiusiil',cfg['A']['path'],'--url-phish',cfg['B']['path'],
                  '--output',str(path),'--trees','2','--min-df','1','--binary-features','100','--tfidf-features','100']
            stream=io.StringIO()
            with patch.object(run,'audit_csvs',return_value=(rows,audit)),patch.object(sys,'argv',argv),contextlib.redirect_stdout(stream):
                run.main()
            report=json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(len(report['results']),16)
            self.assertEqual(len(report['validation_selections']),8)
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            self.assertNotIn('fixture-',json.dumps(report));self.assertNotIn('fixture-',stream.getvalue())
            with patch.object(sys,'argv',argv),self.assertRaises(FileExistsError): run.main()

if __name__=='__main__': unittest.main()
