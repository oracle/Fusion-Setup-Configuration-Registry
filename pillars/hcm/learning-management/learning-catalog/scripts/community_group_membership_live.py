"""Read-only group identity and participant snapshots for Community qualification.

Uses the Learning Audience learningOrganizations owner and returned child links.
No source-group mutation, criterion submission or ESS authority is exposed here.
Keep the returned participant identities in private host memory.
"""
from pathlib import Path
from urllib.parse import unquote

import community_membership_live as M
from community_parent_proposal import require, fingerprint, subtype

COLLECTION = '/hcmRestApi/resources/' + M.O.R.VERSION + '/learningOrganizations'
GROUP_FIELDS = ('learningOrganizationId', 'learningOrganizationNumber', 'title',
                'status', 'processingStatus', 'participantsCount')


class Reads(M.O.LiveProvider):
    read_roots = M.O.LiveProvider.read_roots + (COLLECTION,)


def identifier(value):
    require(not isinstance(value, bool) and isinstance(value, (str, int))
            and str(value).isascii() and str(value).isdecimal() and int(value) > 0,
            'Group or participant ID is missing or invalid.')
    return str(value)


def pages(reads, path, query=None, *, max_pages=20):
    rows, identities = [], set()
    for _ in range(max_pages):
        body = reads.get(path, {**(query or {}), 'offset': str(len(rows)), 'limit': '100'})
        page = body.get('items') if isinstance(body, dict) else None
        require(isinstance(page, list) and type(body.get('hasMore')) is bool
                and body.get('offset') == len(rows) and len(page) <= 100
                and all(isinstance(r, dict) for r in page), 'Incomplete group pagination.')
        for row in page:
            key = identifier(row.get('learningOrganizationId') if path == COLLECTION else row.get('personId'))
            require(key not in identities, 'Repeated group or participant identity; snapshot is incomplete.')
            identities.add(key)
        rows.extend(page)
        if not body['hasMore']: return rows
        require(page, 'Empty nonterminal group page; snapshot is incomplete.')
    require(False, 'Group pagination limit reached; refine the selected group before qualification.')


def snapshot(reads, selector):
    require(isinstance(selector, dict) and set(selector) == {'kind', 'value'}
            and selector['kind'] in ('name', 'number') and isinstance(selector['value'], str)
            and bool(selector['value'].strip()) and selector['value'] == selector['value'].strip()
            and all(ord(c) >= 32 for c in selector['value']), 'Use an exact User Group name or number.')
    # Reuse the Audience owner's complete accessible collection semantics.
    groups = pages(reads, COLLECTION, {'fields': ','.join(GROUP_FIELDS)}, max_pages=2)
    field = 'title' if selector['kind'] == 'name' else 'learningOrganizationNumber'
    selected = [r for r in groups if r.get(field) == selector['value']]
    require(len(selected) == 1, 'User Group did not resolve to exactly one accessible record.')
    group = selected[0]
    require(group.get('status') == 'ORA_ACTIVE'
            and group.get('processingStatus') == 'ORA_PROCESSING_SUCCEEDED',
            'Finish the source User Group processing before qualifying its Community membership.')
    root = M.V.safe_path(M.O.returned_link(group, 'self'), reads.host, COLLECTION, item=True)
    link = M.V.safe_path(M.O.returned_link(group, 'child', 'participantPersonList'),
                        reads.host, unquote(root) + '/child/participantPersonList')
    participants = pages(reads, link)
    require(all(r.get('status') in ('ORA_ACTIVE', 'ORA_INACTIVE') for r in participants),
            'Source group has an unqualified participant status.')
    active = [r for r in participants if r['status'] == 'ORA_ACTIVE']
    require(all(r.get('removedOnDate') is None for r in active), 'Active participant has a removal date.')
    count = group.get('participantsCount')
    require(not isinstance(count, bool) and isinstance(count, (str, int)) and str(count).isdecimal()
            and int(count) == len(active), 'Source participant count differs from complete active readback.')
    result = {'group': {k: group.get(k) for k in GROUP_FIELDS},
              'group_id': identifier(group['learningOrganizationId']),
              'participant_ids': sorted(identifier(r['personId']) for r in active),
              'complete': True, 'source': COLLECTION, 'write_eligible': False}
    return {**result, 'snapshot_fingerprint': fingerprint(result)}


