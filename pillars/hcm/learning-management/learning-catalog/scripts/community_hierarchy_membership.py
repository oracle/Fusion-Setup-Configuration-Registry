"""Native Directs/organization criteria and exact server-audience readback.

Fusion determines the audience. No pre-load roster or independent workforce
hierarchy verification is claimed. Only returned profile/criterion/record links
are used; the Community is never replaced by a Learning Assignment create.
"""
from copy import deepcopy
from pathlib import Path
from urllib.parse import unquote

import community_native_membership as N

C, S, M = N.C, N.W.S, N.M
require, fingerprint = N.require, N.fingerprint
ROOT = '/hcmRestApi/resources/' + M.O.R.VERSION + '/learningAssignmentProfiles'
MAX_PROFILES, MAX_RECORDS = 20, 100
RESULT_FIELDS = {
    'learningAssignmentProfiles': ('assignmentProfileId', 'learningItemId', 'assignmentType',
        'assignmentProfileStatus', 'processingRule', 'withdrawOnProcessing'),
    'learningAssignmentProfileCriteria': ('assignmentProfileCriteriaId', 'assignmentProfileId',
        'assignmentProfileCriteriaType', 'assignmentProfileCriteriaTypeId', 'assignmentProfileCriteriaCount'),
    'assignmentProfileRecords': ('assignmentRecordId', 'assignmentProfileId', 'learningItemId',
        'assignmentType', 'assignedToId', 'assignmentStatus', 'assignmentProcessingStatus'),
}


class Reads(S.Reads):
    read_roots = S.Reads.read_roots + (ROOT,)


def result_metadata(reads):
    """Qualify the read contract without inventing a profile or child URL."""
    root = M.O.R.resource(reads.get(ROOT + '/describe'), 'learningAssignmentProfiles')
    children = root.get('children', {})
    require(isinstance(children, dict), 'Profile Describe children are unavailable.')
    contract = {}
    for name, fields in RESULT_FIELDS.items():
        node = root if name == 'learningAssignmentProfiles' else children.get(name, {})
        attrs = M.O.R.attributes(node)
        actions = node.get('collection', {}).get('actions', [])
        require(isinstance(actions, list) and all(isinstance(a, dict) for a in actions)
                and any(a.get('method') == 'GET' for a in actions)
                and all(k in attrs for k in fields), 'Profile result GET contract is incomplete: ' + name)
        contract[name] = {'fields': sorted(fields), 'collection_get': True}
    attrs = M.O.R.attributes(root)
    require(all(attrs.get(k, {}).get('queryable') is True for k in ('learningItemId', 'assignmentType')),
            'Profile scope fields must be queryable.')
    return {'resource': ROOT, 'scope_fields': {'learningItemId': True, 'assignmentType': True},
            'metadata_fingerprint': fingerprint(contract)}


def qualify_result_route(reads, parent, role):
    metadata = result_metadata(reads)
    existing = profiles(reads, parent, role)
    for profile in existing:
        child(reads, profile, 'learningAssignmentProfileCriteria', 'assignmentProfileCriteriaId', MAX_PROFILES)
        child(reads, profile, 'assignmentProfileRecords', 'assignmentRecordId', MAX_RECORDS)
    # Direct membershipCriteria POST creates EventAssignment + destination in
    # the same transaction. An empty target is valid before its first POST.
    # Describe advertises children; actual child authorization is still checked
    # through returned links after loading, never assumed from Describe alone.
    return {**metadata, 'qualified': True, 'profile_ids_before': sorted(
                str(p['assignmentProfileId']) for p in existing),
            'profile_read_complete': True, 'child_access_verified': bool(existing),
            'pending_profile_policy': 'receipt_bound_poll'}


def pages(reads, path, query, key, limit):
    rows, seen = [], set()
    for _ in range(3):
        body = reads.get(path, {**query, 'offset': str(len(rows)), 'limit': str(limit)})
        batch = body.get('items') if isinstance(body, dict) else None
        require(isinstance(batch, list) and type(body.get('hasMore')) is bool
                and body.get('offset') == len(rows) and all(isinstance(r, dict) for r in batch),
                'Incomplete hierarchy result pagination.')
        for row in batch:
            identity = row.get(key)
            # Pending result rows can have no generated assignment record yet.
            if identity is not None:
                require(C.positive_id(str(identity)) and str(identity) not in seen,
                        'Invalid or repeated hierarchy result identity.')
                seen.add(str(identity))
            elif key != 'assignmentRecordId':
                require(False, 'Missing hierarchy source identity.')
        rows.extend(batch)
        require(len(rows) <= limit, 'Hierarchy readback exceeds its qualification bound.')
        if body['hasMore'] is False:
            return rows
        require(batch and len(rows) < limit, 'Hierarchy result is truncated; refine the test scope.')
    require(False, 'Hierarchy result pagination did not complete.')


