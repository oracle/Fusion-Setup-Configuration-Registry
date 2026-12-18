"""Business update proposals for exact existing SPL numbers; no external calls.

Identity resolution supplies the current parent to to_request. The standard
foundation, complete baseline, capture, approval and receipt checks remain owners.
"""
from copy import deepcopy

from catalog_access import fingerprint
from self_paced_business_input import header, effort, calendar_value
import self_paced_fields as fields
import self_paced_intake as intake

VERSION = 'spl.update-intake.v1'
BUSINESS = {'catalog_profile', 'author_reference', 'instructor_reference', 'effort_hours', 'effort_minutes',
            'catalog_visibility', 'visibility_overrides', 'course_number', 'course_title'}


def tabular(path, **options):
    from self_paced_business_input import tabular as read
    return read(path, intake.LABELS, intake.ALIASES, identity_headers=('Number',), **options)


def normalize(rows, source, *, context):
    from course_child_eligibility import number
    if (not isinstance(rows, list) or not rows or len(rows) > intake.MAX_ROWS
            or any(not isinstance(source.get(k), str) or not source[k] for k in ('reference', 'reader', 'digest'))):
        raise ValueError('SPL-UPDATE-INTAKE: bounded rows and attributable source required')
    result = {'version': VERSION, 'revision': 1, 'context': deepcopy(context),
              'source': deepcopy(source), 'rows': [], 'authorization': 'proposal only'}
    seen = set()
    for index, raw in enumerate(rows, 1):
        values, provenance, seen_fields = {}, {}, set()
        for key, value in raw.items():
            if key.startswith('_source_'):
                provenance[key] = deepcopy(value); continue
            label = header(key, intake.LABELS, intake.ALIASES)
            field = intake.LABELS.get(label, label)
            if field in seen_fields:
                raise ValueError('SPL-UPDATE-INTAKE: duplicate business aliases')
            seen_fields.add(field)
            # A returned business template can retain empty create-only
            # columns. Only known blank columns are omitted; unknown headers
            # and populated content/lifecycle changes remain explicit errors.
            if value == '' and label in intake.LABELS:
                continue
            if field == 'row_ref':
                if not isinstance(value, str) or not value.strip():
                    raise ValueError('SPL-UPDATE-INTAKE: nonblank row reference required')
                provenance['row_reference'] = value
                continue
            if field not in fields.FIELDS | BUSINESS | {'learningItemNumber'}:
                raise ValueError('SPL-UPDATE-INTAKE: unknown, duplicate or create-only field: ' + str(key))
            if value != '':
                values[field] = calendar_value(value) if field in fields.DATES else deepcopy(value)
        num = number(values.pop('learningItemNumber', None))
        if num in seen:
            raise ValueError('SPL-UPDATE-INTAKE: duplicate item number; combine its changes in one row')
        seen.add(num)
        if 'effort_hours' in values or 'effort_minutes' in values:
            seconds = effort(values.pop('effort_hours', None), values.pop('effort_minutes', None))
            if 'learningItemExpectedEffortInSeconds' in values and str(values['learningItemExpectedEffortInSeconds']) != seconds:
                raise ValueError('SPL-UPDATE-INTAKE: conflicting effort units')
            values['learningItemExpectedEffortInSeconds'] = seconds
        from self_paced_visibility import visibility, overrides
        if 'catalog_visibility' in values:
            code = visibility(values.pop('catalog_visibility'))
            if 'learningItemVisibility' in values and values['learningItemVisibility'] != code:
                raise ValueError('SPL-UPDATE-INTAKE: conflicting visibility choices')
            values['learningItemVisibility'] = code
        if 'visibility_overrides' in values:
            for field, value in overrides(values.pop('visibility_overrides')).items():
                if field in values and values[field] != value:
                    raise ValueError('SPL-UPDATE-INTAKE: conflicting visibility overrides')
                values[field] = value
        course = {key: values.pop('course_' + key) for key in ('number', 'title') if 'course_' + key in values}
        if course:
            from self_paced_course_handoff import course_intent
            course_intent({'relationships': {'course': course}})
        if not values:
            raise ValueError('SPL-UPDATE-INTAKE: explicit changes required for ' + num)
        for field, value in values.items():
            if field in fields.FIELDS:
                fields.scalar(field, value)
            elif not isinstance(value, str) or not value.strip():
                raise ValueError('SPL-UPDATE-INTAKE: nonblank business reference required')
        result['rows'].append({'row_ref': 'update-' + num, 'number': num, 'changes': values,
                               'source_row': index, 'provenance': provenance})
        if course:
            result['rows'][-1]['relationships'] = {'course': course}
    result['fingerprint'] = fingerprint(result)
    return result


