"""Synthetic overview, leakage and plotting checks; no real URLs or network."""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import numpy
    import matplotlib
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    matplotlib.use('Agg')
    from kaggle_tv3.overview_eda import inspect_raw_sources, summarize_advanced_train, plot_advanced_eda, _js_divergence
    from test_train_eda import example_rows
    DEPS=True


@unittest.skipUnless(DEPS,'numpy/matplotlib/tldextract missing')
class OverviewEdaTest(unittest.TestCase):
    def files(self,tmp):
        inputs={
            'A': [('https://a.example.com/foo','0',''),('https://a.example.com/foo','0','ok'),
                  ('http://b.example.org/path','1','ok'),('no-scheme.example/x','1','ok'),('', 'mystery','NA')],
            'B': [('https://a.example.com/foo','1','ok'),('https://c.example.net/path','0','ok')],
        }
        config={}
        for s,rows in inputs.items():
            path=Path(tmp)/(s+'.csv')
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.writer(stream);writer.writerow(['URL','label','extra']);writer.writerows(rows)
            config[s]={'path':str(path),'url_column':'URL','label_column':'label',
                       'label_map':{'0':0,'1':1},'expected_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        return config

    def test_overview_quality_overlap_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('no network')):
            result=inspect_raw_sources(self.files(tmp))
        self.assertEqual(result['sources']['A']['rows'],5)
        self.assertEqual(result['sources']['A']['labels_mapped'],{'0':2,'1':2,'unmapped':1})
        self.assertEqual(result['sources']['A']['unsupported_urls'],2)
        self.assertEqual(result['sources']['A']['unsupported_reason_counts']['missing_url'],1)
        self.assertEqual(result['sources']['A']['unsupported_reason_counts']['missing_scheme'],1)
        self.assertEqual(result['sources']['A']['column_missing_counts_1based'],[1,0,2])
        self.assertEqual(result['sources']['A']['duplicate_canonical_url_rows'],1)
        self.assertEqual(result['overlap']['shared_canonical_urls'],1)
        self.assertEqual(result['overlap']['shared_urls_with_conflicting_labels'],1)
        text=json.dumps(result)
        for private in ('example.com','no-scheme','mystery','/foo'): self.assertNotIn(private,text)

    def test_hash_mismatch_fails_before_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg=self.files(tmp);cfg['B']['expected_sha256']='0'*64
            with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):inspect_raw_sources(cfg)

    def test_train_only_and_json_finite(self):
        class ForbiddenRow(dict):
            def get(self,key,*args):
                if key!='partition':raise AssertionError('held-out content must not be read')
                return super().get(key,*args)
        rows=example_rows(); expected=summarize_advanced_train(rows)
        self.assertEqual(expected,summarize_advanced_train(rows+[ForbiddenRow(partition='test'),ForbiddenRow(partition='validation')]))
        self.assertEqual(expected['sources']['A']['classes']['0']['rows'],1)
        self.assertEqual(expected['sources']['A']['classes']['0']['flag_rates']['https'],1)
        self.assertEqual(_js_divergence([1,0],[0,1]),1.0)
        self.assertEqual(_js_divergence([1,0],[1,0]),0.0)
        self.assertIsNone(expected['sources']['A']['pearson_train_all_rows'][0][0])
        self.assertNotIn('fixture-',json.dumps(expected,allow_nan=False))

    def test_aggregate_plots(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('no network')):
            raw=inspect_raw_sources(self.files(tmp)); train=summarize_advanced_train(example_rows())
            out=Path(tmp)/'plots'; paths=plot_advanced_eda(raw,train,out,show=False)
            self.assertEqual(len(paths),7)
            self.assertTrue(all(Path(p).is_file() for p in paths))
            with self.assertRaises(FileExistsError):plot_advanced_eda(raw,train,out,show=False)

if __name__=='__main__':unittest.main()
