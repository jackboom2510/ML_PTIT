"""Check EDA isolation and aggregate-only outputs using synthetic data."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
try:
    import numpy
    import matplotlib
except ModuleNotFoundError:
    DEPS = False
else:
    matplotlib.use('Agg')
    from kaggle_tv3.train_eda import summarize_train_eda, plot_train_eda
    DEPS = True


def example_rows():
    return [
        {'partition': 'train', 'source': s, 'label': y, 'url': f'https://fixture-{s}.example/{y}',
         'url_key': f'private-key-{s}-{y}', 'group': f'private-group-{s}'}
        for s in ('A', 'B') for y in (0, 1)
    ]


@unittest.skipUnless(DEPS, 'numpy/matplotlib missing')
class TrainEdaTest(unittest.TestCase):
    def test_heldout_values_are_never_inspected(self):
        class ForbiddenRow(dict):
            def get(self, key, *args):
                if key != 'partition':
                    raise AssertionError('held-out content must not be read')
                return super().get(key, *args)
        train = example_rows()
        expected = summarize_train_eda(train)
        heldout = [ForbiddenRow(partition='test'), ForbiddenRow(partition='validation')]
        self.assertEqual(expected, summarize_train_eda(train + heldout))
        self.assertEqual(expected['scope'], 'accepted_train_only_before_scratch_sampling')
        for source in ('A', 'B'):
            entry = expected['sources'][source]
            self.assertEqual(entry['rows'], 2)
            self.assertEqual(entry['unique_groups'], 1)
            self.assertEqual(sum(entry['group_size_bin_counts']), 1)
            self.assertEqual(sum(entry['classes']['0']['length_bin_counts']), 1)
        text = json.dumps(expected)
        for secret in ('fixture-', 'private-key-', 'private-group-'):
            self.assertNotIn(secret, text)

    def test_duplicate_and_scheme_and_bins(self):
        rows = example_rows()
        rows.append(dict(rows[0]))
        rows[1]['url'] = 'http://fixture.example/' + 'x' * 1100
        summary = summarize_train_eda(rows)
        a = summary['sources']['A']
        self.assertEqual(a['duplicate_rows'], 1)
        self.assertEqual(a['classes']['1']['https_share'], 0.0)
        self.assertEqual(a['classes']['1']['length_bin_counts'][-1], 1)
        self.assertEqual(a['classes']['0']['rows'], 2)

    def test_figures_and_no_overwrite(self):
        summary = summarize_train_eda(example_rows())
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket', side_effect=AssertionError('network forbidden')):
            paths = plot_train_eda(summary, tmp, show=False)
            self.assertEqual(len(paths), 4)
            self.assertTrue(all(Path(p).is_file() for p in paths))
            with self.assertRaises(FileExistsError):
                plot_train_eda(summary, tmp, show=False)

    def test_missing_train_class_fails(self):
        with self.assertRaises(ValueError):
            summarize_train_eda([r for r in example_rows() if r['source'] != 'B'])

if __name__ == '__main__': unittest.main()
