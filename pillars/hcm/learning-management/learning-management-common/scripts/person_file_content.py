"""Shared inline FILE bytes for Learning audiences; no identity or transport.

Callers own person resolution, normalization, linkage, metadata and approval.
Community email files stay email files; Assignment Profiles supply their already
resolved person-number bytes. Never add generated keys or response-only fields.
"""
import base64
import binascii

MAX_BYTES = 1024 * 1024


def prepare_inline_file(content, filename, *, max_bytes=MAX_BYTES):
    if (not isinstance(content, bytes) or not content or type(max_bytes) is not int
            or max_bytes <= 0 or len(content) > max_bytes):
        raise ValueError('Supply nonempty file bytes within the preparation limit.')
    if (not isinstance(filename, str) or not filename or filename in ('.', '..')
            or any(c in '/\\' or ord(c) < 32 or ord(c) == 127 for c in filename)):
        raise ValueError('Use a plain attachment filename without paths or controls.')
    return {'DatatypeCode': 'FILE', 'FileName': filename,
            'FileContents': base64.b64encode(content).decode('ascii')}


def decode_inline_file(encoded, *, max_bytes=MAX_BYTES):
    """Bound allocation before strict decoding; never include input in errors."""
    if (type(max_bytes) is not int or max_bytes <= 0 or not isinstance(encoded, str)
            or not encoded or len(encoded) > 4 * ((max_bytes + 2) // 3)):
        raise ValueError('Missing or oversized inline file content.')
    try:
        content = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError('Malformed inline file content.') from None
    if not content or len(content) > max_bytes:
        raise ValueError('Missing or oversized decoded file content.')
    return content
