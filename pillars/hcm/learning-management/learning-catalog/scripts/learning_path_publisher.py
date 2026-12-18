"""Resolve create-only Publisher intent through current Core-backed lookup reads."""
from copy import deepcopy
from datetime import date
from community_create_resolver import VERSION, resolve_lookup

FIELD = 'learningItemPublisher'
LOOKUP_TYPE = 'ORA_WLF_PUBLISHER'
DEFAULT = 'ORA_LEARNING_DEPT'
CODES = f'/fscmRestApi/resources/{VERSION}/commonLookups/{LOOKUP_TYPE}/child/lookupCodes'


def _validity_metadata(row):
    if row.get('EnabledFlag') not in ('Y', 'N', True, False):
        raise ValueError('Publisher lookup enabled-state metadata is missing.')
    for key in ('StartDateActive', 'EndDateActive'):
        if key not in row:
            raise ValueError('Publisher lookup validity metadata is incomplete.')
        if row[key]:
            if not isinstance(row[key], str):
                raise ValueError('Publisher lookup validity date is malformed.')
            date.fromisoformat(row[key][:10])


def resolve(request, reads, *, today=None):
    """Return normalized intent, never write Fusion or reinterpret update requests.

    Preserve original input across pre-capture and final validation so an invalid
    explicit selection remains visible rather than becoming a silent default.
    Failed/incomplete reads propagate; they do not prove a bad user selection.
    """
    result = deepcopy(request)
    if (result.get('task') != 'manage-learning-paths'
            or result.get('operation') != 'create'):
        return result
    root = result['inputs']['learning_path']
    previous = result.get('publisher_intent')
    if previous is not None:
        if (not isinstance(previous, dict) or 'supplied_value' not in previous
                or root.get(FIELD) != previous.get('resolved_code')):
            raise ValueError('Publisher intent changed; restart creation validation.')
        supplied = previous['supplied_value']
    else:
        supplied = root.get(FIELD)
    explicit = supplied is not None and (not isinstance(supplied, str) or bool(supplied.strip()))
    value = supplied.strip() if isinstance(supplied, str) else supplied
    rows = reads.pages(CODES)
    if (not isinstance(rows, list) or any(not isinstance(row, dict)
            or not isinstance(row.get('LookupCode'), str) or not row['LookupCode']
            or not isinstance(row.get('Meaning'), str)
            or row.get('LookupType', LOOKUP_TYPE) != LOOKUP_TYPE for row in rows)):
        raise ValueError('Publisher lookup response is incomplete or has the wrong lookup type.')
    matches = [row for row in rows if row['LookupCode'] == value] if explicit else []
    if explicit and not matches and isinstance(value, str):
        matches = [row for row in rows if row['Meaning'].strip().casefold() == value.casefold()]
    code = None
    if explicit and len(matches) == 1:
        _validity_metadata(matches[0])
        try:
            code = resolve_lookup(rows, expected=matches[0]['LookupCode'], today=today)
        except ValueError:
            pass  # Disabled/expired/ambiguous explicit selection uses the default below.
    warning = None
    if code is None:
        # A missing/disabled default is a technical readiness issue, not an
        # excuse to send invalid text or to blame a user who supplied nothing.
        for row in rows:
            if row['LookupCode'] == DEFAULT:
                _validity_metadata(row)
        code = resolve_lookup(rows, expected=DEFAULT, today=today)
        if explicit:
            warning = ('Publisher '+repr(supplied)[:160]+' is not a unique enabled, current '
                       +LOOKUP_TYPE+' code or meaning; using '+DEFAULT+' and continuing creation.')
    root[FIELD] = code
    result['publisher_intent'] = {'supplied_value': supplied, 'resolved_code': code}
    warnings = result.setdefault('reference_warnings', [])
    old_warning = result.pop('publisher_warning', None)
    if old_warning in warnings:
        warnings.remove(old_warning)
    if warning:
        result['publisher_warning'] = warning
        if warning not in warnings:
            warnings.append(warning)
    return result
