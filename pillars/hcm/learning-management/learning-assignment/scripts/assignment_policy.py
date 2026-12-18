"""Assignment business checks over Core-captured rows and independently read state.

No authentication, file parsing, payload construction, network calls, submission,
approval, or persistence lives here. A clean result means these business checks
passed; Core mapping, task rules, authorization and readback still apply.
"""
from __future__ import annotations

from datetime import date, datetime
from collections.abc import Mapping
import importlib.util
from pathlib import Path
import profile_values as numeric

_person_file_spec = importlib.util.spec_from_file_location(
    'assignment_person_file', Path(__file__).with_name('person_list_attachment.py'))
person_file = importlib.util.module_from_spec(_person_file_spec)
_person_file_spec.loader.exec_module(person_file)

_analysis_spec = importlib.util.spec_from_file_location(
    'assignment_analysis_reports', Path(__file__).with_name('analysis_reports.py'))
analysis_reports = importlib.util.module_from_spec(_analysis_spec)
_analysis_spec.loader.exec_module(analysis_reports)

PROFILE_OPERATIONS = frozenset({'create', 'update', 'cancel', 'process'})
RECORD_OPERATIONS = frozenset({'create', 'update', 'withdraw', 'delete'})
ASSIGNMENT_TYPES = frozenset({'ORA_REQUIRE_ASSIGNMENT', 'ORA_JOIN_ASSIGNMENT'})
PROFILE_SUBTYPES = frozenset({'ORA_EVT_SUBT_ADMIN', 'ORA_EVT_SUBT_MANAGER', 'ORA_EVT_SUBT_SELF'})
PROCESSING_RULES = frozenset({'ORA_WLF_ASSGN_PRULE_ONE_TIME', 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'})
CATALOG_ITEM_TYPES = frozenset({'ORA_COURSE', 'ORA_SPECIALIZATION', 'ORA_ELEARNING'})
ITEM_FAMILIES = {
    'course': frozenset({'ORA_COURSE'}),
    'learning_path': frozenset({'ORA_SPECIALIZATION'}),
    # Events owner REST exposes delivery subtypes; the assignment model uses
    # ORA_ELEARNING. Generic model rows also need the explicit Event category.
    'event': frozenset({'ORA_IN_PERSON', 'ORA_WEBINAR', 'ORA_ELEARNING'}),
    'self_paced': frozenset({'ORA_ARTICLE', 'ORA_ASSESSMENT', 'ORA_AUDIO_BOOK',
                             'ORA_BLENDED_LEARNING', 'ORA_BOOK', 'ORA_DOCUMENT',
                             'ORA_LEARNING_EVENT', 'ORA_SS_TUTORIAL',
                             'ORA_OBSERVATION_CHECKLIST', 'ORA_ONLINE_COURSE',
                             'ORA_PODCAST', 'ORA_PRESENTATION', 'ORA_ROLE_PLAY',
                             'ORA_SS_VIDEO', 'ORA_TASK', 'ORA_VIDEO', 'ORA_ELEARNING'}),
}
PROFILE_ITEM_TYPES = {'course': 'ORA_COURSE', 'learning_path': 'ORA_SPECIALIZATION',
                      'self_paced': 'ORA_ELEARNING', 'event': 'ORA_ELEARNING'}
CANCEL_FIELDS = frozenset({'assignmentProfileStatus', 'statusChangeReasonCode',
                          'excludeEnrollmentFromHistory', 'statusChangeComments',
                          'targetAssignmentStatus'})
READ_ONLY = frozenset({'assignedOnDate', 'createdBy', 'creationDate', 'lastModifiedDate',
                      'lastProcessedDate', 'assignmentProfileStatusMeaning',
                      'assignmentRecordStatusMeaning', 'assignmentTypeMeaning',
                      'learningItemCoverArtLink', 'learningItemTitle',
                      'learningItemSubTypeMeaning', 'learningItemTypeMeaning',
                      'recommendationCategoryMeaning', 'assignmentProfileRecords'})
AUDIENCE_TYPES = {
    'individuals': frozenset({'ORA_DEST_INDIVIDUAL'}),
    'uploaded_person_lists': frozenset({'ORA_DEST_PERSON_FILE', 'ORA_DEST_PERSON_NUMBERS', 'ORA_PERSON_EMAIL_LIST'}),
    'filtered_lists': frozenset({'ORA_WORKER_ASGN_FLTRD_LST', 'ORA_LEARNER_ASGN_FLTRD_LST'}),
    'manager_hierarchies': frozenset({'ORA_DEST_DIRECT', 'ORA_DEST_ORG'}),
    'user_groups': frozenset({'ORA_LEARNING_ORGANIZATION'}),
    'analysis_reports': frozenset({'ORA_DEST_ANALYSIS'}),
}
RECORD_INVARIANTS = ('LearningItemNumber', 'AssignmentType', 'AssignmentSubType', 'AssignmentAttributionNumber')
RECORD_CREATE_REQUIRED = ('AssignmentNumber', 'LearningRecordNumber', 'LearningItemType',
                          'LearningItemNumber', 'AssignmentType', 'AssignmentSubType',
                          'AssignedByPersonNumber', 'AssignmentAttributionType',
                          'AssignmentAttributionNumber', 'AssignmentAttributionCode',
                          'LearnerNumber', 'LearningRecordStatus', 'LearningRecordStartDate')


def issue(code, field, message):
    # Never echo learner values, report paths, payloads or protected identities.
    return {'code': code, 'field': field, 'message': message}


def present(value):
    return value is not None and (not isinstance(value, str) or bool(value.strip()))


def positive_id(value):
    text = str(value)
    return (not isinstance(value, bool) and text.isascii() and text.isdecimal()
            and len(text) <= 18 and int(text) > 0)


def scalar_fields(row):
    return all(isinstance(k, str) and (v is None or isinstance(v, (str, int, float, bool)))
               for k, v in row.items())


def validate_load_readiness(task_plan, rule_results=None):
    """Require unwaived Profiles checks before requesting Core's preview.

    The host supplies the actual Core plan and, after task validation, its exact
    rule results. Core still owns result completeness, capture integrity and
    approval. This local guard neither changes Core's preview nor authorizes I/O.
    """
    if (not isinstance(task_plan, Mapping)
            or task_plan.get('taskCode') != 'CUSTOM_LEARNING_ASSIGNMENT_PROFILES'
            or task_plan.get('taskValidationStatus') != 'ready'):
        return [issue('ASSIGNMENT_READINESS_REQUIRED', 'taskPlan',
                      'Learning Assignment requires its ready Profiles plan without a readiness waiver; resolve the original findings before preview.')]
    if rule_results is None:
        return []
    if (not isinstance(rule_results, (list, tuple)) or not rule_results
            or any(not isinstance(row, Mapping)
                   or row.get('status') not in ('passed', 'not_applicable')
                   for row in rule_results)):
        return [issue('ASSIGNMENT_RULES_REQUIRED', 'ruleResults',
                      'Learning Assignment requires passed checks or justified not-applicable results; blocked, waived or incomplete checks cannot proceed to preview.')]
    return []


def validate_execution_scope(operation, profile, audiences):
    """Gate the selected scenario, independently of registry authoring readiness.

    audiences is the complete captured criteria collection. Administrator create
    supports both assignment types and processing rules for the released audiences.
    Business validation, current metadata, privileges and Core approval still run.
    """
    if not isinstance(profile, Mapping) or not scalar_fields(profile) or not isinstance(audiences, (list, tuple)):
        return [issue('INVALID_EXECUTION_SCOPE', 'scope', 'Supply the captured profile and complete criteria collection.')]
    if operation != 'create':
        return [issue('LIFECYCLE_QUALIFICATION_REQUIRED', 'operation', 'Update, cancel and explicit processing retain their own qualification workflow; this create release does not enable them.')]
    if any(not isinstance(row, Mapping) or not scalar_fields(row) for row in audiences):
        return [issue('INVALID_EXECUTION_SCOPE', 'audience', 'Supply every captured criterion without omitting unsupported methods.')]
    types = [row.get('assignmentProfileCriteriaType') for row in audiences]
    if not types:
        return [issue('AUDIENCE_REQUIRED', 'audience', 'Select at least one supported audience for this profile. Empty migration staging belongs to the unresolved Records contract.')]
    if any(t in AUDIENCE_TYPES['uploaded_person_lists'] - {'ORA_DEST_PERSON_FILE'} for t in types):
        return [issue('PERSON_LIST_INLINE_ROUTE_PENDING', 'audience', 'Inline person-number/email serialization is not qualified; no external lookup or substitute audience is selected.')]
    if (profile.get('assignmentSubType') != 'ORA_EVT_SUBT_ADMIN'
            or profile.get('dataSecurityPrivilege') not in (None, 'ORA_LEARN_SPECIALIST')
            or profile.get('assignmentType') not in ASSIGNMENT_TYPES
            or profile.get('learningItemType') not in CATALOG_ITEM_TYPES | {None}):
        return [issue('CREATE_SCOPE_QUALIFICATION_REQUIRED', 'scope', 'Use administrator required or voluntary catalog creation for a course, learning path, self-paced item or Event. Resolve the exact catalog family before preview; other actors and noncatalog items retain separate contracts.')]
    rule = profile.get('processingRule')
    if rule not in PROCESSING_RULES:
        return [issue('INVALID_PROCESSING_RULE', 'processingRule', 'Select the external Once or Continuous processing code.')]
    supported = {'ORA_DEST_INDIVIDUAL', 'ORA_DEST_PERSON_FILE', 'ORA_DEST_DIRECT', 'ORA_DEST_ORG',
                 'ORA_LEARNING_ORGANIZATION', 'ORA_WORKER_ASGN_FLTRD_LST', 'ORA_LEARNER_ASGN_FLTRD_LST', 'ORA_DEST_ANALYSIS'}
    if types and set(types) <= supported:
        report_rows = [r for r in audiences if r.get('assignmentProfileCriteriaType') == 'ORA_DEST_ANALYSIS']
        for row in report_rows:
            findings = analysis_reports.validate_criterion(row)
            if findings:
                return findings
        report_names = [r['reportName'] for r in report_rows]
        if len(report_names) != len(set(report_names)):
            return [issue('RECIPIENT_ALREADY_ADDED', 'audience', 'The exact report was selected twice.')]
        if any(row.get('assignmentProfileCriteriaType') != 'ORA_DEST_PERSON_FILE'
               and present(row.get('assignmentProfileCriteriaId')) for row in audiences):
            return [issue('GENERATED_CRITERION_ID_ON_CREATE', 'assignmentProfileCriteriaId',
                          'Omit generated criterion IDs for Person, hierarchy and group rows; retain qualified LOCAL keys only for FILE attachment parents.')]
        identities = [(row.get('assignmentProfileCriteriaType'), str(int(row['assignmentProfileCriteriaTypeId'])))
                      for row in audiences if row.get('assignmentProfileCriteriaType') != 'ORA_DEST_PERSON_FILE'
                      and positive_id(row.get('assignmentProfileCriteriaTypeId'))]
        if len(set(identities)) != len(identities):
            return [issue('RECIPIENT_ALREADY_ADDED', 'audience', 'The same criterion type and resolved identity was added twice; preserve distinct audience methods and overlapping members.')]
        return []
    return [issue('AUDIENCE_QUALIFICATION_REQUIRED', 'audience', 'Use Person, FILE, Directs, Org, existing User Groups or existing Worker or Learning filtered lists or analysis reports, separately or mixed.')]


def validate_catalog_item(profile, item, *, family):
    """Check independently resolved owner-resource identity, never search evidence.

    The caller owns current target, eligibility and access evidence. Public SPL
    parent types are not assignment-profile type codes. Prefer ID/number-only
    creation when the selected schema makes learningItemType read-only.
    """
    if (not isinstance(family, str) or family not in ITEM_FAMILIES or not isinstance(profile, Mapping)
            or not scalar_fields(profile) or not isinstance(item, Mapping)
            or not positive_id(item.get('learningItemId'))
            or not isinstance(item.get('learningItemNumber'), str)
            or not present(item.get('learningItemNumber'))
            or not isinstance(item.get('learningItemType'), str)
            or item.get('learningItemType') not in ITEM_FAMILIES[family]
            or (family != 'event' and item.get('learningItemCategory') == 'ORA_EVENT')
            or (family == 'event' and (
                item.get('learningItemCategory') not in (None, 'ORA_EVENT')
                or (item.get('learningItemType') == 'ORA_ELEARNING'
                    and item.get('learningItemCategory') != 'ORA_EVENT')))):
        return [issue('CATALOG_ITEM_REQUIRED', 'learningItem', 'Resolve one eligible exact course, learning path, self-paced parent or Event through its declared catalog owner reader; noncatalog and search-only identities do not qualify.')]
    expected_type = PROFILE_ITEM_TYPES[family]
    supplied = [key for key in ('learningItemId', 'learningItemNumber') if present(profile.get(key))]
    if (not supplied or any(str(profile[key]) != str(item.get(key)) for key in supplied)
            or profile.get('learningItemType') not in (None, expected_type)):
        return [issue('CATALOG_ITEM_MISMATCH', 'learningItem', 'Match every supplied item ID/number and the assignment-profile family to the independently resolved catalog item.')]
    return validate_event_profile(profile) if family == 'event' else []


def validate_event_profile(profile):
    """Event-only guards after independent owner identity, including ID-only creates.

    Source: DefaultAssignmentProfilePersistenceHelper validates Event category
    separately from other eLearning. Never infer Event from ORA_ELEARNING alone.
    """
    errors = []
    if profile.get('processingRule') != 'ORA_WLF_ASSGN_PRULE_ONE_TIME':
        errors.append(issue('EVENT_ONCE_REQUIRED', 'processingRule', 'Event assignments support Once processing only.'))
    if profile.get('assignmentType') == 'ORA_REQUIRE_ASSIGNMENT' and (
            profile.get('assignmentDueDateType') != 'ORA_SPECIFIC_DATE'
            or not present(profile.get('assignmentDueDate'))
            or any(present(profile.get(f)) for f in ('assignmentDueIn', 'assignmentDueInUnits'))):
        errors.append(issue('EVENT_SPECIFIC_DUE_REQUIRED', 'assignmentDueDate', 'Required Event assignments need a specific due date; relative due rules are unsupported.'))
    if profile.get('enableRenewals') == 'Y':
        errors.append(issue('EVENT_RENEWAL_QUALIFICATION_REQUIRED', 'enableRenewals', 'Event renewal is outside the qualified create contract.'))
    if profile.get('increaseMaximumCapacity') == 'Y':
        errors.append(issue('EVENT_CAPACITY_QUALIFICATION_REQUIRED', 'increaseMaximumCapacity', 'Increasing Event capacity requires its separate qualified catalog workflow.'))
    return errors


def validate_profile(operation, changes, current=None):
    """Check REST business fields, separately from loader control/key columns."""
    if operation not in PROFILE_OPERATIONS:
        return [issue('UNSUPPORTED_OPERATION', 'operation', 'Select create, update, cancel or process; profile DELETE is disabled.')]
    if not isinstance(changes, Mapping) or not scalar_fields(changes):
        return [issue('INVALID_INPUT', 'changes', 'Supply a captured field mapping.')]
    errors = []
    if operation != 'create':
        if not isinstance(current, Mapping) or not positive_id(current.get('assignmentProfileId')):
            return [issue('CURRENT_PROFILE_REQUIRED', 'assignmentProfileId', 'Resolve one current profile through the qualified exact-number field query and returned item link.')]
        if current.get('assignmentProfileStatus') == 'ORA_ASSIGN_INACTIVE':
            errors.append(issue('INACTIVE_PROFILE', 'assignmentProfileStatus', 'Inactive profiles cannot be edited, cancelled again or processed by this workflow.'))
    for field in changes:
        if field in READ_ONLY:
            errors.append(issue('READ_ONLY_FIELD', field, 'Do not send a response-only field as a business change.'))
    if operation == 'process':
        if changes:
            errors.append(issue('PROCESS_BODY_FIELDS', 'changes', 'Processing has no business change fields; do not combine it with a profile edit.'))
        return errors
    if operation == 'cancel':
        if current.get('assignmentProfileStatus') != 'ORA_ASSIGN_ACTIVE':
            errors.append(issue('CANCEL_REQUIRES_ACTIVE', 'assignmentProfileStatus', 'Cancellation requires an Active source profile.'))
        if changes.get('assignmentProfileStatus') != 'ORA_ASSIGN_INACTIVE':
            errors.append(issue('CANCEL_TARGET', 'assignmentProfileStatus', 'Request Inactive; the service manages its intermediate Cancelling state.'))
        if changes.get('targetAssignmentStatus') not in {'ORA_ASSN_REC_WITHDRAWN', 'ORA_ASSN_REC_INCOMPLETE'}:
            errors.append(issue('CANCEL_ASSIGNMENT_TARGET', 'targetAssignmentStatus', 'Select Withdrawn or Incomplete for affected assignments.'))
        if not present(changes.get('statusChangeReasonCode')):
            errors.append(issue('CANCEL_REASON_REQUIRED', 'statusChangeReasonCode', 'Resolve an applicable enabled cancellation reason.'))
        for field in set(changes) - CANCEL_FIELDS:
            errors.append(issue('MIXED_CANCEL_EDIT', field, 'Cancellation cannot include ordinary profile changes.'))
        if 'excludeEnrollmentFromHistory' in changes and changes['excludeEnrollmentFromHistory'] not in {'Y', 'N'}:
            errors.append(issue('INVALID_FLAG', 'excludeEnrollmentFromHistory', 'Use Y or N and disclose the resulting transcript effect.'))
        return errors
    if operation == 'update':
        if current.get('processingRule') != 'ORA_WLF_ASSGN_PRULE_AUTOMATIC':
            errors.append(issue('ONE_TIME_PROFILE_EDIT', 'processingRule', 'Ordinary edits require a continuous profile; cancellation is separate.'))
        if not changes:
            errors.append(issue('NO_CHANGES', 'changes', 'Supply the intended sparse changes.'))
        for field in CANCEL_FIELDS.intersection(changes):
            errors.append(issue('CANCEL_FIELDS_IN_EDIT', field, 'Use the cancellation workflow for status-change fields.'))
    if operation == 'create':
        for field in CANCEL_FIELDS - {'assignmentProfileStatus'}:
            if present(changes.get(field)):
                errors.append(issue('CANCEL_FIELDS_ON_CREATE', field, 'Status-change and cancellation settings are not supported on profile creation.'))
        for field in ('assignmentActualScore','assignmentActualEffort','assignmentCompletionDate',
                      'completionComments','completionReasonCode'):
            if present(changes.get(field)):
                errors.append(issue('RECORD_OPERATION_OUTSIDE_PROFILE_CREATE', field, 'Recording learner completion, score or effort belongs to the separate Learning Records workflow.'))
        for field in ('assignmentProfileId', 'processId', 'lastProcessedDate'):
            if field in changes:
                errors.append(issue('GENERATED_FIELD_ON_CREATE', field, 'Do not supply system-generated identity or processing state for a new profile.'))
        for field in ('assignmentType', 'assignmentSubType', 'processingRule', 'assignmentProfileStatus',
                      'assignmentProfileTitle', 'assignmentProfileStartDate'):
            if not present(changes.get(field)):
                errors.append(issue('MISSING_REQUIRED', field, 'Supply the required field and verify its target-supported value.'))
        if not any(present(changes.get(f)) for f in ('learningItemId', 'learningItemNumber')):
            errors.append(issue('LEARNING_IDENTITY_REQUIRED', 'learningItemNumber', 'Resolve the learning item; external/noncatalog creation needs its separate contract.'))
    if 'assignmentType' in changes and changes['assignmentType'] not in ASSIGNMENT_TYPES:
        errors.append(issue('INVALID_ASSIGNMENT_TYPE', 'assignmentType', 'This task supports required and voluntary assignments.'))
    if 'processingRule' in changes and changes['processingRule'] not in PROCESSING_RULES:
        errors.append(issue('INVALID_PROCESSING_RULE', 'processingRule', 'Use the REST processing-rule code, not an internal Y/N flag.'))
    if 'assignmentSubType' in changes and changes['assignmentSubType'] not in PROFILE_SUBTYPES:
        errors.append(issue('INVALID_PROFILE_SUBTYPE', 'assignmentSubType',
                            'Use ORA_EVT_SUBT_ADMIN for administrator, ORA_EVT_SUBT_MANAGER for manager, or ORA_EVT_SUBT_SELF for self enrollment. Do not infer the initiating actor.'))
    if operation == 'create' and changes.get('assignmentSubType') == 'ORA_EVT_SUBT_ADMIN':
        community = changes.get('attributionType') == 'ORA_COMMUNITY'
        if not community and not present(changes.get('assignAs')):
            errors.append(issue('ASSIGN_AS_REQUIRED', 'assignAs',
                                'Administrator creation requires an effective Assign As value validated through the current advertised lookup. Use a verified product default with its origin when omitted; do not invent Self or a department alias.'))
        if not community and any(changes.get(k) is not None for k in ('attributionId', 'attributionType')):
            errors.append(issue('UNSUPPORTED_ATTRIBUTION_FIELDS', 'attributionType',
                                'Explicit attributionId and attributionType on specialist creation are supported only by the separate community-attribution contract.'))
    for field, size in [('assignmentProfileTitle', 250), ('assignmentProfileDescription', 4000),
                        ('assignmentProfileNumber', 30), ('assignmentNotes', 255), ('processingFrequency', 30)]:
        if field in changes and changes[field] is not None and not isinstance(changes[field], str):
            errors.append(issue('INVALID_TEXT_FIELD', field, 'Supply text without implicit conversion or truncation.'))
        if field in changes and len(str(changes[field])) > size:
            errors.append(issue('FIELD_TOO_LONG', field, 'The value exceeds the documented maximum length.'))
    for field in ('enableRenewals', 'withdrawOnProcessing', 'waivePrerequisites', 'increaseMaximumCapacity'):
        if field in changes and changes[field] not in {'Y', 'N'}:
            errors.append(issue('INVALID_FLAG', field, 'Use an explicit Y or N value.'))
    merged = dict(current or {}); merged.update(changes)
    if operation == 'create':
        dates = {}
        for field in ('assignmentProfileStartDate', 'assignmentProfileEndDate', 'assignmentDueDate',
                      'ongoingAssignmentDueDate'):
            if present(merged.get(field)):
                try:
                    value = merged[field]
                    if not isinstance(value, str) or len(value) != 10:
                        raise ValueError
                    dates[field] = date.fromisoformat(value)
                except ValueError:
                    errors.append(issue('INVALID_PROFILE_DATE', field, 'Supply an unambiguous ISO date-only value; preserve its calendar day.'))
        start = dates.get('assignmentProfileStartDate')
        if start and dates.get('assignmentDueDate', start) < start:
            errors.append(issue('PROFILE_DATE_ORDER', 'assignmentDueDate', 'Initial due date must be on or after Start Date.'))
        if start and dates.get('assignmentProfileEndDate', date.max) <= start:
            errors.append(issue('PROFILE_DATE_ORDER', 'assignmentProfileEndDate', 'Stop Date must be later than Start Date.'))
        if merged.get('assignmentType') == 'ORA_JOIN_ASSIGNMENT':
            if merged.get('enableRenewals') == 'Y':
                errors.append(issue('VOLUNTARY_RENEWALS', 'enableRenewals', 'Renewals apply only to Required assignments. Correct the incompatible instruction.'))
            for field in ('assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits',
                          'ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits'):
                if present(merged.get(field)):
                    errors.append(issue('INAPPLICABLE_VOLUNTARY_FIELD', field, 'Due rules do not apply to Voluntary. Reconcile the instruction before capture.'))
    if ((operation == 'create' or 'processingRule' in changes)
            and merged.get('processingRule') == 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'
            and not present(merged.get('withdrawOnProcessing'))):
        errors.append(issue('CONTINUOUS_WITHDRAWAL_REQUIRED', 'withdrawOnProcessing',
                            'A continuous profile requires an explicit Y or N withdrawal-on-processing setting; do not infer one.'))
    required = merged.get('assignmentType') == 'ORA_REQUIRE_ASSIGNMENT'
    continuous = merged.get('processingRule') == 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'
    if operation == 'create':
        if 'runAsPersonId' in merged and not positive_id(merged['runAsPersonId']):
            errors.append(issue('INVALID_RUN_AS_ID', 'runAsPersonId', 'Resolve the effective Evaluate As identity through Choose Run As authorization; ordinary person search is insufficient.'))
        if continuous and required and merged.get('ongoingDueDateType') == 'ORA_SPECIFIC_DATE':
            value = merged.get('minimumDaysToComplete')
            if not numeric.whole(value,9999):
                errors.append(issue('MINIMUM_DAYS_REQUIRED', 'minimumDaysToComplete', 'Specific-date new-assignee deadlines require Minimum Days to Complete from 1 to 9999.'))
        elif present(merged.get('minimumDaysToComplete')):
            errors.append(issue('INAPPLICABLE_MINIMUM_DAYS', 'minimumDaysToComplete', 'Minimum Days applies only to Required Continuous with a specific new-assignee deadline. Reconcile stale values.'))
    if operation == 'create' and required and not present(merged.get('assignmentDueDateType')):
        errors.append(issue('REQUIRED_DUE_DATE', 'assignmentDueDateType', 'Required creation needs an explicit initial specific or relative due-date rule.'))
    if operation == 'create' and required and continuous and not present(merged.get('ongoingDueDateType')):
        errors.append(issue('REQUIRED_ONGOING_DUE_DATE', 'ongoingDueDateType', 'Required Continuous creation needs an explicit due-date rule for assignments created on subsequent processing runs.'))
    for kind, specific, amount, units in [('assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits'),
                                         ('ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits')]:
        if not {kind, specific, amount, units}.intersection(changes):
            continue
        mode = merged.get(kind)
        if mode not in {'ORA_SPECIFIC_DATE', 'ORA_RELATIVE_DATE'}:
            errors.append(issue('DUE_DATE_GROUP', kind, 'Select an explicit specific or relative due-date rule for supplied due fields.'))
        elif mode == 'ORA_SPECIFIC_DATE' and (not present(merged.get(specific)) or present(merged.get(amount)) or present(merged.get(units))):
            errors.append(issue('DUE_DATE_GROUP', kind, 'A specific due date cannot be mixed with changed relative-date fields.'))
        elif mode == 'ORA_RELATIVE_DATE' and (not numeric.whole(merged.get(amount)) or not present(merged.get(units)) or present(merged.get(specific))):
            errors.append(issue('DUE_DATE_GROUP', kind, 'A relative due date needs quantity and units and cannot include a changed specific date.'))
        if operation == 'create' and mode == 'ORA_RELATIVE_DATE':
            maximum = {'ORA_DAYS':9999, 'ORA_MONTHS':99, 'ORA_YEARS':10}.get(merged.get(units))
            if maximum is None:
                errors.append(issue('DUE_DURATION_UNIT', units, 'Relative due rules support Days, Months or Years; use the current native choice.'))
            elif numeric.whole(merged.get(amount)) and not numeric.whole(merged[amount],maximum):
                errors.append(issue('DUE_DURATION_RANGE', amount, 'Relative due quantities exceed the supported limit for the selected unit.'))
        if mode == 'ORA_SPECIFIC_DATE' and present(merged.get(specific)):
            try:
                value = str(merged[specific])
                date.fromisoformat(value) if len(value) == 10 else datetime.fromisoformat(value.replace('Z', '+00:00'))
            except ValueError:
                errors.append(issue('INVALID_PROFILE_DATE', specific, 'Use a valid ISO date or timestamp supported by current metadata.'))
    return errors


def validate_audience(kind, criteria, filtered_list=None, *, attachments=None, prepared_person_file=None,
                      report_observation=None, context=None, now=None, max_age_seconds=300,
                      file_schema=None, file_key_mappings=None):
    """Validate selection semantics; caller still verifies each authority and grant."""
    if (kind not in AUDIENCE_TYPES or not isinstance(criteria, Mapping)
            or not scalar_fields(criteria)):
        return [issue('INVALID_AUDIENCE', 'audience', 'Select one of the six documented audience methods and its criteria.')]
    typ = criteria.get('assignmentProfileCriteriaType')
    if typ not in AUDIENCE_TYPES[kind]:
        return [issue('AUDIENCE_TYPE_MISMATCH', 'assignmentProfileCriteriaType', 'The criteria type does not match the selected audience method.')]
    if kind == 'uploaded_person_lists':
        if typ != 'ORA_DEST_PERSON_FILE':
            return [issue('PERSON_LIST_INLINE_ROUTE_PENDING', 'personAttachment', 'Inline person-number/email adapters require their own contract; preserve the selected audience method.')]
        try:
            return person_file.validate_captured_attachment(criteria, attachments, prepared_person_file,
                schema=file_schema, key_mappings=file_key_mappings)
        except person_file.PersonListError as error:
            return [error.issue]
    if kind == 'analysis_reports':
        errors = analysis_reports.validate_criterion(criteria)
        errors += analysis_reports.validate_observation(report_observation, context=context,
                                                        now=now, max_age_seconds=max_age_seconds)
        if not errors and criteria['reportName'] != report_observation['report']['reportName']:
            errors.append(issue('ANALYSIS_REPORT_MISMATCH', 'reportName', 'Resolve the exact selected report.'))
        return errors
    if not positive_id(criteria.get('assignmentProfileCriteriaTypeId')) and not present(criteria.get('assignmentProfileCriteriaTypeNumber')):
        return [issue('AUDIENCE_IDENTITY_REQUIRED', 'assignmentProfileCriteriaTypeId', 'Resolve a current exact person, hierarchy root, group or filtered-list identity.')]
    if kind == 'filtered_lists':
        if not isinstance(filtered_list, Mapping):
            return [issue('FILTERED_LIST_REQUIRED', 'ListId', 'Read the selected HCM list and its object, subscriber and active state.')]
        expected = ('WORKER_ASSIGNMENT_EXTRACT', 'LEARNING') if typ == 'ORA_WORKER_ASGN_FLTRD_LST' else ('LEARNING_RECORDS', 'LEARNING_AUDIENCE')
        if (str(filtered_list.get('ListId')) != str(criteria.get('assignmentProfileCriteriaTypeId')) or
            (filtered_list.get('ObjectName'), filtered_list.get('Subscriber')) != expected or filtered_list.get('Active') != 'Y'):
            return [issue('FILTERED_LIST_INELIGIBLE', 'ListId', 'The list identity, object, subscriber or active state is incompatible with this audience.')]
    return []


def _hdl_date(value):
    for fmt in ('%Y/%m/%d', '%Y/%m/%d %H:%M:%S'):
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            pass
    raise ValueError('Invalid HDL date')


def validate_record(operation, row, current=None, *, as_of=None, learning_item=None):
    """Check logical LearningRecord lifecycle operations; never authorize purge."""
    if operation not in RECORD_OPERATIONS or not isinstance(row, Mapping) or not scalar_fields(row):
        return [issue('UNSUPPORTED_OPERATION', 'operation', 'Use create, update, withdraw or logical delete for LearningRecord.')]
    errors = []
    action = row.get('DataLoaderAction', 'MERGE')
    if action not in ('', 'MERGE') or row.get('LearningRecordPurgeFlag') not in (None, '', 'N'):
        errors.append(issue('PURGE_NOT_SELECTED', 'DataLoaderAction', 'Native DELETE/purge is a separate permanent operation; logical deletion uses MERGE and Deleted status.'))
    if any(f in row for f in ('RestAction', '$operation', 'assignmentProfileStatus', 'processingRule')):
        errors.append(issue('WRONG_OBJECT_FIELDS', 'row', 'Do not pass REST profile or BOSS fields into an HDL LearningRecord.'))
    if operation == 'create':
        for field in RECORD_CREATE_REQUIRED:
            if field == 'AssignmentAttributionCode' and row.get('AssignmentSubType') == 'ORA_EVT_SUBT_MANAGER':
                continue
            if not present(row.get(field)):
                errors.append(issue('MISSING_REQUIRED', field, 'Supply the required LearningRecord creation field.'))
        if not present(row.get('LearningRecordEffectiveStartDate', row.get('EffectiveStartDate'))):
            errors.append(issue('MISSING_REQUIRED', 'LearningRecordEffectiveStartDate', 'Use the exact effective-start field exposed by the current HDL template.'))
        if str(row.get('LearningRecordNumber', '')).upper().startswith('OLC'):
            errors.append(issue('RESERVED_RECORD_NUMBER', 'LearningRecordNumber', 'Do not use the Oracle-generated prefix for a newly assigned external record number.'))
    else:
        if not isinstance(current, Mapping) or not present(current.get('LearningRecordNumber')):
            return errors + [issue('CURRENT_RECORD_REQUIRED', 'LearningRecordNumber', 'Read the exact current record before proposing its lifecycle change.')]
        if str(row.get('LearningRecordNumber')) != str(current['LearningRecordNumber']):
            errors.append(issue('RECORD_IDENTITY_MISMATCH', 'LearningRecordNumber', 'The submitted record must match the independently resolved baseline.'))
        for field in RECORD_INVARIANTS:
            if not present(row.get(field)) or str(row[field]) != str(current.get(field)):
                errors.append(issue('RECORD_INVARIANT_MISMATCH', field, 'Include the existing value unchanged on an update.'))
        if current.get('LearningRecordStatus') == 'ORA_ASSN_REC_ACTIVE' and current.get('renewalConfigured') is not False:
            if row.get('LearningRecordStatus', 'ORA_ASSN_REC_ACTIVE') != 'ORA_ASSN_REC_ACTIVE':
                errors.append(issue('RENEWAL_TRANSITION_BLOCKED', 'LearningRecordStatus', 'A status change from Active requires evidence that renewal restrictions do not apply.'))
    expected = {'withdraw': 'ORA_ASSN_REC_WITHDRAWN', 'delete': 'ORA_ASSN_REC_DELETED'}.get(operation)
    if expected and row.get('LearningRecordStatus') != expected:
        errors.append(issue('RECORD_TARGET_STATUS', 'LearningRecordStatus', 'Use the status corresponding to the requested lifecycle operation.'))
    status = row.get('LearningRecordStatus')
    if status in {'ORA_ASSN_REC_WITHDRAWN', 'ORA_ASSN_REC_DELETED'} or (status == 'ORA_ASSN_REC_COMPLETE' and row.get('AssignmentAttributionType') == 'ORA_SPECIALIST'):
        for field in ('LearningRecordReasonCode', 'LearningRecordComments'):
            if not present(row.get(field)):
                errors.append(issue('REASON_OR_COMMENT_REQUIRED', field, 'This lifecycle change requires an applicable reason and comment.'))
    for target, field in [('ORA_ASSN_REC_WITHDRAWN', 'LearningRecordWithdrawnDate'), ('ORA_ASSN_REC_DELETED', 'LearningRecordDeletedDate'), ('ORA_ASSN_REC_COMPLETE', 'LearningRecordCompletionDate')]:
        if status == target and not present(row.get(field)):
            errors.append(issue('LIFECYCLE_DATE_REQUIRED', field, 'Supply the date for the requested lifecycle outcome.'))
    if row.get('AssignmentType') == 'ORA_REQUIRE_ASSIGNMENT':
        attribution = 'ORA_PERSON' if row.get('AssignmentSubType') == 'ORA_EVT_SUBT_MANAGER' else 'ORA_SPECIALIST'
        if row.get('AssignmentAttributionType') != attribution:
            errors.append(issue('REQUIRED_ATTRIBUTION', 'AssignmentAttributionType', 'Required learning needs attribution matching its specialist or manager origin.'))
        if not present(row.get('LearningRecordDueDate')):
            errors.append(issue('REQUIRED_DUE_DATE', 'LearningRecordDueDate', 'Required assignments need a due date.'))
    if row.get('AssignmentSubType') in {'ORA_SELF', 'ORA_ADMIN'}:
        errors.append(issue('INVALID_SUBTYPE', 'AssignmentSubType', 'ORA_ADMIN and ORA_SELF are unsupported aliases; use a supported native LearningRecord subtype.'))
    elif present(row.get('AssignmentSubType')) and row['AssignmentSubType'] not in PROFILE_SUBTYPES:
        errors.append(issue('INVALID_SUBTYPE', 'AssignmentSubType', 'Select a supported HDL assignment subtype.'))
    if row.get('AssignmentSubType') == 'ORA_EVT_SUBT_MANAGER' and operation == 'create':
        if row.get('AssignmentAttributionType') != 'ORA_PERSON' or row.get('AssignedByPersonNumber') != row.get('AssignmentAttributionNumber'):
            errors.append(issue('MANAGER_ATTRIBUTION', 'AssignmentAttributionNumber', 'Resolve the assigning line manager and preserve their attribution.'))
    if present(row.get('AssignmentType')) and row['AssignmentType'] not in ASSIGNMENT_TYPES:
        errors.append(issue('INVALID_ASSIGNMENT_TYPE', 'AssignmentType', 'This workflow supports required and voluntary learning assignments.'))
    if present(status) and status not in {'ORA_ASSN_REC_ACTIVE', 'ORA_ASSN_REC_COMPLETE', 'ORA_ASSN_REC_WITHDRAWN', 'ORA_ASSN_REC_DELETED'}:
        errors.append(issue('INVALID_RECORD_STATUS', 'LearningRecordStatus', 'Use a lifecycle status qualified for this workflow.'))
    if present(row.get('LearningRecordTotalActualEffortUOM')) and row['LearningRecordTotalActualEffortUOM'] != 'ORA_DUR_HOUR':
        errors.append(issue('INVALID_EFFORT_UNIT', 'LearningRecordTotalActualEffortUOM', 'Actual effort uses hours.'))
    if present(row.get('CPEPoints')) and not present(row.get('CPEType')):
        errors.append(issue('CPE_TYPE_REQUIRED', 'CPEType', 'CPE points need their corresponding type.'))
    dates = {}
    for field, value in row.items():
        if 'Date' in field and present(value):
            try:
                dates[field] = _hdl_date(value)
            except ValueError:
                errors.append(issue('INVALID_HDL_DATE', field, 'Use YYYY/MM/DD or supported UTC date-time text.'))
    if row.get('AssignmentType') == 'ORA_REQUIRE_ASSIGNMENT' and status == 'ORA_ASSN_REC_COMPLETE':
        if not present(row.get('LearningRecordValidFromDate')):
            errors.append(issue('VALID_FROM_REQUIRED', 'LearningRecordValidFromDate', 'Completed required learning needs a valid-from date.'))
        if not isinstance(current, Mapping) or current.get('renewalConfigured') not in (True, False):
            errors.append(issue('RENEWAL_STATE_REQUIRED', 'renewalConfigured', 'Read the learning renewal configuration independently.'))
        elif current['renewalConfigured'] and not present(row.get('LearningRecordExpiryDate')):
            errors.append(issue('EXPIRY_REQUIRED', 'LearningRecordExpiryDate', 'Completed required learning with renewal needs an expiry date.'))
    if dates:
        if not isinstance(as_of, date):
            errors.append(issue('DATE_CONTEXT_REQUIRED', 'as_of', 'Supply the selected target business date; do not infer it from this computer.'))
        else:
            today = as_of.date() if isinstance(as_of, datetime) else as_of
            effective_status = status or (current or {}).get('LearningRecordStatus')
            for field in ('EffectiveStartDate', 'LearningRecordEffectiveStartDate', 'LearningRecordStartDate', 'LearningRecordDueDate', 'LearningRecordCompletionDate', 'LearningRecordRequestApprovedDate'):
                if effective_status == 'ORA_ASSN_REC_ACTIVE' and field in {'LearningRecordStartDate', 'LearningRecordDueDate'}:
                    continue
                if (effective_status == 'ORA_ASSN_REC_ACTIVE' and row.get('AssignmentSubType') == 'ORA_EVT_SUBT_MANAGER'
                        and field in {'EffectiveStartDate', 'LearningRecordEffectiveStartDate'} and dates.get(field) == dates.get('LearningRecordStartDate')):
                    continue
                if field in dates and dates[field].date() >= today:
                    errors.append(issue('HDL_HISTORICAL_DATE', field, 'The published HDL loading contract requires this date before the selected business date; qualify conflicting target behavior before proceeding.'))
            for field in ('EffectiveEndDate', 'LearningRecordEffectiveEndDate'):
                if field in dates and dates[field].date() <= today:
                    errors.append(issue('HDL_END_DATE', field, 'Effective end must follow the selected business date.'))
        start_key = 'LearningRecordEffectiveStartDate' if 'LearningRecordEffectiveStartDate' in dates else 'EffectiveStartDate'
        end_key = 'LearningRecordEffectiveEndDate' if 'LearningRecordEffectiveEndDate' in dates else 'EffectiveEndDate'
        ordered_pairs = [(start_key, 'LearningRecordStartDate'), ('LearningRecordStartDate', 'LearningRecordDueDate'),
                         ('LearningRecordStartDate', 'LearningRecordRequestApprovedDate'), ('LearningRecordStartDate', 'LearningRecordWithdrawnDate'),
                         ('LearningRecordDueDate', end_key), ('LearningRecordCompletionDate', 'LearningRecordExpiryDate'), (start_key, end_key)]
        if row.get('AssignmentType') == 'ORA_REQUIRE_ASSIGNMENT':
            ordered_pairs.append(('LearningRecordWithdrawnDate', 'LearningRecordExpiryDate'))
        for earlier, later in ordered_pairs:
            if (earlier == start_key and later == 'LearningRecordStartDate' and row.get('AssignmentSubType') == 'ORA_EVT_SUBT_MANAGER'
                    and status == 'ORA_ASSN_REC_ACTIVE' and dates.get(earlier) == dates.get(later)):
                continue
            if earlier in dates and later in dates and dates[earlier] >= dates[later]:
                errors.append(issue('HDL_DATE_ORDER', later, 'The published lifecycle date ordering is not satisfied.'))
        if start_key in dates or end_key in dates:
            if not isinstance(learning_item, Mapping) or not all(present(learning_item.get(k)) for k in ('EffectiveStartDate', 'EffectiveEndDate')):
                errors.append(issue('ITEM_DATE_CONTEXT_REQUIRED', 'learning_item', 'Read the exact learning item effective interval independently.'))
            else:
                try:
                    low, high = (_hdl_date(learning_item[k]) for k in ('EffectiveStartDate', 'EffectiveEndDate'))
                    if low > high or any(not low <= dates[k] <= high for k in (start_key, end_key) if k in dates):
                        errors.append(issue('ITEM_DATE_RANGE', 'learning_item', 'Learning record effective dates must fit the learning item interval.'))
                except ValueError:
                    errors.append(issue('ITEM_DATE_CONTEXT_REQUIRED', 'learning_item', 'The current learning item interval could not be interpreted.'))
    return errors


def validate_profile_describe(response, *, processing_rule_lov=None):
    """Check profile identity/processing-rule metadata, not the Process action.

    Creation queues its own processing after commit. An explicit Process request
    additionally selects validate_process_action_describe; its signature cannot
    block an otherwise qualified create.
    """
    resource = response.get('Resources', {}).get('learningAssignmentProfiles') if isinstance(response, Mapping) else None
    if not isinstance(resource, Mapping):
        return [issue('PROFILE_DESCRIBE_REQUIRED', 'describe', 'Read the exact selected-target profiles Describe resource through Core.')]
    errors = []
    item = resource.get('item', {})
    actions = {a.get('name'): a for a in item.get('actions', []) if isinstance(a, Mapping)}
    if 'delete' in actions:
        errors.append(issue('PROFILE_DELETE_CONTRACT', 'delete', 'Unexpected root deletion metadata needs explicit source/contract review.'))
    attrs = {a.get('name'): a for a in resource.get('attributes', []) if isinstance(a, Mapping)}
    if attrs.get('assignmentProfileNumber', {}).get('queryable') is not True:
        errors.append(issue('PROFILE_NUMBER_QUERY_REQUIRED', 'assignmentProfileNumber',
                            'Describe must mark the exact-number field queryable; the offering finder cannot establish course-profile absence.'))
    rule = attrs.get('processingRule', {})
    if str(rule.get('maxLength', rule.get('precision', ''))) == '1' or rule.get('defaultValue') in {'Y', 'N'}:
        items = processing_rule_lov.get('items') if isinstance(processing_rule_lov, Mapping) else None
        complete = (isinstance(items, list) and processing_rule_lov.get('hasMore') is False
                    and type(processing_rule_lov.get('offset')) is int and processing_rule_lov['offset'] == 0
                    and all(isinstance(row, Mapping) and row.get('LookupType') == 'ORA_WLF_ASSGN_PROCESS_RULE'
                            and isinstance(row.get('LookupCode'), str) for row in items))
        codes = [row['LookupCode'] for row in items] if complete else []
        if not complete or len(set(codes)) != len(codes) or not PROCESSING_RULES.issubset(codes):
            errors.append(issue('PROCESSING_RULE_MAPPING_PENDING', 'processingRule', 'Read the same-target processing-rule LOV advertised by Describe and require complete, unique external REST codes; do not substitute Y/N.'))
        # Complete LOV evidence resolves the external enum, not root/child loader
        # serialization, enabled/effective lookup checks or live write acceptance.
    return errors


def validate_process_action_describe(response):
    """Qualify only the separately selected, no-parameter Process action.

    The source returns java.lang.Long. Observed Describe representations are
    BigInt string/integer and number without a format. Metadata does not prove
    privileges, execution acceptance or a usable returned request identifier.
    """
    try:
        resource = response['Resources']['learningAssignmentProfiles']
        matches = [a for a in resource['item']['actions'] if a.get('name') == 'process']
        if len(matches) != 1:
            raise ValueError()
        process = matches[0]
        signature = (process.get('resultType'), process.get('format'))
        request_types = process.get('requestType')
        parameters = process.get('parameters')
        if (process.get('method') != 'POST'
                or signature not in {('string', 'BigInt'), ('integer', 'BigInt'), ('number', None)}
                or parameters is not None and (not isinstance(parameters, (list, tuple)) or parameters)
                or not isinstance(request_types, (list, tuple))
                or 'application/vnd.oracle.adf.action+json' not in request_types):
            raise ValueError()
    except (KeyError, TypeError, AttributeError, ValueError):
        return [issue('PROCESS_ACTION_CONTRACT', 'process',
                      'Require one qualified no-parameter POST Process action with action JSON media type and a supported Long result representation.')]
    return []


def process_request_id(response):
    """Read an exact positive Java Long job ID from the Core action response.

    Core must parse JSON integer tokens losslessly. Never coerce a float or
    reconstruct a rounded ID. Invalid post-dispatch results require reconciliation
    of that original action, not another processing invocation.
    """
    value = response.get('result') if isinstance(response, Mapping) else None
    if type(value) in (int, str):
        text = str(value)
        if (text.isascii() and text.isdecimal() and len(text) <= 19
                and 0 < int(text) <= 9223372036854775807):
            return text
    raise ValueError('PROCESS_RESULT_UNVERIFIED: reconcile the original action; do not resubmit.')


def evaluate_outcome(operation, expected, observed, execution_status, *, processing_status=None):
    """Do not turn matching fields or an accepted request into verified success."""
    if execution_status != 'SUCCEEDED':
        return 'FAILED' if execution_status == 'FAILED' else 'PENDING'
    if (operation not in PROFILE_OPERATIONS | RECORD_OPERATIONS or not isinstance(expected, Mapping)
            or not expected or not any(present(expected.get(k)) for k in ('assignmentProfileId', 'LearningRecordNumber'))
            or not isinstance(observed, Mapping) or any(not numeric.equal(k,v,observed.get(k)) for k,v in expected.items())):
        return 'PENDING'
    if operation in {'cancel', 'process'} and processing_status != 'SUCCEEDED':
        return 'FAILED' if processing_status == 'FAILED' else 'PENDING'
    return 'VERIFIED'
