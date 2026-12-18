"""Independent, bounded membership observation; never submits or retries writes."""
from copy import deepcopy
import community_membership_contract as C
from community_membership_resolver import snapshot
from community_parent_proposal import require


def verify(resolution, provider):
    """Observe supported effects, not load attribution or execution authorization."""
    baseline = resolution['baseline']
    require(baseline.get('complete') is True, 'Complete baseline required.')
    parent = baseline['parent']
    rows = resolution['rows']
    include_criteria = any(r['operation'] in ('add_member', 'change_member_type') for r in rows)
    current = snapshot(provider, parent, include_criteria=include_criteria)
    C.validate_rows(rows, resolved=True)
    require(all(r['parent_id'] == parent['id'] for r in rows), 'Wrong readback parent.')
    before = {r['key']: r for r in baseline['roles']}
    after = {r['key']: r for r in current['roles']}
    results, touched = [], set()
    for row in rows:
        action = row['operation']; key = row.get('role_key')
        if key:
            require(key in before and before[key]['person_id'] == row['person_id'], 'Invalid baseline role.')
            touched.add(key)
        if action in ('approve_request', 'reject_request'):
            results.append({'row_id': row['row_id'], 'status': 'blocked', 'reason': 'Pending-request contract unconfirmed'})
            continue
        if action in ('add_manager', 'add_member'):
            kind = 'manager' if action == 'add_manager' else row['member_type']
            matches = [r for r in after.values() if r['person_id'] == row['person_id'] and
                       r['role'] == kind and r['status'] == 'active']
            done = len(matches) == 1
        else:
            found = after.get(key)
            done = bool(found and found['person_id'] == row['person_id'])
            if action == 'change_member_type':
                done = done and found['role'] == row['member_type'] and found['status'] == 'active'
            else:
                done = done and found['role'] == before[key]['role'] and found['status'] == 'withdrawn'
                if action == 'remove_member':
                    done = done and not any(r['person_id'] == row['person_id'] and
                                            r['role'] == before[key]['role'] and r['status'] == 'active'
                                            for r in after.values())
                if action == 'remove_manager':
                    done = done and any(r['role'] == 'manager' and r['status'] == 'active' for r in after.values())
        results.append({'row_id': row['row_id'], 'status': 'observed' if done else 'awaiting_role'})
    preserved = all(key in after and all(after[key][f] == role[f] for f in
                    ('person_id', 'parent_id', 'role', 'status', 'source'))
                    for key, role in before.items() if key not in touched)
    return {'status': 'preservation_conflict' if not preserved else
            ('observed' if all(r['status'] == 'observed' for r in results) else 'pending'),
            'rows': results, 'preserved': preserved, 'mutation_ready': False,
            'load_attribution_verified': False}


def monitor(resolution, provider, *, max_attempts=3):
    """Bounded observations only. Caller schedules later resume; no sleeping or I/O writes."""
    require(type(max_attempts) is int and 1 <= max_attempts <= 20, 'Use 1–20 read attempts.')
    for attempt in range(1, max_attempts + 1):
        result = verify(deepcopy(resolution), provider)
        result['attempts'] = attempt
        if result['status'] != 'pending' or any(r['status'] == 'blocked' for r in result['rows']):
            return result
    result['status'] = 'timeout'
    result['next_action'] = 'Resume independent readback; do not resubmit the load.'
    return result


# Current session addition observations; the resolution-based verifier above
# remains available to existing removal and type-change callers.
import community_membership_live as L
from community_parent_proposal import require, subtype

ACTIVE = 'ORA_ASSN_REC_ACTIVE'
CRITERIA_TYPES = {
    'ORA_CMNTY_REQUIRED_MEMBER': 'ORA_REQUIRE_ASSIGNMENT',
    'ORA_CMNTY_REGULAR_MEMBER': 'ORA_JOIN_ASSIGNMENT',
}
MANAGER = 'ORA_CMNTY_MANAGER'


