"""Existing Learning user-group audience reads and private preparation.

Only the active Profiles reference step may supply core_get. It owns Core GET,
Framework 9, current Describe, target identity and authorization. This module
never authenticates, creates groups, submits loads or grants access. Retain all
identities/membership in memory; diagnostic codes contain no business values.
"""
from copy import deepcopy
from datetime import datetime, timezone
import math
import re
import time
from urllib.parse import quote, urljoin, urlsplit

import assignment_policy as policy
import profile_loader_keys as loader_keys
import profile_audience as audience

TYPE = 'ORA_LEARNING_ORGANIZATION'
ROOT = 'learningAssignmentProfiles'
CHILD = 'learningAssignmentProfileCriteria'
RESOURCE = 'learningOrganizations'
OWNER = 'resolve_assignment_user_group'
DEPENDENCY = 'hcm.learning-management.learning-audience'
FIELDS = ('learningOrganizationId', 'learningOrganizationNumber', 'title', 'status',
          'visibilityAdministrator', 'processingStatus', 'participantsCount')


class UserGroupError(ValueError):
    def __init__(self, code, message, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(message)


def fail(code, message, failure_class='catalog_mismatch'):
    raise UserGroupError(code, message, failure_class)


def text(value, maximum=255):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= maximum
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def count(value):
    if (type(value) not in (str, int) or not str(value).isascii()
            or not str(value).isdecimal() or len(str(value)) > 18):
        fail('USER_GROUP_COUNT_INVALID', 'Require a nonnegative whole participant count.')
    return int(value)


def identity(group):
    if (not isinstance(group, dict) or not policy.positive_id(group.get('learningOrganizationId'))
            or not text(group.get('learningOrganizationNumber')) or not text(group.get('title'))):
        fail('USER_GROUP_IDENTITY_REQUIRED', 'Require the exact group ID, number and title.')
    return str(int(group['learningOrganizationId'])), group['learningOrganizationNumber']


def resolve(reference, describe, *, context, core_get, identifier_kind=None,
            selected_number=None, version='11.13.18.05', max_pages=20,
            clock=time.monotonic, now=None):
    """Resolve an exact name/number and read its complete processed population.

    Blank kind checks both name and number, without preferring either. Ambiguous
    names return title/number/available count for explicit selection. A fresh
    invocation repeats discovery before accepting selected_number. No match
    returns the owning dependency, never group creation or a person fallback.
    core_get(endpoint, query, timeout=seconds) must enforce the supplied bound.
    """
    if (not text(reference) or '\\' in reference or identifier_kind not in (None, 'name', 'number')
            or selected_number is not None and not text(selected_number)):
        fail('USER_GROUP_REFERENCE_REQUIRED', 'Supply an exact User Group name or number.', 'input_validation')
    if (not isinstance(context, dict) or any(not text(context.get(k), 2048) for k in
            ('origin', 'environment', 'principal', 'evaluate_as', 'learning_item'))
            or not callable(core_get) or type(max_pages) is not int or not 1 <= max_pages <= 20
            or not isinstance(version, str) or not re.fullmatch(r'\d+(?:\.\d+){3}', version)):
        fail('USER_GROUP_CONTEXT_REQUIRED', 'Bind current target, principal, Evaluate As and learning.', 'input_validation')
    try:
        origin = context['origin']
        trusted = urlsplit(origin)
        port = trusted.port
        if (trusted.scheme != 'https' or not trusted.hostname or trusted.username is not None
                or trusted.password is not None or trusted.netloc.endswith(':')
                or trusted.path or trusted.query or trusted.fragment):
            raise ValueError()
        resource = describe['Resources'][RESOURCE]
        attrs = {a['name']: a for a in resource['attributes']}
        if len(attrs) != len(resource['attributes']):
            raise ValueError()
        fields = ['title', 'learningOrganizationNumber'] if identifier_kind is None else [
            'title' if identifier_kind == 'name' else 'learningOrganizationNumber']
        if (any(attrs[f].get('queryable') is not True for f in fields + ['learningOrganizationId'])
                or not any(a.get('method') == 'GET' and not a.get('header')
                           for a in resource['collection']['actions'])):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError):
        fail('USER_GROUP_METADATA_REQUIRED', 'Require current queryable group selectors and collection GET.')
    observed_at = datetime.now(timezone.utc) if now is None else now
    if not isinstance(observed_at, datetime) or observed_at.tzinfo is None:
        fail('USER_GROUP_TIME_REQUIRED', 'Require an aware observation time.', 'input_validation')
    path = '/hcmRestApi/resources/' + version + '/' + RESOURCE
    endpoint = origin + path; started = clock()
    child_origins = {origin}
    if port is None:
        child_origins.add(origin + ':443')
    elif port == 443:
        child_origins.add(origin.rsplit(':', 1)[0])

    def get(url, query):
        remaining = 60 - (clock() - started)
        if remaining <= 0:
            fail('USER_GROUP_TIMEOUT', 'Group lookup timed out; repeat the read, never a load.', 'process_timeout')
        result = core_get(url, query, timeout=min(15, remaining))
        if clock() - started >= 60:
            fail('USER_GROUP_TIMEOUT', 'Group lookup timed out; repeat the read, never a load.', 'process_timeout')
        return result

    def pages(url, query, key):
        rows = []; seen = set(); offset = 0
        for _ in range(max_pages):
            page = get(url, {**query, 'limit': '100', 'offset': str(offset)})
            if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
                    or type(page.get('offset')) is not int or page['offset'] != offset
                    or type(page.get('count')) is not int or page['count'] != len(page['items'])
                    or len(page['items']) > 100 or type(page.get('hasMore')) is not bool
                    or page['hasMore'] and not page['items']):
                fail('USER_GROUP_PAGINATION', 'Require complete consistent group/member pages.')
            for row in page['items']:
                if not isinstance(row, dict) or not policy.positive_id(row.get(key)):
                    fail('USER_GROUP_READ_SHAPE', 'A returned group/member identity is missing.')
                ident = str(int(row[key]))
                if ident in seen:
                    fail('USER_GROUP_PAGINATION', 'Repeated identities make the group read inconclusive.')
                seen.add(ident); rows.append(deepcopy(row))
            if not page['hasMore']:
                return rows
            offset += len(page['items'])
        fail('USER_GROUP_PAGE_LIMIT', 'Group lookup exceeded its page budget; refine the reference.')

    def item_path(group):
        metadata = group.get('@context') if isinstance(group, dict) else None
        key = metadata.get('key') if isinstance(metadata, dict) else None
        if not text(key, 4096):
            fail('USER_GROUP_ITEM_KEY_REQUIRED', 'Require the returned opaque group item key.')
        return endpoint + '/' + quote(key, safe='')

    def child(group, name):
        metadata = group.get('@context', {})
        links, other = group.get('links', []), metadata.get('links', [])
        if not isinstance(links, list) or not isinstance(other, list):
            fail('USER_GROUP_CHILD_LINK_REQUIRED', 'Require valid group child link metadata.')
        links = links + other
        matches = [l.get('href') for l in links if isinstance(l, dict)
                   and l.get('rel') == 'child' and l.get('name') == name]
        if len(matches) != 1 or not isinstance(matches[0], str):
            fail('USER_GROUP_CHILD_LINK_REQUIRED', 'Require the exact returned group child link.')
        href = urljoin(origin + '/', matches[0])
        expected = item_path(group) + '/child/' + name
        # Only the spelling of the default HTTPS port may differ.
        child_path = urlsplit(expected).path
        if href not in {base + child_path for base in child_origins}:
            fail('USER_GROUP_CHILD_LINK_REQUIRED', 'Group child link differs from its selected parent.')
        return pages(expected, {}, 'personId')

    matches = {}
    for field in fields:
        query = field + "='" + reference.replace("'", "''") + "'"
        for row in pages(endpoint, {'q': query}, 'learningOrganizationId'):
            gid, _ = identity(row)
            if row.get(field) != reference:
                fail('USER_GROUP_QUERY_MISMATCH', 'Exact group filtering returned a different reference.')
            if gid in matches and any(matches[gid].get(k) != row.get(k) for k in FIELDS):
                fail('USER_GROUP_CHANGED', 'Group changed during reference discovery; refresh it.')
            matches[gid] = row
    candidates = [{k: row.get(k) for k in FIELDS} for row in matches.values()]
    for candidate in candidates:
        if candidate['participantsCount'] is not None:
            candidate['participantsCount'] = count(candidate['participantsCount'])
    result = {'status': 'not_found', 'candidates': candidates, 'complete': True,
              'dependency': DEPENDENCY, 'dependency_task': 'CUSTOM_MANAGE_USER_GROUPS',
              'next_action': 'Correct the reference or use Learning Audience / Manage User Groups to resolve the missing dependency. Do not create a group in this assignment workflow.'}
    selected = list(matches.values())
    if selected_number is not None:
        selected = [row for row in selected if row['learningOrganizationNumber'] == selected_number]
        if len(selected) != 1:
            fail('USER_GROUP_SELECTION_CHANGED', 'Select again from the fresh exact group matches.')
    if not selected:
        return result
    if len(selected) != 1:
        return dict(result, status='needs_selection', next_action='Select the intended group number from the candidates.')
    candidate = selected[0]; gid, number = identity(candidate)
    exact = pages(endpoint, {'q': 'learningOrganizationId=' + gid}, 'learningOrganizationId')
    if len(exact) != 1 or identity(exact[0]) != (gid, number):
        fail('USER_GROUP_CHANGED', 'Selected group identity changed during independent resolution.')
    group = get(item_path(exact[0]), {})
    if (identity(group) != (gid, number) or group['title'] != candidate['title']
            or item_path(group) != item_path(exact[0])):
        fail('USER_GROUP_CHANGED', 'Current group differs from the selected reference.')
    if group.get('status') != 'ORA_ACTIVE' or group.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED':
        fail('USER_GROUP_NOT_READY', 'Resolve inactive or unsettled group processing through Manage User Groups.')
    visibility = group.get('visibilityAdministrator')
    if visibility not in ('ORA_OPEN', 'ORA_PRIVATE'):
        fail('USER_GROUP_ACCESS_UNVERIFIED', 'Require current group administrator visibility.', 'auth/authz')
    if visibility == 'ORA_PRIVATE':
        if not policy.positive_id(context.get('principal_person_id')):
            fail('USER_GROUP_ACCESS_UNVERIFIED', 'Resolve the authenticated principal person before private-group selection.', 'auth/authz')
        managers = child(group, 'managerPersonList')
        if not any(str(int(m['personId'])) == str(int(context['principal_person_id']))
                   and m.get('status') == 'ORA_ACTIVE' and 'removedOnDate' in m
                   and m['removedOnDate'] is None for m in managers):
            fail('USER_GROUP_ACCESS_DENIED', 'The authenticated principal is not a current private-group manager.', 'auth/authz')
    members = child(group, 'participantPersonList')
    if any(m.get('status') not in ('ORA_ACTIVE', 'ORA_INACTIVE') or 'removedOnDate' not in m
           or m.get('status') == 'ORA_ACTIVE' and m['removedOnDate'] is not None for m in members):
        fail('USER_GROUP_MEMBERSHIP_UNVERIFIED', 'Require complete active/nonremoved processed membership.')
    ids = sorted(str(int(m['personId'])) for m in members if m['status'] == 'ORA_ACTIVE')
    available = group.get('participantsCount')
    if available is not None and count(available) != len(ids):
        fail('USER_GROUP_COUNT_MISMATCH', 'Group count differs from complete current membership; reconcile the source group.')
    # Re-read the group after child pagination to detect processing/identity drift.
    current = get(item_path(group), {})
    if any(current.get(k) != group.get(k) for k in FIELDS) or item_path(current) != item_path(group):
        fail('USER_GROUP_CHANGED', 'Group changed while reading membership; refresh before proposal.')
    body = {'owner': OWNER, 'status': 'resolved', 'context': deepcopy(context),
            'observed_at': observed_at.isoformat(), 'group': {k: group.get(k) for k in FIELDS},
            'item_key': group['@context']['key'], 'participant_ids': ids,
            'participant_count': len(ids), 'available_participant_count': None if available is None else count(available),
            'complete': True, 'access_verified': True}
    return dict(body, evidence_digest=audience.digest(body))


