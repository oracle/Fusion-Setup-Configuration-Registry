"""Group criterion and expanded-role comparison, separate from individual intake.

Callers supply complete reads from the selected Community and a verified source
group snapshot. These observations cannot authorize a load or an ESS request.
"""
from copy import deepcopy

import community_group_membership_contract as C
from community_parent_proposal import require

PARENT_FIELDS = ('learningItemId', 'learningItemNumber', 'learningItemSubType', 'learningItemStatus')
ROLE_FIELDS = ('userAccessNumber', 'userAccessPersonId', 'userAccessType',
               'userAccessStatus', 'sourceId', 'sourceType')
ACTIVE = 'ORA_ASSN_REC_ACTIVE'


def criterion_selection(criteria, group_id, intent):
    """A person's existing role never replaces the requested group criterion."""
    intent = C.normalize(intent)
    require(isinstance(criteria, list) and all(isinstance(c, dict) for c in criteria),
            'Complete group criteria readback required.')
    matches = [c for c in criteria if c.get('membershipCriteriaType') == C.TYPE
               and str(c.get('membershipCriteriaTypeId')) == group_id
               and c.get('membershipType') == C.CRITERIA_TYPES[intent['role']]]
    if not matches:
        return {'status': 'candidate'}
    require(len(matches) == 1 and matches[0].get('membershipCriteriaId') is not None,
            'Multiple or unidentified group criteria require reconciliation.')
    row = matches[0]
    expected_withdraw = 'N' if intent['evaluation'] == 'Once' or intent['withdraw'] == 'No' else 'Y'
    require(row.get('processingRule') == C.EVALUATIONS[intent['evaluation']]
            and row.get('withdrawOnProcessing') == expected_withdraw,
            'Existing group evaluation settings differ; do not overwrite them with an addition.')
    status = row.get('membershipCriteriaStatus')
    require(status in ('ORA_ASSIGN_ACTIVE', 'ORA_ASSIGN_NEW'),
            'Inactive or unknown group criterion requires a separate transition.')
    return {'status': 'no_op' if status == 'ORA_ASSIGN_ACTIVE' else 'pending',
            'criterion_id': str(row['membershipCriteriaId'])}


def baseline(parent, roles):
    require(isinstance(parent, dict) and all(parent.get(k) for k in PARENT_FIELDS)
            and parent['learningItemStatus'] == 'ORA_ACTIVE', 'Exact active parent required.')
    require(isinstance(roles, list) and all(isinstance(r, dict) and r.get('userAccessNumber')
            for r in roles), 'Complete role collection required.')
    require(len({str(r['userAccessNumber']) for r in roles}) == len(roles), 'Duplicate role keys.')
    return {'parent': {k: parent[k] for k in PARENT_FIELDS},
            'roles': [{k: r.get(k) for k in ROLE_FIELDS} for r in roles]}


def verify(before, parent, criteria, roles, *, intent, group):
    """Report configuration and role outcomes independently of loader row counts.

    Once source membership is pinned at preparation. A changed source group must
    be reconciled by the caller; it must not silently redefine expected people.
    Existing independent roles, including Managers, must remain unchanged.
    """
    intent = C.normalize(intent)
    current = baseline(parent, roles)
    require(isinstance(before, dict) and current['parent'] == before.get('parent'),
            'Community identity or state changed.')
    require(isinstance(group, dict) and group.get('complete') is True
            and isinstance(group.get('group_id'), str) and group['group_id']
            and isinstance(group.get('participant_ids'), list)
            and all(isinstance(p, str) and p for p in group['participant_ids'])
            and len(set(group['participant_ids'])) == len(group['participant_ids']),
            'Complete pinned group participant snapshot required.')
    selection = criterion_selection(criteria, group['group_id'], intent)
    now_by_key = {str(r['userAccessNumber']): r for r in current['roles']}
    preserved = all(now_by_key.get(str(r['userAccessNumber'])) == r for r in before['roles'])
    outcomes = []
    for index, person in enumerate(group['participant_ids'], 1):
        matches = [r for r in roles if str(r.get('userAccessPersonId')) == person
                   and r.get('userAccessType') == C.ROLES[intent['role']]]
        active = [r for r in matches if r.get('userAccessStatus') == ACTIVE]
        status = ('active' if len(active) == 1 else 'ambiguous_role' if len(active) > 1
                  else 'nonactive_role_requires_reconciliation' if matches else 'missing_role')
        outcomes.append({'participant': index, 'status': status})
    criterion_verified = selection['status'] == 'no_op'
    roles_verified = all(r['status'] == 'active' for r in outcomes)
    status = ('preservation_conflict' if not preserved else 'verified'
              if criterion_verified and roles_verified else 'criterion_missing'
              if selection['status'] == 'candidate' else 'pending')
    return {'status': status, 'criterion': deepcopy(selection),
            'criterion_verified': criterion_verified, 'roles_verified': roles_verified,
            'expected_participant_count': len(outcomes), 'participant_outcomes': outcomes,
            'preserved': preserved, 'write_eligible': False,
            'processing_qualified': False, 'load_attribution_verified': False}
