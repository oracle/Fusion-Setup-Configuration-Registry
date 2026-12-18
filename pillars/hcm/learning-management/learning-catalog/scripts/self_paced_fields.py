"""SPL scalar maintenance and field-specific comparison; no writes or grants."""
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import re

from catalog_access import validate_envelope

PROVIDER = 'learning-catalog.manage-self-paced-learning'
TEXT = set('''learningItemTitle learningItemShortDescription learningItemLongDescription
learningItemObjective learningItemIdealLearner learningItemInstructorDisplayName'''.split())
DATES = set('''learningItemPublishStartDate learningItemPublishEndDate learningItemFeatureStartDate
learningItemFeatureEndDate learningItemEnrollmentStartDate learningItemEnrollmentEndDate'''.split())
NUMBERS = {'learningItemExpectedEffortInSeconds'}
LANGUAGES = 'learningItemSupportedLanguages'
CODES = set('''learningItemPublisher learningItemBusinessDriver learningItemLearningLevel
learningItemAuthorType learningItemInstructorType learningItemNotificationPattern
learningItemEnrollCondition learningItemApprovalRuleESS learningItemApprovalRuleMSS
learningItemWithdrawalRuleESS learningItemWithdrawalRuleMSS learningItemSelfEnrollRetakeRule
learningItemEnrollmentVisibilityMSS learningItemLearnerDataCollectionTypeESS'''.split())
FLAGS = set('''learningItemCommunityOverridesVisibility learningItemLearningPathOverridesVisibility
learningItemMarkCompleteMSS learningItemCompletionCertificateEnabled completionWorkflowEnabled'''.split())
REFERENCES = set('''learningItemAuthorPersonNumber learningItemInstructorPersonNumber
learningItemCoordPersonNumber learningItemLearnerDataQuestionnaireCodeESS
learningItemCompletionCertificateFileName'''.split()) | {LANGUAGES}
FIELDS = TEXT | DATES | NUMBERS | CODES | FLAGS | REFERENCES | {'learningItemVisibility'}
ENROLL_MODE = 'learningItemEnrollCondition'
ENROLL_DATES = ('learningItemEnrollmentStartDate', 'learningItemEnrollmentEndDate')
PUBLISH_DATES = ('learningItemPublishStartDate', 'learningItemPublishEndDate')
ENROLL_GROUP = (ENROLL_MODE, *ENROLL_DATES, *PUBLISH_DATES)
ENROLL_SOURCE = 'https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f39633.htm'
GROUPS = tuple((p + 'StartDate', p + 'EndDate') for p in
               ('learningItemPublish', 'learningItemFeature', 'learningItemEnrollment')) + (
    ('learningItemAuthorType', 'learningItemAuthorPersonNumber'),
    ('learningItemInstructorType', 'learningItemInstructorPersonNumber', 'learningItemInstructorDisplayName'),
    ('learningItemLearnerDataCollectionTypeESS', 'learningItemLearnerDataQuestionnaireCodeESS'),
    ('learningItemCompletionCertificateEnabled', 'learningItemCompletionCertificateFileName'))


def languages(value):
    if not isinstance(value, str):
        raise ValueError('SPL-LANGUAGE: comma-separated exact language codes required')
    values = [v.strip() for v in value.split(',')]
    if not values or any(not re.fullmatch(r'[A-Za-z0-9_-]+', v) for v in values) or len(values) != len(set(values)):
        raise ValueError('SPL-LANGUAGE: empty, duplicate or malformed language code')
    return sorted(values)


def number(value):
    try:
        result = Decimal(str(value))
        if isinstance(value, bool) or not result.is_finite() or result < 0 or result != result.to_integral():
            raise ValueError('SPL-NUMBER: nonnegative integral effort required')
        return result
    except InvalidOperation:
        raise ValueError('SPL-NUMBER: nonnegative integral effort required') from None


def scalar(field, value):
    if value is None or value == '' or value == '#NULL':
        raise ValueError('SPL-CLEAR: loader clearing is unqualified: ' + field)
    if field in NUMBERS:
        return format(number(value), 'f')
    if not isinstance(value, str) or not value.strip() or any(c in value for c in '|\x00'):
        raise ValueError('SPL-SCALAR: unsupported value: ' + field)
    if field == 'learningItemVisibility' and value not in ('PUBLIC', 'PRIVATE'):
        raise ValueError('SPL-VISIBILITY: resolved Open or Private code required')
    if field in FLAGS and value not in ('Y', 'N'):
        raise ValueError('SPL-FLAG: Y or N required: ' + field)
    if field in DATES:
        if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
            raise ValueError('SPL-DATE: YYYY-MM-DD required')
        date.fromisoformat(value)
    if field == LANGUAGES:
        languages(value)
    return value


def date_value(value):
    if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        return date.fromisoformat(value)
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo != timezone.utc or any((parsed.hour, parsed.minute, parsed.second, parsed.microsecond)):
        raise ValueError('Only a calendar date or UTC midnight represents the same date')
    return parsed.date()


