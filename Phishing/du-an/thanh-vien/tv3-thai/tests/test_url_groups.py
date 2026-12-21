"""Offline synthetic tests for proposed URL parsing and cross-source groups."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
try:
    import tldextract
except ModuleNotFoundError:
    DEPS_AVAILABLE = False
else:
    DEPS_AVAILABLE = True
    from kaggle_tv3.url_groups import parse_url, partition_for_group, verify_global_partitions


@unittest.skipUnless(DEPS_AVAILABLE, "Install approved tldextract 5.3.0 to run these tests")
class UrlGroupsTest(unittest.TestCase):
    def test_case_path_query_fragment_and_default_port(self):
        with patch('socket.socket', side_effect=AssertionError('network disabled')):
            key, group = parse_url('HTTPS://WWW.Example.COM:443/Case?Key=VALUE#frag')
        self.assertEqual(key, 'https://www.example.com/Case?Key=VALUE')
        self.assertEqual(group, 'example.com')
        self.assertNotEqual(key, parse_url('https://www.example.com/case?Key=VALUE')[0])

    def test_private_suffix(self):
        self.assertEqual(parse_url('https://foo.appspot.com/path')[1], 'foo.appspot.com')
        self.assertNotEqual(parse_url('https://foo.appspot.com')[1],parse_url('https://bar.appspot.com')[1])

    def test_reject_invalid_hosts(self):
        for sample in ('https://127.0.0.1/path','https://localhost/path', 'https://bad_host.com/',
                       'example.com/path','https://u:p@example.com/', 'https://example.com:99999/',
                       'https://example.com/\nsecret'):
            with self.subTest(sample=sample), self.assertRaises(ValueError): parse_url(sample)

    def test_global_group_and_url_injected_leak(self):
        group='example.com'; part=partition_for_group(group)
        self.assertEqual(part,partition_for_group(group))
        rows=[{'group':group,'url_key':'same','partition':part},
              {'group':group,'url_key':'same','partition':part}]
        self.assertTrue(verify_global_partitions(rows))
        rows[1]['partition']='test' if part!='test' else 'train'
        with self.assertRaises(ValueError): verify_global_partitions(rows)


if __name__ == '__main__': unittest.main()
