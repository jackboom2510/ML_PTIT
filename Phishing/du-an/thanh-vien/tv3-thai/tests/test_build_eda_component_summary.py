"""Offline, dependency-free checks for aggregate-only descriptive EDA."""
import importlib.util
import json
import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

SCRIPT=Path(__file__).resolve().parents[1]/'scripts'/'build_eda_component_summary.py'
spec=importlib.util.spec_from_file_location('build_eda_component_summary',SCRIPT)
eda=importlib.util.module_from_spec(spec)
spec.loader.exec_module(eda)


class AggregateEDATest(unittest.TestCase):
    def test_js_identity_bounds_symmetry(self):
        self.assertEqual(eda.js_divergence([1,0],[1,0]),0)
        self.assertAlmostEqual(eda.js_divergence([1,0],[0,1]),1)
        a,b=[.2,.3,.5],[.4,.1,.5]
        self.assertAlmostEqual(eda.js_divergence(a,b),eda.js_divergence(b,a))
        self.assertGreater(eda.js_divergence(a,b),0)
        with self.assertRaises(ValueError):eda.js_divergence([.2,.3],[.5,.5])
        with self.assertRaises(ValueError):eda.js_divergence([-1,2],[.5,.5])

    def test_path_distribution_and_group_guard(self):
        row={'has_any_path_rate':.7,'root_slash_only_rate':.4,'has_non_root_path_rate':.3,
             'https_rate':.6,'has_query_rate':.1}
        for got,expected in zip(eda.feature_distribution(row,'path'),[.3,.4,.3]):
            self.assertAlmostEqual(got,expected)
        self.assertEqual(eda.feature_distribution(row,'scheme'),[.4,.6])
        with self.assertRaises(ValueError):eda.feature_distribution(row,'other')

    def test_build_selects_only_development_and_preserves_suppression(self):
        template={'rows':80,'groups':40,'has_any_path_rate':.7,
                  'has_non_root_path_rate':.3,'root_slash_only_rate':.4,
                  'has_query_rate':.1,'https_rate':.6,'url_length_median':25.,'path_length_median':1.}
        baseline={'source_files_sha256':{'A':'a','B':'b'},'lexical_summary':[]}
        for source in ('A','B'):
            for part in ('train','validation'):
                for label in (0,1):
                    baseline['lexical_summary'].append(dict(template,source=source,partition=part,label=label))
        baseline['lexical_summary'].append({'partition':'test','url':'DO_NOT_EXPORT_TEST'})
        components={'cells':[]}
        for view in ('V0','V2','H+S','H+P','H+Q'):
            for model in ('RF','LinearSVC'):
                components['cells'].append({'view':view,'model':model,'source':'A','target':'B',
                    'partition':'validation','subgroups':[{'label':0,'attribute':'path','value':'empty',
                    'status':'suppressed','rows':1,'url':'DO_NOT_EXPORT_RAW'}]})
        result=eda.build_summary(baseline,components)
        self.assertEqual(len(result['lexical']),8)
        self.assertEqual(len(result['js_train_to_validation']),8)
        self.assertTrue(all(math.isclose(r['path'],0,abs_tol=1e-12) for r in result['js_train_to_validation']))
        self.assertEqual(len(result['b_validation_benign_prediction_subgroups']),10)
        text=json.dumps(result)
        self.assertNotIn('DO_NOT_EXPORT',text)
        self.assertNotIn('rows',result['b_validation_benign_prediction_subgroups'][0]['subgroups'][0])
        for image in (eda.svg_paths(result),eda.svg_flags(result)):
            ET.fromstring(image)
            self.assertNotIn('DO_NOT_EXPORT',image)
        baseline['lexical_summary'][0]['rows']=29
        with self.assertRaisesRegex(ValueError,'Insufficient subgroup support'):
            eda.build_summary(baseline,components)

if __name__=='__main__':unittest.main()
