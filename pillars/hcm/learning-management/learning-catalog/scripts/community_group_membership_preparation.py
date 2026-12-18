"""Exact direct-criteria rows for existing User Groups; no submission API.

The Once default trial is explicit and remains distinct from deployed acceptance.
Independent-person preparation and its metadata fingerprints are unchanged.
"""
from copy import deepcopy

import community_group_membership_contract as C
import community_group_membership_readback as R
from community_parent_proposal import require, fingerprint


def mapping(discovery, intent, *, qualify_once_default=False):
    intent = C.normalize(intent)
    assessed = C.assess(discovery, intent['evaluation'])
    fallback = assessed['status'] == 'server_default_qualification_required'
    require(assessed['status'] == 'mapping_available' or fallback and qualify_once_default is True,
            ' '.join([*assessed.get('gaps', []), assessed['next_step']]))
    require(not qualify_once_default or fallback,
            'Once default qualification applies only to the exact missing processingRule contract.')
    component = discovery['components']['membershipCriteria']
    attributes = component['attributes']
    require(len({a['AttributeName'] for a in attributes}) == len(attributes),
            'Ambiguous group metadata attributes.')
    attrs = {a['AttributeName']: a for a in attributes}
    fields = [f for f in assessed['fields'] if not (fallback and f == 'processingRule')]
    lengths = {}
    for field in fields:
        value = attrs[field].get('DataLength')
        if value is not None:
            require(not isinstance(value, bool) and str(value).isascii() and str(value).isdecimal()
                    and int(value) > 0, 'Invalid explicit group field length.')
            lengths[field] = int(value)
    return {'component': 'membershipCriteria', 'fields': fields, 'lengths': lengths,
            'metadata_fingerprint': assessed['metadata_fingerprint'],
            'once_default_trial': fallback, 'deployed_default_verified': False,
            'write_eligible': False}


def prepare(discovery, parent, group, criteria, roles, intent, *, qualify_once_default=False):
    """Retain one group criterion as one loader row, never flatten participants."""
    intent = C.normalize(intent)
    mapped = mapping(discovery, intent, qualify_once_default=qualify_once_default)
    require(isinstance(group, dict) and group.get('complete') is True
            and isinstance(group.get('group_id'), str) and group['group_id'].isascii()
            and group['group_id'].isdecimal() and int(group['group_id']) > 0
            and isinstance(group.get('snapshot_fingerprint'), str)
            and group['snapshot_fingerprint'] == fingerprint({k: v for k, v in group.items()
                if k not in ('snapshot_fingerprint', 'task', 'binding', 'environment')}),
            'Use an intact complete source-group snapshot.')
    field = 'title' if intent['group']['kind'] == 'name' else 'learningOrganizationNumber'
    require(group.get('group', {}).get(field) == intent['group']['value'],
            'Resolved User Group differs from the business selection.')
    before = R.baseline(parent, roles)
    selected = R.criterion_selection(criteria, group['group_id'], intent)
    observed = (R.verify(before, parent, criteria, roles, intent=intent, group=group)
                if selected['status'] != 'candidate' else None)
    expected = {'learningItemNumber': parent['learningItemNumber'], 'RestAction': 'POST',
                'membershipCriteriaType': C.TYPE, 'membershipCriteriaTypeId': group['group_id'],
                'membershipType': C.CRITERIA_TYPES[intent['role']],
                'processingRule': C.EVALUATIONS[intent['evaluation']],
                'withdrawOnProcessing': 'Y' if intent['withdraw'] == 'Yes' else 'N'}
    values = {f: str(expected[f]) for f in mapped['fields']}
    for field, value in values.items():
        require(not any(c in value for c in ('|', '\r', '\n', '\x00')),
                'Unsupported delimiter in group loader field: ' + field + '.')
        limit = mapped['lengths'].get(field)
        if field == 'processingRule':
            gaps = C.processing_rule_gaps(value, {'AttributeName': field, 'DataLength': limit})
            require(not gaps, ' '.join(gaps))
        else:
            require(limit is None or len(value) <= limit,
                    'Group loader field ' + field + ' exceeds registered DataLength '
                    + str(limit) + ' (value length ' + str(len(value))
                    + '). Correct the input or registration; no value was truncated.')
    return {'status': 'ready_for_session_validation' if selected['status'] == 'candidate'
            else 'no_op' if observed['status'] == 'verified' else 'requires_reconciliation',
            'intent': deepcopy(intent), 'mapping': mapped, 'selection': selected,
            'readback': observed,
            'group': deepcopy(group), 'baseline': before,
            'section': {'discriminator': 'membershipCriteria', 'headers': list(values),
                        'rows': [list(values.values())]}
                if selected['status'] == 'candidate' else None,
            'load_row_count': 1 if selected['status'] == 'candidate' else 0,
            'participant_count': len(group['participant_ids']), 'write_eligible': False}