def profiles(reads, parent, role):
    query = {'q': 'learningItemId=' + str(parent['learningItemId'])
             + ' AND assignmentType=' + M.O.quote(C.G.CRITERIA_TYPES[role])}
    rows = pages(reads, ROOT, query, 'assignmentProfileId', MAX_PROFILES)
    require(all(str(r.get('learningItemId')) == str(parent['learningItemId'])
                and r.get('assignmentType') == C.G.CRITERIA_TYPES[role] for r in rows),
            'Profile readback returned another Community or membership type.')
    return rows


def child(reads, profile, name, key, limit):
    require(name in ('learningAssignmentProfileCriteria', 'assignmentProfileRecords'),
            'Unsupported hierarchy result child.')
    item = M.V.safe_path(M.O.returned_link(profile, 'self'), reads.host, ROOT, item=True)
    path = M.V.safe_path(M.O.returned_link(profile, 'child', name), reads.host,
                        unquote(item) + '/child/' + name)
    return pages(reads, path, {}, key, limit)


def count(value):
    require(type(value) in (int, str) and str(value).isascii() and str(value).isdecimal(),
            'Hierarchy audience count is unavailable.')
    return int(value)


def audience(reads, parent, criterion, intent, *, shared_report_count=False, allow_pending_profile=False):
    """Complete records of the profile containing this exact destination ID."""
    require(not shared_report_count or (intent['method'] == 'Analysis report'
            and criterion['membershipCriteriaType'] == 'ORA_DEST_ANALYSIS'),
            'Only the qualified Analysis route treats the report-source count as shared.')
    matches = []
    for profile in profiles(reads, parent, intent['role']):
        criteria = child(reads, profile, 'learningAssignmentProfileCriteria',
                         'assignmentProfileCriteriaId', MAX_PROFILES)
        exact = [r for r in criteria if str(r.get('assignmentProfileCriteriaId'))
                 == str(criterion['membershipCriteriaId'])]
        if exact:
            require(len(criteria) == len(exact) == 1, 'Isolate this criterion from other profile audiences.')
            c = exact[0]
            require(str(c.get('assignmentProfileId')) == str(profile['assignmentProfileId'])
                    and c.get('assignmentProfileCriteriaType') == criterion['membershipCriteriaType']
                    and str(c.get('assignmentProfileCriteriaTypeId')) == str(criterion['membershipCriteriaTypeId'])
                    and profile.get('processingRule') == criterion['processingRule']
                    and profile.get('withdrawOnProcessing') == criterion['withdrawOnProcessing'],
                    'Hierarchy profile/criterion settings differ.')
            matches.append((profile, c))
    if not matches and allow_pending_profile:
        return {'status': 'pending', 'awaiting_profile': True, 'audience_count_known': False,
                'server_count': 0, 'observed_count': 0, 'active_record_count': 0,
                'error_count': 0, 'pending_record_count': 0, 'person_ids': [], 'profile_id': None,
                'complete': True, 'verification_basis': 'saved_criterion_awaiting_exact_profile',
                'independent_hierarchy_verified': False}
    require(len(matches) == 1, 'Resolve exactly one profile for the saved Community criterion.')
    profile, source = matches[0]
    rows = child(reads, profile, 'assignmentProfileRecords', 'assignmentRecordId', MAX_RECORDS)
    displayed_count = count(criterion.get('membershipCriteriaCount'))
    profile_count = count(source.get('assignmentProfileCriteriaCount'))
    # Analysis destinations can share an AnalysisReportId. The displayed count
    # queries WLF_PERSON_GROUPS_V by source ID/type, without DestinationId. It is
    # not a count of this profile's complete returned assignment records.
    total = len(rows) if shared_report_count else displayed_count
    if not shared_report_count:
        require(total == profile_count and total <= MAX_RECORDS,
                'Hierarchy criterion counts differ or exceed the qualification bound.')
    people, active, errors, pending = [], 0, 0, 0
    for row in rows:
        require(str(row.get('assignmentProfileId')) == str(profile['assignmentProfileId']),
                'Record belongs to a different hierarchy profile.')
        if row.get('assignmentStatus') == 'ORA_ASSN_REC_ERRORED' or row.get('assignmentProcessingStatus') == 'ORA_ERROR':
            errors += 1
        elif row.get('assignmentStatus') != N.B.ACTIVE or row.get('assignmentProcessingStatus') != 'ORA_CREATED':
            pending += 1
        else:
            require(C.positive_id(str(row.get('assignedToId')))
                    and str(row.get('learningItemId')) == str(parent['learningItemId'])
                    and row.get('assignmentType') == C.G.CRITERIA_TYPES[intent['role']],
                    'Active hierarchy record identity or membership type differs.')
            people.append(str(row['assignedToId'])); active += 1
    require(len(people) == len(set(people)), 'Duplicate hierarchy learners require reconciliation.')
    complete = (total > 0 and total == len(rows) == active and not errors and not pending
                and profile.get('assignmentProfileStatus') == 'ORA_ASSIGN_ACTIVE')
    return {'status': 'verified' if complete else 'processing_failed' if errors else 'pending',
            'server_count': total, 'observed_count': len(rows), 'active_record_count': active,
            'error_count': errors, 'pending_record_count': pending, 'person_ids': sorted(people),
            'profile_id': str(profile['assignmentProfileId']), 'complete': True,
            'displayed_source_count': displayed_count, 'displayed_profile_source_count': profile_count,
            'count_basis': 'complete_exact_profile_records' if shared_report_count else 'criterion_count',
            'verification_basis': 'exact_criterion_profile_and_complete_server_records',
            'independent_hierarchy_verified': False}


