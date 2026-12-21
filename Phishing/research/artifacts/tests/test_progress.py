"""Offline checks for the progress board and its generated static shell."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

class ShellParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs: self.ids.append(attrs['id'])
        if tag == 'script' and 'src' in attrs: self.scripts.append(attrs['src'])

class ProgressTest(unittest.TestCase):
    def test_generated_page_and_link(self):
        page = (ROOT / 'phan-cong.html').read_text(encoding='utf-8')
        parsed = ShellParser(); parsed.feed(page)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        for name in ('task-form', 'task-area', 'setup-notice', 'sync-state', 'identity-gate', 'selected-workspace', 'choose-thang', 'choose-tan', 'choose-thai', 'change-identity'):
            self.assertIn(name, parsed.ids)
        scripts = [src.split('?')[0] for src in parsed.scripts]
        self.assertLess(scripts.index('assets/progress-config.js'), scripts.index('assets/progress.js'))
        for src in parsed.scripts:
            if src.startswith(('assets/progress-config.js', 'assets/progress-plan.js', 'assets/progress.js')):
                self.assertRegex(src, r'\?v=[0-9a-f]{12}$')
        self.assertIn('phan-cong.html', (ROOT / 'index.html').read_text(encoding='utf-8'))
        self.assertIn('không phản ánh tiến độ thực tế', page)
        self.assertLess(scripts.index('assets/progress-plan.js'), scripts.index('assets/progress.js'))
        self.assertIn('bất kỳ ai cũng có thể xem, sửa và xóa', page)
        self.assertLess(parsed.ids.index('choose-tan'), parsed.ids.index('choose-thai'))
        self.assertLess(parsed.ids.index('choose-thai'), parsed.ids.index('choose-thang'))
        self.assertIn('id="glasses"', (ROOT / 'assets' / 'avatar-thai.svg').read_text(encoding='utf-8'))
        for name in ('Tân', 'Thái', 'Thắng'):
            self.assertIn('@' + name + ' <span>', page)
        self.assertNotIn('login-form', parsed.ids)
        self.assertIn('không phải đăng nhập bảo mật', page)
        for name in ('thang', 'tan', 'thai'):
            self.assertTrue((ROOT / 'assets' / ('avatar-' + name + '.svg')).is_file())

    def test_plan_mapping_and_seed_are_reproducible(self):
        import sys
        sys.path.insert(0, str(ROOT))
        try:
            import progress_plan
            tasks = progress_plan.tasks()
        finally:
            sys.path.pop(0)
        self.assertEqual(len(tasks), 66)
        self.assertEqual(len({task['id'] for task in tasks}), 66)
        self.assertEqual({task['assignee'] for task in tasks[:22]}, {None})
        self.assertEqual({task['assignee'] for task in tasks[22:44]}, {'Tân'})
        self.assertEqual({task['assignee'] for task in tasks[44:]}, {'Thái'})
        self.assertTrue(all(t['status'] == 'todo' and t['due_date'] is None for t in tasks))
        self.assertTrue(all(len(t['title']) <= 180 and len(t['description']) <= 4000 and len(t['phase']) <= 80 for t in tasks))
        self.assertIn('ON CONFLICT', (ROOT / 'progress' / 'seed-plan.sql').read_text(encoding='utf-8').upper())
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'assets').mkdir(); (root/'progress').mkdir()
            progress_plan.build(root)
            for name in ('assets/progress-plan.js', 'progress/seed-plan.sql'):
                self.assertEqual((root/name).read_text(encoding='utf-8'), (ROOT/name).read_text(encoding='utf-8'))

    def test_public_rls(self):
        sql = (ROOT / 'progress' / 'schema.sql').read_text(encoding='utf-8')
        self.assertIn('enable row level security', sql)
        self.assertIn('grant select, insert, update, delete on public.atlas_tasks to anon, authenticated', sql)
        self.assertNotIn('atlas_members', sql)

    def test_js_smoke(self):
        subprocess.run(['node', str(ROOT / 'tests' / 'progress_smoke.js')], check=True, timeout=20)

if __name__ == '__main__': unittest.main()
