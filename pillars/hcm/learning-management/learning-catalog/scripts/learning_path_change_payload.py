"""Learning Path Changes -> sparse child Data Loader rows; no live execution."""
from pathlib import Path
import hashlib
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
from change_mapping import bind, columns, identifier, result, text
from catalog_component_contract import assess, component_path
from learning_path_activity_resolver import TYPE_CODES, selection_type

SECTION_OPTIONS = {'activitySectionDisplayOrder', 'activitySectionCompletionRule',
                   'activitySectionCompletionRequirement', 'activitySectionCompletionAccessRequirement',
                   'isVisibleInSelfService', 'activitySectionDisplayPredecessorNumber',
                   'activitySectionCompletionAccessPredecessorNumber'}
ACTIVITY_OPTIONS = {'activityDisplayOrder', 'activityCompletionRequirement',
                    'activityCompletionAccessRequirement', 'activityDisplayPredecessorNumber',
                    'activityCompletionAccessPredecessorNumber'}
REQUIRED = {'activitySections': {'activitySectionDisplayOrder', 'activitySectionCompletionRule',
                               'activitySectionCompletionRequirement', 'activitySectionCompletionAccessRequirement'},
            'activities': {'activityDisplayOrder', 'activityCompletionRequirement', 'activityCompletionAccessRequirement'}}


def _options(resolved, component):
    options = resolved.get('options', {})
    allowed = SECTION_OPTIONS if component == 'activitySections' else ACTIVITY_OPTIONS
    if not isinstance(options, dict) or set(options) - allowed or not REQUIRED[component].issubset(options):
        raise ValueError('Collect explicit order/completion/access choices before preparing ' + component)
    for key, value in options.items(): text(value, key)
    order = 'activitySectionDisplayOrder' if component == 'activitySections' else 'activityDisplayOrder'
    identifier(options[order], order)
    return dict(options)


def _validate(schema, registration, describe, component, operation, row, business):
    path = 'learningPaths/activitySections' + ('/activities' if component == 'activities' else '')
    if component_path(schema, component) != path:
        raise ValueError('Incorrect registered component ancestry.')
    columns(schema, component, row, operation)
    nested_new = component == 'activities' and operation == 'POST' and 'PathSectionImportKey' in row and 'learningItemNumber' not in row
    route = '/learningPaths/<learningItemNumber>/child/activitySections'
    if component == 'activities': route += '/<activitySectionNumber>/child/activities'
    if operation == 'DELETE': route += '/<activitySectionNumber>'
    reg = registration.get(component, {}).get(operation, {})
    if (reg.get('url') != route or not reg.get('source_ref')
            or (not nested_new and not set(re.findall(r'<([^<>]+)>', route)).issubset(schema.sections_by_discriminator[component].attribute_names))):
        raise ValueError('Validate the published child operation URL for this exact ancestry.')
    if 'PathSectionImportKey' in row:
        key_role = 'ObjectUserKeys' if component == 'activitySections' else 'ParentUserKeys'
        if ('PathSectionImportKey' not in reg.get(key_role, [])
                or 'PathSectionImportKey' not in reg.get('excluded_payload', [])):
            raise ValueError('Verify generated-section import-key correlation and payload exclusion.')
    assessment = assess('manage-learning-paths', path, 'create' if operation == 'POST' else 'delete', business, describe, schema)
    if assessment['status'] != 'eligible_for_task_validation':
        raise ValueError('Unmapped or unsupported child payload: ' + str(assessment['errors']))


