"""Pure calendar lookup evidence checks. No credentials, network or fallback labels."""
from datetime import datetime, timezone, date
from urllib.parse import urlsplit

LOOKUP_TYPE = 'PJO_TIME_PHASED_TYPE'
ENDPOINT = '/fscmRestApi/resources/11.13.18.05/standardLookups/' + LOOKUP_TYPE + '/child/lookupCodes'
ALLOWED_CODES = frozenset({'G', 'P'})


class CalendarLookupError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise CalendarLookupError(code)


def origin(value):
    p = urlsplit(value)
    require(p.scheme == 'https' and p.hostname and not p.username and not p.password
            and p.path in ('', '/') and not p.query and not p.fragment,
            'CALENDAR_LOOKUP_TARGET_INVALID')
    return (p.hostname.lower(), p.port or 443)


def checked_rows(evidence, environment=None, *, now=None):
    now = now or datetime.now(timezone.utc)
    require(isinstance(now, datetime) and now.tzinfo is not None, 'CALENDAR_LOOKUP_TIME_INVALID')
    now = now.astimezone(timezone.utc)
    require(isinstance(evidence, dict), 'CALENDAR_LOOKUP_UNAVAILABLE')
    require(evidence.get('lookupType') == LOOKUP_TYPE
            and evidence.get('endpoint') == ENDPOINT
            and evidence.get('complete') is True
            and evidence.get('acquiredBy') == 'core.fusion-api.apps-common.lookups',
            'CALENDAR_LOOKUP_INCOMPLETE')
    target = origin(evidence.get('environment', ''))
    if environment is not None:
        require(target == origin(environment), 'CALENDAR_LOOKUP_TARGET_MISMATCH')
    try:
        captured = datetime.fromisoformat(evidence['capturedAt'])
        age = (now - captured).total_seconds()
    except (KeyError, ValueError, TypeError):
        raise CalendarLookupError('CALENDAR_LOOKUP_TIME_INVALID') from None
    max_age = evidence.get('maxAgeSeconds')
    require(type(max_age) is int and 0 < max_age <= 1800
            and 0 <= age <= max_age and captured.astimezone(timezone.utc).date() == now.date(),
            'CALENDAR_LOOKUP_EXPIRED')
    rows = evidence.get('items')
    require(isinstance(rows, list), 'CALENDAR_LOOKUP_INCOMPLETE')
    seen = set()
    result = []
    for row in rows:
        require(isinstance(row, dict) and row.get('LookupType', LOOKUP_TYPE) == LOOKUP_TYPE
                and isinstance(row.get('LookupCode'), str)
                and isinstance(row.get('Meaning'), str) and bool(row['Meaning'].strip())
                and ((type(row.get('EnabledFlag')) is bool) or (type(row.get('EnabledFlag')) is str and row['EnabledFlag'] in ('Y', 'N')))
                and 'StartDateActive' in row and 'EndDateActive' in row,
                'CALENDAR_LOOKUP_INCOMPLETE')
        require(row['LookupCode'] not in seen, 'CALENDAR_LOOKUP_AMBIGUOUS')
        seen.add(row['LookupCode'])
        active = row['EnabledFlag'] in ('Y', True)
        bounds = {}
        for field in ('StartDateActive', 'EndDateActive'):
            value = row[field]
            if value is not None:
                try:
                    bounds[field] = date.fromisoformat(value)
                except (ValueError, TypeError):
                    raise CalendarLookupError('CALENDAR_LOOKUP_INCOMPLETE') from None
        start, end = bounds.get('StartDateActive'), bounds.get('EndDateActive')
        require(start is None or end is None or start <= end,
                'CALENDAR_LOOKUP_INCOMPLETE')
        # Explicit FSCR validation policy, not a Fusion application-date reader.
        as_of = now.date()
        effective = (start is None or start <= as_of) and (end is None or as_of <= end)
        result.append(dict(row, eligible=active and row['LookupCode'] in ALLOWED_CODES and effective,
                           eligibilityDate=as_of.isoformat(), dateBasis='fscr_utc_day_inclusive'))
    return result


def resolve(choice, evidence, *, environment=None, native_code=None, now=None):
    require(isinstance(choice, str) and bool(choice.strip()), 'CALENDAR_CHOICE_REQUIRED')
    rows = checked_rows(evidence, environment, now=now)
    key = choice.strip().casefold()
    matches = [row for row in rows if key in
               {row['LookupCode'].casefold(), row['Meaning'].strip().casefold()}]
    require(bool(matches), 'CALENDAR_REFERENCE_NOT_FOUND')
    require(len(matches) == 1, 'CALENDAR_REFERENCE_AMBIGUOUS')
    row = matches[0]
    require(row['eligible'], 'CALENDAR_REFERENCE_INELIGIBLE')
    require(native_code is None or native_code == row['LookupCode'],
            'CALENDAR_CHOICE_CODE_MISMATCH')
    return dict(requestedChoice=choice, label=row['Meaning'], code=row['LookupCode'],
                eligibilityDate=row['eligibilityDate'], dateBasis=row['dateBasis'])
