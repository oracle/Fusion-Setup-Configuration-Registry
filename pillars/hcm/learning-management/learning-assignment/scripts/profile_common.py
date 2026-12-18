"""Shared profile identity, metadata and freshness checks; no attachment operations."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = '/hcmRestApi/resources/11.13.18.05/learningAssignmentProfiles'
KEY = r'(?:[A-Za-z0-9_,-]|%2[cC])+'
MAX_AGE = 300
REPO_ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())


class ProfileError(ValueError):
    def __init__(self, code, failure_class='input_validation'):
        self.code, self.failure_class = code, failure_class
        super().__init__(code)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                   ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def context(value):
    try:
        result = {k: value[k] for k in ('environment', 'principal', 'learning_item')}
        result['origin'] = value.get('origin', value.get('host'))
        if any(not isinstance(v, str) or not v.strip() for v in result.values()):
            raise ValueError()
        u = urlsplit(result['origin']); u.port
        if (u.scheme != 'https' or not u.hostname or u.username or u.password or u.path
                or u.query or u.fragment or any(ord(c) < 33 for c in result['origin'])
                or value.get('host', result['origin']) != result['origin']):
            raise ValueError()
        return result
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ProfileError('CONTEXT_REQUIRED') from None


def timestamp(now=None):
    now = datetime.now(timezone.utc) if now is None else now
    if not isinstance(now, datetime) or now.utcoffset() is None:
        raise ProfileError('AWARE_TIME_REQUIRED')
    return now


def fresh(observed_at, now=None):
    try:
        delta = (timestamp(now) - datetime.fromisoformat(observed_at)).total_seconds()
        if not 0 <= delta <= MAX_AGE: raise ValueError()
    except (TypeError, ValueError):
        raise ProfileError('STALE_PREPARATION', 'catalog_mismatch') from None


def text(value, limit=2048):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= limit
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def links(row):
    return row.get('links', []) + row.get('@context', {}).get('links', [])


def owner_link(row, ctx, rel, name, *, exact=None, collection=None):
    names = {name}
    if rel == 'self' and name == 'self':
        # ADF names self links after their resource. Derive that name only
        # from the caller's owner-bound path; never trust the returned URL.
        resource = (collection.rsplit('/', 1)[-1] if collection is not None
                    else exact.rsplit('/', 2)[-2] if exact is not None else None)
        if resource in {ROOT.rsplit('/', 1)[-1]}:
            names.add(resource)
    matches = {x.get('href') for x in links(row) if x.get('rel') == rel and x.get('name') in names}
    if len(matches) != 1: raise ProfileError('OWNER_LINK_REQUIRED', 'fusion_api')
    value = next(iter(matches))
    try:
        u, host = urlsplit(value), urlsplit(ctx['origin'])
        if (u.scheme != 'https' or (u.hostname, u.port or 443) != (host.hostname, host.port or 443)
                or u.username or u.password or u.query or u.fragment or '\\' in value
                or any(ord(c) < 33 for c in value)
                or exact is not None and u.path != exact
                or collection is not None and not re.fullmatch(re.escape(collection) + '/' + KEY, u.path)):
            raise ValueError()
        return u.path
    except (TypeError, ValueError):
        raise ProfileError('UNSAFE_OWNER_LINK', 'fusion_api') from None


def attributes(node):
    rows = node.get('attributes', [])
    if (not isinstance(rows, list) or any(not isinstance(a, dict) or not a.get('name') for a in rows)
            or len({a['name'] for a in rows}) != len(rows)):
        raise ProfileError('INVALID_METADATA', 'catalog_mismatch')
    return {a['name']: a for a in rows}
