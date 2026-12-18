"""Informational business summary of a validated capture; no approval or I/O."""
import html
import re

from goal_object_references import CHILDREN, LOCAL


LABELS = {
    'GoalName': 'Goal', 'GoalExternalId': 'External ID', 'GoalPlanName': 'Goal plan',
    'GoalPlanExternalId': 'Plan External ID', 'ReviewPeriodName': 'Review period',
    'StartDate': 'Start date', 'EndDate': 'End date',
    'TargetCompletionDate': 'Target completion date', 'StatusCode': 'Status',
    'GoalPlanActiveCode': 'Plan status', 'PriorityCode': 'Priority',
    'TypeCode': 'Goal type', 'Visible': 'Visibility', 'AvailableTo': 'Availability',
    'DepartmentId': 'Department', 'DepartmentName': 'Department',
    'BusinessUnitId': 'Business unit', 'BusinessUnitName': 'Business unit',
    'JobId': 'Job', 'JobName': 'Job', 'LegalEntityId': 'Legal employer',
    'LegalEntityName': 'Legal employer', 'LocationId': 'Location',
    'LocationName': 'Location', 'GoalPlanTypeCode': 'Plan type',
    'ReviewPeriodId': 'Review period', 'GoalPlanId': 'Goal plan',
    'ReferenceContentItemId': 'Source library goal',
    'EligibilityProfileId': 'Eligibility profile', 'EligibilityProfileName': 'Eligibility profile',
    'DocumentTypeId': 'Document type', 'RequiredFlag': 'Required',
    'AllowKeyAttrUpdateFlag': 'Employee can edit goal definition',
    'CascadingLevel': 'Assignment scope', 'PrimaryGoalPlanFlag': 'Primary plan',
    'PrivateFlag': 'Private', 'Weighting': 'Weight', 'Weight': 'Weight',
    'Description': 'Description', 'GoalSourceCode': 'Goal source',
    'GoalVersionTypeCode': 'Goal version', 'PerfCategoryCode': 'Performance category',
    'DevCategoryCode': 'Development category', 'GoalSubTypeCode': 'Goal subtype',
}
PERSON_FIELDS = {'PersonId', 'PersonNumber', 'AssignmentId', 'AssignmentNumber',
                 'AssignedByPersonId', 'AssignedByPersonNumber', 'ManagerId',
                 'ManagerAssignmentId', 'UserId', 'UserName', 'PersonName',
                 'EmployeeId', 'EmployeeNumber', 'WorkerId', 'WorkerNumber'}
TECHNICAL_FIELDS = {'object', 'RestAction', 'SourceSystemOwner', 'SourceSystemId', 'ContextName',
                    'ContentItemId', 'MassRequestId', 'GoalPlanGoalId', 'GoalPlanAssignmentId'}
OBJECTS = {'goal_plan': 'Goal plan', 'plan_goal': 'Plan goal/association',
           'review_period': 'Review period', 'included_worker': 'Employee inclusion',
           'excluded_worker': 'Employee exclusion', 'eligibility_profile': 'Eligibility association',
           'document_association': 'Document association', 'assignee': 'Plan assignment'}


def _cell(value):
    text = html.escape(str(value), quote=False).replace('\n', ' ').replace('\r', ' ')
    return re.sub(r'([\\|`*_[\]{}()])', r'\\\1', text)


def _personal(field):
    normalized = re.sub(r'[^a-z]', '', field.lower())
    return normalized in {name.lower() for name in PERSON_FIELDS}


def _value(field, value):
    if value is None or value == '':
        return 'Blank'
    if field in {'StatusCode', 'GoalPlanActiveCode'}:
        return {'I': 'Inactive', 'A': 'Active'}.get(value, str(value))
    if field == 'CascadingLevel':
        return LOCAL['CascadingLevel'].get(str(value), str(value))
    if field == 'PriorityCode':
        return str(value).capitalize()
    return str(value)


