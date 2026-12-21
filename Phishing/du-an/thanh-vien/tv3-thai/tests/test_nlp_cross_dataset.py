"""URL NLP cross-validation and private duplicate extraction, synthetic only."""
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import numpy as np
    import pandas as pd
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS=False
else:
    DEPS=True
    import kaggle_tv3.nlp_cross_dataset as nlp
    from kaggle_tv3.data_audit import audit_csvs
    from kaggle_tv3.url_groups import partition_for_group


def synthetic_inputs(directory):
    groups={part:[] for part in ('train','validation','test')}
    sizes={'train':9,'validation':3,'test':3}
    for i in range(5000):
        group=f'cvfixture-{i}.com'; part=partition_for_group(group,42)
        if len(groups[part])<sizes[part]: groups[part].append(group)
        if all(len(groups[p])==sizes[p] for p in groups): break
    cfg={}
    for source in ('A','B'):
        path=Path(directory)/(source+'.csv')
        with path.open('w',encoding='utf8',newline='') as f:
            writer=csv.writer(f);writer.writerow(['URL','label'])
            for hosts in groups.values():
                for host in hosts:
                    for label in (0,1):
                        writer.writerow([f'https://{host}/shared-{label}',label])
                        writer.writerow([f'https://{host}/{source*8}-{label}',label])
            if source=='A': writer.writerow([f'https://{groups["train"][0]}/shared-0',0])
        cfg[source]={'path':str(path),'url_column':'URL','label_column':'label',
                     'label_map':{'0':0,'1':1},'expected_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return cfg


@unittest.skipUnless(DEPS,'NLP test dependencies missing')
class NLPCrossDatasetTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.cfg=synthetic_inputs(self.tmp.name);self.rows,_=audit_csvs(self.cfg)
        self.opts=nlp.NLPOptions(folds=3,min_df=1,max_features=200,max_chars=120,
                                 min_validation_negatives=1,min_validation_negative_groups=1)

    def test_duplicate_extraction_and_sensitive_export(self):
        subsets,summary=nlp.extract_duplicate_subsets(self.rows)
        self.assertEqual(summary['canonical_shared_keys'],30)
        self.assertEqual(summary['within_source_duplicate_keys'],{'A':1,'B':0})
        self.assertEqual(len(subsets['within_source']),2)
        self.assertEqual(len(subsets['cross_source']),61)
        paths=nlp.export_duplicate_subsets(subsets,self.tmp.name)
        self.assertEqual(stat.S_IMODE(os.stat(paths[0]).st_mode),0o600)
        with open(paths[0],encoding='utf8',newline='') as f: self.assertEqual(len(list(csv.DictReader(f))),61)
        with self.assertRaises(FileExistsError):nlp.export_duplicate_subsets(subsets,self.tmp.name)
        self.assertNotIn('cvfixture-',json.dumps(summary))

    def test_train_vocabulary_and_heldout_guard(self):
        train=[r for r in self.rows if r['partition']=='train']
        features,stats=nlp.discover_feature_sets(train,self.opts)
        self.assertEqual(features['common'],features['A_full']&features['B_full'])
        self.assertEqual(features['A_unique'],features['A_full']-features['B_full'])
        self.assertEqual(stats['B_unique'],len(features['B_unique']))
        changed=[dict(r,label=1-r['label']) if r['source']=='B' else dict(r) for r in train]
        second,_=nlp.discover_feature_sets(changed,self.opts)
        self.assertEqual(features,second) # target train labels cannot affect vocabulary
        with self.assertRaisesRegex(ValueError,'train rows only'):
            nlp.discover_feature_sets(self.rows,self.opts)
        models,_,_,_=nlp.fit_nlp_models(train,self.opts)
        with self.assertRaisesRegex(ValueError,'validation rows only'):
            nlp.select_nlp_thresholds(self.rows,models,self.opts)

    def test_cv_has_no_group_leak_and_only_train_partitions(self):
        train=[r for r in self.rows if r['partition']=='train']
        calls=[];original=nlp.fit_nlp_models
        def spy(rows,opts):
            self.assertTrue(all(r['partition']=='train' for r in rows))
            calls.append({r['group'] for r in rows})
            return original(rows,opts)
        with patch('socket.socket',side_effect=AssertionError('network forbidden')), patch.object(nlp,'fit_nlp_models',side_effect=spy):
            fold_results,features=nlp.cross_validate_nlp(self.rows,self.opts)
        self.assertEqual(len(fold_results),42);self.assertEqual(len(features),3)
        allgroups={r['group'] for r in train}
        heldouts=[allgroups-g for g in calls]
        self.assertEqual(set.union(*heldouts),allgroups)
        self.assertTrue(all(not (heldouts[i]&heldouts[j]) for i in range(3) for j in range(i+1,3)))
        self.assertTrue(all(r['threshold']==0. for r in fold_results if r['status']=='ok'))
        summary=nlp.nlp_cv_summary(fold_results)
        self.assertEqual(len(summary),14);self.assertTrue((summary.folds_total==3).all())
        self.assertNotIn('cvfixture-',json.dumps(fold_results))

    def test_cv_does_not_read_validation_or_test_url_and_empty_features_na(self):
        class Unreadable:
            def __getitem__(self,key): raise AssertionError('held-out URL accessed')
        protected=[dict(r,url=Unreadable()) if r['partition']!='train' else r for r in self.rows]
        opts=nlp.NLPOptions(folds=3,min_df=100000,max_features=5)
        cv,features=nlp.cross_validate_nlp(protected,opts)
        self.assertTrue(all(r['status']!='ok' for r in cv))
        self.assertTrue(all(r['A_full']==0 and r['B_full']==0 for r in features))
        table=nlp.nlp_cv_summary(cv)
        self.assertTrue((table['f1_folds']==0).all())

    def test_final_fixed_models_and_aggregate_csv(self):
        train=[r for r in self.rows if r['partition']=='train']
        val=[r for r in self.rows if r['partition']=='validation']
        test=[r for r in self.rows if r['partition']=='test']
        models,stats,training,feature_sets=nlp.fit_nlp_models(train,self.opts)
        thresholds,log=nlp.select_nlp_thresholds(val,models,self.opts)
        results=nlp.evaluate_nlp(test,models,thresholds,self.opts)
        self.assertEqual(len(results),14)
        self.assertEqual(stats['A_unique'],len(feature_sets['A_unique']))
        self.assertTrue(all(0<=r['nonempty_document_fraction']<=1 for r in results if r['status']=='ok'))
        self.assertEqual(len({(r['source'],r['representation'],r['target']) for r in results}),14)
        self.assertTrue(all(r['tn']+r['fp']+r['fn']+r['tp']==r['support'] for r in results if r['status']=='ok'))
        cv,counts=nlp.cross_validate_nlp(self.rows,self.opts)
        _,dup=nlp.extract_duplicate_subsets(self.rows)
        paths=nlp.save_nlp_reports(self.tmp.name,cv,counts,nlp.nlp_cv_summary(cv),results,stats,training,log,dup,self.opts)
        self.assertEqual(len(paths),6)
        for path in paths: self.assertNotIn('cvfixture-',Path(path).read_text(encoding='utf8'))

    def test_notebook_all_cells_offline_and_snapshot(self):
        obj=json.loads((ROOT/'notebooks/08_nlp_cross_dataset_cv.ipynb').read_text(encoding='utf8'))
        cells={c['id']:''.join(c['source']) for c in obj['cells']}
        for cell,file in (('defs-url','url_groups.py'),('defs-audit','data_audit.py'),('defs-nlp','nlp_cross_dataset.py')):
            raw=(ROOT/'src/kaggle_tv3'/file).read_text(encoding='utf8')
            self.assertEqual(cells[cell].strip(),'\n'.join(x for x in raw.splitlines() if not x.startswith('from .')).strip())
        ids=[c['id'] for c in obj['cells']]
        self.assertLess(ids.index('cv'),ids.index('final-fit'));self.assertLess(ids.index('final-fit'),ids.index('evaluate'))
        self.assertLess(ids.index('evaluate'),ids.index('export'))
        ns={'__name__':'__main__'}; out=io.StringIO()
        with patch('socket.socket',side_effect=AssertionError('network forbidden')), contextlib.redirect_stdout(out):
            for cell in obj['cells']:
                if cell['cell_type']!='code': continue
                src=''.join(cell['source'])
                src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/PhiUSIIL_Phishing_URL_Dataset.csv',self.cfg['A']['path'])
                src=src.replace('/kaggle/input/datasets/j4cknguyn/phsingdataset/URL_Phish_dataset.csv',self.cfg['B']['path'])
                src=src.replace('/kaggle/working',self.tmp.name)
                src=src.replace('a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6',self.cfg['A']['expected_sha256'])
                src=src.replace('d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1',self.cfg['B']['expected_sha256'])
                if cell['id']=='setup':
                    src=src.replace("'url_column':'url'","'url_column':'URL'").replace("'label_map':{'0':1,'1':0}","'label_map':{'0':0,'1':1}")
                exec(compile(src,cell['id'],'exec'),ns)
                if cell['id']=='setup': ns['opts']=ns['NLPOptions'](folds=3,min_df=1,max_features=200)
        self.assertNotIn('cvfixture-',out.getvalue())
        self.assertEqual(len(ns['cv_results']),42);self.assertEqual(len(ns['test_results']),14)
        self.assertEqual(len(ns['duplicate_paths']),2);self.assertTrue(all(Path(p).is_file() for p in ns['report_paths']))
        self.assertEqual(len(ns['plot_paths']),3);self.assertTrue(all(Path(p).is_file() for p in ns['plot_paths']))


if __name__=='__main__': unittest.main()