def reference(reads, value):
    """Resolve an untyped consultant reference without preferring name or number."""
    require(isinstance(value, str) and value == value.strip() and bool(value)
            and all(ord(c) >= 32 for c in value), 'Use an exact User Group reference.')
    groups = pages(reads, COLLECTION, {'fields': ','.join(GROUP_FIELDS)}, max_pages=2)
    matches = [g for g in groups if value in (g.get('title'), g.get('learningOrganizationNumber'))]
    require(len(matches) == 1,
            'User Group reference must match exactly one accessible group by name or number; use an explicit selector if ambiguous.')
    number = matches[0].get('learningOrganizationNumber')
    require(isinstance(number, str) and number == number.strip() and bool(number)
            and all(ord(c) >= 32 for c in number), 'Resolved User Group number is missing or invalid.')
    return {'kind': 'number', 'value': number}


def resolve_reference(project, task, value, factory=Reads):
    """Bind only a concrete selector; normal snapshot/readiness checks still follow."""
    subtype(task)
    project = Path(project).resolve()
    reads = factory(project, task=task)
    binding = M.W.binding(project, reads)
    result = reference(reads, value)
    require(M.W.binding(project, reads) == binding, 'Group reference target or Run Book changed.')
    return result


def inspect(project, task, selector, factory=Reads):
    subtype(task)
    reads = factory(Path(project).resolve(), task=task)
    binding = M.W.binding(Path(project).resolve(), reads)
    result = snapshot(reads, selector)
    require(M.W.binding(Path(project).resolve(), reads) == binding, 'Group read target or Run Book changed.')
    return {**result, 'task': task, 'binding': binding, 'environment': reads.environment}


def prepare_membership(project, task, number, intent, *, qualify_once_default=False, factory=Reads):
    """Read-only readiness for one group criterion, using existing access checks.

    Produces private intent/row evidence for the dedicated group Core session.
    This function neither captures input nor authorizes loading or processing.
    """
    import community_group_membership_contract as contract
    import community_group_membership_preparation as preparation

    intent = contract.normalize(intent)
    subtype(task)
    project = Path(project).resolve()
    reads = factory(project, task=task)
    binding = M.W.binding(project, reads)
    parent = M.O.find(reads, {'number': number})
    require(parent.get('learningItemStatus') == 'ORA_ACTIVE', 'Active parent required.')
    roles = M.child_rows(reads, parent, 'userAccess')
    criteria = M.child_rows(reads, parent, 'membershipCriteria')
    request = {'task': task, 'operation': 'membership', 'membership_operation': 'add_member',
        'environment': reads.environment, 'host': reads.host, 'runbook_ref': reads.runbook_ref,
        'principal': '', 'object_key': str(parent['learningItemId']), 'inputs': intent,
        'scope': {}, 'execution_route': 'data_loader'}
    bound, evidence = M.O.foundations.collect(request, project)
    M.authorize(bound, evidence, reads.session_person(bound['principal']), roles)
    schema, registration = reads.loader()
    discovery = M.M.assess(schema, registration, reads.get(M.O.R.ROOT + '/describe'))
    evidence.setdefault('read_observations', {})['loader_registration'] = M.O.preflight.loader_observation(
        evidence, schema, registration)
    loader_access = M.O.preflight.assess_loader_access(bound, evidence)
    require(loader_access['status'] == 'satisfied' or M.O.preflight.permits_loader_assessment(loader_access),
            'Loader access assessment incomplete.', 'auth/authz')
    group = snapshot(reads, intent['group'])
    prepared = preparation.prepare(discovery, parent, group, criteria, roles, intent,
                                   qualify_once_default=qualify_once_default)
    require(M.W.binding(project, reads) == binding, 'Group preparation target or Run Book changed.')
    return reads, {**prepared, 'task': task, 'number': number, 'binding': binding,
        'environment': reads.environment, 'checked_at': evidence['checked_at'],
        'expires_at': evidence['expires_at'], 'loader_access': loader_access}