def _current_record(pre, row, obj):
    """Use only a matching identity from the owner's verified target state."""
    identities = {'goal_plan': ('GoalPlanId', 'GoalPlanExternalId'),
                  'review_period': ('ReviewPeriodId',),
                  'plan_goal': ('GoalId', 'GoalExternalId'),
                  'Library goal': ('GoalId', 'GoalExternalId')}.get(obj, ())
    state = pre.get('targetState', {})
    candidates = [state] + [value for value in state.values() if isinstance(value, dict)]
    # Never match a plan-goal to its plan merely through the parent foreign key.
    for key in identities:
        if row.get(key) is not None:
            matches = [item for item in candidates if item.get(key) is not None
                       and str(item[key]) == str(row[key])]
            if len(matches) == 1:
                return matches[0]
            return {}
    return {}


def build_business_summary(context):
    """Consume only context already accepted by validate_context.

    Reference meanings come from that capture's validated resolution evidence.
    Never reopen a source, infer a successful load, or expose raw preconditions.
    """
    pre = context['preconditions']
    stage = pre.get('nativeIdentityStage', {})
    capture = pre.get('referenceCapture') or pre.get('objectReferenceCapture') or {}
    current = {}
    if stage.get('operation') in {'repair', 'activate'}:
        operation = stage['operation']
        current = pre['repairRead' if operation == 'repair' else 'activationRead']['goal']
        rows = []
        for native in stage['capturedNativeRows']:
            proposed = {}
            if 'ItemText12' in native:
                proposed['GoalExternalId'] = native['ItemText12']
            if 'ItemText1' in native:
                proposed['StatusCode'] = native['ItemText1']
            rows.append(proposed)
        action = 'Finalize External ID' if operation == 'repair' else 'Activate library goal'
    else:
        rows = capture.get('canonicalRows')
        action = pre.get('taskOperation', {}).get('activity', 'Load business data')
    if not isinstance(rows, list) or not rows or not pre.get('environment'):
        raise ValueError('Captured business rows and environment required for load summary')
    entries = []
    objects = capture.get('objects', [])

    def collect(row, obj, path):
        if not isinstance(row, dict):
            raise ValueError('Captured business row must be an object')
        entries.append((row, obj, path))
        for field, child_type in CHILDREN.items():
            for index, child in enumerate(row.get(field, [])):
                collect(child, child_type, path + '.' + field + '[' + str(index) + ']')

    for index, row in enumerate(rows):
        collect(row, objects[index] if index < len(objects) else 'Library goal', str(index))
    lines = ['**Load summary: ' + _cell(action) + '**', '',
             'Environment: ' + _cell(pre['environment']),
             'Task: ' + _cell(context['task']['task_name']),
             'Business records/associations: ' + str(len(entries)), '']
    evidence = capture.get('resolution', {}).get('evidence', {})
    for index, (row, obj, path) in enumerate(entries):
        label = OBJECTS.get(obj, obj)
        existing = current if current else _current_record(pre, row, obj)
        lines.extend(['**' + _cell(label) + ' ' + str(index + 1) + '**', '',
                      '| Field | Value / current → proposed |', '|---|---|'])
        # Narrow follow-ups retain useful verified context without suggesting
        # that unchanged fields are part of the update.
        values = {key: value for key, value in existing.items() if key in LABELS}
        values.update(row)
        for field, value in values.items():
            if (_personal(field) or field in TECHNICAL_FIELDS
                    or re.search(r'password|credential|authorization|secret|token|cookie|fingerprint|privatekey',
                                 re.sub(r'[^a-z]', '', field.lower()))):
                continue
            if field in CHILDREN:
                continue
            if isinstance(value, (dict, list)):
                raise ValueError('Business summary requires supported structured business fields')
            proof = evidence.get(path + '.' + field, {})
            requested = proof.get('requested')
            if requested is not None and str(proof.get('values', {}).get(field)) == str(value):
                value = requested
            display = _value(field, value)
            if field in row and field in existing:
                display = _value(field, existing[field]) + ' → ' + display
            label = LABELS.get(field, re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', field))
            lines.append('| ' + _cell(label) + ' | ' + _cell(display) + ' |')
        if any(_personal(field) for field in row):
            lines.append('| Employee identity | Selected existing employee; identifiers redacted |')
        lines.append('')
    lines.append('This summary describes the proposed load. Core validation and approval follow separately.')
    return '\n'.join(lines)
