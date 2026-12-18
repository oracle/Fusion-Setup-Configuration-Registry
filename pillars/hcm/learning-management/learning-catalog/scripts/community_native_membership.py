"""Native list criteria: preparation and independent membership readback.

Uses existing Community access, metadata and Core session ownership. A source
list is never replaced by individual access rows. Other selector readers remain
separate qualification work.
"""
from copy import deepcopy
from pathlib import Path

import community_selection_contract as C
import community_worker_list as W
import community_learning_list as L
import community_group_membership_readback as B

M, require, fingerprint = W.S.G.M, C.require, C.fingerprint
METHOD = 'Worker assignment filtered list'
READERS = {METHOD: W, L.METHOD: L}
CRITERION_FIELDS = ('membershipCriteriaId', 'membershipCriteriaType', 'membershipCriteriaTypeId',
                    'membershipType', 'processingRule', 'withdrawOnProcessing', 'membershipCriteriaStatus')
PARENT_FIELDS = (*B.PARENT_FIELDS, 'learningItemTitle', 'learningItemDescription',
                 'learningItemVisibility', 'allowMemberUploads',
                 'learningItemFeatureStartDate', 'learningItemFeatureEndDate')


def select(criteria, source_id, intent):
    if intent['method'] in C.HIERARCHY_METHODS:
        require(not any(str(r.get('membershipCriteriaTypeId')) == source_id
                        and r.get('membershipType') == C.G.CRITERIA_TYPES[intent['role']]
                        and not r.get('membershipCriteriaType') for r in criteria),
                'An existing criterion has unresolved source type; reconcile it first.')
    same_source = [r for r in criteria if str(r.get('membershipCriteriaTypeId')) == source_id
                   and r.get('membershipType') == C.G.CRITERIA_TYPES[intent['role']]
                   and (intent['method'] not in C.HIERARCHY_METHODS
                        or r.get('membershipCriteriaType') == C.METHODS[intent['method']][0])]
    require(all(r.get('membershipCriteriaType') == C.METHODS[intent['method']][0] for r in same_source),
            'An existing criterion for this source has a different or unresolved list type; reconcile it.')
    matches = same_source
    if not matches:
        return {'status': 'candidate'}
    require(len(matches) == 1 and C.positive_id(str(matches[0].get('membershipCriteriaId'))),
            'Multiple or unidentified native criteria require reconciliation.')
    row = matches[0]
    require(row.get('processingRule') == C.G.EVALUATIONS[intent['evaluation']]
            and row.get('withdrawOnProcessing') == ('Y' if intent['withdraw'] == 'Yes' else 'N'),
            'Existing native criterion settings differ; an addition cannot overwrite them.')
    require(row.get('membershipCriteriaStatus') in ('ORA_ASSIGN_NEW', 'ORA_ASSIGN_ACTIVE'),
            'Existing inactive or unknown criterion needs reconciliation.')
    return {'status': 'no_op' if row['membershipCriteriaStatus'] == 'ORA_ASSIGN_ACTIVE' else 'pending',
            'criterion_id': str(row['membershipCriteriaId'])}


def baseline(parent, roles, criteria):
    result = B.baseline(parent, roles)
    require(isinstance(criteria, list) and all(isinstance(c, dict)
            and C.positive_id(str(c.get('membershipCriteriaId'))) for c in criteria),
            'Complete criterion identities are required.')
    require(len({str(c['membershipCriteriaId']) for c in criteria}) == len(criteria),
            'Duplicate criterion identities.')
    result['settings'] = {k: parent.get(k) for k in PARENT_FIELDS}
    result['criteria'] = sorted(({k: c.get(k) for k in CRITERION_FIELDS} for c in criteria),
                                key=lambda c: str(c['membershipCriteriaId']))
    return result


