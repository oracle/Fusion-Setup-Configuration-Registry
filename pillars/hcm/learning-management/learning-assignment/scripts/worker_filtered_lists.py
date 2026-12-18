"""Existing Worker and Learning filtered-list references for assignment profiles.

The host supplies current Core GET and verified login identity for backend
selection-access assessment. No authentication, list authoring, learner extraction or submission.
Keep observations private. Native criteria retain the list rather than a roster.
"""
from copy import deepcopy
from datetime import datetime, timezone
import importlib.util
import math
from pathlib import Path
from urllib.parse import urlsplit
import json

import assignment_policy as policy
import profile_loader_keys as loader_keys
import profile_audience as audience

_spec = importlib.util.spec_from_file_location('assignment_list_lookup',
    Path(__file__).resolve().parents[2] / 'learning-audience/scripts/filtered_list_lookup.py')
lookup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lookup)

TYPE = 'ORA_WORKER_ASGN_FLTRD_LST'
LEARNING_TYPE = 'ORA_LEARNER_ASGN_FLTRD_LST'
TYPES = frozenset({TYPE, LEARNING_TYPE})
OWNER = 'resolve_assignment_worker_filtered_list'
PERMISSION = '/vbcs/hcm/learning-assignments/flows/main/pages/assignment-details/actions/worker-assignment-filtered-list'
PRIVILEGE = 'WLF_SELECT_LEARNING_AUDIENCE_BY_FILTERED_LIST_PRIV'
SCIM = '/hcmRestApi/scim/Users'
# Reviewed hcmLearn JAZN: 2030-2057, 20229-20265, 22599-22722.
# A source mapping is an assessment, not a target effective-policy export.
MAPPED_ROLES = frozenset({'ORA_WLF_LEARNING_SPECIALIST_JOB',
    'ORA_WLF_LEARNING_ASSIGNMENT_MANAGEMENT_DUTY',
    'ORA_WLF_LEARNING_CATALOG_ALL_ITEMS_MANAGEMENT_DUTY',
    'ORA_WLF_LEARNING_CATALOG_MANAGEMENT_DUTY'})
ROLE_WARNING = {'code': 'WORKER_LIST_ROLE_ACCESS_ASSESSED', 'message':
               ('Filtered-list selection access is assessed from current assigned roles and reviewed JAZN. '
                'Effective grants and source-to-target deployment equivalence are not independently verified. '
                'Fusion enforces the approved operation; stop on any denial.')}
FIELDS = ('ListId', 'Name', 'ObjectName', 'Subscriber', 'Active', 'ListScope', 'LastUpdateDate', 'Criteria')
ROOT = 'learningAssignmentProfiles'
CHILD = 'learningAssignmentProfileCriteria'


# Retain the module name and Worker defaults for existing callers. Each request
# selects its own kind; never switch module globals between audiences.
def kind(criteria_type=TYPE):
    if not isinstance(criteria_type, str) or criteria_type not in TYPES:
        fail('FILTERED_LIST_TYPE_REQUIRED', 'Select Worker or Learning assignment filtered lists.', 'input_validation')
    learning = criteria_type == LEARNING_TYPE
    return {
        'type': criteria_type,
        'owner': 'resolve_assignment_learning_filtered_list' if learning else OWNER,
        'permission': PERMISSION.replace('/worker-assignment-', '/learning-assignment-') if learning else PERMISSION,
        'source': 'ORA_LEARNING_RECORD_LIST' if learning else 'ORA_HCM_LIST',
        'summary_key': 'learning_filtered_lists' if learning else 'worker_filtered_lists',
        'prefix': 'LEARNING_LIST' if learning else 'WORKER_LIST',
        'required_code': 'CURRENT_LEARNING_FILTERED_LIST_REQUIRED' if learning else 'CURRENT_WORKER_FILTERED_LIST_REQUIRED',
        'warning': dict(ROLE_WARNING, code='LEARNING_LIST_ROLE_ACCESS_ASSESSED') if learning else deepcopy(ROLE_WARNING),
    }