def validate_observation(observation, *, context, now, max_age_seconds):
    """Validate the host's retained owner result; this cannot attest real I/O."""
    try:
        body = {k: v for k, v in observation.items() if k != 'evidence_digest'}
        stamp = datetime.fromisoformat(body['observed_at'].replace('Z', '+00:00'))
        ids = body['participant_ids']; group = body['group']; identity(group)
        if (body['owner'] != OWNER or body['status'] != 'resolved' or body['context'] != context
                or body['complete'] is not True or body['access_verified'] is not True
                or audience.digest(body) != observation['evidence_digest'] or not text(body['item_key'], 4096)
                or not isinstance(now, datetime) or now.tzinfo is None or stamp.tzinfo is None
                or type(max_age_seconds) not in (int, float) or not math.isfinite(max_age_seconds)
                or not 0 <= (now-stamp).total_seconds() <= max_age_seconds
                or group.get('status') != 'ORA_ACTIVE' or group.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED'
                or group.get('visibilityAdministrator') not in ('ORA_OPEN', 'ORA_PRIVATE')
                or not isinstance(context, dict) or any(not text(context.get(k), 2048) for k in
                    ('origin', 'environment', 'principal', 'evaluate_as', 'learning_item'))
                or not isinstance(ids, list) or any(not policy.positive_id(p) for p in ids)
                or len({str(int(p)) for p in ids}) != len(ids) or type(body['participant_count']) is not int
                or body['participant_count'] != len(ids)
                or body['available_participant_count'] is not None and count(body['available_participant_count']) != len(ids)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return [{'code': 'CURRENT_USER_GROUP_REQUIRED', 'field': 'audience'}]
    return []


def build_create_population(profile, observation, *, schema):
    """Keep one native group reference for Once/Continuous; never serialize members."""
    try:
        stamp = datetime.fromisoformat(observation['observed_at'])
        if validate_observation(observation, context=observation['context'], now=stamp, max_age_seconds=0):
            raise ValueError()
        gid, number = identity(observation['group'])
        root = dict(profile, RestAction='POST')
        if profile.get('RestAction', 'POST') != 'POST' or not text(root.get('AssignmentProfileImportKey')):
            raise ValueError()
        criterion = {'RestAction': 'POST', 'AssignmentProfileImportKey': root['AssignmentProfileImportKey'],
                     'assignmentProfileCriteriaType': TYPE, 'assignmentProfileCriteriaTypeId': gid,
                     'assignmentProfileCriteriaTypeNumber': number}
        parent = loader_keys.parent_key(schema, CHILD)
        if (schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
                or schema.components[CHILD]['ParentBusObjFileDiscriminator'] != ROOT
                or parent.get('AttributeMapKeyReferenceType') != 'PARENT'
                or parent.get('UserKeyAttrNames') != 'AssignmentProfileImportKey'
                or not set(root) <= set(schema.sections_by_discriminator[ROOT].attribute_names)
                or not set(criterion) <= set(schema.sections_by_discriminator[CHILD].attribute_names)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, StopIteration):
        fail('USER_GROUP_PREPARATION_REQUIRED', 'Require the intact resolved group and current native parent mapping.')
    findings = policy.validate_execution_scope('create', root, [criterion])
    findings += policy.validate_profile('create', {k: v for k, v in root.items()
                                                  if k not in ('RestAction', 'AssignmentProfileImportKey')})
    if findings:
        fail(findings[0]['code'], findings[0]['message'], 'input_validation')
    return {ROOT: [deepcopy(root)], CHILD: [criterion]}
