"""End-to-end checks on manufactured data only; never accesses network."""
import csv
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

try:
    import numpy
    import torch
    import sklearn
    import tldextract
except ModuleNotFoundError:
    DEPS = False
else:
    DEPS = True
    from kaggle_tv3.full_pipeline import Options, run_pipeline, _threshold, _TokenDataset, CharCNN
    from kaggle_tv3.url_groups import partition_for_group


@unittest.skipUnless(DEPS, 'Install synthetic test dependencies')
class FullPipelineTest(unittest.TestCase):
    def build_inputs(self, directory):
        groups = {p: [] for p in ('train', 'validation', 'test')}
        for i in range(1000):
            host = f'domain-{i}.com'
            partition = partition_for_group(host, 42)
            if len(groups[partition]) < 2: groups[partition].append(host)
            if all(len(v) == 2 for v in groups.values()): break
        config = {}
        for source in ('A', 'B'):
            path = Path(directory) / (source + '.csv')
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f); writer.writerow(['URL', 'label'])
                for hosts in groups.values():
                    for host in hosts:
                        for label in (0, 1):
                            writer.writerow([f'https://{host}/{source}/fixture-{label}', label])
            config[source] = {'path': str(path), 'url_column': 'URL', 'label_column': 'label',
                              'label_map': {'0': 0, '1': 1},
                              'expected_sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        return config

    def test_full_pipeline_12_cells_no_network(self):
        torch.set_num_threads(1)
        with tempfile.TemporaryDirectory() as tmp, patch('socket.socket', side_effect=AssertionError('network forbidden')):
            report = run_pipeline(self.build_inputs(tmp), Options(trees=3, cnn_epochs=1,
                cnn_patience=1, batch_size=8, max_url_length=48, use_gpu=False))
        self.assertEqual(len(report['validation_selections']), 6)
        self.assertEqual(len(report['results']), 12)
        self.assertEqual(len({(x['model'], x['source'], x['target']) for x in report['results']}), 12)
        self.assertTrue(all(x['support'] == 4 for x in report['results']))
        self.assertTrue(all('fallback' in x['threshold_method'] for x in report['validation_selections']))

    def test_threshold_uses_ties_and_fpr_constraint(self):
        rows = [{'label': x, 'group': str(i)} for i, x in enumerate([0, 0, 1, 1])]
        opts = Options(min_validation_negatives=1, min_validation_negative_groups=1, max_validation_fpr=0)
        threshold, method = _threshold(rows, [0.1, 0.3, 0.4, 0.3], 0, opts)
        self.assertAlmostEqual(threshold, 0.4)
        self.assertEqual(method, 'validation_max_recall_under_fpr')

    def test_cnn_padding_invariant_and_unknown(self):
        torch.manual_seed(2)
        model = CharCNN().eval()
        row = [{'url': 'ab💡', 'label': 0}]
        a, al, _ = _TokenDataset(row, 6)[0]
        b, bl, _ = _TokenDataset(row, 12)[0]
        self.assertEqual(a[2].item(), 1)
        with torch.no_grad():
            torch.testing.assert_close(model(a[None], torch.tensor([al])), model(b[None], torch.tensor([bl])))

if __name__ == '__main__': unittest.main()
