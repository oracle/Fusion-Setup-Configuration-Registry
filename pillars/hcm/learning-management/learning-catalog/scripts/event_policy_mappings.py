"""Events business policy mappings. Qualification is read-only; never approves a load.

Source bindings: manage-events/references/policy-lookup-mappings.md.
Values are deliberately not seeded here: consuming LOV and enabled/effective
owner evidence must be read again by the active workflow.
"""
from copy import deepcopy
from urllib.parse import urlsplit

# label, registered attribute, kind, Describe accessor, configured lookup type
MAPPINGS = {
    'Events': [
        ('Waitlisting', 'eventWaitlistEnabled', 'lov', 'EnableWaitlistLOVVA', 'YES_NO'),
        ('Waitlist Limit', 'eventWaitlistMaximumEnabled', 'lov', 'EnableWaitlistMaximumLOVVA', 'YES_NO'),
        ('Waitlist Maximum', 'eventWaitlistMaximum', 'integer', None, None),
        ('Waitlist Joining Rule', 'eventWaitlistRule', 'lov', 'WaitlistRuleLOVVA', 'ORA_WLF_EVENT_WAITLIST_RULE'),
        ('Waitlist Cutoff Days', 'eventWaitlistCutoffDays', 'integer', None, None),
    ],
    'Activities': [
        ('Completion Type', 'completionType', 'lov', 'CompletionTypeLOVVA', 'ORA_WLF_ACTIVITY_COMPLETION'),
        ('Completion Rule', 'completionRule', 'lov', 'ActivityCompletionRuleLOVVA', 'ORA_WLF_EVENT_ACT_COMPL_RULE'),
        ('Minimum Attendance', 'minimumAttendance', 'integer', None, None),
        ('Attendance Unit', 'minimumAttendanceUOM', 'lov', 'ActivityAutoCompletionUOMLOVVA', 'ORA_WLF_EVENT_AUTO_COMPL_UOM'),
        ('Attendance Processing', 'enableAttendanceProcessing', 'lov', 'EnableAttendanceProcessingLOVVA', 'YES_NO'),
        ('Nonattendance Status', 'learnerNotAttendStatus', 'lov', 'ActivityStatusLookupLOVVA', 'ORA_WLF_LI_ASSIGN_TASK_STATUS'),
        ('Insufficient Attendance Status', 'learnerNoMinimumAttendanceStatus', 'lov', 'ActivityStatusLookupLOVVA', 'ORA_WLF_LI_ASSIGN_TASK_STATUS'),
        ('Breakout Rooms', 'enableBreakoutRooms', 'lov', 'EnableBreakoutRoomsLOVVA', 'YES_NO'),
        ('Expected Effort (seconds)', 'expectedEffortInSeconds', 'integer', None, None),
        ('Activity Description', 'description', 'text', None, None),
        ('External Details URL', 'externalDetailsURL', 'url', None, None),
    ],
}
LOOKUP_TYPES = frozenset(m[4] for fields in MAPPINGS.values() for m in fields if m[4])


def fields(sheet):
    return [dict(name=label, requirement='Dependent' if label in
                 ('Waitlist Maximum', 'Minimum Attendance', 'Attendance Unit') else 'Optional',
                 guidance=('Automatic online attendance: enabling processing or supplying thresholds/outcomes requires a validated instructor provider-account meeting. Ask the skill for current configured choices; blank leaves unspecified.'
                           if attr in {'minimumAttendance','minimumAttendanceUOM','enableAttendanceProcessing','learnerNotAttendStatus','learnerNoMinimumAttendanceStatus'} else
                           'Use a current configured value; ask the skill to list choices. Blank leaves unspecified.'
                           if kind == 'lov' else 'Supply only when applicable. Blank leaves unspecified; values are validated before loading.'),
                 choices=[]) for label, attr, kind, _, _ in MAPPINGS.get(sheet, [])]