def prepare(discovery, parent, roles, criteria, intent, selection, route):
    intent, notes = C.normalize(intent)
    require(intent['method'] in C.HIERARCHY_METHODS and selection.get('intent') == intent
            and selection.get('complete') is True and selection.get('population_verified') is False
            and C.positive_id(selection.get('selection_id'))
            and selection.get('snapshot_fingerprint') == fingerprint({k: v for k, v in selection.items()
                                                                     if k != 'snapshot_fingerprint'}),
            'Use one freshly resolved hierarchy anchor, not a supplied roster.')
    require(route.get('qualified') is True and route.get('resource') == ROOT,
            'Qualify the native profile readback route before creation.')
    selected = N.select(criteria, selection['selection_id'], intent)
    mapping, section = N.criterion_section(discovery, parent, intent, selection['selection_id'])
    return {'intent': intent, 'notes': notes, 'mapping': mapping, 'selection': selected,
            'source': {'selection': deepcopy(selection)}, 'readback_route': route,
            'baseline': N.baseline(parent, roles, criteria), 'load_row_count': 1,
            'status': 'ready_for_session_validation' if selected['status'] == 'candidate' else 'requires_reconciliation',
            'section': section if selected['status'] == 'candidate' else None,
            'write_eligible': False, 'advance_population_verified': False}


def prepare_membership(project, task, number, intent, *, factory=Reads):
    intent, _ = C.normalize(intent)
    require(intent['method'] in C.HIERARCHY_METHODS, 'Select Directs or Hierarchy manager.')
    project = Path(project).resolve(); reads = factory(project, task=task)
    binding = M.W.binding(project, reads)
    parent = M.O.find(reads, {'number': number})
    require(parent.get('learningItemStatus') == 'ORA_ACTIVE', 'An active Community is required.')
    roles, criteria = M.child_rows(reads, parent, 'userAccess'), M.child_rows(reads, parent, 'membershipCriteria')
    request = {'task': task, 'operation': 'membership', 'membership_operation': 'add_member',
               'environment': reads.environment, 'host': reads.host, 'runbook_ref': reads.runbook_ref,
               'principal': '', 'object_key': str(parent['learningItemId']), 'inputs': intent,
               'scope': {}, 'execution_route': 'data_loader'}
    bound, evidence = M.O.foundations.collect(request, project)
    M.authorize(bound, evidence, reads.session_person(bound['principal']), roles)
    schema, registration = reads.loader()
    discovery = M.M.assess(schema, registration, reads.get(M.O.R.ROOT + '/describe'))
    evidence.setdefault('read_observations', {})['loader_registration'] = M.O.preflight.loader_observation(evidence, schema, registration)
    access = M.O.preflight.assess_loader_access(bound, evidence)
    require(access['status'] == 'satisfied' or M.O.preflight.permits_loader_assessment(access),
            'Loader access assessment incomplete.', 'auth/authz')
    selection = S.hierarchy_anchor(reads, intent)
    route = qualify_result_route(reads, parent, intent['role'])
    prepared = prepare(discovery, parent, roles, criteria, intent, selection, route)
    require(M.W.binding(project, reads) == binding, 'Hierarchy environment or Run Book changed.')
    return reads, {**prepared, 'task': task, 'number': number, 'binding': binding,
                   'environment': reads.environment, 'loader_access': access}


