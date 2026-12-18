"""Source-backed lifecycle rules; no transport, approval or filesystem writes.

The sibling Learning services remain the owners of renewal calendar validation,
reference resolution and configuration code mappings. This module adds update
semantics: sparse changes, explicit clears, immutable identity and child removal.
"""
from collections import Counter
from copy import deepcopy
from datetime import date, datetime
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, urlsplit

SHARED = Path(__file__).resolve().parents[2] / 'scripts'
if str(SHARED) not in sys.path:
    sys.path.insert(0, str(SHARED))
import assignment_policy as policy
import profile_configuration as configuration
import profile_common as common
import profile_renewal as renewal
import profile_values as values

ROOT = common.ROOT
BASE = ROOT.rsplit('/', 1)[0]
CRITERIA = 'learningAssignmentProfileCriteria'
RECORDS = 'assignmentProfileRecords'
ACTIVE = 'ORA_ASSIGN_ACTIVE'
INACTIVE = 'ORA_ASSIGN_INACTIVE'
CONTINUOUS = 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'
METADATA = frozenset({
    'assignmentProfileTitle', 'assignmentProfileDescription', 'assignmentNotes',
    'assignmentProfileStartDate', 'assignmentProfileEndDate', 'processingFrequency',
    'assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits',
    'ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits',
    'minimumDaysToComplete', 'withdrawOnProcessing', 'waivePrerequisites',
})
NUMBER_TYPES = frozenset({'ORA_DEST_INDIVIDUAL', 'ORA_DEST_DIRECT', 'ORA_DEST_ORG',
                          'ORA_LEARNING_ORGANIZATION'})
ID_TYPES = frozenset({'ORA_WORKER_ASGN_FLTRD_LST', 'ORA_LEARNER_ASGN_FLTRD_LST'})
DATE_FIELDS = ('assignmentProfileStartDate', 'assignmentProfileEndDate',
               'assignmentDueDate', 'ongoingAssignmentDueDate')
DUE_GROUPS = (
    ('assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits'),
    ('ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits'),
)
CHOICE_ALIASES = dict(configuration.CHOICE_FIELDS)


class LifecycleError(ValueError):
    def __init__(self, code, failure_class='input_validation', fields=()):
        self.code, self.failure_class, self.fields = code, failure_class, tuple(fields)
        super().__init__(code)  # Do not expose protected values in errors.


def require(condition, code, failure_class='input_validation', fields=()):
    if not condition:
        raise LifecycleError(code, failure_class, fields)


def link(row, ctx, *, collection=None, child=None):
    """Use one advertised owner link, never synthesize an opaque resource key."""
    metadata = row.get('@context', {})
    require(isinstance(metadata, dict), 'INVALID_OWNER_LINKS', 'catalog_mismatch')
    groups = (row.get('links', []), metadata.get('links', []))
    require(all(isinstance(group, list) and all(isinstance(x, dict) for x in group)
                for group in groups), 'INVALID_OWNER_LINKS', 'catalog_mismatch')
    candidates = [x for group in groups for x in group if
                  (x.get('rel') == 'child' and x.get('name') == child if child else
                   x.get('rel') == 'self')]
    require(candidates, 'EXACT_OWNER_LINK_REQUIRED', 'catalog_mismatch')
    origin = urlsplit(ctx['origin'])
    paths = set()
    for candidate in candidates:
        value = candidate.get('href')
        require(isinstance(value, str) and '\\' not in value and
                not any(ord(c) < 33 or ord(c) == 127 for c in value),
                'OWNER_LINK_TARGET_MISMATCH', 'catalog_mismatch')
        try:
            u = urlsplit(value)
            require(u.scheme == 'https' and not u.username and not u.password and not u.query
                    and not u.fragment and (u.hostname, u.port or 443) == (origin.hostname, origin.port or 443),
                    'OWNER_LINK_TARGET_MISMATCH', 'catalog_mismatch')
        except ValueError:
            raise LifecycleError('OWNER_LINK_TARGET_MISMATCH', 'catalog_mismatch') from None
        if collection:
            require(re.fullmatch(re.escape(collection) + '/' + common.KEY, u.path),
                    'OPAQUE_ITEM_LINK_REQUIRED', 'catalog_mismatch')
        paths.add(u.path)
    require(len(paths) == 1, 'EXACT_OWNER_LINK_REQUIRED', 'catalog_mismatch')
    path = paths.pop()
    if child:
        parent = link(row, ctx, collection=ROOT)
        require(path == parent + '/child/' + child, 'CHILD_OWNER_MISMATCH', 'catalog_mismatch')
    return path


