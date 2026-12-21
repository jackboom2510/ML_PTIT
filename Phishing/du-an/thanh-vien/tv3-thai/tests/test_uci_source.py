"""Mocked acquisition tests; no real requests or malicious URLs."""
import hashlib
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from kaggle_tv3 import uci_source

try:
    import pandas as pd
except ModuleNotFoundError:
    pd = None


class UciSourceTest(unittest.TestCase):
    def test_guard_no_network_or_file(self):
        with patch.dict(sys.modules, {'ucimlrepo': None}):
            with self.assertRaises(PermissionError):
                uci_source.fetch_phiusiil_url_labels('/tmp/illegal.csv')

    @unittest.skipIf(pd is None, 'pandas needed for mocked acquisition')
    def test_derived_url_and_label_only(self):
        features = pd.DataFrame({'URL': ['https://one.example/a', 'https://two.example/B'],
                                 'leaky_feature': ['not-exported', 'not-exported']})
        targets = pd.DataFrame({'label': [0, 1]})
        obj = types.SimpleNamespace(data=types.SimpleNamespace(features=features, targets=targets))
        fake = types.SimpleNamespace(fetch_ucirepo=lambda **kw: obj if kw == {'id': 967} else None)
        with tempfile.TemporaryDirectory() as tmp, patch.object(uci_source, 'WORK_ROOT', Path(tmp)), \
                patch.dict(sys.modules, {'ucimlrepo': fake}):
            path = Path(tmp) / 'output.csv'
            info = uci_source.fetch_phiusiil_url_labels(path, confirm_download=True)
            frame = pd.read_csv(path)
            self.assertEqual(list(frame.columns), ['URL', 'label_raw'])
            self.assertEqual(frame['label_raw'].tolist(), [0, 1])
            self.assertEqual(info['derived_file_sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError):
                uci_source.fetch_phiusiil_url_labels(path, confirm_download=True)
            with self.assertRaises(ValueError):
                uci_source.fetch_phiusiil_url_labels(Path(tmp).parent / 'escape.csv', confirm_download=True)

    @unittest.skipIf(pd is None, 'pandas needed for mocked acquisition')
    def test_bad_label_refuses_to_create_file(self):
        obj = types.SimpleNamespace(data=types.SimpleNamespace(
            features=pd.DataFrame({'URL': ['https://one.example/a']}),
            targets=pd.DataFrame({'label': [4]})))
        fake = types.SimpleNamespace(fetch_ucirepo=lambda **kw: obj)
        with tempfile.TemporaryDirectory() as tmp, patch.object(uci_source, 'WORK_ROOT', Path(tmp)), \
                patch.dict(sys.modules, {'ucimlrepo': fake}):
            path = Path(tmp) / 'bad.csv'
            with self.assertRaises(ValueError):
                uci_source.fetch_phiusiil_url_labels(path, confirm_download=True)
            self.assertFalse(path.exists())

if __name__ == '__main__': unittest.main()
