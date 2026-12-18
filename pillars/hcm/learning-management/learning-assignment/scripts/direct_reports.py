"""Pure preparation and result checks for administrator hierarchy creates.

The host supplies current Core schema, independently resolved identities and
complete Core readback. This helper does not attest access, fetch a hierarchy,
capture a source, authorize a load, or perform I/O. Protected values stay in
the host; result diagnostics contain counts and codes only.
"""
from collections.abc import Mapping
from copy import deepcopy
from datetime import date, datetime

import assignment_policy as policy
import profile_loader_keys as loader_keys
import profile_values as values


ROOT = 'learningAssignmentProfiles'
CHILD = 'learningAssignmentProfileCriteria'
CONTROL_FIELDS = {'RestAction', 'AssignmentProfileImportKey'}
HIERARCHY_TYPES = ('ORA_DEST_DIRECT', 'ORA_DEST_ORG')


class DirectReportsError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.issue = policy.issue(code, 'direct_reports', message)


def _manager(person):
    if (not isinstance(person, Mapping) or not policy.positive_id(person.get('PersonId'))
            or not isinstance(person.get('PersonNumber'), str)
            or not person['PersonNumber'].strip() or len(person['PersonNumber']) > 255
            or any(ord(c) < 32 or ord(c) == 127 for c in person['PersonNumber'])):
        raise DirectReportsError('DIRECT_REPORTS_MANAGER_REQUIRED',
                                 'Supply the current scoped manager PersonId and exact PersonNumber.')
    return str(int(person['PersonId'])), person['PersonNumber']


def _validate_criteria_type(criteria_type):
    if criteria_type not in HIERARCHY_TYPES:
        raise DirectReportsError('HIERARCHY_DESTINATION_REQUIRED',
                                 'Select Direct reports or the full organization hierarchy explicitly.')


def _same_profile_value(field, expected, actual):
    if field in values.NUMBERS:
        return values.equal(field, expected, actual)
    if (field in {'assignmentProfileStartDate', 'assignmentProfileEndDate',
                  'assignmentDueDate', 'ongoingAssignmentDueDate'}
            and isinstance(expected, str) and len(expected) == 10):
        try:
            expected_date = date.fromisoformat(expected)
            actual_date = (datetime.fromisoformat(actual.replace('Z', '+00:00')).date()
                           if 'T' in actual else date.fromisoformat(actual))
            return expected_date == actual_date
        except (TypeError, ValueError, AttributeError):
            return False
    return str(actual) == str(expected)


def build_create_population(profile, manager, *, schema, criteria_type='ORA_DEST_DIRECT'):
    """Return two native source sections, omitting the generated criterion ID.

    The root import key binds the criterion to its parent. There is no attachment
    descendant requiring a local criterion surrogate. Keep schema and returned
    population in memory for the normal Core capture/approval workflow. Existing
    direct-report callers retain their default; Org must be explicitly selected.
    """
    _validate_criteria_type(criteria_type)
    person_id, number = _manager(manager)
    if (not isinstance(profile, Mapping) or not policy.scalar_fields(profile)
            or profile.get('RestAction', 'POST') != 'POST'
            or not isinstance(profile.get('AssignmentProfileImportKey'), str)
            or not profile['AssignmentProfileImportKey'].strip()):
        raise DirectReportsError('DIRECT_REPORTS_PROFILE_REQUIRED',
                                 'Supply a new profile and its native parent import key.')
    root = dict(profile, RestAction='POST')
    criterion = {'RestAction': 'POST',
                 'AssignmentProfileImportKey': root['AssignmentProfileImportKey'],
                 'assignmentProfileCriteriaType': criteria_type,
                 'assignmentProfileCriteriaTypeId': person_id,
                 'assignmentProfileCriteriaTypeNumber': number}
    findings = policy.validate_execution_scope('create', root, [criterion])
    findings += policy.validate_profile('create', {k: v for k, v in root.items()
                                                  if k not in CONTROL_FIELDS})
    if findings:
        raise DirectReportsError(findings[0]['code'], findings[0]['message'])
    try:
        parent_key = loader_keys.parent_key(schema, CHILD)
        if (schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
                or schema.components[CHILD]['ParentBusObjFileDiscriminator'] != ROOT
                or parent_key['AttributeMapKeyReferenceType'] != 'PARENT'
                or parent_key.get('UserKeyAttrNames') != 'AssignmentProfileImportKey'
                or not set(root).issubset(schema.sections_by_discriminator[ROOT].attribute_names)
                or not set(criterion).issubset(schema.sections_by_discriminator[CHILD].attribute_names)):
            raise ValueError()
    except (AttributeError, KeyError, StopIteration, TypeError, ValueError):
        raise DirectReportsError('DIRECT_REPORTS_NATIVE_LINKAGE',
                                 'Verify exact root/criterion sections and native parent import-key mapping.') from None
    return {ROOT: [deepcopy(root)], CHILD: [criterion]}