def voluntary_replacements(case, *, include_hierarchy_anchor=False):
    """Expected Required supersession, without changing the profile audience."""
    if include_hierarchy_anchor:
        require(case['intent']['method'] in C.HIERARCHY_METHODS
                and C.positive_id(case['source']['selection']['selection_id']),
                'Only a resolved native hierarchy anchor can extend preservation scope.')
    if case['intent']['role'] != 'Required':
        return []
    selected = set(case['source']['population']['person_ids'])
    if include_hierarchy_anchor:
        selected.add(case['source']['selection']['selection_id'])
    rows = case['baseline']['roles']
    already_required = {str(r['userAccessPersonId']) for r in rows
                        if r['userAccessType'] == C.G.ROLES['Required'] and r['userAccessStatus'] == B.ACTIVE}
    return [r for r in rows if str(r['userAccessPersonId']) in selected - already_required
            and r['userAccessType'] == C.G.ROLES['Voluntary'] and r['userAccessStatus'] == B.ACTIVE]


def verify(case, parent, roles, criteria, *, selector=select, include_hierarchy_anchor=False):
    current = baseline(parent, roles, criteria)
    before = case['baseline']
    require(current['parent'] == before['parent'], 'Native membership parent identity changed.')
    by_role = {str(r['userAccessNumber']): r for r in current['roles']}
    by_criterion = {str(c['membershipCriteriaId']): c for c in current['criteria']}
    expected_replacements = {str(r['userAccessNumber']): r for r in
                             voluntary_replacements(case, include_hierarchy_anchor=include_hierarchy_anchor)}
    changes, conflicts = [], []
    for row in before['roles']:
        key, person = str(row['userAccessNumber']), str(row['userAccessPersonId'])
        if by_role.get(key) == row:
            continue
        active = [r for r in roles if str(r.get('userAccessPersonId')) == person
                  and r.get('userAccessStatus') == B.ACTIVE]
        # Fusion's Required-member before-insert rule withdraws this person's
        # Voluntary role; userAccess excludes withdrawn rows. Recognize only
        # that source-confirmed transition, never arbitrary missing records.
        superseded = (key in expected_replacements and key not in by_role
                      and sum(r.get('userAccessType') == C.G.ROLES['Required'] for r in active) == 1
                      and not any(r.get('userAccessType') == C.G.ROLES['Voluntary'] for r in active))
        (changes if superseded else conflicts).append(key)
    preserved = (current['settings'] == before['settings'] and not conflicts
                 and all(by_criterion.get(str(c['membershipCriteriaId'])) == c for c in before['criteria']))
    selection = selector(criteria, case['source']['selection']['selection_id'], case['intent'])
    outcomes = []
    role = C.G.ROLES[case['intent']['role']]
    for index, pid in enumerate(case['source']['population']['person_ids'], 1):
        matches = [r for r in roles if str(r.get('userAccessPersonId')) == pid and r.get('userAccessType') == role]
        active = [r for r in matches if r.get('userAccessStatus') == B.ACTIVE]
        status = ('active' if len(active) == 1 else 'ambiguous_role' if len(active) > 1
                  else 'nonactive_role_requires_reconciliation' if matches else 'missing_role')
        outcomes.append({'participant': index, 'status': status})
    # Independent list extraction establishes the initial expected population.
    # Concurrent/unrelated new roles are not attributed to this load.
    complete = bool(outcomes) and all(r['status'] == 'active' for r in outcomes)
    return {'status': 'preservation_conflict' if not preserved else 'criterion_missing'
            if selection['status'] == 'candidate' else 'verified'
            if selection['status'] == 'no_op' and complete else 'pending',
            'criterion': selection, 'criterion_verified': selection['status'] == 'no_op',
            'roles_verified': complete, 'participant_outcomes': outcomes, 'preserved': preserved,
            'all_prior_roles_unchanged': not changes and not conflicts,
            'expected_voluntary_to_required_transitions': len(changes),
            'unexpected_role_changes': len(conflicts),
            'expected_participant_count': len(outcomes), 'future_evaluation_verified': False,
            'load_attribution_verified': False}


