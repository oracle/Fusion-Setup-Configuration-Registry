"""Verify a receipt-correlated Event and each scheduled activity through owner GETs."""
from datetime import datetime
from event_owner_reads import read_event


def instant(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('EVT-READBACK: timezone-aware persisted schedule required')
    return parsed


def verify(reads, request, number, *, expected_status):
    """number must come from this load's status/object result, never a guessed OLC value."""
    if not isinstance(number, str) or not number.isalnum():
        raise ValueError('EVT-READBACK: exact returned Event number required')
    expected = request['inputs']['event']
    if expected.get('learningItemNumber') and expected['learningItemNumber'] != number:
        raise ValueError('EVT-READBACK: returned identity differs from the approved custom number')
    parent, rows = read_event(reads, number)
    problems = []
    for field, value in {'learningItemTitle': expected['learningItemTitle'],
                         'learningItemType': expected['learningItemType'],
                         'learningItemVisibility': expected['learningItemVisibility'],
                         'learningItemCatalogProfileNumber': request['cap_number'],
                         'learningItemStatus': expected_status}.items():
        if parent.get(field) != value:
            problems.append(field + ' differs')
    used = set()
    for proposed in expected['activities']:
        matches = []
        for index, row in enumerate(rows):
            try:
                matched = (row.get('title') == proposed['title']
                           and row.get('activityType') == proposed['activityType']
                           and row.get('timezone') == proposed['timezone']
                           and instant(row['startDate']) == instant(proposed['startDate'])
                           and instant(row['endDate']) == instant(proposed['endDate']))
            except (ValueError, TypeError, KeyError):
                matched = False
            if matched:
                matches.append(index)
        if len(matches) != 1 or matches[0] in used:
            problems.append('Activity missing, duplicated or mismatched: ' + proposed['title'])
            continue
        used.add(matches[0])
        row = rows[matches[0]]
        if proposed.get('onlineMeetingType') == 'ORA_INSTRUCTOR_ACCOUNT' and expected_status == 'ORA_ACTIVE':
            from event_delivery import https_url
            try:
                https_url(row.get('virtualClassroomURL'))
            except ValueError:
                problems.append('Provider meeting URL missing or invalid; reconcile provider processing without replay: ' + proposed['title'])
        if not row.get('activityNumber') or not row.get('activityId'):
            problems.append('Activity identifiers unavailable: ' + proposed['title'])
        for key, value in proposed.items():
            if key not in ('title', 'activityType', 'timezone', 'startDate', 'endDate') and str(row.get(key)) != value:
                problems.append('Activity ' + key + ' differs: ' + proposed['title'])
    if len(rows) != len(expected['activities']):
        problems.append('Persisted activity count differs')
    handled = {'activities', 'learningItemTitle', 'learningItemType',
               'learningItemVisibility', 'learningItemCatalogProfileNumber',
               'learningItemStatus'}
    for field, value in expected.items():
        if field in handled:
            continue
        actual = parent.get(field)
        matched = actual == value or (actual is not None and value is not None
                                     and str(actual) == str(value))
        if not matched and isinstance(value, str) and isinstance(actual, str) and 'T' in value:
            try:
                matched = instant(actual) == instant(value)
            except (ValueError, TypeError):
                pass
        if field not in parent or not matched:
            problems.append(field + ' differs')
    return {'status': 'mismatched' if problems else 'verified', 'event_number': number,
            'activity_count': len(rows), 'expected_status': expected_status,
            'problems': problems, 'automaticRetry': False}
