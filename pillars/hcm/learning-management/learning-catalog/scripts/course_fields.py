"""Course scalar intent and source-bound checks shared by create and PATCH.

No transport, approval or inferred reference identities. Current Describe and
the registered loader template remain authoritative for each submitted field.
"""
from datetime import date
from decimal import Decimal, InvalidOperation
import re

from catalog_access import validate_envelope

TEXT = frozenset('''learningItemTitle learningItemShortDescription learningItemLongDescription
learningItemIdealLearner learningItemObjective'''.split())
FLAGS = frozenset('''learningItemCommunityOverridesVisibility learningItemLearningPathOverridesVisibility
learningItemConversationOverride learningItemConversationOnCatalog learningItemConversationOnEnrollment
completionWorkflowEnabled learningItemCompletionWorkflowEnabled learningItemCompletionCertificateEnabled assignmentEnableRenewals
learningItemApprovalESSAutoActivate learningItemApprovalMSSAutoActivate learningItemMarkCompleteMSS'''.split())
DATES = frozenset('''learningItemPublishStartDate learningItemPublishEndDate
learningItemFeatureStartDate learningItemFeatureEndDate'''.split())
DECIMALS = frozenset(('learningItemMinimumPrice', 'learningItemMaximumPrice'))
INTEGERS = frozenset('''assignmentReassignNumber assignmentDueInNumber assignmentDueOnDay
assignmentReassignOnDay assignmentValidityPeriodExpiryNumber assignmentValidityPeriodExpiryDay'''.split())
CODES = frozenset('''learningItemPublisher learningItemLearningLevel learningItemAuthorType
learningItemInstructorType courseDefaultFacilitatorType assignmentValidityPeriodBeginRule
assignmentValidityPeriodExpiryRule assignmentValidityPeriodExpiryFrom assignmentValidityPeriodExpiryUOM
assignmentValidityPeriodExpiryMonth assignmentRenewalPeriod assignmentRenewalOption assignmentReassignUOM
assignmentReassignOnMonth assignmentDueInUOM assignmentDueMonth raiseCompletionSignal
learningItemSupportedEvents learningItemCompletionSignalCondition
learningItemLearnerDataCollectionTypeESS learningItemApprovalRuleESS learningItemApprovalRuleMSS
learningItemEnrollmentVisibilityMSS assignmentInitialStatus'''.split())
REFERENCES = frozenset('''learningItemCurrency learningItemAuthorPersonNumber learningItemInstructorPersonNumber
learningItemCoordPersonNumber courseDefaultFacilitatorNumber courseDefaultInstructors
learningItemLearnerDataQuestionnaireCodeESS learningItemCompletionCertificateFileName'''.split())
FIELDS = TEXT | FLAGS | DATES | DECIMALS | INTEGERS | CODES | REFERENCES
INSTRUCTORS = 'courseDefaultInstructors'
INTENT = 'instructorChanges'
GROUPS = (
    ('learningItemMinimumPrice', 'learningItemMaximumPrice', 'learningItemCurrency'),
    ('learningItemPublishStartDate', 'learningItemPublishEndDate'),
    ('learningItemFeatureStartDate', 'learningItemFeatureEndDate'),
    ('learningItemAuthorPersonNumber', 'learningItemAuthorType'),
    ('learningItemInstructorPersonNumber', 'learningItemInstructorType'),
    ('courseDefaultFacilitatorNumber', 'courseDefaultFacilitatorType'),
    ('assignmentDueInNumber', 'assignmentDueInUOM'),
    ('assignmentReassignNumber', 'assignmentReassignUOM'),
    ('assignmentValidityPeriodExpiryNumber', 'assignmentValidityPeriodExpiryUOM'),
    ('assignmentDueOnDay', 'assignmentDueMonth'),
    ('assignmentReassignOnDay', 'assignmentReassignOnMonth'),
    ('assignmentValidityPeriodExpiryDay', 'assignmentValidityPeriodExpiryMonth'),
    ('learningItemLearnerDataCollectionTypeESS', 'learningItemLearnerDataQuestionnaireCodeESS'),
)


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError('CRS-FIELD-NUMBER: finite nonnegative decimal required')
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError('CRS-FIELD-NUMBER: finite nonnegative decimal required') from None
    if not result.is_finite() or result < 0 or str(value).strip() != str(value):
        raise ValueError('CRS-FIELD-NUMBER: finite nonnegative decimal required')
    return result


