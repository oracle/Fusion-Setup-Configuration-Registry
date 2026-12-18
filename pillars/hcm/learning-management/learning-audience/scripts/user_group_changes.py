"""Map User Group Changes intake to child-only Data Loader rows after resolution.

No Fusion calls. Evidence is supplied by the declared identity/registration
workflow. Manager deletes are deferred to fresh single-removal preparation.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
from change_mapping import bind, columns, identifier, result, text
from user_group_registration import validate_criteria_registration
from user_group_validation import resolved_criterion, validate_report_name
from user_group_managers import plan_manager_update, removal_request
from person_resolution import normalize_reference, resolve_exact

KINDS = {'Person ID': 'person_id', 'Name': 'partial_name', 'Person Number': 'person_number',
         'Work Email': 'email', 'Username': 'username'}


def resolution_inputs(request, attachments=None):
    """Expand lists with the same parsing and attachment rules as creation."""
    from user_group_spreadsheet import _list_people, _filtered_names, participant_options
    from user_group_attachments import AttachmentRegistry
    v, row = request['values'], request['row']
    if v['Action'] == 'Remove' and v['Criterion ID']:
        return [{'criteriaId': identifier(v['Criterion ID'], 'Criterion ID')}]
    method = v.get('Selection Method') or 'Person'
    if method == 'Person':
        return [{'person': normalize_reference({'kind': KINDS[v['Person Identifier Type']], 'value': v['Person']})}]
    code = participant_options()['by_label'][method]['code']
    details = v['Details']
    if code == 'ORA_ANALYSIS':
        return [{'sourceType': code, 'reportName': validate_report_name(details)}]
    if code in {'ORA_HCM_LIST', 'ORA_LEARNING_RECORD_LIST'}:
        return [{'sourceType': code, 'filtered_list_name': name, 'rule_name': name}
                for name in _filtered_names(details, row)]
    kind = 'person_number' if code == 'ORA_PERSON_LIST' else 'email'
    if details.casefold().startswith('file:'):
        return AttachmentRegistry(attachments).people(details, kind, sheet_row=row, remaining=10000)
    return [{'person': p} for p in _list_people(details, kind, row, remaining=10000)]


def _criterion(item, resolved, role, target=None):
    if resolved.get('input') != item:
        raise ValueError('Resolution must match each expanded reference exactly.')
    if 'person' in item:
        person = resolved.get('person', {})
        ref = item['person']
        if ref['kind'] == 'partial_name':
            if resolved.get('selected_person_id') != str(person.get('PersonId')) or resolved.get('id_verified') is not True:
                raise ValueError('Name resolution requires candidate selection and fresh ID verification.')
        else:
            resolve_exact(ref, [person], complete=True)
        return resolved_criterion(person, role=role)
    if item['sourceType'] == 'ORA_ANALYSIS':
        return {'sourceType': 'ORA_ANALYSIS', 'reportName': item['reportName'], 'RestAction': 'POST'}
    if role != 'participantCriteria':
        raise ValueError('Filtered lists are supported only for participants.')
    from filtered_list_lookup import prepare_criterion
    return prepare_criterion(item, resolved, target=target)



def _registration(schema, registration, role, operation):
    evidence = registration.get(role, {}).get(operation, {})
    validate_criteria_registration(schema, role=role, operation=operation,
                                   url=evidence.get('url'), excluded_payload=evidence.get('excluded_payload', []))


def prepare_changes(intake, evidence, schema, *, target, registration, attachments=None):
    if schema.discriminator != 'learningOrganizations':
        raise ValueError('Use the learningOrganizations schema.')
    requests, resolved_rows = bind(intake, evidence, target)
    output, seen, manager_groups, deferred, provenance = {}, set(), {}, [], []
    for request in requests:
        v = request['values']; resolved = resolved_rows[str(request['row'])]
        parent = resolved.get('parent', {})
        key = text(parent.get('learningOrganizationItemKey'), 'Returned parent key')
        field = 'learningOrganizationId' if v['Group Identifier Type'] == 'Group ID' else 'learningOrganizationNumber'
        if str(parent.get(field)) != v['Group Identifier']:
            raise ValueError('Resolved parent differs from the requested group.')
        identifier(parent.get('learningOrganizationId'), 'Group ID')
        role = 'managerCriteria' if v['Role'] == 'Manager' else 'participantCriteria'
        snapshot = resolved.get('snapshot', {})
        if (snapshot.get('target') != target or snapshot.get('group_key') != key
                or snapshot.get('complete') is not True or not snapshot.get('source_ref') or not snapshot.get('checked_at')
                or not isinstance(snapshot.get('items'), list)):
            raise ValueError('Require complete role-specific current criteria readback.')
        if snapshot.get('role') != role:
            raise ValueError('Criteria snapshot is for a different role.')
        operation = 'POST' if v['Action'] == 'Add' else 'DELETE'
        _registration(schema, registration, role, operation)
        inputs = resolution_inputs(request, attachments)
        resolutions = resolved.get('references', [])
        if len(resolutions) != len(inputs):
            raise ValueError('Resolve every expanded reference, without omissions.')
        if role == 'managerCriteria':
            group = manager_groups.setdefault(key, {'snapshot': snapshot, 'add': [], 'remove': []})
            if group['snapshot'] != snapshot:
                raise ValueError('Manager rows must share the same complete baseline.')
        for entry, (item, resolution) in enumerate(zip(inputs, resolutions), 1):
            if 'criteriaId' in item:
                if resolution.get('input') != item:
                    raise ValueError('Criterion resolution differs from input.')
                matches = [c for c in snapshot['items'] if str(c.get('criteriaId')) == item['criteriaId']]
            else:
                values = _criterion(item, resolution, role, target)
                matches = [c for c in snapshot['items'] if c.get('sourceType') == values['sourceType']
                           and (c.get('reportName') == values.get('reportName') if values['sourceType'] == 'ORA_ANALYSIS'
                                else str(c.get('sourceId')) == values['sourceId'])]
            if operation == 'DELETE':
                if len(matches) != 1:
                    raise ValueError('Removal must resolve one existing criterion in the selected group and role.')
                criteria_id = identifier(matches[0].get('criteriaId'), 'criteriaId')
                values = {'criteriaId': criteria_id, 'RestAction': 'DELETE'}
                identity = (key, role, 'criterion', criteria_id)
            else:
                if matches:
                    raise ValueError('Criterion already exists; do not add a duplicate.')
                identity = (key, role, values['sourceType'], values.get('sourceId', values.get('reportName')))
            if identity in seen:
                raise ValueError('Duplicate resolved change target.')
            seen.add(identity)
            values = {'learningOrganizationItemKey': key, **values}
            columns(schema, role, values, operation)
            if role == 'managerCriteria':
                group['add' if operation == 'POST' else 'remove'].append(values.get('sourceId', values.get('criteriaId')))
            if role == 'managerCriteria' and operation == 'DELETE':
                deferred.append({'source_row': request['row'], 'group_key': key, 'criteriaId': values['criteriaId']})
            else:
                output.setdefault(role, []).append(values)
                provenance.append({'component': role, 'loader_row': len(output[role]),
                                   'source_row': request['row'], 'entry': entry})
    plans = {key: plan_manager_update(g['snapshot'], target=target, group_key=key,
                                     add_person_ids=g['add'], remove_criteria_ids=g['remove'])
             for key, g in manager_groups.items()}
    return result(output, deferred_manager_removals=deferred, manager_plans=plans, row_provenance=provenance,
                  execution_order='add_verify_then_remove_one_at_a_time')


def prepare_manager_removal(plan, snapshot, criteria_id, schema, registration):
    candidate = removal_request(plan, snapshot, criteria_id)
    if candidate['status'] == 'already_absent':
        return result({}, status_detail='already_absent')
    _registration(schema, registration, 'managerCriteria', 'DELETE')
    values = candidate['candidate_row']
    columns(schema, 'managerCriteria', values, 'DELETE')
    return result({'managerCriteria': [values]}, execution_order='single_removal_then_readback')


def prepare_spreadsheet(path, evidence, schema, *, target, registration, attachments=None):
    from user_group_spreadsheet import parse_spreadsheet
    return prepare_changes(parse_spreadsheet(path, attachments=attachments), evidence, schema,
                           target=target, registration=registration, attachments=attachments)