class FilteredListError(ValueError):
    def __init__(self, code, message, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(message)


def fail(code, message, failure_class='catalog_mismatch'):
    raise FilteredListError(code, message, failure_class)


def _text(value):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= 2048
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _context(context):
    if not isinstance(context, dict) or any(not _text(context.get(k)) for k in
            ('origin', 'environment', 'principal', 'evaluate_as', 'learning_item')):
        raise ValueError()
    origin = urlsplit(context['origin'])
    if (origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
            or origin.path or origin.query or origin.fragment):
        raise ValueError()
    origin.port


def _fresh(stamp, now, maximum):
    observed = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    return (isinstance(now, datetime) and now.tzinfo is not None and observed.tzinfo is not None
            and type(maximum) in (int, float) and math.isfinite(maximum) and 0 <= maximum <= 300
            and 0 <= (now-observed).total_seconds() <= maximum)


def _audit_grant(audit, context, observed_at, permission):
    """Consume current security-owner evidence, never a caller allow flag.

    The host obtains/normalizes the audit through its owner. This local contract
    validates attribution and binding; a digest cannot authenticate an input.
    """
    if (not isinstance(audit, dict) or audit.get('owner') != 'hcm-security'
            or not _text(audit.get('report_reference')) or audit.get('context') != context
            or audit.get('complete') is not True
            or not _fresh(audit.get('observed_at'), observed_at, 300)
            or not isinstance(audit.get('rows'), list) or not audit['rows']):
        raise ValueError()
    matching = []
    for row in audit['rows']:
        if (not isinstance(row, dict) or row.get('userName') != context['principal']
                or not _text(row.get('resource')) or not _text(row.get('operation'))
                or row.get('decision') not in {'allow', 'deny'}):
            raise ValueError()
        if row['resource'] == permission and row['operation'] == 'view':
            matching.append(row)
    if (not matching or any(r['decision'] == 'deny' for r in matching)
            or not any(r.get('privilege') == PRIVILEGE for r in matching)):
        raise ValueError()
    return audit['report_reference'], audit['observed_at']


def _assigned_roles(payload, principal):
    """Require the complete exact active account, as in Learning Catalog.

    Do not guess inherited/custom-role hierarchies from display names.
    """
    if (not isinstance(payload, dict) or not isinstance(payload.get('Resources'), list)
            or len(payload['Resources']) != 1 or payload.get('hasMore', False) is not False
            or type(payload.get('totalResults', 1)) is not int or payload.get('totalResults', 1) != 1
            or type(payload.get('startIndex', 1)) is not int or payload.get('startIndex', 1) != 1):
        raise ValueError()
    user = payload['Resources'][0]
    if (not isinstance(user, dict) or not isinstance(user.get('userName'), str)
            or user['userName'].casefold() != principal.casefold()
            or not (user.get('active') is True or user.get('active') == 'true')
            or not isinstance(user.get('roles'), list) or user.get('rolesHasMore', False) is not False):
        raise ValueError()
    roles = set()
    for role in user['roles']:
        if not isinstance(role, dict):
            raise ValueError()
        code = role.get('value') or role.get('name')
        if not _text(code):
            raise ValueError()
        if role.get('value') and role.get('name') and role['value'] != role['name']:
            raise ValueError()
        roles.add(code)
    return sorted(roles)


def observe_selection_access(*, context, identity, core_get, observed_at, audit=None, criteria_type=TYPE):
    """Assess selection through the declared Core read or a current owner audit.

    identity comes from the existing verified OAuth subject for this target and
    Core session, never typed input. core_get uses that same session. No login,
    direct transport, UI, security mutation or assignment submission occurs here.
    An unmapped role needs an audit; a list GET is not a selection grant.
    """
    selected = kind(criteria_type)
    try:
        _context(context)
        if (identity != {'userName': context['principal'], 'source': 'verified_oauth_subject'}
                or not isinstance(observed_at, datetime) or observed_at.tzinfo is None):
            raise ValueError()
        if audit is not None:
            reference, stamp = _audit_grant(audit, context, observed_at, selected['permission'])
            facts = {'basis': 'effective_access_audit', 'report_reference': reference,
                     'grants_verified': True, 'deployment_verified': True, 'warnings': []}
        else:
            if not callable(core_get):
                raise ValueError()
            # Core owns target pinning, auth, redirects and bounded request handling.
            payload = core_get(context['origin'] + SCIM,
                {'filter': 'userName eq ' + json.dumps(context['principal']), 'count': '2'}, timeout=15)
            roles = _assigned_roles(payload, context['principal'])
            mapped = sorted(MAPPED_ROLES.intersection(roles))
            if not mapped:
                fail(selected['prefix'] + '_SELECTION_ACCESS_UNVERIFIED',
                     'No reviewed filtered-list role chain was found; obtain a current exact security-owner audit.', 'auth/authz')
            stamp = observed_at.isoformat()
            facts = {'basis': 'documented_role_chain_assessment', 'roles': roles, 'mapped_roles': mapped,
                     'grants_verified': False, 'deployment_verified': False, 'warnings': [deepcopy(selected['warning'])]}
    except (TypeError, ValueError, AttributeError, OverflowError) as exc:
        if isinstance(exc, FilteredListError):
            raise
        fail(selected['prefix'] + '_ACCESS_REQUIRED', 'Require current exact-user role evidence or a bound security-owner audit.', 'auth/authz')
    body = {'owner': selected['owner'] + '_access', 'context': deepcopy(context),
            'observed_at': stamp, 'permission': selected['permission'], 'privilege': PRIVILEGE, 'action': 'view',
            'source': 'backend_learning_assignment_audience', 'assessed': True, **facts}
    return dict(body, evidence_digest=audience.digest(body))


def validate_access(access, *, context, now, max_age_seconds, criteria_type=TYPE):
    selected = kind(criteria_type)
    try:
        _context(context)
        body = {k: v for k, v in access.items() if k != 'evidence_digest'}
        if (body['owner'] != selected['owner'] + '_access' or body['context'] != context
                or body['permission'] != selected['permission'] or body['source'] != 'backend_learning_assignment_audience'
                or body['privilege'] != PRIVILEGE or body['action'] != 'view' or body['assessed'] is not True
                or audience.digest(body) != access['evidence_digest']
                or not _fresh(body['observed_at'], now, max_age_seconds)):
            raise ValueError()
        if body['basis'] == 'documented_role_chain_assessment':
            if (not isinstance(body['roles'], list) or not all(_text(r) for r in body['roles'])
                    or body['mapped_roles'] != sorted(MAPPED_ROLES.intersection(body['roles']))
                    or not body['mapped_roles'] or body['grants_verified'] is not False
                    or body['deployment_verified'] is not False or body['warnings'] != [selected['warning']]):
                raise ValueError()
        elif body['basis'] == 'effective_access_audit':
            if (not _text(body['report_reference']) or body['grants_verified'] is not True
                    or body['deployment_verified'] is not True or body['warnings'] != []):
                raise ValueError()
        else:
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return [{'code': selected['prefix'] + '_SELECTION_ACCESS_REQUIRED', 'field': 'audience'}]
    return []


def access_summary(access):
    """Preserve assessment limits through private proposals and final readback."""
    return {'selection_access_assessed': True, 'selection_access_verified': access['grants_verified'],
            'selection_access_basis': access['basis'], 'privilege': PRIVILEGE,
            'selection_permission': access['permission'],
            'selection_access_observed_at': access['observed_at'],
            'deployment_verified': access['deployment_verified'], 'warnings': deepcopy(access['warnings'])}


def identity(row):
    if (not isinstance(row, dict) or not policy.positive_id(row.get('ListId'))
            or not _text(row.get('Name'))):
        fail('FILTERED_LIST_IDENTITY_REQUIRED', 'Require the exact list name and lossless list number.')
    return str(int(row['ListId']))


def resolve(reference, describe, *, collection_path, context, core_get, access,
            identifier_kind=None, selected_number=None, now=None, max_age_seconds=300, criteria_type=TYPE):
    """Resolve name or native list number (ListId); preserve ambiguity explicitly.

    Reuse Learning Audience's fully paged scoped hcmLists collection reader.
    Independently reread the selected item. No names/IDs are evidence of creation
    or eligible membership; no-match never starts list definition authoring.
    """
    selected = kind(criteria_type)
    now = datetime.now(timezone.utc) if now is None else now
    if validate_access(access, context=context, now=now, max_age_seconds=max_age_seconds, criteria_type=criteria_type):
        fail(selected['prefix'] + '_SELECTION_ACCESS_REQUIRED', "Verify the selected list kind's audience-selection permission.", 'auth/authz')
    if (not _text(reference) or len(reference) > 255 or identifier_kind not in (None, 'name', 'number')
            or selected_number is not None and not policy.positive_id(selected_number)
            or identifier_kind == 'number' and not policy.positive_id(reference)):
        fail(selected['prefix'] + '_REFERENCE_REQUIRED', 'Supply an exact list name or decimal list number.', 'input_validation')
    try:
        path = lookup.collection_path(collection_path)
        resource = describe['Resources']['hcmLists']
        attrs = {a['name'] for a in resource['attributes']}
        if (not set(FIELDS[:5]) <= attrs or not callable(core_get)
                or not any(a.get('method') == 'GET' for a in resource['collection']['actions'])
                or not any(a.get('method') == 'GET' for a in resource['item']['actions'])):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        fail(selected['prefix'] + '_METADATA_REQUIRED', 'Require the observed hcmLists path, fields, finder and collection/item GET metadata.')
    finders = resource['collection'].get('finders', [])
    if (not isinstance(finders, list) or any(not isinstance(f, dict) for f in finders)
            or not any(f.get('name') == 'findByWord' for f in finders)):
        fail(selected['prefix'] + '_METADATA_REQUIRED', 'Require the current findByWord finder.')
    endpoint = context['origin'] + path
    # This callback preserves the existing shared client's timeout and target checks.
    rows = lookup.collect(lambda query, timeout: core_get(endpoint, query, timeout=timeout), selected['source'])
    matches = {}
    for row in rows:
        lid = identity(row)
        by_name = row['Name'].strip() == reference.strip() and identifier_kind != 'number'
        by_number = (identifier_kind != 'name' and policy.positive_id(reference)
                     and lid == str(int(reference)))
        if not (by_name or by_number):
            continue
        if lid in matches:
            fail(selected['prefix'] + '_PAGINATION', 'Repeated list identities make discovery inconclusive.')
        matches[lid] = row
    candidates = [{k: r.get(k) for k in FIELDS[:6]} for r in matches.values()]
    result = {'status': 'not_found', 'complete': True, 'candidates': candidates,
              'dependency': 'hcm.hcm-tool.hcm-filtered-lists',
              'next_action': 'Correct the reference or have the HCM Filtered Lists owner prepare an accessible existing list. Definition authoring is not selected.'}
    if selected_number is not None:
        if str(int(selected_number)) not in matches:
            fail(selected['prefix'] + '_SELECTION_CHANGED', 'Select again from the current exact matches.')
        matches = {str(int(selected_number)): matches[str(int(selected_number))]}
    if not matches:
        return result
    if len(matches) != 1:
        return dict(result, status='needs_selection', next_action='Select the intended list number from the exact matches.')
    lid, candidate = next(iter(matches.items()))
    current = core_get(endpoint + '/' + lid, {}, timeout=15)
    if identity(current) != lid or any(current.get(k) != candidate.get(k) for k in FIELDS if k in candidate):
        fail(selected['prefix'] + '_CHANGED', 'List definition changed during resolution; refresh it.')
    criterion = {'assignmentProfileCriteriaType': criteria_type, 'assignmentProfileCriteriaTypeId': lid}
    if policy.validate_audience('filtered_lists', criterion, current):
        fail(selected['prefix'] + '_INELIGIBLE', 'Require an active list with the selected audience object and subscriber.')
    body = {'owner': selected['owner'], 'status': 'resolved', 'context': deepcopy(context),
            'observed_at': now.isoformat(), 'list': {k: current[k] for k in FIELDS if k in current},
            'selection_access': deepcopy(access), 'complete': True}
    return dict(body, evidence_digest=audience.digest(body))


def validate_observation(observation, *, context, now, max_age_seconds, criteria_type=TYPE):
    selected = kind(criteria_type)
    try:
        body = {k: v for k, v in observation.items() if k != 'evidence_digest'}
        lid = identity(body['list'])
        if (body['owner'] != selected['owner'] or body['status'] != 'resolved' or body['context'] != context
                or body['complete'] is not True or audience.digest(body) != observation['evidence_digest']
                or not _fresh(body['observed_at'], now, max_age_seconds)
                or validate_access(body['selection_access'], context=context, now=now, max_age_seconds=max_age_seconds, criteria_type=criteria_type)
                or policy.validate_audience('filtered_lists', {
                    'assignmentProfileCriteriaType': criteria_type, 'assignmentProfileCriteriaTypeId': lid}, body['list'])):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return [{'code': selected['required_code'], 'field': 'audience'}]
    return []


def build_create_population(profile, observation, *, schema, criteria_type=TYPE):
    """Emit one dynamic native criterion, never a snapshot of filtered learners."""
    selected = kind(criteria_type)
    try:
        if validate_observation(observation, context=observation['context'],
                now=datetime.fromisoformat(observation['observed_at']), max_age_seconds=300, criteria_type=criteria_type):
            raise ValueError()
        root = dict(profile, RestAction='POST')
        criterion = {'RestAction': 'POST', 'AssignmentProfileImportKey': root['AssignmentProfileImportKey'],
                     'assignmentProfileCriteriaType': criteria_type,
                     'assignmentProfileCriteriaTypeId': identity(observation['list'])}
        parent = loader_keys.parent_key(schema, CHILD)
        if (profile.get('RestAction', 'POST') != 'POST' or not _text(root['AssignmentProfileImportKey'])
                or schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
                or schema.components[CHILD]['ParentBusObjFileDiscriminator'] != ROOT
                or parent.get('AttributeMapKeyReferenceType') != 'PARENT'
                or parent.get('UserKeyAttrNames') != 'AssignmentProfileImportKey'
                or not set(root) <= set(schema.sections_by_discriminator[ROOT].attribute_names)
                or not set(criterion) <= set(schema.sections_by_discriminator[CHILD].attribute_names)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, StopIteration):
        fail(selected['prefix'] + '_PREPARATION_REQUIRED', 'Require current list/access evidence and native parent mapping.')
    findings = policy.validate_execution_scope('create', root, [criterion])
    findings += policy.validate_profile('create', {k: v for k, v in root.items()
                                                if k not in ('RestAction', 'AssignmentProfileImportKey')})
    if findings:
        fail(findings[0]['code'], findings[0]['message'], 'input_validation')
    return {ROOT: [deepcopy(root)], CHILD: [criterion]}
