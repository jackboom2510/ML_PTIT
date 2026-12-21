"""Fixed-schema, URL-only character features; no corpus fitting."""
from urllib.parse import urlsplit
import math
from collections import Counter
import numpy as np

# Fixed order and schema shared by both sources. No network-derived features.
_SYMBOLS = '.-_/?=@&!~, +*#$%:;'
_COMPONENTS = ('url', 'host', 'directory', 'file', 'query')


def component_character_features(url):
    """Compute reproducible character counts and ratios from URL components.

    Query means the literal query string; directory and file split the literal
    path at its last slash. No decoding or lookup. Non-ASCII letters count as
    alphabetic; vowels are English a/e/i/o/u. Values are fixed-schema numeric.
    """
    if not isinstance(url, str) or not url:
        raise ValueError('Expected non-empty URL')
    parsed = urlsplit(url)
    directory, slash, filename = parsed.path.rpartition('/')
    directory = directory + slash if slash else ''
    if not slash: filename = parsed.path
    parts = (url, parsed.hostname or '', directory, filename, parsed.query)
    values = []
    for part in parts:
        counts = Counter(part); length = len(part); denom = max(1, length)
        digits = sum(ch.isdigit() for ch in part)
        letters = sum(ch.isalpha() for ch in part)
        entropy = -sum((n/denom)*math.log2(n/denom) for n in counts.values())
        values.extend([length, digits, letters, sum(ch.lower() in 'aeiou' for ch in part),
                       digits/denom, letters/denom, entropy])
        values.extend(counts.get(symbol, 0) for symbol in _SYMBOLS)
    values.extend([int(parsed.scheme.lower() == 'https'),
                   0 if not parsed.query else parsed.query.count('&')+1,
                   int(any(ord(ch)>127 for ch in url))])
    return np.asarray(values, dtype=np.float32)