def to_request(proposal, row_ref, parent):
    if (proposal.get('version') != VERSION
            or proposal.get('fingerprint') != fingerprint({k:v for k,v in proposal.items() if k != 'fingerprint'})):
        raise ValueError('SPL-PROPOSAL: update proposal changed')
    rows = [r for r in proposal['rows'] if r['row_ref'] == row_ref]
    if len(rows) != 1 or parent.get('learningItemNumber') != rows[0]['number']:
        raise ValueError('SPL-PROPOSAL: exact existing-item identity required')
    from course_child_eligibility import item_id, number
    row = rows[0]
    inputs = {'learningItemNumber': row['number'], **{k:deepcopy(v) for k,v in row['changes'].items() if k in fields.FIELDS}}
    result = {**deepcopy(proposal['context']), 'task': 'manage-self-paced-learning', 'operation': 'update',
        'execution_route': 'data_loader', 'row_id': row_ref + '-r' + str(proposal['revision']),
        'object_key': row['number'], 'object_id': item_id(parent.get('learningItemId')),
        'cap_number': number(parent.get('learningItemCatalogProfileNumber')), 'inputs': inputs,
        'scope': {'content_readiness': True, 'cap_reference': True},
        'proposal_binding': {'revision': proposal['revision'], 'fingerprint': proposal['fingerprint'], 'row_ref': row_ref}}
    if row.get('relationships'):
        result['relationships'] = deepcopy(row['relationships'])
    if 'catalog_profile' in row['changes']:
        result['cap_name'] = row['changes']['catalog_profile']
    from self_paced_business_references import CODES
    result['reference_intents'] = {k:deepcopy(v) for k,v in inputs.items()
        if k in CODES | {fields.LANGUAGES}}
    if fields.LANGUAGES in result['reference_intents']:
        inputs.pop(fields.LANGUAGES)
    people = {role: row['changes'][role + '_reference'] for role in ('author', 'instructor') if role + '_reference' in row['changes']}
    if people:
        result['person_intents'] = people
    if result['reference_intents'] or people:
        result['intake_reference_version'] = 1
    else:
        result.pop('reference_intents')
    result['proposal_binding']['business_fingerprint'] = fingerprint(result)
    return result


def validate_request(proposal, request):
    parent = {'learningItemNumber': request.get('object_key'), 'learningItemId': request.get('object_id'),
              'learningItemCatalogProfileNumber': request.get('cap_number')}
    expected = to_request(proposal, request.get('proposal_binding', {}).get('row_ref'), parent)
    # A name-only CAP is resolved by the CAP owner before evidence binding.
    resolved = set()
    if request.get('reference_resolution'):
        from self_paced_references import validate_resolution
        resolved = set(validate_resolution(request)['selections'].get('business', {})) | {fields.LANGUAGES}
    for key, value in expected.items():
        if key == 'inputs':
            if any(request['inputs'].get(k) != v for k,v in value.items() if k not in resolved):
                raise ValueError('SPL-PROPOSAL: accepted update values changed')
        elif request.get(key) != value:
            raise ValueError('SPL-PROPOSAL: accepted update selection changed')
    if request.get('relationships') != expected.get('relationships'):
        raise ValueError('SPL-PROPOSAL: unexplained Course relationship changed')
    technical = resolved | ({'learningItemCatalogProfileNumber'} if 'cap_name' in expected else set())
    if set(request['inputs']) - set(expected['inputs']) - technical:
        raise ValueError('SPL-PROPOSAL: unexplained update fields added')
    return True