def _calendar_date(value, *, allow_timestamp=False):
    if not isinstance(value, str):
        raise ValueError('Date text required')
    if len(value) == 10:
        return date.fromisoformat(value)
    if allow_timestamp and re.fullmatch(r'\d{4}-\d{2}-\d{2}T.+', value):
        return datetime.fromisoformat(value.replace('Z', '+00:00')).date()
    raise ValueError('ISO calendar date required')


def scalar_equal(field, expected, actual):
    if expected is None or actual is None:
        return expected is None and actual is None
    if field in DATE_FIELDS:
        # These are calendar dates; REST can return a midnight timestamp.
        try:
            return (_calendar_date(expected, allow_timestamp=True)
                    == _calendar_date(actual, allow_timestamp=True))
        except ValueError:
            return False
    if field in values.NUMBERS:
        return values.equal(field,expected,actual)
    return expected == actual


def _comparable_asset_links(record, fields):
    result = deepcopy(record)
    for field, parameter in fields.items():
        value = result.get(field)
        if not isinstance(value, str):
            continue
        try:
            url = urlsplit(value)
            query = parse_qsl(url.query, keep_blank_values=True, strict_parsing=True)
            if (url.scheme == 'https' and url.hostname and not url.username
                    and not url.password and len(query) == 1
                    and query[0][0] == parameter and query[0][1]):
                result[field] = url._replace(query=parameter +
                    '=<rotating-cover-art-credential>').geturl()
        except ValueError:
            pass
    return result


def comparable_profile(profile):
    """Retain every state/version field except a sole rotating image token.

    Raw responses are unchanged. Image addresses and unrecognized URL shapes
    remain exact comparisons.
    """
    return _comparable_asset_links(profile, {'learningItemCoverArtLink': '__token__'})


def comparable_catalog_item(item):
    """Stable catalog-owner evidence for profile edits, not content authorization.

    Independently read SPL representations rotate credentials in six asset URLs.
    Preserve their addresses and every business/version field. Only the explicit
    single-parameter HTTPS shapes observed for these fields are normalized.
    Callers still own fresh identity, access, eligibility and exact item reads.
    """
    return _comparable_asset_links(item, {
        'learningItemCoverArtHighRenditionLink': '__token__',
        'learningItemCoverArtMedRenditionLink': '__token__',
        'learningItemCoverArtLowRenditionLink': '__token__',
        'learningItemDeliveryURL': 'hdnts',
        'learningItemDownloadURL': 'hdnts',
        'learningItemPreviewURL': 'hdnts',
    })


def fingerprint(snapshot):
    """Include current child identities/versions, ignoring representation ordering."""
    return common.digest({
        'profile': comparable_profile(snapshot['profile']),
        'criteria': sorted(snapshot['criteria'], key=common.digest),
        'records': sorted(snapshot['records'], key=common.digest),
        'etag': snapshot.get('etag'),
        'effective_date': snapshot.get('effective_date'),
    })


