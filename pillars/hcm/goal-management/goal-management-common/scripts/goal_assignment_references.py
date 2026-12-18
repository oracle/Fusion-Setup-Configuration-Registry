"""Conditional authenticated-assignment enrichment for Goal Management reads.

Uses only a trusted ReferenceReader and current metadata. Returned person and
assignment data are runtime context; never durable project evidence or defaults.
"""
from copy import deepcopy
import importlib.util
from urllib.parse import urlencode

from library_goal_references import AREA, ReferenceResolutionError, positive_id, _active, _attributes

_spec = importlib.util.spec_from_file_location('gm_assignment_runtime', AREA / 'goal-plan/goal-plans/scripts/goal_plan_runtime.py')
_runtime = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_runtime)

ASSIGNMENT_FIELDS = {
    'BusinessUnitId': ('BusinessUnitId', None, None),
    'DepartmentId': ('DepartmentId', 'departmentsLov', 'OrganizationId'),
    'JobId': ('JobId', 'jobsLov', 'JobId'),
    'PositionId': ('PositionId', 'positionsLov', 'PositionId'),
    'JobFamilyId': ('JobId', 'jobsLov', 'JobId'),
    'LegalEmployerId': ('LegalEmployerId', 'legalEntitiesLov', 'LegalEntityId'),
}


def resolve_assignment_context(reader, fields):
    if not fields or set(fields) - ASSIGNMENT_FIELDS.keys():
        raise ReferenceResolutionError('ASSIGNMENT_REFERENCE_FIELDS_INVALID')
    path, metadata = reader.describe('workerAssignmentsLOV')
    if not any(f.get('name') == 'findMyAssignments' for f in metadata.get('collection', {}).get('finders', [])):
        raise ReferenceResolutionError('AUTHENTICATED_ASSIGNMENT_FINDER_REQUIRED')
    rows = reader.pages(path, {'finder': 'findMyAssignments'})
    rows = [r for r in rows if _active(r, reader.today)]
    caller = _runtime.resolve_active_primary_admin({'items': rows, 'hasMore': False})
    person, assignment = positive_id(caller['PersonId']), positive_id(caller['AssignmentId'])
    path, metadata = reader.describe('employmentAssignments')
    attrs = _attributes(metadata)
    if not {'PersonId', 'AssignmentId'} <= attrs.keys() or any(not attrs[k].get('queryable') for k in ('PersonId', 'AssignmentId')):
        raise ReferenceResolutionError('ASSIGNMENT_IDENTITY_METADATA_REQUIRED')
    selected_fields = {'PersonId', 'AssignmentId', 'BusinessUnitId'}
    for field in fields:
        parent, child, child_id = ASSIGNMENT_FIELDS[field]
        if parent not in attrs:
            raise ReferenceResolutionError('ASSIGNMENT_SELECTED_REFERENCE_REQUIRED: ' + field)
        selected_fields.add(parent)
        if child: selected_fields.add(child)
    assignments = reader.pages(path, {'fields': ','.join(sorted(selected_fields)),
        'q': f'AssignmentId={assignment} and PersonId={person}'})
    assignments = [r for r in assignments if _active(r, reader.today)]
    if len(assignments) != 1 or str(assignments[0].get('PersonId')) != str(person) or str(assignments[0].get('AssignmentId')) != str(assignment):
        raise ReferenceResolutionError('ASSIGNMENT_IDENTITY_MISMATCH')
    row = assignments[0]
    values = {}
    for field in fields:
        parent, child, child_id = ASSIGNMENT_FIELDS[field]
        value = positive_id(row.get(parent))
        if child:
            collection = row.get(child)
            if not isinstance(collection, dict) or collection.get('hasMore') is not False:
                raise ReferenceResolutionError('ASSIGNMENT_CHILD_INCOMPLETE: ' + field)
            options = collection.get('items')
            if not isinstance(options, list):
                raise ReferenceResolutionError('ASSIGNMENT_CHILD_INVALID: ' + field)
            # A LOV item is a choice until its ID matches the parent selected FK.
            matches = [r for r in options if str(r.get(child_id)) == str(value) and _active(r, reader.today)]
            if len(matches) != 1:
                raise ReferenceResolutionError('ASSIGNMENT_SELECTED_REFERENCE_UNRESOLVED: ' + field)
            if field == 'JobFamilyId':
                value = positive_id(matches[0].get('JobFamilyId'))
            if field == 'LegalEmployerId':
                # An entity ID alone is not proof that the entity is a legal employer.
                resolved, _ = reader.field(field, value, variant='PERFORMANCE', location=field)
                if resolved != value: raise ReferenceResolutionError('ASSIGNMENT_LEGAL_EMPLOYER_MISMATCH')
        values[field] = value
    return {'PersonId': person, 'AssignmentId': assignment, 'values': values}


def apply_assignment_scopes(rows, selections, reader):
    """selections maps row indexes to explicitly requested assignment fields."""
    if not isinstance(selections, dict):
        raise ReferenceResolutionError('ASSIGNMENT_SCOPE_SELECTION_INVALID')
    result = deepcopy(rows)
    fields = set()
    for index, selected in selections.items():
        if not str(index).isdigit() or int(index) >= len(rows) or not isinstance(selected, list):
            raise ReferenceResolutionError('ASSIGNMENT_SCOPE_SELECTION_INVALID')
        if any(field in result[int(index)] or field[:-2] + 'Name' in result[int(index)] for field in selected):
            raise ReferenceResolutionError('EXPLICIT_SCOPE_CONFLICTS_WITH_ASSIGNMENT')
        fields.update(selected)
    if not fields: return result
    context = resolve_assignment_context(reader, sorted(fields))
    for index, selected in selections.items():
        row = result[int(index)]
        for field in selected:
            if field in row or field[:-2] + 'Name' in row:
                raise ReferenceResolutionError('EXPLICIT_SCOPE_CONFLICTS_WITH_ASSIGNMENT: ' + field)
            row[field] = context['values'][field]
    return result
