"""Offline tests; no real data, dependencies, network, or model training."""
import ast
import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from kaggle_tv3 import setup, stages


class SkeletonTest(unittest.TestCase):
    def test_default_config_is_fail_closed(self):
        cfg = setup.load_config(ROOT / 'configs/kaggle.example.json')
        self.assertFalse(cfg['approval_confirmed'])
        with self.assertRaises(PermissionError):
            stages.audit_and_split(cfg)
        for fn, args in ((stages.train_classical, (None,)), (stages.train_cnn, (None,)),
                         (stages.evaluate_locked, (None, None))):
            with self.assertRaises(PermissionError):
                fn(cfg, *args)

    def test_preflight_and_audit_without_fingerprint_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'input'; data.mkdir()
            work = Path(tmp) / 'working'; work.mkdir()
            for name in ('a.csv', 'b.csv'):
                (data / name).write_text('not real dataset')
            cfg = {'approval_confirmed': True, 'output_dir': str(work / 'out'), 'datasets': {
                s: {'path': str(data / f'{s.lower()}.csv'), 'url_column': 'url',
                    'label_column': 'label', 'label_map': {'safe': 0, 'unsafe': 1}}
                for s in ('A', 'B')}}
            with patch.object(setup, 'DATASET_ROOT', data), patch.object(setup, 'OUTPUT_ROOT', work):
                state = setup.preflight(cfg)
                self.assertTrue(all(all(v.values()) for v in state['sources'].values()))
                with self.assertRaises(ValueError):
                    stages.audit_and_split(cfg)
                self.assertFalse((work / 'out').exists())
                cfg['datasets']['A']['path'] = str(data / '..' / 'secret')
                with self.assertRaises(ValueError): setup.validate_config(cfg)

    def test_uci_derived_file_only_allowed_for_source_a(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'input'; data.mkdir()
            work = Path(tmp) / 'working'; work.mkdir()
            cfg = setup.load_config(ROOT / 'configs/kaggle.example.json')
            cfg['output_dir'] = str(work / 'output')
            cfg['datasets']['A']['path'] = str(work / 'uci-derived.csv')
            with patch.object(setup, 'DATASET_ROOT', data), patch.object(setup, 'OUTPUT_ROOT', work):
                setup.validate_config(cfg)
                cfg['datasets']['B']['path'] = str(work / 'not-a-mounted-input.csv')
                with self.assertRaises(ValueError):
                    setup.validate_config(cfg)

    def test_invalid_label_mapping_rejected(self):
        cfg = setup.load_config(ROOT / 'configs/kaggle.example.json')
        cfg['datasets']['A']['label_map'] = {'a': True, 'b': False}
        with self.assertRaises(ValueError): setup.validate_config(cfg)

    def test_notebooks_are_clean_and_python_parses(self):
        files = sorted((ROOT / 'notebooks').glob('*.ipynb'))
        self.assertEqual(len(files), 10)
        for path in files:
            obj = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual((obj['nbformat'], obj['nbformat_minor']), (4, 5))
            for cell in obj['cells']:
                if cell['cell_type'] == 'code':
                    self.assertEqual(cell['outputs'], [])
                    self.assertIsNone(cell['execution_count'])
                    ast.parse(''.join(cell['source']), filename=str(path))

    def test_notebooks_use_supplied_kaggle_mounts(self):
        root = ROOT / 'notebooks'
        package = '/kaggle/input/datasets/j4cknguyn/phisingptit'
        dataset = '/kaggle/input/datasets/j4cknguyn/phsingdataset'
        for path in sorted(root.glob('*.ipynb')):
            obj = json.loads(path.read_text(encoding='utf-8'))
            code = '\n'.join(''.join(c['source']) for c in obj['cells'] if c['cell_type'] == 'code')
            with self.subTest(notebook=path.name):
                if path.name not in ('06_pipeline_code_trong_notebook.ipynb', '07_pipeline_from_scratch_numpy.ipynb', '08_nlp_cross_dataset_cv.ipynb'):
                    self.assertIn(package, code)
                self.assertNotIn('CHINH-LAI-THU-MUC-SOURCE', code)
                if path.name != '00b_uci_phiusiil.ipynb':
                    self.assertIn(dataset + '/PhiUSIIL_Phishing_URL_Dataset.csv', code)
                    self.assertIn(dataset + '/URL_Phish_dataset.csv', code)
                    if path.name != '01_audit_split.ipynb':
                        self.assertNotIn("config['approval_confirmed'] = True\nprint", code)

    def test_package_has_explicit_allowlist(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('package_kaggle', ROOT / 'scripts/package_kaggle.py')
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        self.assertEqual(len(module.FILES), 18)
        for filename in ('character_features.py','character_variants.py','scratch_characters.py','comparison_tables.py','nlp_cross_dataset.py'):
            self.assertIn('src/kaggle_tv3/'+filename, module.FILES)
        self.assertTrue(all((ROOT / path).is_file() for path in module.FILES))
        self.assertTrue(all(Path(path).suffix in ('.py', '.json') for path in module.FILES))


if __name__ == '__main__':
    unittest.main()
