"""Offline tests of isolated URL component views and development safeguards."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
try:
    import numpy
    import sklearn
    import torch
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    from kaggle_tv3.ablation_dev import audit_development_csvs, extract_view
    from kaggle_tv3.component_ablation import (component_features,relative_delta,
        fit_component_models,evaluate_component_models)
    import test_ablation_dev as existing_tests


@unittest.skipUnless(DEPS,'Install ablation dependencies')
class ComponentAblationTest(unittest.TestCase):
    def test_dimensions_and_baseline_parity(self):
        u='https://www.example.com/a-b/23?q=abc&x=12'
        self.assertEqual([len(component_features(u,v)) for v in ('V0','V2','H+S','H+P','H+Q')],[17,9,10,17,17])
        for v in ('V0','V2'):self.assertEqual(component_features(u,v),extract_view(u,v))
        with self.assertRaises(ValueError):component_features(u,'V3')

    def test_component_isolation(self):
        url='https://www.example.com:443/foo/bar?a=1#part'
        self.assertEqual(component_features(url,'H+S'),component_features('https://www.example.com:9999/other?b=2','H+S'))
        self.assertNotEqual(component_features(url,'H+S'),component_features('http://www.example.com/foo/bar?a=1','H+S'))
        self.assertEqual(component_features(url,'H+P'),component_features('http://www.example.com:8080/foo/bar?z=99','H+P'))
        self.assertNotEqual(component_features(url,'H+P'),component_features('https://www.example.com/xyz?a=1','H+P'))
        self.assertEqual(component_features(url,'H+Q'),component_features('http://www.example.com:8080/else?a=1#x','H+Q'))
        self.assertNotEqual(component_features(url,'H+Q'),component_features('https://www.example.com/foo/bar?aa=1111','H+Q'))
        self.assertNotEqual(component_features('https://www.example.com','H+P'),component_features('https://www.example.com/','H+P'))

    def test_percentages_and_zero_baseline(self):
        d=relative_delta(.2,.8)
        self.assertAlmostEqual(d['percentage_points'],-60)
        self.assertAlmostEqual(d['relative_percent'],-75)
        self.assertIsNone(relative_delta(.2,0)['relative_percent'])

    def test_synthetic_supported_cells_and_paired_deltas(self):
        from kaggle_tv3.url_groups import parse_url, partition_for_group
        groups={'train':[], 'validation':[]}
        for i in range(10000):
            host=f'synthetic-{i}.com'
            part=partition_for_group(host,42)
            if part in groups and len(groups[part])<40:groups[part].append(host)
            if all(len(v)==40 for v in groups.values()):break
        rows=[]
        for source in ('A','B'):
            for part,hosts in groups.items():
                for host in hosts:
                    for label in (0,1):
                        url=f'https://{host}/{source}/{label}?class={label}'
                        key,group=parse_url(url)
                        rows.append({'source':source,'partition':part,'label':label,
                                     'url':url,'url_key':key,'group':group})
        with patch('socket.socket',side_effect=AssertionError('network')):
            fitted,parts,matrices=fit_component_models(rows,trees=3,threads=1)
            result=evaluate_component_models(fitted,parts,matrices,bootstrap_iterations=4)
        self.assertTrue(all(c['status']=='ok' for c in result['cells']))
        self.assertTrue(all(c['bootstrap']['status']=='ok' for c in result['paired_comparisons']))
        cells={(c['view'],c['model'],c['source'],c['target']):c for c in result['cells']}
        for comparison in result['paired_comparisons']:
            key=(comparison['model'],comparison['source'],comparison['target'])
            candidate=cells[(comparison['view'],*key)]
            baseline=cells[(comparison['baseline'],*key)]
            for metric,change in comparison['changes'].items():
                self.assertAlmostEqual(change['percentage_points'],100*(candidate[metric]-baseline[metric]))
                expected=relative_delta(candidate[metric],baseline[metric])
                self.assertEqual(change,expected)
            self.assertIn(comparison['baseline'],comparison['bootstrap']['interval'])

    def test_full_synthetic_no_network_no_test_no_raw(self):
        fixture=existing_tests.AblationDevelopmentTest()
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket',side_effect=AssertionError('network')):
            rows,audit=audit_development_csvs(fixture.build_inputs(tmp,conflict=True))
            self.assertTrue(audit['root_normalized_development_label_conflicts_detected'])
            fitted,parts,matrices=fit_component_models(rows,trees=3,threads=1)
            result=evaluate_component_models(fitted,parts,matrices,bootstrap_iterations=2)
        self.assertEqual(len(fitted),20);self.assertEqual(len(result['cells']),40)
        self.assertEqual(len(result['paired_comparisons']),48)
        self.assertTrue(all(c['partition']=='validation' for c in result['cells']))
        self.assertTrue(all(c['bootstrap']['status'].startswith('suppressed') for c in result['paired_comparisons']))
        self.assertNotIn('fixture-',json.dumps(result));self.assertNotIn('DO_NOT_READ',json.dumps(result))
        with self.assertRaisesRegex(ValueError,'test forbidden'):
            fit_component_models(rows+[dict(rows[0],partition='test')],trees=2,threads=1)

if __name__=='__main__':unittest.main()
