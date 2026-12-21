"""Audit tests with fabricated local data and no network or real URLs."""
import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
try:
    import tldextract
except ModuleNotFoundError:
    tldextract = None
else:
    from kaggle_tv3.data_audit import audit_csvs
    from kaggle_tv3.url_groups import partition_for_group


@unittest.skipIf(tldextract is None, 'Install tldextract to run audit tests')
class DataAuditTest(unittest.TestCase):
    def make_files(self, directory, bad_label=False, bad_url=False, conflict=False):
        groups = {part: [] for part in ('train', 'validation', 'test')}
        for i in range(1000):
            group = f'fixture-{i}.com'
            part = partition_for_group(group, 42)
            if len(groups[part]) < 2:
                groups[part].append(group)
            if all(len(x) == 2 for x in groups.values()): break
        configs = {}
        for source in ('A', 'B'):
            rows = [(f'https://{g}/row-{label}', str(label))
                    for group_list in groups.values() for g in group_list for label in (0, 1)]
            if source == 'B' and conflict:
                rows[0] = (rows[0][0], '1')
            if source == 'B' and bad_label:
                rows[0] = (rows[0][0], 'unknown')
            if source == 'B' and bad_url:
                rows[0] = ('not-a-url', '0')
            path = Path(directory) / f'{source}.csv'
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f); writer.writerow(['URL', 'label', 'unused']);
                writer.writerows((url, label, 'ignored') for url, label in rows)
            configs[source] = {'path': str(path), 'url_column': 'URL', 'label_column': 'label',
                               'label_map': {'0': 0, '1': 1},
                               'expected_sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        return configs

    def test_global_split_and_overlap_without_network(self):
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket', side_effect=AssertionError('network forbidden')):
            cfg = self.make_files(tmp)
            rows, summary = audit_csvs(cfg)
            self.assertEqual(len(rows), 24)
            self.assertEqual(summary['cross_source_canonical_urls'], 12)
            self.assertEqual(summary['cross_source_groups'], 6)
            by_group = {}
            for row in rows: by_group.setdefault(row['group'], set()).add(row['partition'])
            self.assertTrue(all(len(parts) == 1 for parts in by_group.values()))

    def test_optional_exclusion_reports_unsupported_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = self.make_files(tmp, bad_url=True)
            rows, summary = audit_csvs(cfg, invalid_url_policy='drop')
            self.assertEqual(len(rows), 23)
            self.assertEqual(summary['excluded_unsupported_urls']['B'], 1)
            self.assertEqual(summary['included_rows']['B'], 11)
            self.assertEqual(summary['invalid_url_policy'], 'drop')

    def test_rejects_invalid_labels_urls_conflicts_and_hash(self):
        for field in ('bad_label', 'bad_url', 'conflict'):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                cfg = self.make_files(tmp, **{field: True})
                with self.assertRaises(ValueError): audit_csvs(cfg)
        with tempfile.TemporaryDirectory() as tmp:
            cfg = self.make_files(tmp)
            cfg['B']['expected_sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'): audit_csvs(cfg)

if __name__ == '__main__': unittest.main()
