"""Existing-Event intent preparation; never authorizes or submits a mutation."""
from copy import deepcopy

from catalog_access import fingerprint
from event_definition import definition, require
from event_owner_reads import read_event

SOURCE = 'event-update-plan-v1'


def baseline(parent, activities):
    def clean(row):
        return {k: deepcopy(v) for k, v in row.items() if k not in ('links', '@context')}
    return {'event': clean(parent), 'activities': sorted(
        [clean(row) for row in activities], key=lambda row: str(row.get('activityNumber')))}


def normalize(edits):
    """Keep is omission; Set is explicit. No null transport is qualified yet."""
    from event_update_contract import FIELDS, changes
    require(isinstance(edits, list), 'Update edits must be a list')
    delta, seen = {}, set()
    for edit in edits:
        require(isinstance(edit, dict) and set(edit) <= {'field', 'action', 'value'},
                'Expected field, action and optional value')
        field, action = edit.get('field'), edit.get('action')
        require(isinstance(field, str) and field in FIELDS and field not in seen,
                'Unknown or duplicate update field')
        seen.add(field)
        require(action in ('Keep', 'Set', 'Clear'), 'Choose Keep, Set or Clear')
        if action == 'Clear':
            raise ValueError('EVT-UPDATE: Clear requires individually qualified Data Loader null transport: ' + field)
        if action == 'Keep':
            require(edit.get('value') in (None, ''), 'Keep cannot carry a replacement value')
        else:
            delta[field] = edit.get('value')
    return changes({'inputs': {'changes': delta}}) if delta else {}


def build(parent, activities, delta, *, dependent_intents=None):
    """Retain full saved state, sidecar intents and an exact expected graph."""
    saved = baseline(parent, activities)
    return {'contract': SOURCE, 'baseline': saved, 'baseline_fingerprint': fingerprint(saved),
            'event_number': parent.get('learningItemNumber'), 'event_id': parent.get('learningItemId'),
            'changes': deepcopy(delta), 'affected_resources': ['learningEvents'] if delta else [],
            'phases': [{'kind': 'parent-patch', 'status': 'requires-owner-validation',
                        'fields': sorted(delta)}] if delta else [],
            'dependent_intents': deepcopy(dependent_intents or {}),
            'expected_parent': {**deepcopy(saved['event']), **deepcopy(delta)},
            'expected_activities': deepcopy(saved['activities']),
            'approval': 'required through retained Core session; this plan grants none'}


def prepare_request(context, reads, number, edits):
    from event_update_contract import changes
    require(context.get('task') == 'manage-events', 'Events task context required')
    require(context.get('environment') == reads.environment
            and context.get('host', '').rstrip('/') == reads.host.rstrip('/'), 'Update target changed')
    require(context.get('runbook_ref') == reads.runbook_ref, 'Update Run Book changed')
    parent, activities = read_event(reads, number)
    result = deepcopy(context)
    delta = normalize(edits)
    require(delta, 'No changes requested')
    result.update(operation='update', object_key=number, object_id=str(parent['learningItemId']),
                  cap_number=parent.get('learningItemCatalogProfileNumber'))
    for key in ('phase', 'cap_intent', 'cap_name', 'artifact_sha256', 'preflight_envelope',
                'previewId', 'approval', 'approval_binding', 'approval_receipt', 'execution_authorization'):
        result.pop(key, None)
    # Rebuild operation scope; do not inherit creation aliases or child flags.
    result['inputs'] = {'changes': delta, 'event': definition(parent, activities, delta)}
    result['scope'] = {'new_children': False, 'other_references': False,
                       'unified_listing': context.get('scope', {}).get('unified_listing', False),
                       'private_audience': parent.get('learningItemVisibility') == 'PRIVATE'}
    changes(result)
    sidecars = {k: result[k] for k in ('audiences', 'audience_selections', 'audience_intent',
                'audience_receipts', 'delivery_intent',
                'media_intent', 'media_receipts', 'materials_intent', 'materials_receipts',
                'material_receipts', 'notifications_intent') if k in result}
    result['update_plan'] = build(parent, activities, delta, dependent_intents=sidecars)
    return result


def prepare_generation(context, reads, number, fields):
    from event_generation import request
    require(context.get('task') == 'manage-events'
            and context.get('environment') == reads.environment
            and context.get('host', '').rstrip('/') == reads.host.rstrip('/')
            and context.get('runbook_ref') == reads.runbook_ref, 'Generation target or Run Book changed')
    parent, activities = read_event(reads, number)
    state = deepcopy(context)
    state.setdefault('inputs', {})['event'] = deepcopy(parent)
    state['generation_binding'] = {k: context.get(k) for k in
                                  ('environment', 'host', 'principal', 'runbook_ref')}
    state['generation_binding'].update(event_number=number, event_id=str(parent['learningItemId']),
                                       baseline_fingerprint=fingerprint(baseline(parent, activities)))
    state.pop('event_details', None)
    return request(state, fields)


