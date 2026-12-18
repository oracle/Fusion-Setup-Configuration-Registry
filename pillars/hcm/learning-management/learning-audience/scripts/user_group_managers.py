"""Plan direct-person manager changes and guard each removal using fresh readback."""
from user_group_followup import digest


def numeric(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).isdecimal():
        raise ValueError('A resolved decimal manager/person/criterion ID is required.')
    return str(int(value))


def managers(snapshot, target, group_key):
    if (not isinstance(snapshot, dict) or snapshot.get('target') != target
            or snapshot.get('group_key') != group_key or snapshot.get('complete') is not True
            or not snapshot.get('source_ref') or not snapshot.get('checked_at')
            or not isinstance(snapshot.get('items'), list)):
        raise ValueError('Require complete target-bound manager readback for the exact group.')
    result = {}
    for row in snapshot['items']:
        if row.get('sourceType') != 'ORA_PERSON':
            raise ValueError('Non-person manager criteria need a verified population contract; do not count rules as managers.')
        key = numeric(row.get('criteriaId'))
        if key in result:
            raise ValueError('Ambiguous duplicate manager criterion in readback.')
        result[key] = numeric(row.get('sourceId'))
    return result


def plan_manager_update(snapshot, *, target, group_key, add_person_ids=(), remove_criteria_ids=()):
    """Inputs are already resolved people and exact existing criterion IDs."""
    if not isinstance(group_key, str) or not group_key or not isinstance(target, dict) or not target.get('origin'):
        raise ValueError('Require the selected target and exact returned composite group key.')
    current = managers(snapshot, target, group_key)
    additions = [numeric(value) for value in add_person_ids]
    removals = [numeric(value) for value in remove_criteria_ids]
    if len(set(additions)) != len(additions) or len(set(removals)) != len(removals):
        raise ValueError('Duplicate requested manager changes require correction.')
    if any(value not in current for value in removals):
        raise ValueError('A removal does not belong to this group manager set.')
    if set(additions) & {current[key] for key in removals}:
        raise ValueError('The same person cannot be added and removed in one proposal.')
    additions = [value for value in additions if value not in current.values()]
    remaining = {person for key, person in current.items() if key not in removals} | set(additions)
    if not remaining:
        raise ValueError('Cannot leave the group with zero managers; provide a replacement first.')
    plan = {'target': target, 'group_key': group_key, 'baseline_managers': current,
            'add_person_ids': additions, 'remove_criteria_ids': removals,
            'expected_person_ids': sorted(remaining), 'order': 'add_verify_then_remove',
            'status': 'planned' if additions or removals else 'no_op'}
    return {**plan, 'proposal_sha256': digest(plan)}


def removal_request(plan, fresh_snapshot, criteria_id):
    """Reevaluate after additions and before EACH deletion; never emits a zero-manager step."""
    body = {k: v for k, v in plan.items() if k != 'proposal_sha256'}
    if digest(body) != plan.get('proposal_sha256'):
        raise ValueError('Manager proposal changed; obtain fresh approval.')
    key = numeric(criteria_id)
    if key not in plan['remove_criteria_ids']:
        raise ValueError('Criterion is not an approved removal.')
    current = managers(fresh_snapshot, plan['target'], plan['group_key'])
    if not set(plan['add_person_ids']).issubset(set(current.values())):
        raise ValueError('Replacement is not verified; keep the existing manager and stop removal.')
    baseline = plan['baseline_managers']
    for criterion, person in baseline.items():
        if criterion in current and current[criterion] != person:
            raise ValueError('Manager identity changed; refresh the proposal.')
        if criterion not in current and criterion not in plan['remove_criteria_ids']:
            raise ValueError('An unaffected manager disappeared; refresh the proposal.')
    for criterion, person in current.items():
        if criterion not in baseline and person not in plan['add_person_ids']:
            raise ValueError('Manager set changed unexpectedly; refresh the proposal.')
    if key not in current:
        return {'status': 'already_absent', 'criteriaId': key}
    if not {person for criterion, person in current.items() if criterion != key}:
        raise ValueError('Removing this manager would leave zero managers.')
    return {'status': 'ready', 'execution_route': 'data-loader',
            'business_object': 'learningOrganizations', 'component': 'managerCriteria',
            'candidate_row': {'learningOrganizationItemKey': plan['group_key'],
                              'criteriaId': key, 'RestAction': 'DELETE'},
            'requires_live_registration_validation': True,
            'submission_approved': False, 'criteriaId': key}


def verify_manager_update(plan, snapshot):
    current = managers(snapshot, plan['target'], plan['group_key'])
    return {'status': 'verified' if set(current.values()) == set(plan['expected_person_ids'])
            and not set(plan['remove_criteria_ids']) & set(current) else 'readback_mismatch',
            'manager_count': len(set(current.values()))}