def validate_request(request):
    require(isinstance(request, dict) and set(request) <= {
        'operation', 'profile_number', 'changes', 'add', 'remove', 'renewal'}, 'INVALID_REQUEST')
    require(request.get('operation') in ('update', 'cancel'), 'LIFECYCLE_OPERATION_REQUIRED')
    require(common.text(request.get('profile_number'), 30), 'EXACT_PROFILE_NUMBER_REQUIRED')
    require(isinstance(request.get('changes', {}), dict), 'CHANGES_OBJECT_REQUIRED')
    require(isinstance(request.get('add', []), list) and isinstance(request.get('remove', []), list),
            'AUDIENCE_DELTA_REQUIRED')
    require(len(request.get('add', [])) + len(request.get('remove', [])) <= 200,
            'AUDIENCE_CHANGE_LIMIT')
    if request['operation'] == 'cancel':
        require(not request.get('add') and not request.get('remove') and 'renewal' not in request,
                'CANCELLATION_MUST_BE_SEPARATE')
    else:
        require(set(request.get('changes', {})) <= METADATA, 'IMMUTABLE_OR_UNSELECTED_FIELD',
                fields=set(request.get('changes', {})) - METADATA)


def renewal_delta(model, current, *, family, now, time_zone):
    """Omission means preserve; explicit null means disable with Never expiry.

    When enabled, let the server derive expiry rather than round-tripping
    derived GET values. The REST rule transformer owns derived expiry and the
    obsolete calendars identified by renewal_managed_clears(). Sending those
    calendars back, even as null, invokes their inapplicable-field validators.
    """
    result = {field: None for field in configuration.RENEWAL_FIELDS
              if current.get(field) is not None
              and (not isinstance(current[field], str) or current[field].strip())}
    if model is None:
        result.update(dict.fromkeys(configuration.EXPIRY_FIELDS))
        # The server derives ORA_RENEW_NONE on disabling. It is a GET value,
        # not necessarily a selectable option in the renewal timing LOV.
        result.update(enableRenewals='N', validityPeriodExpiryRule='ORA_EXP_NEVER')
        return result
    validated = renewal.validate_renewal(model,
        assignment_type={'ORA_REQUIRE_ASSIGNMENT': 'Required', 'ORA_JOIN_ASSIGNMENT': 'Voluntary'}[
            current['assignmentType']], family=family, validation_at=now, time_zone=time_zone)
    require(not validated['issues'] and validated['timeline']['status'] == 'Validated',
            'INVALID_RENEWAL_CONFIGURATION', fields=[x['field'] for x in validated['issues']])
    result.update(validated['native_candidate'])
    for field in renewal_managed_clears(result):
        result.pop(field, None)
    if result['renewalPeriod'] == 'ORA_START_SPECIFIC_DATE':
        # Fixed-start transformation does not write RENEWAL_OPTION. Explicitly
        # neutralize an old Before-due-date option before its interval is reset.
        # A non-null renewalPeriod continues to enable the fixed-start schedule.
        # The ordinary metadata gate must independently accept this current LOV.
        result['renewalOption'] = 'ORA_RENEW_NONE'
    return result


def renewal_managed_clears(payload):
    """Calendar effects of the source-owned renewalPeriod PATCH transformation.

    These fields are omitted from the request, but their clearing remains part
    of the independent saved-value check. A yearly-to-monthly fixed-start edit
    still needs its explicit reassignOnMonth clear; the server does not own it.
    """
    if payload.get('enableRenewals') != 'Y':
        return frozenset()
    period = payload.get('renewalPeriod')
    due = {'dueOnDay', 'dueMonth'}
    start = {'reassignOnDay', 'reassignOnMonth'}
    return frozenset({
        'ORA_ANNUAL_DUE_DATE': start,
        'ORA_START_SPECIFIC_DATE': due,
        'ORA_REL_TO_PRIOR_COMPLETION': due | start,
    }.get(period, ()))