def apply_reviewed_generation(context, state, reads):
    from event_generation import FIELDS
    job, bound = state.get('event_generation', {}), state.get('generation_binding', {})
    require(job.get('phase') == 'accepted' and job.get('accepted'), 'Explicitly reviewed AI text required')
    require(all(bound.get(k) == context.get(k) for k in
                ('environment', 'host', 'principal', 'runbook_ref')), 'Generation target or principal changed')
    parent, activities = read_event(reads, bound.get('event_number'))
    require(str(parent.get('learningItemId')) == bound.get('event_id')
            and fingerprint(baseline(parent, activities)) == bound.get('baseline_fingerprint'),
            'Saved Event changed after generation; regenerate or review against the new baseline')
    edits = []
    for label, value in job['accepted'].items():
        require(label in FIELDS and state.get('event_details', {}).get(label) == value,
                'Reviewed generation differs from accepted text')
        edits.append({'field': FIELDS[label][0], 'action': 'Set', 'value': value})
    result = prepare_request(context, reads, bound['event_number'], edits)
    # prepare_request reads again: reject a change between the two reads too.
    require(result['update_plan']['baseline_fingerprint'] == bound['baseline_fingerprint'],
            'Saved Event changed while preparing generated update')
    result['update_generation_receipt'] = deepcopy({'binding': bound, 'job': job})
    return result


def template_spec(rows=100):
    from event_update_contract import FIELDS
    require(type(rows) is int and 1 <= rows <= 5000, 'Template rows must be between 1 and 5000')
    def field(name, requirement, guidance, choices=()):
        return dict(name=name, requirement=requirement, guidance=guidance, choices=list(choices))
    choices = sorted(FIELDS - {'learningItemDescription'})
    selector = field('Field', 'Required', 'Registered business attribute; owner validation remains mandatory.')
    selector['listFormula'] = 'INDIRECT("\'Update Fields\'!$A$4:$A$' + str(3 + len(choices)) + '")'
    return {'title': 'Existing Event updates', 'rows': rows, 'sheets': [{'title': 'Updates', 'fields': [
        field('Event Number', 'Required', 'Exact existing Event number; never creates an Event.'),
        selector,
        field('Action', 'Required', 'Keep preserves; Set requires a value. Clear is blocked pending transport qualification.', ['Keep', 'Set']),
        field('Value', 'Dependent', 'Required for Set. Exact reference/lookup codes; blank is never Clear.')]},
        {'title': 'Update Fields', 'fields': [field('Field', 'Optional', 'Reference list only; changes remain owner validated.')],
         'values': [[name] for name in choices]}],
        'instructions': [['Workflow', 'One row per field. Return for fresh baseline validation and Core approval.'],
                         ['Clear', 'Not enabled: null/empty transport must be qualified per field.'],
                         ['Compatibility', 'This opt-in update workbook does not replace creation workbooks.']]}


def read_template(path):
    from pathlib import Path
    from community_create_handoff import shared
    reader = shared('event_update_intake_reader', 'core/data-loader/scripts/xlsx_sample_workbook.py')
    book = reader._read_workbook(Path(path))
    require(set(book.sheetnames) == {'Updates', 'Update Fields', 'Instructions'},
            'Expected Updates, Update Fields and Instructions sheets')
    rows = book.sheet('Updates').rows
    require(rows and tuple(rows[0]) == ('Event Number', 'Field', 'Action', 'Value'), 'Update headers changed')
    fields = template_spec(1)['sheets'][0]['fields']
    require(len(rows) >= 3 and tuple(rows[1]) == tuple(f['requirement'] for f in fields)
            and tuple(rows[2]) == tuple(f['guidance'] for f in fields),
            'Update requirement/guidance rows changed; do not remove them or shift input rows')
    groups = {}
    for row in rows[3:]:
        if not any(v not in (None, '') for v in row):
            continue
        require(len(row) <= 4, 'Unexpected update columns')
        values = list(row) + [None] * (4 - len(row))
        number, field, action, value = values
        require(isinstance(number, str) and number.strip(), 'Exact Event number required')
        groups.setdefault(number, []).append({'field': field, 'action': action, 'value': value})
    # Validate the entire batch before preparing any request.
    for edits in groups.values():
        normalize(edits)
    return groups