def equal(field, expected, actual):
    try:
        if expected is not None and actual is not None:
            if field == 'learningItemInactiveDate':
                from self_paced_deactivation import instant
                return instant(expected) == instant(actual)
            if field in NUMBERS:
                return number(expected) == number(actual)
            if field in DATES:
                return date_value(expected) == date_value(actual)
            if field == LANGUAGES:
                return languages(expected) == languages(actual)
        return type(expected) is type(actual) and expected == actual
    except (ValueError, TypeError, AttributeError):
        return False


def content_language_projection(payload, baseline, content_before):
    """Qualify the read-only Web URL language projection, never a child write.

    LearningContentVO aggregates parent language rows through the content's
    activity association. A shared/unknown baseline cannot use this bounded rule.
    """
    if LANGUAGES not in payload:
        return None
    expected = scalar(LANGUAGES, payload[LANGUAGES])
    before = None
    if payload['RestAction'] != 'POST':
        if (len(content_before) != 1 or content_before[0].get('type') != 'ORA_WEBLINK'
                or LANGUAGES not in baseline or 'sourceSupportedLanguages' not in content_before[0]
                or not equal(LANGUAGES, baseline[LANGUAGES], content_before[0]['sourceSupportedLanguages'])):
            raise ValueError('SPL-CONTENT-LANGUAGES: complete parent-matching Web URL baseline required')
        before = content_before[0]['sourceSupportedLanguages']
    return {'field': 'content.sourceSupportedLanguages', 'before': before, 'after': expected,
            'source': 'LearningContentVO language_codes projection; references/search-and-readback-repair.md#content-language-projection'}


def metadata(field, value, attr, action):
    flag = attr.get('creatable', attr.get('updatable')) if action == 'POST' else attr.get('updatable')
    if flag is not True or attr.get('allowChanges') not in (('always', 'inCreate') if action == 'POST' else ('always',)):
        raise ValueError('SPL-MAPPING: field writability unresolved: ' + field)
    kind = attr.get('type')
    if field == 'learningItemInactiveDate':
        from self_paced_deactivation import instant
        instant(value)
        if kind != 'datetime' and not (kind == 'string' and attr.get('format') == 'date-time'):
            raise ValueError('SPL-MAPPING: deactivation requires a timestamp attribute, not date-only metadata')
    if field in NUMBERS:
        if kind not in ('integer', 'number') and not (kind == 'string' and attr.get('format') in ('BigInt', 'BigDecimal')):
            raise ValueError('SPL-MAPPING: numeric type unresolved: ' + field)
        val = number(value)
        if ('minimum' in attr and val < Decimal(str(attr['minimum'])) or
                'maximum' in attr and val > Decimal(str(attr['maximum']))):
            raise ValueError('SPL-RANGE: ' + field)
    elif kind not in (('string', 'date', 'datetime') if field in DATES or field == 'learningItemInactiveDate' else ('string',)):
        raise ValueError('SPL-MAPPING: scalar type unresolved: ' + field)
    for limit in ('maxLength', 'loaderLength', *(['precision'] if kind == 'string' and not attr.get('format') else [])):
        if limit in attr and (int(attr[limit]) < 1 or len(str(value)) > int(attr[limit])):
            raise ValueError('SPL-LENGTH: ' + field)


def enrollment(payload, baseline):
    """Resolve only affected enrollment settings; never add fields to the write.

    Lookup/reference and source-contract qualification still belong to owner_checks.
    Derived dates are preview/read-back expectations, not silent payload edits.
    """
    result = {'settings': {}, 'derived_changes': []}
    if not set(ENROLL_GROUP) & payload.keys():
        return result
    create = payload['RestAction'] == 'POST'
    explicit_dates = set(ENROLL_DATES) & payload.keys()
    if create and explicit_dates and ENROLL_MODE not in payload:
        raise ValueError('SPL-ENROLLMENT-MODE: explicit enrollment dates require an explicit qualified mode')
    # Publication-only creation leaves enrollment defaults to Fusion. No
    # independent enrollment window or derived-value promise is inferred.
    if create and ENROLL_MODE not in payload:
        return result
    if not create and any(k not in baseline and k not in payload for k in ENROLL_GROUP):
        raise ValueError('SPL-BASELINE: complete enrollment mode and date settings required')
    merged = {k: payload.get(k, baseline.get(k)) for k in ENROLL_GROUP}
    mode = merged[ENROLL_MODE]
    if mode not in ('ORA_WHEN_VISIBLE', 'ORA_DATE_RANGE'):
        raise ValueError('SPL-ENROLLMENT-MODE: resolve the current supported enrollment mode')
    if mode == 'ORA_DATE_RANGE' and any(merged[k] is None for k in (PUBLISH_DATES[0], ENROLL_DATES[0])):
        raise ValueError('SPL-ENROLLMENT-DATES: Specific date range requires known publication and enrollment start dates')
    if mode == 'ORA_WHEN_VISIBLE':
        for enroll, publish in zip(ENROLL_DATES, PUBLISH_DATES):
            value = merged[publish]
            if enroll in payload and (publish not in payload and publish not in baseline
                                      or not equal(enroll, payload[enroll], value)):
                raise ValueError('SPL-ENROLLMENT-DATES: independent dates require Specific date range')
            # Reviewed syncEnrollmentDates copies the start only when the
            # publication start is non-null; it always copies the end, even
            # null. Do not promise a server-derived start-date clearing.
            if publish == PUBLISH_DATES[0] and value is None:
                continue
            # For POST, an omitted publication bound is an unresolved server
            # default. For PATCH the complete baseline makes null meaningful.
            if enroll not in payload and (publish in payload or publish in baseline):
                if not equal(enroll, baseline.get(enroll), value):
                    result['derived_changes'].append({'field': enroll, 'before': baseline.get(enroll),
                        'after': value, 'source': ENROLL_SOURCE})
            merged[enroll] = value
    for low, high in (PUBLISH_DATES, ENROLL_DATES):
        if merged[low] is not None and merged[high] is not None and date_value(merged[low]) > date_value(merged[high]):
            raise ValueError('SPL-DATES: start exceeds end in resulting enrollment/publication settings')
    result['settings'] = merged
    return result