def validate_dates(changes, current, today):
    merged = dict(current, **changes)
    parsed = {}
    for field in DATE_FIELDS:
        value = merged.get(field)
        if value is None:
            continue
        try:
            # Keep user changes date-only, while accepting the current REST
            # representation without modifying the captured baseline.
            parsed[field] = _calendar_date(value, allow_timestamp=field not in changes)
        except (TypeError, ValueError):
            raise LifecycleError('INVALID_PROFILE_DATE', fields=[field]) from None
    start = parsed.get('assignmentProfileStartDate')
    require(start is not None, 'START_DATE_REQUIRED')
    if 'assignmentProfileStartDate' in changes:
        require(start >= today, 'START_BEFORE_TODAY', fields=['assignmentProfileStartDate'])
        for field in ('assignmentProfileEndDate', 'assignmentDueDate'):
            require(field not in parsed or parsed[field] >= start, 'PROFILE_DATE_ORDER', fields=[field])
    for field in ('assignmentProfileEndDate', 'assignmentDueDate', 'ongoingAssignmentDueDate'):
        if field in changes and field in parsed:
            require(parsed[field] >= max(today, start), 'PROFILE_DATE_ORDER', fields=[field])


def requested_profile_changes(request, current, *, family, now, time_zone):
    """Share effective delta detection between capture planning and validation.

    This does not qualify an edit: profile_delta and the normal session still
    own state, dates, access, metadata and audience validation.
    """
    # Strip unchanged scalars; mere presence of advanced-rule fields triggers
    # expensive learner rule reconciliation in the inspected server code.
    changes = {k: deepcopy(v) for k, v in request.get('changes', {}).items()
               if not scalar_equal(k, v, current.get(k))}
    if 'renewal' in request:
        group = renewal_delta(request['renewal'], current, family=family, now=now, time_zone=time_zone)
        # Derived expiry fields are not comparable with the write representation.
        if any(not scalar_equal(k, v, current.get(k)) for k, v in group.items()
               if not (k == 'renewalOption' and v is None and current.get(k) == 'ORA_RENEW_NONE')
               if k not in configuration.EXPIRY_FIELDS):
            changes.update(group)
    return changes


def profile_delta(request, current, *, family, now, time_zone, today):
    validate_request(request)
    require(policy.positive_id(current.get('assignmentProfileId')), 'CURRENT_PROFILE_REQUIRED')
    require(current.get('assignmentProfileNumber') == request['profile_number'], 'PROFILE_IDENTITY_MISMATCH')
    require(current.get('assignmentProfileStatus') == ACTIVE, 'PROFILE_NOT_ACTIVE')
    require(current.get('assignmentSubType') == 'ORA_EVT_SUBT_ADMIN', 'ADMINISTRATOR_PROFILE_REQUIRED')
    require(current.get('assignmentType') in policy.ASSIGNMENT_TYPES, 'UNSUPPORTED_ASSIGNMENT_TYPE')
    if request['operation'] == 'cancel':
        changes = deepcopy(request.get('changes', {}))
        require(set(changes) <= policy.CANCEL_FIELDS, 'CANCEL_FIELDS_ONLY')
        changes.setdefault('assignmentProfileStatus', INACTIVE)
        changes.setdefault('excludeEnrollmentFromHistory', 'N')
        errors = policy.validate_profile('cancel', changes, current)
        require(not errors, 'INVALID_CANCELLATION', fields=[x['field'] for x in errors])
        return changes
    require(current.get('processingRule') == CONTINUOUS, 'CONTINUOUS_PROFILE_REQUIRED')
    require(family in ('Course', 'Learning Path', 'Self-Paced Learning'), 'UNSUPPORTED_EDIT_FAMILY')
    changes = requested_profile_changes(request, current, family=family, now=now, time_zone=time_zone)
    if changes:
        errors = policy.validate_profile('update', changes, current)
        require(not errors, 'INVALID_PROFILE_UPDATE', fields=[x['field'] for x in errors])
    validate_dates(changes, current, today)
    require('assignmentProfileTitle' not in changes or common.text(changes['assignmentProfileTitle'], 250),
            'TITLE_REQUIRED')
    merged = dict(current, **changes)
    if merged.get('assignmentType') == 'ORA_JOIN_ASSIGNMENT':
        require(merged.get('enableRenewals') != 'Y' and not any(
            merged.get(k) is not None for group in DUE_GROUPS for k in group), 'VOLUNTARY_RULE_CONFLICT')
    for kind, specific, amount, units in DUE_GROUPS:
        if not set((kind, specific, amount, units)).intersection(changes):
            continue
        if merged.get(kind) == 'ORA_RELATIVE_DATE':
            maximum = {'ORA_DAYS': 9999, 'ORA_MONTHS': 99, 'ORA_YEARS': 10}.get(merged.get(units))
            require(maximum and renewal.whole(merged.get(amount), maximum), 'DUE_DURATION_RANGE', fields=[amount])
    if set(changes) & {'ongoingDueDateType', 'minimumDaysToComplete'}:
        if merged.get('ongoingDueDateType') == 'ORA_SPECIFIC_DATE':
            require(renewal.whole(merged.get('minimumDaysToComplete'), 9999), 'MINIMUM_DAYS_REQUIRED')
        else:
            require(merged.get('minimumDaysToComplete') is None, 'MINIMUM_DAYS_INAPPLICABLE')
    return values.normalize_profile(changes)