def criterion_section(discovery, parent, intent, source_id):
    mapping = C.assess(discovery, intent['method'], intent['evaluation'])
    require(mapping['status'] == 'mapping_available', ' '.join(mapping['gaps']), 'catalog mismatch')
    attrs = {a['AttributeName']: a for a in discovery['components']['membershipCriteria']['attributes']}
    require(len(attrs) == len(discovery['components']['membershipCriteria']['attributes']), 'Ambiguous native metadata.')
    identity_field = C.METHODS[intent['method']][1]
    require(identity_field is not None, 'Use the separate file criterion builder for CSV.')
    values = {'learningItemNumber': parent['learningItemNumber'], 'RestAction': 'POST',
              'membershipCriteriaType': C.METHODS[intent['method']][0],
              identity_field: source_id,
              'membershipType': C.G.CRITERIA_TYPES[intent['role']],
              'processingRule': C.G.EVALUATIONS[intent['evaluation']],
              'withdrawOnProcessing': 'Y' if intent['withdraw'] == 'Yes' else 'N'}
    values = {f: values[f] for f in mapping['fields']}
    for name, value in values.items():
        require(isinstance(value, str) and value and not any(c in value for c in '|\r\n\x00'),
                'Invalid native criterion field: ' + name)
        if name == 'processingRule':
            require(not C.G.processing_rule_gaps(value, attrs[name]), 'Invalid native processing-rule mapping.')
        elif attrs[name].get('DataLength') is not None:
            limit = attrs[name]['DataLength']
            require(type(limit) in (str, int) and str(limit).isascii() and str(limit).isdecimal()
                    and 0 < len(value) <= int(limit), 'Native criterion exceeds registered length: ' + name)
    return mapping, {'discriminator': 'membershipCriteria', 'headers': list(values),
                     'rows': [list(values.values())]}


def prepare(discovery, parent, roles, criteria, intent, source):
    intent, notes = C.normalize(intent)
    require(intent['method'] in READERS, 'Use a separately qualified reader for this selection method.')
    reader = READERS[intent['method']]
    selected, population = source.get('selection', {}), source.get('population', {})
    require(selected.get('intent') == intent and selected.get('complete') is True
            and selected.get('snapshot_fingerprint') == fingerprint({k: v for k, v in selected.items()
                                                                     if k != 'snapshot_fingerprint'}),
            'Use an intact selection bound to the requested native intent.')
    require(population.get('complete') is True and population.get('list_id') == selected.get('selection_id')
            and population.get('source') == reader.PATH
            and population.get('snapshot_fingerprint') == fingerprint({k: v for k, v in population.items()
                                                                       if k != 'snapshot_fingerprint'})
            and isinstance(population.get('person_ids'), list)
            and 0 < len(population['person_ids']) <= reader.MAX_PEOPLE
            and all(C.positive_id(p) for p in population['person_ids'])
            and population['person_ids'] == sorted(set(population['person_ids'])),
            'Use the complete bounded native-list population, never an anchor or count alone.')
    mapping, section = criterion_section(discovery, parent, intent, selected['selection_id'])
    case = {'intent': intent, 'notes': notes, 'mapping': mapping, 'source': deepcopy(source),
            'baseline': baseline(parent, roles, criteria), 'load_row_count': 1, 'write_eligible': False}
    selection = select(criteria, selected['selection_id'], intent)
    observed = verify(case, parent, roles, criteria) if selection['status'] != 'candidate' else None
    return {**case, 'selection': selection, 'readback': observed,
            'status': 'ready_for_session_validation' if selection['status'] == 'candidate' else
                      'no_op' if observed['status'] == 'verified' else 'requires_reconciliation',
            'section': section if selection['status'] == 'candidate' else None}


def prepare_membership(project, task, number, intent, *, factory=None):
    intent, _ = C.normalize(intent)
    require(intent['method'] in READERS, 'Use the separately qualified reader for another selection method.')
    reader = READERS[intent['method']]
    project = Path(project).resolve()
    reads = (factory or reader.Reads)(project, task=task)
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
    source = reader.snapshot(reads, intent)
    prepared = prepare(discovery, parent, roles, criteria, intent, source)
    require(M.W.binding(project, reads) == binding, 'Native membership environment or Run Book changed.')
    return reads, {**prepared, 'task': task, 'number': number, 'binding': binding,
                   'environment': reads.environment, 'loader_access': access}
