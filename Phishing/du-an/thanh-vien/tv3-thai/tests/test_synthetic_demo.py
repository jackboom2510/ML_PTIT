"""Synthetic-only verification. Not a substitute for an independent critic."""
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
try:
    import numpy, torch, sklearn
except ModuleNotFoundError:
    DEPS_AVAILABLE = False
else:
    DEPS_AVAILABLE = True
    from kaggle_tv3.synthetic_demo import DemoCNN, dry_run, encode, make_fixtures, verify_split
    import torch


@unittest.skipUnless(DEPS_AVAILABLE, "Install approved synthetic dependencies to run these tests")
class SyntheticDemoTest(unittest.TestCase):
    def test_group_leak_injected_is_rejected(self):
        rows = make_fixtures()
        self.assertTrue(verify_split(rows))
        rows.append(replace(rows[0], split='test'))
        with self.assertRaisesRegex(ValueError, 'leaked'):
            verify_split(rows)

    def test_pad_invariance_and_unknown(self):
        torch.manual_seed(4); model = DemoCNN().eval()
        a, lengths_a = encode(['ab💡'], 8)
        b, lengths_b = encode(['ab💡'], 16)
        self.assertEqual(a[0, 2].item(), 1)
        with torch.no_grad():
            torch.testing.assert_close(model(a, lengths_a), model(b, lengths_b))

    def test_dry_run_two_by_two_no_network(self):
        with patch('socket.socket', side_effect=AssertionError('network prohibited')):
            result = dry_run()
        self.assertEqual(len(result), 12)
        self.assertEqual(len({(x['model'],x['source'],x['target']) for x in result}), 12)
        self.assertTrue(all(x['tn']+x['fp']+x['fn']+x['tp'] == 16 for x in result))


if __name__ == '__main__': unittest.main()