def grouped(payload, baseline, *, enrollment_rules=True):
    result = {}
    for group in GROUPS:
        if set(group) & payload.keys():
            if payload['RestAction'] == 'PATCH' and any(k not in baseline and k not in payload for k in group):
                raise ValueError('SPL-BASELINE: incomplete affected settings group')
            result.update({k: payload.get(k, baseline.get(k)) for k in group})
            if group[0] in DATES and (group != ENROLL_DATES or not enrollment_rules):
                low, high = (result[k] for k in group)
                if low is not None and high is not None and date_value(low) > date_value(high):
                    raise ValueError('SPL-DATES: start exceeds end')
    if enrollment_rules:
        result.update(enrollment(payload, baseline)['settings'])
    return result


def owner_checks(request, findings, name, expected, baseline_fingerprint, now=None):
    """Attributable owner review is required; a user readiness boolean is not evidence."""
    if name == 'field_semantics' and request.get('operation') in ('create', 'update'):
        # These Y/N flags delegate visibility through containing items without
        # creating associations. Scalar, current loader/REST writability and
        # existing-item usage/dependency impact checks still apply. Their source contract is task-owned, not an
        # arbitrary reviewed-pass input (catalog-visibility-and-audience.md).
        from self_paced_visibility import OVERRIDES
        for field in set(OVERRIDES.values()) & expected.keys():
            scalar(field, expected[field])
        expected = {k: v for k, v in expected.items() if k not in OVERRIDES.values()}
    if name in ('field_references', 'field_semantics') and (findings or {}).get('business_references'):
        from self_paced_business_references import validated_values
        selected = validated_values(request, findings['business_references'], now)
        if any(expected[k] != selected[k] for k in expected.keys() & selected.keys()):
            raise ValueError('SPL-REFERENCES: resolved business values differ from the prepared values')
        expected = {k: v for k, v in expected.items() if k not in selected}
    if name == 'field_references' and LANGUAGES in expected and (findings or {}).get('language', {}).get('source') == 'self_paced_references.v1':
        from self_paced_references import validate_language
        validate_language(request, findings['language'], now=now)
        if findings['language']['value'] != expected[LANGUAGES]:
            raise ValueError('The resolved content languages differ from the prepared values.')
        expected = {k: v for k, v in expected.items() if k != LANGUAGES}
    if not expected:
        return
    fact = (findings or {}).get(name, {})
    if (not validate_envelope(request, fact, now) or fact.get('provider') != PROVIDER
            or fact.get('source') != 'reviewed_owner_evaluation' or not fact.get('report_reference')
            or fact.get('baseline_fingerprint') != baseline_fingerprint):
        raise ValueError('SPL-' + name.upper() + ': current baseline-bound owner findings required')
    required = {'field_references': ('exact_identity', 'active_state', 'compatible_scope'),
                'field_semantics': ('compatible_settings', 'source_contract'),
                'field_impact': ('complete_impact', 'history_preserved', 'no_reconciliation'),
                'processing': ('terminal_success', 'content_usable', 'no_pending_changes')}[name]
    for field, value in expected.items():
        row = fact.get('fields', {}).get(field, {})
        if row.get('value') != value or row.get('result') != 'pass' or not row.get('evidence_ref'):
            raise ValueError('SPL-' + name.upper() + ': unresolved ' + field)
        checks = row.get('checks', {})
        if any(not isinstance(checks.get(k), dict) or checks[k].get('result') != 'pass'
               or not checks[k].get('evidence_ref') for k in required):
            raise ValueError('SPL-' + name.upper() + ': incomplete ' + field)