def scalar(field, value):
    if value is None or isinstance(value, str) and not value.strip():
        raise ValueError('CRS-CLEAR: loader clear encoding is unverified for ' + field)
    if field in DECIMALS:
        return format(number(value), 'f')
    if field in INTEGERS:
        if isinstance(value, bool) or not re.fullmatch(r'0|[1-9][0-9]*', str(value)):
            raise ValueError('CRS-FIELD-INTEGER: ' + field)
        if field.endswith(('OnDay', 'ExpiryDay')) and not 1 <= int(value) <= 31:
            raise ValueError('CRS-FIELD-DAY: ' + field)
        return str(value)
    if not isinstance(value, str) or any(c in value for c in '|\r\n\x00') or value == '#NULL':
        raise ValueError('CRS-FIELD-TEXT: unsupported scalar encoding for ' + field)
    if field in FLAGS and value not in ('Y', 'N'):
        raise ValueError('CRS-FIELD-FLAG: ' + field)
    if field in DATES:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value, re.ASCII):
            raise ValueError('CRS-FIELD-DATE: use YYYY-MM-DD for ' + field)
        date.fromisoformat(value)
    return value


def instructor_list(value):
    values = value.split(',') if isinstance(value, str) else value
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError('CRS-INSTRUCTORS: exact resource numbers required')
    result = [v.strip() for v in values]
    if any(any(c in v for c in '|,;=\r\n\x00') or v == '#NULL' for v in result) or len(result) != len(set(result)):
        raise ValueError('CRS-INSTRUCTORS: duplicate or unsafe resource number')
    return result


def normalize_instructors(intent, baseline):
    """Source handler synchronizes a complete set; never send an add-only list."""
    if not isinstance(intent, dict) or not intent or set(intent) - {'add', 'remove', 'replace'}:
        raise ValueError('CRS-INSTRUCTORS: use add/remove or replace')
    if 'replace' in intent and len(intent) != 1:
        raise ValueError('CRS-INSTRUCTORS: replace cannot be combined with add/remove')
    old = [] if baseline is None or baseline == '' else instructor_list(baseline)
    add, remove = instructor_list(intent.get('add', [])), instructor_list(intent.get('remove', []))
    if set(add) & set(remove) or set(remove) - set(old):
        raise ValueError('CRS-INSTRUCTORS: conflicting change or absent removal')
    desired = instructor_list(intent['replace']) if 'replace' in intent else [v for v in old if v not in remove] + [v for v in add if v not in old]
    if not desired:
        raise ValueError('CRS-CLEAR: removing all instructors requires verified loader clear encoding')
    return {'value': ','.join(desired), 'added': [v for v in desired if v not in old],
            'removed': [v for v in old if v not in desired], 'before': old, 'after': desired}


def normalized(inputs, baseline=None):
    changes = {k: scalar(k, v) for k, v in inputs.items() if k in FIELDS}
    delta = None
    if INTENT in inputs:
        if INSTRUCTORS in inputs:
            raise ValueError('CRS-INSTRUCTORS: supply intent or a complete list, not both')
        if baseline is None or INSTRUCTORS not in baseline:
            raise ValueError('CRS-INSTRUCTORS: current full instructor baseline required')
        delta = normalize_instructors(inputs[INTENT], baseline[INSTRUCTORS])
        changes[INSTRUCTORS] = delta['value']
    elif INSTRUCTORS in changes:
        delta = normalize_instructors({'replace': instructor_list(changes[INSTRUCTORS])},
                                      (baseline or {}).get(INSTRUCTORS))
        changes[INSTRUCTORS] = delta['value']
    return changes, delta


def validate_groups(payload, baseline=None):
    baseline = baseline or {}
    for group in GROUPS:
        if not set(group) & payload.keys():
            continue
        if payload.get('RestAction') == 'PATCH' and any(k not in payload and k not in baseline for k in group):
            raise ValueError('CRS-FIELD-BASELINE: complete affected group required')
        merged = {k: payload.get(k, baseline.get(k)) for k in group}
        if group[0] in DECIMALS:
            low, high, currency = merged.values()
            if low is None or high is None or not currency:
                raise ValueError('CRS-PRICING: both bounds and currency required')
            if number(low) > number(high):
                raise ValueError('CRS-PRICING: minimum exceeds maximum')
        elif group[0] in DATES:
            low, high = merged.values()
            if low is not None and high is not None and str(low)[:10] > str(high)[:10]:
                raise ValueError('CRS-DATES: start exceeds end')
        elif group[0] == 'learningItemLearnerDataCollectionTypeESS':
            kind, questionnaire = merged.values()
            if kind != 'ORA_NONE' and not questionnaire:
                raise ValueError('CRS-QUESTIONNAIRE: exact questionnaire required')
            if kind == 'ORA_NONE' and questionnaire:
                raise ValueError('CRS-CLEAR: questionnaire removal encoding is unverified')
        elif merged[group[0]] is not None and not merged[group[1]]:
            raise ValueError('CRS-FIELD-COUNTERPART: ' + group[1])