def criterion_identity(row):
    typ = row.get('assignmentProfileCriteriaType')
    if typ in NUMBER_TYPES:
        key = row.get('assignmentProfileCriteriaTypeNumber')
        require(common.text(key, 255), 'CRITERION_NUMBER_REQUIRED')
    elif typ in ID_TYPES:
        key = row.get('assignmentProfileCriteriaTypeId')
        require(policy.positive_id(key), 'CRITERION_ID_REQUIRED')
        key = str(int(key))
    elif typ == 'ORA_DEST_ANALYSIS':
        key = row.get('reportName')
        require(common.text(key), 'EXACT_REPORT_NAME_REQUIRED')
    elif typ == 'ORA_DEST_PERSON_FILE':
        # Existing FILE criteria can be retained/removed as a whole. New FILE
        # creation uses the separately qualified file-upload workflow.
        key = row.get('assignmentProfileCriteriaTypeId')
        require(policy.positive_id(key), 'FILE_TRACKER_REQUIRED')
        key = str(int(key))
    else:
        raise LifecycleError('UNSUPPORTED_AUDIENCE_TYPE')
    return typ, key


def addition_payload(observed):
    """A current owner resolver supplies the native reference; never a free ID."""
    typ, identity = criterion_identity(observed)
    require(typ != 'ORA_DEST_PERSON_FILE', 'FILE_ADDITION_REQUIRES_UPLOAD_WORKFLOW')
    field = ('assignmentProfileCriteriaTypeId' if typ in ID_TYPES else
             'reportName' if typ == 'ORA_DEST_ANALYSIS' else 'assignmentProfileCriteriaTypeNumber')
    result = {'assignmentProfileCriteriaType': typ,
              field: int(identity) if typ in ID_TYPES else identity}
    if typ in NUMBER_TYPES:
        # A business number identifies the requested audience; it does not
        # replace the independently resolved person/group ID in a child POST.
        # Keep decimal text lossless for the current string/BigInt contract.
        resolved_id = observed.get('assignmentProfileCriteriaTypeId')
        require(policy.positive_id(resolved_id), 'RESOLVED_CRITERION_ID_REQUIRED',
                'catalog_mismatch', ['assignmentProfileCriteriaTypeId'])
        result['assignmentProfileCriteriaTypeId'] = str(int(resolved_id))
    return result