def qualify(sheet, registered, describe, read_choices, *, labels=None):
    """Check current registration/Describe and fetch values through the owner.

    read_choices is an active-workflow read callback, not saved approval evidence.
    It returns enabled/effective rows from the *consuming* configured LOV.
    """
    result = {}
    if labels is not None and not set(labels)<={row[0] for row in MAPPINGS[sheet]}:
        raise ValueError('EVT-POLICY: unknown policy label in qualification')
    for label, attr, kind, accessor, lookup in MAPPINGS[sheet]:
        if labels is not None and label not in labels:
            continue
        meta = describe.get(attr, {})
        if attr not in registered or meta.get('updatable') is not True:
            raise ValueError(f'EVT-POLICY: {label} is not registered and writable')
        choices = []
        if kind == 'lov':
            lov = meta.get('lov', {})
            compact_switch = (attr in ('eventWaitlistEnabled', 'eventWaitlistMaximumEnabled')
                              and 'childRef' not in lov and lookup == 'YES_NO'
                              and {'source': 'LookupCode', 'target': attr} in lov.get('attributeMap', [])
                              and lov.get('displayAttributes') == ['Meaning'])
            if lov.get('childRef') != accessor and not compact_switch:
                raise ValueError(f'EVT-POLICY: changed lookup binding for {label}')
            choices = deepcopy(read_choices(lookup))
            codes = [r.get('LookupCode') for r in choices]
            meanings = [r.get('Meaning') for r in choices]
            if (not codes or any(not isinstance(v, str) or not v.strip() for v in codes + meanings)
                    or len(set(codes)) != len(codes) or len(set(meanings)) != len(meanings)):
                raise ValueError(f'EVT-POLICY: missing or ambiguous choices for {label}')
        result[label] = {'attribute': attr, 'kind': kind, 'choices': choices}
    return result


def apply_choices(spec, qualified):
    result = deepcopy(spec)
    for sheet in result['sheets']:
        for field in sheet['fields']:
            mapping = qualified.get(sheet['title'], {}).get(field['name'])
            if mapping and mapping['kind'] == 'lov':
                field['choices'] = [r['Meaning'] for r in mapping['choices']]
    return result


def map_values(sheet, row, qualified):
    """Map an exact business selection; omission never becomes a default or clear."""
    result = {}
    for label, attr, kind, _, _ in MAPPINGS[sheet]:
        value = row.get(label)
        if value in ('', None):
            continue
        mapping = qualified.get(label)
        if not mapping or mapping['attribute'] != attr or mapping['kind'] != kind:
            raise ValueError(f'EVT-POLICY: current qualification required for {label}')
        if kind == 'lov':
            matches = [r for r in mapping['choices'] if value in (r['LookupCode'], r['Meaning'])]
            if len(matches) != 1:
                raise ValueError(f'EVT-POLICY: unknown or ambiguous {label}')
            value = matches[0]['LookupCode']
        elif kind == 'integer':
            if isinstance(value, bool) or not str(value).isdigit():
                raise ValueError(f'EVT-POLICY: {label} requires a nonnegative whole number')
            value = str(int(value))
        elif kind == 'url':
            url = urlsplit(str(value))
            if url.scheme != 'https' or not url.hostname or url.username or url.password:
                raise ValueError(f'EVT-POLICY: {label} requires an HTTPS URL without credentials')
        if not isinstance(value, str) or any(c in value for c in '|\r\n\x00'):
            raise ValueError(f'EVT-POLICY: {label} cannot be represented by the registered scalar contract')
        result[attr] = value
    if sheet == 'Events':
        if 'eventWaitlistMaximum' in result and not all(result.get(k) == 'Y' for k in
                ('eventWaitlistEnabled', 'eventWaitlistMaximumEnabled')):
            raise ValueError('EVT-POLICY: waitlist maximum requires waitlisting and limit enabled')
        if result.get('eventWaitlistMaximumEnabled') == 'Y' and (
                result.get('eventWaitlistEnabled') != 'Y' or 'eventWaitlistMaximum' not in result):
            raise ValueError('EVT-POLICY: enabled waitlist limit requires waitlisting and maximum')
    else:
        if ('minimumAttendance' in result) != ('minimumAttendanceUOM' in result):
            raise ValueError('EVT-POLICY: attendance threshold and unit must be supplied together')
    return result
