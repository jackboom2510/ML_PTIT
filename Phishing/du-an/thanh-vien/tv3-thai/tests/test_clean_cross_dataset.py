import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from kaggle_tv3.clean_cross_dataset import clean_manifest, reduced_manifest, source_reduced_url


def fixture():
    rows = []
    for s in ('A', 'B'):
        for p in ('train', 'validation', 'test'):
            for y in (0, 1):
                group = f'{s}-{p}-{y}.example'
                url = f'https://{group}/source/path?secret=1'
                rows.append(dict(source=s, partition=p, label=y, group=group, url=url, url_key=url))
    # within-source duplicate, plus group shared across sources (all rows dropped)
    rows.append(dict(rows[0]))
    for s in ('A', 'B'):
        rows.append(dict(source=s, partition='train', label=0, group='shared.example',
                         url='http://shared.example/'+s, url_key='http://shared.example/'+s))
    return rows


class CleaningTests(unittest.TestCase):
    def test_mask_does_not_leak_scheme_user_path_query_fragment_or_host_characters(self):
        a=source_reduced_url('https://Foo9-example.com:1234/a?x=1#secret')
        b=source_reduced_url('http://Bar2-example.net/another?y=no')
        self.assertEqual(a,b)
        self.assertNotIn('example',a); self.assertNotIn('1234',a)
        self.assertEqual(a, 'http://aaa0-aaaaaaa.aaa')

    def test_dedup_removes_shared_domains_and_keeps_split(self):
        original=fixture(); cleaned, audit=clean_manifest(original)
        self.assertEqual(len(cleaned),12)
        self.assertEqual(audit['shared_group_count'],1)
        self.assertEqual(audit['remaining_cross_source_groups'],0)
        self.assertEqual(audit['removed_within_source_duplicates']['A']['train']['0'],1)
        self.assertEqual(audit['removed_shared_group_rows']['B']['train']['0'],1)
        self.assertEqual([r['url_key'] for r in cleaned], [r['url_key'] for r in clean_manifest(list(reversed(original)))[0]])
        reduced=reduced_manifest(cleaned)
        for before, after in zip(cleaned,reduced):
            self.assertEqual(before['group'],after['group']);self.assertEqual(before['partition'],after['partition'])
            self.assertNotIn('/source/',after['url'])

    def test_conflict_and_partition_leak_fail_closed(self):
        r=fixture();extra=dict(r[0],label=1);r.append(extra)
        with self.assertRaisesRegex(ValueError,'Conflicting labels'):clean_manifest(r)
        r=fixture();r.append(dict(r[0],partition='test'))
        with self.assertRaisesRegex(ValueError,'crosses partitions'):clean_manifest(r)

    def test_no_rows_no_classes_or_unsupported(self):
        with self.assertRaises(ValueError):clean_manifest([])
        with self.assertRaises(ValueError):clean_manifest([r for r in fixture() if r['label']==0])
        with self.assertRaises(ValueError):source_reduced_url('not a url')

if __name__=='__main__': unittest.main()