def plan(request, snapshot, additions, *, context, family, now, time_zone, today):
    current = snapshot['profile']
    changes = profile_delta(request, current, family=family, now=now, time_zone=time_zone, today=today)
    parent = link(current, context, collection=ROOT)
    criteria_path = link(current, context, child=CRITERIA)
    existing = {}
    for row in snapshot['criteria']:
        key = str(row.get('assignmentProfileCriteriaId'))
        require(policy.positive_id(key) and key not in existing
                and str(row.get('assignmentProfileId')) == str(current['assignmentProfileId']),
                'INVALID_CURRENT_CRITERIA', 'fusion_api')
        existing[key] = row
    removed = request.get('remove', [])
    require(all(policy.positive_id(k) for k in removed), 'EXACT_CRITERION_IDS_REQUIRED')
    removed = [str(int(k)) for k in removed]
    require(len(set(removed)) == len(removed) and set(removed) <= set(existing), 'UNKNOWN_OR_REPEATED_REMOVAL')
    require(len(additions) == len(request.get('add', [])), 'UNRESOLVED_ADDITIONS')
    added = [addition_payload(a) for a in additions]
    identities = [criterion_identity(r) for k, r in existing.items() if k not in removed]
    identities.extend(criterion_identity(r) for r in added)
    require(len(identities) == len(set(identities)), 'DUPLICATE_AUDIENCE_CRITERION')
    require(not set(criterion_identity(existing[k]) for k in removed) & set(map(criterion_identity, added)),
            'CONTRADICTORY_AUDIENCE_DELTA')
    # Empty final audience is an intentional supported edit, with prominent
    # withdrawal/mass-withdraw suppression disclosure in the preview.
    require(changes or added or removed, 'NO_CHANGES')
    if added:
        changes[CRITERIA] = added
    if not changes and removed:
        # Ensure the root update processor marks the profile Modified for a
        # removal-only batch, without resending advanced configuration fields.
        require(common.text(current.get('assignmentProfileTitle'), 250), 'TITLE_REQUIRED')
        changes['assignmentProfileTitle'] = current['assignmentProfileTitle']
    parts = [{'id': 'profile', 'path': parent[len(BASE):], 'operation': 'update',
              'effectiveOf': 'RangeMode=UPDATE', 'payload': changes}]
    if snapshot.get('etag'):
        parts[0]['ifMatch'] = snapshot['etag']
    for index, key in enumerate(removed, 1):
        row = existing[key]
        path = link(row, context, collection=criteria_path)
        part = {'id': 'remove_' + str(index), 'path': path[len(BASE):], 'operation': 'delete',
                'effectiveOf': 'RangeMode=DELETE_CHANGES', 'payload': {}}
        etag = row.get('@context', {}).get('changeIndicator')
        if etag:
            part['ifMatch'] = str(etag)
        parts.append(part)
    warnings = [
        'Saving is asynchronous; profile status alone does not verify all learner outcomes.',
        'Current roles assess access; Fusion enforces effective grants on the selected item.',
    ]
    if request['operation'] == 'cancel':
        warnings.append('History exclusion requests logical Deleted outcomes instead of Withdrawn/Incomplete.'
            if changes['excludeEnrollmentFromHistory'] == 'Y' else
            'Existing history is retained. Eligible current assignments use the selected cancellation status.')
    elif removed:
        warnings.extend([
            'Removing a criterion does not exclude people who still match another criterion.',
            'Withdrawal depends on the effective profile/learner rule and enhanced-reconciliation setting.',
        ])
        if not identities:
            warnings.append('The final audience is empty. Fusion may suppress an all-withdrawal reconciliation; verify each outcome.')
    if 'renewal' in request:
        warnings.append('Rule updates preserve learner overrides; future renewal generation needs separate acceptance.')
        if request['renewal'] is None:
            warnings.append('Disabling renewals clears renewal settings and sets validity expiry to Never.')
    if not snapshot.get('etag'):
        warnings.append('This target exposes no ETag. A fresh baseline is checked before submission; concurrent writes remain possible.')
    return {'operation': request['operation'], 'context': deepcopy(context),
            'profile_id': str(current['assignmentProfileId']), 'profile_path': parent,
            'profile_number': request['profile_number'], 'family': family,
            'current_status': current['assignmentProfileStatus'],
            'processing_rule': current.get('processingRule'),
            'current_withdrawal_policy': current.get('withdrawOnProcessing'),
            'field_changes': [{'field': k, 'before': deepcopy(current.get(k)), 'after': deepcopy(v)}
                              for k, v in changes.items() if k != CRITERIA
                              and not scalar_equal(k, v, current.get(k))],
            'audience_changes': {'add': deepcopy(added), 'remove': [{
                k: deepcopy(row.get(k)) for k in ('assignmentProfileCriteriaId',
                    'assignmentProfileCriteriaType', 'assignmentProfileCriteriaTypeId',
                    'assignmentProfileCriteriaTypeNumber', 'reportName')}
                for row in (existing[key] for key in removed)]},
            'payload': {'parts': parts}, 'expected_criteria': sorted(identities),
            'baseline_sha256': fingerprint(snapshot), 'warnings': warnings,
            'created_at': now.isoformat(), 'product_date': today.isoformat(),
            'time_zone': time_zone, 'execution_route': 'core-rest-profile-lifecycle',
            'method': 'POST', 'endpoint': BASE,
            'content_type': 'application/vnd.oracle.adf.batch+json',
            'additional_ess_submissions': []}