def verify(case, parent, roles, criteria, result):
    """Server audience evidence is separate from a before-load workforce roster."""
    require(case['intent']['method'] in C.HIERARCHY_METHODS,
            'Use the hierarchy verifier only for Directs or Hierarchy manager.')
    anchor = case['source']['selection']['selection_id']
    require(C.positive_id(anchor), 'A resolved hierarchy anchor is required.')
    in_profile = anchor in result['person_ids']
    local = deepcopy(case)
    local['source']['population'] = {'person_ids': result['person_ids']}
    # Fusion's profile query can omit the selected manager's active role. The
    # preview discloses anchor inclusion and Required supersession. Reconcile
    # only that exact anchor against Community roles; never insert it into the
    # profile records/count or claim a profile association that was not returned.
    observed = N.verify(local, parent, roles, criteria, include_hierarchy_anchor=True)
    wanted = C.G.ROLES[case['intent']['role']]
    anchor_roles = [r for r in roles if str(r.get('userAccessPersonId')) == anchor
                    and r.get('userAccessType') == wanted]
    active = [r for r in anchor_roles if r.get('userAccessStatus') == N.B.ACTIVE]
    require(len(active) <= 1, 'Ambiguous active hierarchy anchor membership requires reconciliation.')
    require(not active or case['intent']['role'] != 'Required'
            or not any(str(r.get('userAccessPersonId')) == anchor
                       and r.get('userAccessType') == C.G.ROLES['Voluntary']
                       and r.get('userAccessStatus') == N.B.ACTIVE for r in roles),
            'Active Required and Voluntary hierarchy anchor roles require reconciliation.')
    anchor_ready = not anchor_roles or len(active) == 1
    anchor_status = 'active' if active else 'nonactive' if anchor_roles else 'not_observed'
    before_voluntary = [r for r in N.voluntary_replacements(local, include_hierarchy_anchor=True)
                        if str(r['userAccessPersonId']) == anchor]
    superseded = (bool(before_voluntary) and bool(active)
                  and all(str(r.get('userAccessNumber')) not in
                          {str(old['userAccessNumber']) for old in before_voluntary} for r in roles)
                  and not any(str(r.get('userAccessPersonId')) == anchor
                              and r.get('userAccessType') == C.G.ROLES['Voluntary']
                              and r.get('userAccessStatus') == N.B.ACTIVE for r in roles))
    done = observed['status'] == 'verified' and result['status'] == 'verified' and anchor_ready
    return {**observed, 'status': 'verified' if done else 'preservation_conflict'
            if not observed['preserved'] else 'processing_failed' if result['error_count'] else 'pending',
            'roles_verified': done, 'server_audience_count': result['server_count'],
            'observed_records': result['observed_count'], 'active_record_count': result['active_record_count'],
            'assignment_error_count': result['error_count'],
            'awaiting_profile': result.get('awaiting_profile', False),
            'audience_count_known': result.get('audience_count_known', True),
            'anchor_included': in_profile,
            'anchor_role_observation': {
                'status': anchor_status, 'in_profile_audience': in_profile,
                'profile_attribution_verified': in_profile,
                'voluntary_to_required_transition': superseded,
                'verification_basis': 'community_role_readback'},
            'verification_basis': result['verification_basis'],
            'advance_population_verified': False, 'independent_hierarchy_verified': False}
