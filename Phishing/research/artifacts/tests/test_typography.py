"""Offline checks for the Vietnamese typography used by the generated atlas."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from struct import unpack_from
import re
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / 'assets' / 'style.css'


def u16(b, offset):
    return unpack_from('>H', b, offset)[0]


def u32(b, offset):
    return unpack_from('>I', b, offset)[0]


def cmap_subtables(font):
    """Return Unicode cmap subtables from a TrueType sfnt, without dependencies."""
    for i in range(u16(font, 4)):
        base = 12 + 16 * i
        if font[base:base + 4] == b'cmap':
            cmap = u32(font, base + 8)
            break
    else:
        raise ValueError('Font has no cmap table')
    tables = []
    for i in range(u16(font, cmap + 2)):
        base = cmap + 4 + 8 * i
        platform, encoding = u16(font, base), u16(font, base + 2)
        if platform == 0 or (platform == 3 and encoding in (1, 10)):
            off = cmap + u32(font, base + 4)
            if u16(font, off) in (4, 12):
                tables.append(off)
    return tables


def contains_glyph(font, off, cp):
    fmt = u16(font, off)
    if fmt == 12:
        for i in range(u32(font, off + 12)):
            start, end, glyph = unpack_from('>III', font, off + 16 + i * 12)
            if start <= cp <= end:
                return glyph + cp - start != 0
        return False
    if cp > 0xffff:
        return False
    segments = u16(font, off + 6) // 2
    ends = off + 14
    starts = ends + segments * 2 + 2
    deltas = starts + segments * 2
    ranges = deltas + segments * 2
    for i in range(segments):
        start, end = u16(font, starts + 2 * i), u16(font, ends + 2 * i)
        if start <= cp <= end:
            delta, roff = u16(font, deltas + 2 * i), u16(font, ranges + 2 * i)
            if roff == 0:
                return (cp + delta) % 65536 != 0
            index = ranges + 2 * i + roff + 2 * (cp - start)
            glyph = u16(font, index)
            return glyph != 0 and (glyph + delta) % 65536 != 0
    return False


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.css = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and attrs.get('rel') == 'stylesheet':
            self.css.append(attrs.get('href'))


class TypographyTest(unittest.TestCase):
    def test_vietnamese_glyphs_in_both_bundled_fonts(self):
        vowels = 'aăâeêioôơuưyAĂÂEÊIOÔƠUƯY'
        tones = '\u0300\u0301\u0303\u0309\u0323'
        text = 'Đđ' + vowels + tones
        for char in vowels:
            for mark in tones:
                text += unicodedata.normalize('NFC', char + mark)
                text += unicodedata.normalize('NFD', char + mark)
        for name in ('NotoSans-VF.ttf', 'NotoSerif-VF.ttf'):
            data = (ROOT / 'assets' / 'fonts' / name).read_bytes()
            tables = cmap_subtables(data)
            self.assertTrue(tables, name + ': no supported Unicode cmap')
            missing = [f'U+{ord(c):04X} {c}' for c in sorted(set(text))
                       if not any(contains_glyph(data, off, ord(c)) for off in tables)]
            self.assertFalse(missing, name + ': missing glyphs: ' + ', '.join(missing))

    def test_mia_headings_use_bundled_serif(self):
        css = CSS.read_text(encoding='utf-8')
        for selector in ('.mia-intro h1', '.mia-takeaways h2,.mia-research h2,.mia-page h2'):
            block = re.search(re.escape(selector) + r'\s*\{([^}]*)\}', css)
            self.assertIsNotNone(block, selector)
            self.assertIn('font-family:var(--serif)', block.group(1))
        self.assertIn("--serif:'Atlas Serif'", css)
        self.assertIn("--sans:'Atlas Sans'", css)
        self.assertTrue((ROOT / 'assets/fonts/OFL.txt').exists())

    def test_pages_use_current_versioned_css(self):
        expected = 'assets/style.css?v=' + sha256(CSS.read_bytes()).hexdigest()[:12]
        pages = list(ROOT.glob('*.html'))
        self.assertGreaterEqual(len(pages), 14)
        for path in pages:
            parser = Links()
            parser.feed(path.read_text(encoding='utf-8'))
            self.assertEqual(parser.css, [expected], str(path))


if __name__ == '__main__':
    unittest.main()
