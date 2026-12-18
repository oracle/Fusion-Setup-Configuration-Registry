"""CAP environment labels are opaque shared identities, never routing URLs."""
import re
from urllib.parse import urlsplit


def origin(value):
    if not isinstance(value, str) or not value or value != value.strip() or any(ord(c) < 33 for c in value):
        raise ValueError('Confirmed HTTPS origin is required')
    p = urlsplit(value)
    if (p.scheme != 'https' or not p.hostname or p.username is not None
            or p.password is not None or p.port not in (None, 443)
            or p.path not in ('', '/') or p.query or p.fragment
            or '?' in value or '#' in value or '\\' in value
            or not re.fullmatch(r'[A-Za-z0-9.-]+', p.hostname)):
        raise ValueError('Confirmed HTTPS origin is required; no credentials, path, query or fragment')
    return 'https://' + p.hostname.lower()


def identity(label, target):
    target_origin = origin(target)
    if not isinstance(label, str) or len(label) > 2048:
        raise ValueError('Confirmed environment identity is required')
    if re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', label):
        display = label
    else:
        if origin(label) != target_origin:
            raise ValueError('Environment URL label contradicts the configured target')
        display = target_origin
    return {'raw_label': label, 'display_label': display, 'target_origin': target_origin}


def same_target(label, target, other_label, other_target):
    """Raw label equality preserves the unchanged shared approval contract."""
    return (identity(label, target)['target_origin'] == identity(other_label, other_target)['target_origin']
            and label == other_label)
