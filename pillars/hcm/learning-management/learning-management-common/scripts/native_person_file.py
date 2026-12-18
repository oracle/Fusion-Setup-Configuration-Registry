"""Shared strict native person-number/email file syntax; no identity or I/O.

Existing CAP rules moved unchanged. Callers own target-specific metadata,
identity resolution, transport, approval and business readback.
"""
import hashlib
import re

TYPES = {'person_number_file': 'ORA_PERSON_LIST', 'work_email_file': 'ORA_PERSON_EMAIL_LIST'}
MAX_BYTES = 1048576
MAX_ROWS = 10000


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate_bytes(data, kind):
    check(kind in TYPES, 'Select person_number_file or work_email_file')
    check(isinstance(data, bytes) and 0 < len(data) <= MAX_BYTES, 'Native CSV must be nonempty and at most 1 MiB')
    try:
        text = data.decode('ascii')
    except UnicodeError:
        raise ValueError('Use ASCII identifiers; non-ASCII encoding needs separate target qualification') from None
    # The product reader splits on commas rather than RFC CSV quoting. A narrow
    # one-value-per-line subset avoids multiline concatenation and header issues.
    check('\r' not in text.replace('\r\n', ''), 'Use LF or CRLF line endings')
    rows = text.replace('\r\n', '\n').split('\n')
    if rows[-1] == '':
        rows.pop()
    check(0 < len(rows) <= MAX_ROWS, 'Native CSV requires 1..10000 values')
    pattern = (r'[A-Za-z0-9][A-Za-z0-9_@#-]{0,127}' if kind == 'person_number_file' else
               r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}")
    for index, value in enumerate(rows, 1):
        check(value.casefold() not in {'personnumber', 'person_number', 'person number', 'email', 'workemail', 'work email'},
              'Native CSV is headerless; do not upload the local intake header')
        check(len(value) <= 254 and re.fullmatch(pattern, value) is not None,
              f'Invalid native CSV value at row {index}; no whitespace, quotes, commas or blank rows')
    check(len(set(rows)) == len(rows), 'Duplicate native CSV values require correction; no silent deduplication')
    return {'kind': kind, 'sourceType': TYPES[kind], 'rows': rows, 'rowCount': len(rows),
            'length': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'writeEligible': False}
