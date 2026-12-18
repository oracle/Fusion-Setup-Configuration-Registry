"""Read-only Event attendance dropdowns; never use the full status lookup as a fallback.

UI source: EditLearningEvent/data-description.json, revision
22c257ac05b7cc49a3819f5e8fb2ed58bd30ed7f, lines 608-656.
See manage-events/references/attendance-dropdowns.md for provenance limits.
"""
from copy import deepcopy
from community_create_resolver import VERSION, attributes, resource

from event_live_values import (ATTENDANCE_LOOKUP as LOOKUP, ATTENDANCE_ROOT as ROOT,
                               ATTENDANCE_FINDER as FINDER, attendance_status_choices as status_choices)

FIELDS = {
    'learnerNotAttendStatus': "Didn't Join",
    'learnerNoMinimumAttendanceStatus': "Didn't Meet Minimum Attendance",
}



def discover(reads, fields=None):
    """Return field-labelled dialogue choices from fresh metadata and owner reads."""
    selected = list(FIELDS) if fields is None else list(fields)
    if not selected or len(set(selected)) != len(selected) or any(f not in FIELDS for f in selected):
        raise ValueError('EVT-ATTENDANCE-CHOICES: select supported attendance outcome fields')
    event = resource(reads.get(f'/hcmRestApi/resources/{VERSION}/learningEvents/describe'), 'learningEvents')
    meta = attributes(event.get('children', {}).get('activities', {}))
    for field in selected:
        attr = meta.get(field, {}); lov = attr.get('lov', {})
        if (attr.get('updatable') is not True or lov.get('childRef') != 'ActivityStatusLookupLOVVA'
                or {'source': 'LookupCode', 'target': field} not in lov.get('attributeMap', [])
                or lov.get('displayAttributes') != ['Meaning']):
            raise ValueError('EVT-ATTENDANCE-CHOICES: changed field binding: ' + field)
    choices = status_choices(reads)
    return {'source': 'event_attendance_choices.discover', 'lookup_type': LOOKUP,
            'context': "learningItemCategory=='ORA_EVENT'", 'finder': FINDER,
            'fields': {field: {'label': FIELDS[field], 'optional': meta[field].get('mandatory') is not True,
                               'choices': deepcopy(choices)} for field in selected},
            'execution_authorized': False}