def metadata(field, value, attr, action):
    create = action == 'POST'
    if (attr.get('creatable', attr.get('updatable')) is not True if create else attr.get('updatable') is not True):
        raise ValueError('CRS-MAPPING: field not writable: ' + field)
    if attr.get('allowChanges') not in (('always', 'inCreate') if create else ('always',)):
        raise ValueError('CRS-MAPPING: field change semantics unresolved: ' + field)
    kind = attr.get('type')
    if kind in ('integer', 'number') or attr.get('format') == 'BigInt':
        val = number(value)
        if (kind == 'integer' or attr.get('format') == 'BigInt') and val != val.to_integral():
            raise ValueError('CRS-MAPPING: integral value required: ' + field)
        for key in ('minimum', 'maximum'):
            if key in attr and (val < Decimal(str(attr[key])) if key == 'minimum' else val > Decimal(str(attr[key]))):
                raise ValueError('CRS-FIELD-RANGE: ' + field)
    elif kind == 'date' or kind == 'datetime' and field in DATES:
        # Fusion Describe exposes these calendar-date fields as datetime.
        # Preserve the existing YYYY-MM-DD contract; do not accept arbitrary
        # timestamps or extend datetime support to unrelated fields.
        date.fromisoformat(value)
    elif kind != 'string':
        raise ValueError('CRS-MAPPING: unsupported metadata type: ' + field)
    for key in ('maxLength', 'loaderLength', *(['precision'] if kind == 'string' and not attr.get('format') else [])):
        if key in attr and len(value) > int(attr[key]):
            raise ValueError('CRS-FIELD-LENGTH: ' + field)


def references(payload, baseline=None):
    values = {k: payload[k] for k in REFERENCES if k in payload}
    for group in GROUPS:
        if set(group) & payload.keys():
            values.update({k: payload.get(k, (baseline or {}).get(k)) for k in group if k in REFERENCES})
    return {k: instructor_list(v) if k == INSTRUCTORS else [v] for k, v in values.items() if v is not None}


def owner_checks(request, evidence, requirement, expected, now=None):
    """Use the Catalog's attributable owner-evaluation model; no ready booleans.

    expected maps field -> exact value(s). The active workflow must obtain and
    review each named provider finding, including evidence refs, before preview.
    """
    if not expected:
        return
    fact = (evidence or {}).get(requirement, {})
    if (not validate_envelope(request, fact, now) or fact.get('provider') != 'learning-catalog.manage-courses'
            or fact.get('source') != 'reviewed_owner_evaluation' or not fact.get('report_reference')):
        raise ValueError('CRS-' + requirement.upper() + ': current attributable owner findings required')
    findings = fact.get('fields', {})
    for field, value in expected.items():
        row = findings.get(field, {})
        if row.get('value') != value or row.get('result') != 'pass' or not row.get('evidence_ref'):
            raise ValueError('CRS-' + requirement.upper() + ': unresolved ' + field)
        required = {'field_references': ('exact_identity', 'active_state', 'compatible_scope'),
                    'field_impact': ('history_preserved', 'no_reconciliation'),
                    'field_semantics': ('compatible_settings', 'source_contract')}[requirement]
        checks = row.get('checks', {})
        if any(not isinstance(checks.get(k), dict) or checks[k].get('result') != 'pass'
               or not checks[k].get('evidence_ref') for k in required):
            raise ValueError('CRS-' + requirement.upper() + ': incomplete ' + field)


def semantics(payload):
    """Individual enabled codes do not establish compatible enrollment periods."""
    return {k: v for k, v in payload.items() if k.startswith('assignment') or k.startswith('learningItemApproval')
            or k in ('completionWorkflowEnabled', 'raiseCompletionSignal', 'learningItemCompletionWorkflowEnabled',
                     'learningItemSupportedEvents', 'learningItemCompletionSignalCondition', 'learningItemLearnerDataCollectionTypeESS',
                     'learningItemMarkCompleteMSS', 'learningItemEnrollmentVisibilityMSS')}


def equivalent(field, expected, actual):
    if field in DECIMALS | INTEGERS and expected is not None and actual is not None:
        try:
            return number(expected) == number(actual)
        except ValueError:
            return False
    if field in DATES and isinstance(expected, str) and isinstance(actual, str):
        # Observed Fusion date representation: date or UTC midnight only.
        return expected == actual or actual in (expected + 'T00:00:00Z', expected + 'T00:00:00+00:00')
    if field == INSTRUCTORS and expected is not None and actual is not None:
        try:
            return set(instructor_list(expected)) == set(instructor_list(actual))
        except ValueError:
            return False
    return type(expected) is type(actual) and expected == actual
