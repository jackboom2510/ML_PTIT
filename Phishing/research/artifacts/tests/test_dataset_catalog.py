"""Offline consistency checks for the catalogue and its Markdown companion."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import dataset_catalog

class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]
        self.links=[]
        self.current=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if 'id' in d: self.ids.append(d['id'])
        if tag=='a' and 'href' in d:
            self.links.append(d['href'])
            if d.get('aria-current')=='page': self.current.append(d['href'])

class DatasetCatalogTest(unittest.TestCase):
    def test_one_sourced_entry_per_dataset(self):
        keys=[d.key for d in dataset_catalog.DATA]
        self.assertEqual(len(keys),len(set(keys)))
        self.assertGreaterEqual(len(keys), 18)
        p=TableParser()
        p.feed((ROOT/'dataset-catalog.html').read_text(encoding='utf-8'))
        for row in dataset_catalog.DATA:
            self.assertEqual(p.ids.count('ds-'+row.key), 1, row.key)
            self.assertTrue(row.sources, row.key)
            for _,url in row.sources:
                self.assertIn(url,p.links)
        self.assertEqual(p.current,['dataset-catalog.html'])

    def test_markdown_is_reproducible_and_retains_version_warning(self):
        report=(ROOT.parent/'2026-11-27-academic-bang-so-sanh-dataset.md').read_text(encoding='utf-8')
        self.assertEqual(report,dataset_catalog.markdown())
        self.assertIn('cùng file ID',report)
        for row in dataset_catalog.DATA:
            self.assertIn(row.name,report)

if __name__ == '__main__':
    unittest.main()
