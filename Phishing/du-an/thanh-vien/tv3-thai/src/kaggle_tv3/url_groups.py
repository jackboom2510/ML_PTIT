"""URL-only parsing primitives for review; no requests or DNS.

These primitives are not wired into real-data stages yet. Rules here are a
proposal: reject IPs, credentials, malformed hosts, missing schemes and hosts
outside the bundled Public Suffix List. Do not use on project data until these
rules and the PSL snapshot are explicitly reviewed and approved.
"""
from hashlib import sha256
from ipaddress import ip_address
import re
from urllib.parse import urlsplit, urlunsplit

import tldextract

# Explicitly offline: no remote suffix-list URL and no cache.
_EXTRACT = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None,
                                include_psl_private_domains=True)
_HOST_LABEL = re.compile(r'^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$')


def parse_url(raw):
    """Return (canonical URL key, registrable domain); may raise ValueError.

    Canonicalization only lowercases scheme/hostname and removes default ports
    and fragment. Path and query are preserved. No network or path decoding.
    Exact comparison intentionally does not collapse percent-encoding variants.
    """
    if not isinstance(raw, str) or not raw or raw != raw.strip() or any(ord(c) < 32 or ord(c) == 127 for c in raw):
        raise ValueError('invalid URL string')
    try:
        parsed = urlsplit(raw)
        scheme = parsed.scheme.lower()
        if scheme not in ('http', 'https') or not parsed.netloc or parsed.username is not None or parsed.password is not None:
            raise ValueError('unsupported scheme or authority')
        host = (parsed.hostname or '').rstrip('.').encode('idna').decode('ascii').lower()
        port = parsed.port
    except (UnicodeError, ValueError) as e:
        raise ValueError('invalid authority') from e
    if not host or len(host) > 253 or not all(_HOST_LABEL.fullmatch(x) for x in host.split('.')):
        raise ValueError('invalid hostname')
    try:
        ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError('IP hosts require a separate approved policy')
    suffix = _EXTRACT(host)
    if not suffix.domain or not suffix.suffix:
        raise ValueError('hostname is not registrable using the bundled PSL')
    registrable = suffix.top_domain_under_public_suffix
    if not registrable:
        raise ValueError('missing registrable domain')
    authority = host if port is None or (scheme, port) in (('http',80),('https',443)) else f'{host}:{port}'
    return urlunsplit((scheme, authority, parsed.path, parsed.query, '')), registrable


def partition_for_group(group, seed='42'):
    """Proposed stable split by group; 70/15/15 are targets, not row guarantees."""
    if not group:
        raise ValueError('group required')
    digest = sha256((str(seed) + '\0' + group).encode('utf-8')).digest()
    value = int.from_bytes(digest[:8], 'big') / 2**64
    return 'train' if value < .70 else 'validation' if value < .85 else 'test'


def verify_global_partitions(records):
    """Validate group and canonical URL do not cross partitions (fail closed).

    Accepts records with group, url_key, partition; counts or identifiers are not
    printed. Caller must additionally audit labels, class counts and provenance.
    """
    group_parts, url_parts = {}, {}
    for row in records:
        partition = row['partition']
        if partition not in ('train', 'validation', 'test') or not row['group'] or not row['url_key']:
            raise ValueError('invalid manifest record')
        for index, key in ((group_parts,row['group']), (url_parts,row['url_key'])):
            if key in index and index[key] != partition:
                raise ValueError('group or URL crosses partitions')
            index[key] = partition
    return True