def observe(reads, *, task, number, expected_roles, operation_ref, operation):
    """Read an exact parent and its complete children; never infer pending state.

    Managers observed active are complete. A missing or nonactive manager is not
    treated as pending until a deployed pending-status contract is qualified.
    """
    expected_subtype = subtype(task)
    require(getattr(reads, 'task', None) == task, 'Readback provider task mismatch.')
    require(operation in ('add_member', 'add_manager'), 'Addition readback only.')
    require(isinstance(number, str) and number and isinstance(operation_ref, str)
            and operation_ref, 'Readback identity is missing.')
    require(isinstance(expected_roles, list) and expected_roles, 'Requested roles are missing.')
    allowed = {MANAGER} if operation == 'add_manager' else set(CRITERIA_TYPES)
    keys = []
    for row in expected_roles:
        require(isinstance(row, dict) and row.get('community_number') == number
                and row.get('role') in allowed and isinstance(row.get('person_id'), str)
                and row['person_id'], 'Requested role does not match this operation.')
        keys.append((row['person_id'], row['role']))
    require(len(keys) == len(set(keys)), 'Duplicate requested roles.')

    parent = L.O.find(reads, {'number': number})
    require(parent.get('learningItemSubType') == expected_subtype
            and parent.get('learningItemNumber') == number
            and parent.get('learningItemStatus') == 'ORA_ACTIVE',
            'Readback requires the exact active community.', 'catalog mismatch')
    roles = L.child_rows(reads, parent, 'userAccess')
    normalized = [{'community_number': number, **{key: row.get(key) for key in
                   ('userAccessNumber', 'userAccessPersonId', 'userAccessType', 'userAccessStatus')}}
                  for row in roles]
    # Do not turn a criteria-read error into a role-read error when all roles exist.
    remaining = [(index, person, role) for index, (person, role) in enumerate(keys, 1)
                 if sum(str(r.get('userAccessPersonId')) == person
                        and r.get('userAccessType') == role
                        and r.get('userAccessStatus') == ACTIVE for r in roles) != 1]
    criteria, criteria_failure = [], None
    if remaining and operation == 'add_member':
        try:
            criteria = L.child_rows(reads, parent, 'membershipCriteria')
        except Exception as error:
            # Complete roles still prove partial outcomes. A failed criteria read
            # cannot qualify a new global processing request.
            criteria_failure = {'stage': 'membership_criteria_readback',
                'exception_type': type(error).__name__,
                'failure_class': getattr(error, 'failure_class', 'transport/environment')}
    outcomes = []
    for index, (person, role) in enumerate(keys, 1):
        matches = [r for r in roles if str(r.get('userAccessPersonId')) == person
                   and r.get('userAccessType') == role]
        active = [r for r in matches if r.get('userAccessStatus') == ACTIVE]
        if len(active) == 1:
            status = 'active'
        elif len(active) > 1:
            status = 'ambiguous_role'
        elif operation == 'add_manager':
            status = 'manager_pending_contract_unqualified' if matches else 'missing_assignment'
        elif matches:
            status = 'nonactive_role_requires_reconciliation'
        elif criteria_failure:
            status = 'criteria_readback_unavailable'
        else:
            exact = [c for c in criteria
                     if c.get('membershipCriteriaType') == 'ORA_DEST_INDIVIDUAL'
                     and str(c.get('membershipCriteriaTypeId')) == person
                     and c.get('membershipType') == CRITERIA_TYPES[role]]
            if len(exact) > 1:
                status = 'ambiguous_criterion'
            elif not exact:
                status = 'missing_assignment'
            elif exact[0].get('membershipCriteriaStatus') == 'ORA_ASSIGN_NEW':
                status = 'pending_assignment'
            else:
                status = 'criterion_requires_reconciliation'
        outcomes.append({'row': index, 'status': status})
    return {'target': {'environment': reads.environment, 'origin': reads.host},
            'operation_ref': operation_ref, 'complete': True, 'roles': normalized,
            'pending_assignment_verified': any(r['status'] == 'pending_assignment' for r in outcomes)
                and all(r['status'] in ('active', 'pending_assignment') for r in outcomes),
            'row_outcomes': outcomes,
            'diagnostics': [criteria_failure] if criteria_failure else []}