def check_saved(preview, snapshot):
    """Keep storage, processing and learner outcomes separate and fail closed."""
    if snapshot.get('effective_date') != preview['product_date']:
        return [{'code': 'PROFILE_EFFECTIVE_DATE_MISMATCH'}]
    current = snapshot['profile']
    errors = []
    if str(current.get('assignmentProfileId')) != preview['profile_id']:
        return [{'code': 'READBACK_IDENTITY_MISMATCH'}]
    expected = preview['payload']['parts'][0]['payload']
    for field in renewal_managed_clears(expected):
        if current.get(field) is not None:
            errors.append({'code': 'SAVED_VALUE_MISMATCH', 'field': field})
    for field, value in expected.items():
        if field in (CRITERIA, 'assignmentProfileStatus'):
            continue
        # GET exposes derived expiry columns when renewals are enabled.
        if field in configuration.EXPIRY_FIELDS and expected.get('enableRenewals') == 'Y':
            continue
        if (field == 'renewalOption' and value is None and current.get(field) == 'ORA_RENEW_NONE'
                and (expected.get('enableRenewals') == 'N'
                     or expected.get('renewalPeriod') == 'ORA_START_SPECIFIC_DATE')):
            continue
        if not scalar_equal(field, value, current.get(field)):
            errors.append({'code': 'SAVED_VALUE_MISMATCH', 'field': field})
    try:
        actual = Counter(criterion_identity(r) for r in snapshot['criteria'])
        if actual != Counter(tuple(v) for v in preview['expected_criteria']):
            errors.append({'code': 'SAVED_AUDIENCE_MISMATCH'})
        for added in preview['audience_changes']['add']:
            if added.get('assignmentProfileCriteriaType') not in NUMBER_TYPES:
                continue
            matches = [row for row in snapshot['criteria']
                       if criterion_identity(row) == criterion_identity(added)]
            if len(matches) == 1:
                expected_id = added.get('assignmentProfileCriteriaTypeId')
                if not policy.positive_id(expected_id):
                    errors.append({'code': 'SAVED_AUDIENCE_REFERENCE_ID_UNVERIFIED',
                                   'field': 'assignmentProfileCriteriaTypeId'})
                    continue
                actual_id = matches[0].get('assignmentProfileCriteriaTypeId')
                if (not policy.positive_id(actual_id)
                        or str(int(actual_id)) != str(int(expected_id))):
                    errors.append({'code': 'SAVED_AUDIENCE_REFERENCE_ID_MISMATCH',
                                   'field': 'assignmentProfileCriteriaTypeId'})
    except LifecycleError:
        errors.append({'code': 'SAVED_AUDIENCE_UNVERIFIED'})
    return errors
