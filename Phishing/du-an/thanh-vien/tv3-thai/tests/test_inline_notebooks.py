"""Execute embedded implementations on fake data without project-module imports."""
import ast
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import numpy
    import torch
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS = False
else:
    import test_full_pipeline
    DEPS = True


@unittest.skipUnless(DEPS,'Inline notebook synthetic dependencies required')
class InlineNotebookTest(unittest.TestCase):
    def test_embedded_code_without_package_and_runs(self):
        for filename in ('06_pipeline_code_trong_notebook.ipynb','07_pipeline_from_scratch_numpy.ipynb'):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as tmp:
                obj=json.loads((ROOT/'notebooks'/filename).read_text(encoding='utf-8'))
                cells={c['id']:''.join(c['source']) for c in obj['cells'] if c['cell_type']=='code'}
                self.assertNotIn('from kaggle_tv3', '\n'.join(cells.values()))
                if filename.startswith('07'):
                    imports=[n for n in ast.walk(ast.parse(cells['defs-model'])) if isinstance(n,(ast.Import,ast.ImportFrom))]
                    names=[a.name for n in imports for a in n.names] + [n.module or '' for n in imports if isinstance(n,ast.ImportFrom)]
                    self.assertFalse(any(name.startswith(('torch','sklearn')) for name in names))
                ns={'__name__':'__main__'}
                with patch('socket.socket',side_effect=AssertionError('network forbidden')):
                    for key in ('defs-url','defs-audit','defs-model'):
                        exec(compile(cells[key],key,'exec'),ns)
                    cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp)
                    rows,summary=ns['audit_csvs'](cfg)
                    if filename.startswith('06'):
                        ns['torch'].set_num_threads(1)
                        opts=ns['Options'](trees=2,cnn_epochs=1,cnn_patience=1,batch_size=8,max_url_length=32,use_gpu=False)
                        models,validation,device=ns['fit_models'](rows,opts)
                        results=ns['evaluate_models'](rows,models,opts,device)
                    else:
                        opts=ns['ScratchOptions'](trees=2,tree_depth=2,tree_min_leaf=1,tree_bins=4,svm_epochs=2,cnn_epochs=1,cnn_batch=4,max_url_length=32)
                        models,validation=ns['fit_scratch_models'](rows,opts)
                        results=ns['evaluate_scratch'](rows,models,opts)
                self.assertEqual(len(results),12)
                self.assertEqual(len(validation),6)
                self.assertEqual(summary['input_rows']['A'],12)

    def test_run_all_three_notebooks_with_synthetic_inputs(self):
        import hashlib
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        files=('05_toan_bo_pipeline.ipynb','06_pipeline_code_trong_notebook.ipynb',
               '07_pipeline_from_scratch_numpy.ipynb')
        original_a='a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6'
        original_b='d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1'
        for filename in files:
            with self.subTest(notebook=filename), tempfile.TemporaryDirectory() as tmp:
                cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp)
                obj=json.loads((ROOT/'notebooks'/filename).read_text(encoding='utf-8'))
                ns={'__name__':'__main__'}
                with patch('socket.socket',side_effect=AssertionError('network forbidden')), \
                     patch.object(plt,'show'), contextlib.redirect_stdout(io.StringIO()):
                    for cell in obj['cells']:
                        if cell['cell_type']!='code': continue
                        src=''.join(cell['source'])
                        src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/PhiUSIIL_Phishing_URL_Dataset.csv', cfg['A']['path'])
                        src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/URL_Phish_dataset.csv', cfg['B']['path'])
                        src=src.replace('/kaggle/input/datasets/j4cknguyn/phisingptit',str(ROOT))
                        src=src.replace('/kaggle/working',tmp)
                        src=src.replace(original_a,cfg['A']['expected_sha256']).replace(original_b,cfg['B']['expected_sha256'])
                        # The fixture uses the same columns and label convention in both sources.
                        if cell['id']=='setup':
                            src=src.replace("'url_column': 'url'", "'url_column': 'URL'")
                            src=src.replace("'url_column':'url'", "'url_column':'URL'")
                            src=src.replace("'label_map': {'0': 1, '1': 0}", "'label_map': {'0': 0, '1': 1}")
                            src=src.replace("'label_map':{'0':1,'1':0}", "'label_map':{'0':0,'1':1}")
                        exec(compile(src,cell['id'],'exec'),ns)
                        if cell['id']=='setup':
                            if filename.startswith('07'):
                                ns['opts']=ns['ScratchOptions'](trees=2,tree_depth=2,tree_min_leaf=1,tree_bins=4,svm_epochs=2,cnn_epochs=1,cnn_batch=4,max_url_length=32)
                            else:
                                ns['torch'].set_num_threads(1) if 'torch' in ns else __import__('torch').set_num_threads(1)
                                ns['opts']=ns['Options'](trees=2,cnn_epochs=1,cnn_patience=1,batch_size=8,max_url_length=32,use_gpu=False)
                self.assertEqual(len(ns['results']),12)
                report=json.loads(ns['output_path'].read_text(encoding='utf-8'))
                self.assertEqual(len(report['results']),12)
                self.assertEqual(len(report['character_results']),16)
                self.assertEqual(len(report['character_validation']),8)
                self.assertEqual(len(report['comparison_files']),3)
                self.assertTrue(all(Path(p).is_file() for p in report['comparison_files']))
                for path in report['comparison_files']:
                    self.assertNotIn('fixture-',Path(path).read_text(encoding='utf-8'))
                self.assertEqual(report['eda']['scope'], 'accepted_train_only_before_scratch_sampling')
                self.assertEqual(len(report['eda_plot_files']), 4)
                self.assertEqual(report['raw_overview']['scope'], 'all_raw_rows_quality_only_includes_future_test')
                self.assertEqual(report['advanced_train_eda']['scope'], 'accepted_train_only_before_scratch_sampling')
                self.assertEqual(len(report['raw_overview_plot_files']), 4)
                self.assertTrue(Path(report['raw_overview_file']).is_file())
                self.assertTrue(Path(report['train_eda_file']).is_file())
                self.assertEqual(len(report['advanced_train_plot_files']), 3)
                self.assertTrue(all(Path(p).is_file() for p in report['raw_overview_plot_files'] + report['advanced_train_plot_files']))
                self.assertTrue(all(Path(p).is_file() for p in report['eda_plot_files']))
                self.assertNotIn('fixture-', json.dumps(report))
                self.assertEqual(len(ns['plot_paths']),8 if filename.startswith('07') else 7)

    def test_raw_overview_is_saved_even_when_audit_fails(self):
        import csv
        import hashlib
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        with tempfile.TemporaryDirectory() as tmp:
            cfg=test_full_pipeline.FullPipelineTest().build_inputs(tmp)
            # Reuse an A URL in B with the opposite label, without emitting it.
            with open(cfg['A']['path'], newline='', encoding='utf-8') as f:
                rows_a=list(csv.reader(f))
            with open(cfg['B']['path'], newline='', encoding='utf-8') as f:
                rows_b=list(csv.reader(f))
            rows_b[1][0]=rows_a[1][0]
            rows_b[1][1]='1' if rows_a[1][1]=='0' else '0'
            with open(cfg['B']['path'], 'w', newline='', encoding='utf-8') as f:
                csv.writer(f).writerows(rows_b)
            cfg['B']['expected_sha256']=hashlib.sha256(Path(cfg['B']['path']).read_bytes()).hexdigest()
            obj=json.loads((ROOT/'notebooks'/'06_pipeline_code_trong_notebook.ipynb').read_text(encoding='utf-8'))
            ns={'__name__':'__main__'}
            with patch('socket.socket',side_effect=AssertionError('network forbidden')), \
                 patch.object(plt,'show'), contextlib.redirect_stdout(io.StringIO()):
                for cell in obj['cells']:
                    if cell['cell_type']!='code': continue
                    src=''.join(cell['source'])
                    src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/PhiUSIIL_Phishing_URL_Dataset.csv',cfg['A']['path'])
                    src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/URL_Phish_dataset.csv',cfg['B']['path'])
                    src=src.replace('/kaggle/working',tmp)
                    src=src.replace('a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6',cfg['A']['expected_sha256'])
                    src=src.replace('d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1',cfg['B']['expected_sha256'])
                    if cell['id']=='setup':
                        src=src.replace("'url_column':'url'", "'url_column':'URL'")
                        src=src.replace("'label_map':{'0':1,'1':0}", "'label_map':{'0':0,'1':1}")
                    if cell['id']=='audit':
                        with self.assertRaisesRegex(ValueError,'Conflicting labels'):
                            exec(compile(src,cell['id'],'exec'),ns)
                        break
                    exec(compile(src,cell['id'],'exec'),ns)
            self.assertEqual(ns['raw_overview']['overlap']['shared_urls_with_conflicting_labels'],1)
            self.assertTrue(ns['raw_overview_path'].is_file())
            self.assertEqual(len(ns['raw_overview_plot_paths']),4)

    def test_overview_snapshots_and_order(self):
        raw=(ROOT/'src'/'kaggle_tv3'/'overview_eda.py').read_text(encoding='utf-8')
        expected='\n'.join(line for line in raw.splitlines() if not line.startswith('from .')).strip()
        for name in ('05_toan_bo_pipeline.ipynb','06_pipeline_code_trong_notebook.ipynb',
                     '07_pipeline_from_scratch_numpy.ipynb'):
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            overview=next(''.join(c['source']) for c in obj['cells'] if c.get('id')=='overview-raw')
            self.assertIn(expected, overview, name)
            ids=[c.get('id') for c in obj['cells']]
            self.assertLess(ids.index('setup'),ids.index('overview-raw'))
            self.assertLess(ids.index('overview-raw'),ids.index('audit'))
            self.assertLess(ids.index('audit'),ids.index('eda-advanced'))
            self.assertLess(ids.index('eda-advanced'),ids.index('train'))

    def test_character_snapshots_and_evaluation_order(self):
        for name,extra in [('06_pipeline_code_trong_notebook.ipynb','character_variants.py'),
                           ('07_pipeline_from_scratch_numpy.ipynb','scratch_characters.py')]:
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            cells={c.get('id'):''.join(c['source']) for c in obj['cells']}
            for file in ('character_features.py',extra,'comparison_tables.py'):
                raw=(ROOT/'src'/'kaggle_tv3'/file).read_text(encoding='utf-8')
                expected='\n'.join(line for line in raw.splitlines() if not line.startswith('from .')).strip()
                self.assertIn(expected,cells['defs-character'])
        for name in ('05_toan_bo_pipeline.ipynb','06_pipeline_code_trong_notebook.ipynb','07_pipeline_from_scratch_numpy.ipynb'):
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            ids=[c.get('id') for c in obj['cells']]
            self.assertLess(ids.index('train'),ids.index('character-train'))
            self.assertLess(ids.index('character-train'),ids.index('evaluate'))
            self.assertLess(ids.index('evaluate'),ids.index('comparison'))

    def test_eda_snapshots_match_source(self):
        raw=(ROOT/'src'/'kaggle_tv3'/'train_eda.py').read_text(encoding='utf-8').strip()
        for name in ('05_toan_bo_pipeline.ipynb','06_pipeline_code_trong_notebook.ipynb',
                     '07_pipeline_from_scratch_numpy.ipynb'):
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            eda=next(''.join(c['source']) for c in obj['cells'] if c.get('id')=='eda')
            self.assertTrue(eda.startswith(raw), name)
            ids=[c.get('id') for c in obj['cells']]
            self.assertLess(ids.index('audit'), ids.index('eda'))
            self.assertLess(ids.index('eda'), ids.index('train'))

    def test_plot_snapshots_match_source(self):
        raw=(ROOT/'src'/'kaggle_tv3'/'plotting.py').read_text(encoding='utf-8').strip()
        for name in ('05_toan_bo_pipeline.ipynb','06_pipeline_code_trong_notebook.ipynb',
                     '07_pipeline_from_scratch_numpy.ipynb'):
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            plot=next(''.join(c['source']) for c in obj['cells'] if c.get('id')=='plot')
            self.assertTrue(plot.startswith(raw), name)

    def test_inline_snapshot_matches_sources(self):
        for name,model in [('06_pipeline_code_trong_notebook.ipynb','full_pipeline.py'),
                           ('07_pipeline_from_scratch_numpy.ipynb','scratch_pipeline.py')]:
            obj=json.loads((ROOT/'notebooks'/name).read_text(encoding='utf-8'))
            cells={c['id']:''.join(c['source']) for c in obj['cells'] if c['cell_type']=='code'}
            for cell,file in [('defs-url','url_groups.py'),('defs-audit','data_audit.py'),('defs-model',model)]:
                raw=(ROOT/'src'/'kaggle_tv3'/file).read_text(encoding='utf-8')
                expected='\n'.join(line for line in raw.splitlines() if not line.startswith('from .')).strip()
                self.assertEqual(cells[cell].strip(),expected)

if __name__=='__main__': unittest.main()
