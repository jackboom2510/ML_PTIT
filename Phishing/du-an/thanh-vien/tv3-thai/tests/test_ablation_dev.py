"""Offline synthetic tests for development-only ablation; no network or raw data."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
try:
    import numpy as np
    import sklearn
    import torch
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.ablation_dev import (audit_development_csvs,normalize_root,extract_view,
        validate_development_rows,fit_development,evaluate_development,paired_domain_bootstrap,
        _subgroups, _summarize)
    from kaggle_tv3.url_groups import partition_for_group
    from kaggle_tv3.full_pipeline import _feature


@unittest.skipUnless(DEPS,'Install ablation test dependencies')
class AblationDevelopmentTest(unittest.TestCase):
    def build_inputs(self,tmp,conflict=False):
        groups={p:[] for p in ('train','validation','test')}
        for i in range(10000):
            host=f'fixture-{i}.com'; part=partition_for_group(host,42)
            if len(groups[part])<12:groups[part].append(host)
            if all(len(v)==12 for v in groups.values()):break
        specs={}
        for source in ('A','B'):
            path=Path(tmp)/(source+'.csv')
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.writer(stream);writer.writerow(['url','label'])
                for part,hosts in groups.items():
                    for host in hosts:
                        for label in (0,1):
                            # Deliberately invalid test labels verify skip-before-label.
                            lab=str(label) if part!='test' else 'DO_NOT_READ_TEST_LABEL'
                            writer.writerow([f'https://{host}/{source}/{label}',lab])
                writer.writerow(['not a url','DO_NOT_READ_UNSUPPORTED_LABEL'])
                if conflict:
                    host=groups['train'][0]
                    writer.writerow([f'https://{host}','0'])
                    writer.writerow([f'https://{host}/','1'])
            specs[source]={'path':str(path),'url_column':'url','label_column':'label',
                           'label_map':{'0':0,'1':1},
                           'expected_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        return specs

    def test_root_normalization_preserves_other_bytes_and_is_idempotent(self):
        fixtures={
          'HTTPS://www.example.com':'HTTPS://www.example.com/',
          'https://www.example.com?':'https://www.example.com/?',
          'http://www.example.com#':'http://www.example.com/#',
          'https://www.example.com?x=%2F#Sec':'https://www.example.com/?x=%2F#Sec',
          'https://www.example.com/foo':'https://www.example.com/foo',
          'https://www.example.com/foo/':'https://www.example.com/foo/',
          'https://www.example.com//foo':'https://www.example.com//foo',
        }
        for original,expected in fixtures.items():
            actual=normalize_root(original)
            self.assertEqual(actual,expected);self.assertEqual(normalize_root(actual),expected)
        with self.assertRaises(ValueError):normalize_root('ftp://www.example.com')
        with self.assertRaises(ValueError):normalize_root('https://127.0.0.1')

    def test_views_have_correct_dimensions_and_boundaries(self):
        u='https://www.example.com/A?q=42'
        self.assertEqual(extract_view(u,'V0'),_feature(u))
        self.assertEqual(extract_view(u,'V1'),_feature(u)[:15]+_feature(u)[16:])
        self.assertEqual([len(extract_view(u,x)) for x in ('V0','V1','V2','V3')],[17,16,9,17])
        self.assertEqual(extract_view('https://www.example.com/a?z=1','V2'),
                         extract_view('http://www.example.com:8080/b?z=2','V2'))
        self.assertEqual(extract_view('https://www.example.com','V3'),
                         extract_view('https://www.example.com/','V3'))
        with self.assertRaises(ValueError):extract_view(u,'unknown')

    def test_audit_skips_test_and_invalid_labels_and_never_exports_urls(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network')):
            rows,audit=audit_development_csvs(self.build_inputs(tmp))
        self.assertTrue(all(r['partition'] in ('train','validation') for r in rows))
        self.assertEqual(audit['test_rows_excluded_without_reading_labels'],{'A':24,'B':24})
        self.assertEqual(audit['unsupported_url_rows_unpartitionable'],{'A':1,'B':1})
        self.assertNotIn('fixture-',json.dumps(audit));self.assertNotIn('DO_NOT_READ',json.dumps(audit))
        self.assertNotIn('test',audit['dev_class_counts']['A'])

    def test_normalized_label_conflict_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows,audit = audit_development_csvs(self.build_inputs(tmp,conflict=True))
            self.assertTrue(audit['root_normalized_development_label_conflicts_detected'])
            self.assertEqual(audit['root_normalized_development_conflict_key_count'],'suppressed_below_30')
            with self.assertRaisesRegex(ValueError,'V3 blocked'):
                fit_development(rows,trees=2,threads=1)
            fitted,parts,matrices=fit_development(rows,trees=2,threads=1,views=('V0','V1','V2'))
            result=evaluate_development(fitted,parts,matrices,bootstrap_iterations=2)
            self.assertEqual(len(result['cells']),24)
            self.assertEqual(result['evaluated_views'],['V0','V1','V2'])

    def test_manifest_test_rows_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows,_=audit_development_csvs(self.build_inputs(tmp))
        bad=dict(rows[0],partition='test')
        with self.assertRaisesRegex(ValueError,'test forbidden'):
            validate_development_rows(rows+[bad])
        broken=dict(rows[0],partition='validation' if rows[0]['partition']=='train' else 'train')
        with self.assertRaises(ValueError):validate_development_rows(rows+[broken])

    def test_full_16_fit_32_validation_cells_no_network(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network')):
            rows,_=audit_development_csvs(self.build_inputs(tmp))
            fitted,parts,matrices=fit_development(rows,seed=42,trees=3,threads=1)
            result=evaluate_development(fitted,parts,matrices,bootstrap_iterations=2,seed=42)
        self.assertEqual(len(fitted),16);self.assertEqual(len(result['cells']),32)
        self.assertEqual(len(result['paired_bootstrap']),24)
        self.assertTrue(all(c['partition']=='validation' for c in result['cells']))
        self.assertTrue(all(c['status']=='suppressed_insufficient_class_support_or_groups' for c in result['cells']))
        serialized=json.dumps(result)
        self.assertNotIn('fixture-',serialized);self.assertNotIn('DO_NOT_READ',serialized)
        self.assertTrue(all('fallback' in ref['threshold_method'] for ref in fitted.values()))

    def test_aggregate_metrics_and_group_suppression(self):
        rows=[{'group':f'g{i%10}','label':i%2,'url':'https://example.com/'} for i in range(100)]
        y=np.array([r['label'] for r in rows]);scores=np.where(y==1,.8,.2)
        summary=_summarize(y,scores,rows,.5)
        self.assertEqual(summary['status'],'ok');self.assertEqual(summary['f1'],1)
        self.assertEqual(summary['oracle_recall_at_fpr_001'],1)
        items=_subgroups(y,scores,rows,.5)
        self.assertTrue(any(x['status']=='suppressed' and 'rows' not in x for x in items))
        comparison=paired_domain_bootstrap(rows,y,scores,.5,scores,.5,iterations=20,seed=1)
        self.assertEqual(comparison['status'],'ok')
        for bounds in comparison['delta_intervals'].values():self.assertEqual(bounds,[0,0])

if __name__=='__main__':unittest.main()