def prepare_changes(intake, evidence, schema, *, target, registration, describe):
    if schema.discriminator != 'learningPaths':
        raise ValueError('Use the learningPaths schema.')
    requests, resolutions = bind(intake, evidence, target)
    parents, new_sections = {}, {}
    for request in requests:
        v = request['values']; resolved = resolutions[str(request['row'])]
        parent = resolved.get('parent', {})
        number = text(parent.get('learningItemNumber'), 'Existing path number')
        identifier(parent.get('learningItemId'), 'Existing path ID')
        field = 'learningItemNumber' if v['Path Identifier Type'] == 'Learning Item Number' else 'learningItemId'
        if str(parent.get(field)) != v['Path Identifier'] or parent.get('learningItemType') != 'ORA_SPECIALIZATION':
            raise ValueError('Resolved path identity does not match the requested existing path.')
        parents[request['row']] = number
        if v['Action'] == 'Add Section':
            key = (number, v['Section Reference'])
            if key in new_sections: raise ValueError('Duplicate resolved new section key.')
            new_sections[key] = 'FSCR_' + hashlib.sha256((intake['source_sha256'] + str(request['row'])).encode()).hexdigest()[:24]
    output, seen, removed, used, orders, provenance = {}, set(), set(), set(), set(), []
    for request in requests:
        v = request['values']; resolved = resolutions[str(request['row'])]; number = parents[request['row']]
        operation = 'DELETE' if v['Action'] == 'Remove Section' else 'POST'
        component = 'activities' if v['Action'] == 'Add Activity' else 'activitySections'
        row = {'learningItemNumber': number, 'RestAction': operation}
        if v['Section Reference Type'] == 'New Section Key':
            section_key = new_sections.get((number, v['Section Reference']))
            if not section_key: raise ValueError('Activity does not identify a new section in this path.')
            row['PathSectionImportKey'] = section_key
        else:
            section = resolved.get('section', {})
            field = 'activitySectionId' if v['Section Reference Type'] == 'Section ID' else 'activitySectionNumber'
            if str(section.get(field)) != v['Section Reference'] or section.get('learningItemNumber') != number:
                raise ValueError('Section identity or parent binding differs from the requested section.')
            identifier(section.get('activitySectionId'), 'Section ID')
            section_key = text(section.get('activitySectionNumber'), 'Section number')
            row['activitySectionNumber'] = section_key
        if v['Action'] == 'Add Section':
            business = {'activitySectionTitle': text(v['Section Title'], 'Section title'), **_options(resolved, component)}
            identity = (number, 'section', section_key)
        elif v['Action'] == 'Add Activity':
            item = resolved.get('item', {})
            field = 'learningItemTitle' if v['Activity Reference Type'] == 'Title' else 'learningItemNumber'
            subtype = TYPE_CODES.get(v['Activity Type'])
            if subtype is None:
                raise ValueError('Unsupported activity type')
            if item.get(field) != v['Activity Reference'] or selection_type(item) != subtype:
                raise ValueError('Existing catalog item does not match the requested title/number and type.')
            business = {'elearnId': identifier(item.get('learningItemId'), 'Existing catalog item ID'),
                        'activitySubType': subtype, **_options(resolved, component)}
            identity = (number, 'item', business['elearnId'])
            used.add((number, section_key))
        else:
            business = {}
            row['effectiveOf'] = 'RangeMode=DELETE_CHANGES'
            identity = (number, 'remove', section_key)
            removed.add((number, section_key))
        if identity in seen: raise ValueError('Duplicate resolved change target.')
        seen.add(identity)
        if operation == 'POST':
            order = business['activitySectionDisplayOrder' if component == 'activitySections' else 'activityDisplayOrder']
            order_key = (number, component, '' if component == 'activitySections' else section_key, int(order))
            if order_key in orders: raise ValueError('Duplicate proposed sibling display order.')
            orders.add(order_key)
        if component == 'activities' and operation == 'POST':
            available = schema.sections_by_discriminator[component].attribute_names
            if 'activitySubType' not in available:
                business.pop('activitySubType')  # Exact item type was validated above; it is not a writable field on every pod.
            if 'PathSectionImportKey' in row and 'learningItemNumber' not in available:
                row.pop('learningItemNumber')  # New section supplies ancestry through registered import-key correlation.
        row.update(business)
        _validate(schema, registration, describe, component, operation, row, business)
        output.setdefault(component, []).append(row)
        provenance.append({"component": component, "loader_row": len(output[component]), "source_row": request["row"]})
    if removed & used: raise ValueError('Cannot add activities to a section being removed.')
    return result(output, required_path_checks=['complete_current_and_final_graph', 'last_section_and_predecessor_checks',
                  'activity_selector_eligibility', 'enabled_completion_and_access_values', 'learner_impact_and_cleanup',
                  'existing_sibling_order_conflicts', 'new_section_runtime_correlation'],
                  row_provenance=provenance)


def prepare_spreadsheet(path, evidence, schema, *, target, registration, describe):
    from learning_path_changes import read_changes
    return prepare_changes(read_changes(path), evidence, schema, target=target,
                           registration=registration, describe=describe)