def reconcile(expected_profile, manager, learning_item, saved_profile, criteria, records, *,
              load_succeeded, criteria_complete, records_complete,
              criteria_type='ORA_DEST_DIRECT', item_family=None):
    """Check the saved criterion and the complete server-calculated audience.

    This does not infer a captured roster from returned learners. A verified
    outcome attests the exact manager criterion, server count and returned
    assignments, not independently verified workforce hierarchy membership.
    It is not an ESS receipt or an input to captured-person-file completion.
    """
    _validate_criteria_type(criteria_type)
    manager_id, manager_number = _manager(manager)
    issues = []

    def finding(code, message):
        issues.append(policy.issue(code, 'direct_reports_readback', message))

    result = {'verification_basis': 'server_audience_count_and_complete_records',
              'criteria_type': criteria_type,
              'processing_rule': expected_profile.get('processingRule') if isinstance(expected_profile, Mapping) else None,
              'future_processing_verified': False,
              'independent_hierarchy_membership_verified': False,
              'ingestion_eligible': False, 'profile_verified': False,
              'criterion_verified': False, 'server_audience_count': None,
              'observed_records': 0, 'verified_assignment_count': 0,
              'assignment_error_count': 0, 'pending_records': 0,
              'duplicate_records': 0, 'invalid_records': 0, 'errors': issues}

    def finish(status='UNVERIFIED'):
        return dict(result, status=status, verification_status=(
            'verified' if status in {'VERIFIED', 'PARTIAL_SUCCESS', 'FAILED', 'NO_WORK'} else 'unverified'),
                    complete=criteria_complete is True and records_complete is True,
                    result_code=0 if status in {'VERIFIED', 'NO_WORK'} else 1)

    if load_succeeded is not True or criteria_complete is not True or records_complete is not True:
        finding('DIRECT_REPORTS_READBACK_INCOMPLETE', 'Require a successful load and both complete child collections.')
        return finish()
    if (not all(isinstance(row, Mapping) for row in
                (expected_profile, learning_item, saved_profile))
            or not isinstance(criteria, (list, tuple)) or not isinstance(records, (list, tuple))
            or any(not isinstance(row, Mapping) for row in (*criteria, *records))):
        finding('DIRECT_REPORTS_READBACK_SHAPE', 'Require profile, catalog item, criteria and assignment mappings.')
        return finish()
    expected = {k: v for k, v in expected_profile.items()
                if k not in CONTROL_FIELDS | {'assignmentProfileStatus'}}
    scope = policy.validate_execution_scope('create', expected_profile,
                                           [{'assignmentProfileCriteriaType': criteria_type}])
    scope += policy.validate_profile('create', {k: v for k, v in expected_profile.items()
                                               if k not in CONTROL_FIELDS})
    if scope:
        finding('DIRECT_REPORTS_PROFILE_MISMATCH', 'Require the supported administrator create scope and valid profile business fields.')
        return finish()
    family = item_family or {'ORA_COURSE': 'course', 'ORA_SPECIALIZATION': 'learning_path',
                             'ORA_ELEARNING': 'self_paced'}.get(expected.get('learningItemType'))
    item_findings = policy.validate_catalog_item(expected_profile, learning_item, family=family)
    expected_item_type = policy.PROFILE_ITEM_TYPES.get(family) if isinstance(family, str) else None
    if (scope or item_findings or not policy.present(expected.get('assignmentProfileNumber'))
            or not policy.positive_id(saved_profile.get('assignmentProfileId'))
            or not policy.positive_id(learning_item.get('learningItemId'))
            or saved_profile.get('assignmentProfileStatus') != 'ORA_ASSIGN_ACTIVE'
            or saved_profile.get('learningItemType') != expected_item_type
            or any(not _same_profile_value(k, v, saved_profile.get(k)) for k, v in expected.items())
            or str(saved_profile.get('learningItemId')) != str(learning_item.get('learningItemId'))
            or saved_profile.get('learningItemNumber') != learning_item.get('learningItemNumber')):
        finding('DIRECT_REPORTS_PROFILE_MISMATCH', 'Verify all supplied profile fields and independent catalog item identity.')
        return finish()
    result['profile_verified'] = True
    profile_id, item_id = str(saved_profile['assignmentProfileId']), str(learning_item['learningItemId'])
    if (len(criteria) != 1 or criteria[0].get('assignmentProfileCriteriaType') != criteria_type
            or not policy.positive_id(criteria[0].get('assignmentProfileCriteriaId'))
            or str(criteria[0].get('assignmentProfileId')) != profile_id
            or str(criteria[0].get('assignmentProfileCriteriaTypeId')) != manager_id
            or criteria[0].get('assignmentProfileCriteriaTypeNumber') != manager_number):
        finding('DIRECT_REPORTS_CRITERION_MISMATCH', 'Require one generated criterion linked to the exact profile and manager.')
        return finish()
    count = criteria[0].get('assignmentProfileCriteriaCount')
    if (isinstance(count, bool) or not isinstance(count, (int, str))
            or not str(count).isascii() or not str(count).isdecimal() or len(str(count)) > 18):
        finding('DIRECT_REPORTS_COUNT_REQUIRED', 'Require the current nonnegative server-calculated audience count.')
        return finish()
    result.update(criterion_verified=True, server_audience_count=int(count), observed_records=len(records))
    if len(records) != int(count):
        finding('DIRECT_REPORTS_COUNT_MISMATCH', 'Complete assignment records must match the server-calculated audience count.')
    record_ids, learner_ids = set(), set()
    assignment_type = expected_profile['assignmentType']
    for row in records:
        record_id, learner_id = row.get('assignmentRecordId'), row.get('assignedToId')
        if not policy.positive_id(record_id) or not policy.positive_id(learner_id):
            result['invalid_records'] += 1
            continue
        record_id, learner_id = str(int(record_id)), str(int(learner_id))
        if record_id in record_ids or learner_id in learner_ids:
            result['duplicate_records'] += 1
        record_ids.add(record_id); learner_ids.add(learner_id)
        is_error = (row.get('assignmentStatus') == 'ORA_ASSN_REC_ERRORED'
                    and row.get('assignmentProcessingStatus') == 'ORA_ERROR')
        if (str(row.get('assignmentProfileId')) != profile_id or str(row.get('learningItemId')) != item_id
                or (criteria_type == 'ORA_DEST_DIRECT' and learner_id == manager_id)
                or row.get('assignmentType') not in (
                    (assignment_type, 'ORA_ERROR_ASSIGNMENT', None, '') if is_error
                    else (assignment_type,))):
            result['invalid_records'] += 1
        elif is_error:
            result['assignment_error_count'] += 1
            duplicate = row.get('reasonCodeMeaning') == 'Duplicate assignment'
            finding('ASSIGNMENT_DUPLICATE' if duplicate else 'ASSIGNMENT_PROCESSING_ERROR',
                    'Duplicate assignment' if duplicate else 'Fusion returned an assignment processing error.')
        elif row.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE' and row.get('assignmentProcessingStatus') == 'ORA_CREATED':
            due = row.get('assignmentDueDate')
            try:
                if assignment_type == 'ORA_REQUIRE_ASSIGNMENT':
                    value = str(due)
                    date.fromisoformat(value) if len(value) == 10 else datetime.fromisoformat(value.replace('Z', '+00:00'))
                    if (expected_profile.get('assignmentDueDateType') == 'ORA_SPECIFIC_DATE'
                            and not _same_profile_value('assignmentDueDate', expected_profile.get('assignmentDueDate'), due)):
                        raise ValueError()
                result['verified_assignment_count'] += 1
            except (TypeError, ValueError):
                result['invalid_records'] += 1
        else:
            result['pending_records'] += 1
    if (len(records) != int(count) or result['invalid_records'] or result['duplicate_records']
            or result['pending_records']):
        finding('DIRECT_REPORTS_OUTCOMES_UNVERIFIED', 'Resolve missing, duplicate, invalid or pending assignment outcomes without replaying the load.')
        return finish()
    if result['assignment_error_count']:
        return finish('PARTIAL_SUCCESS' if result['verified_assignment_count'] else 'FAILED')
    return finish('VERIFIED' if records else 'NO_WORK')
