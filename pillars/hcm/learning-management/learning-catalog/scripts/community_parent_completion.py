"""Business readback, independent of the executor's submission/job outcome."""
from community_parent_proposal import TASK, SUBTYPE, require, fingerprint, subtype
from community_parent_operations import find, managers, administrative_context


def verify(row, identity, reads):
    require(row.get('operation') in ('create', 'update') and row.get('status') in ('ready_for_preparation', 'no_op'),
            'Verify a resolved parent operation, not a blocked proposal.')
    require(isinstance(identity, dict) and set(identity) == {'id', 'number'}
            and all(isinstance(v, str) and v.strip() for v in identity.values()),
            'Use exact parent ID and number from executor row results; never title matching after create.')
    require(row['binding'] == {k: getattr(reads, k) for k in ('host', 'environment', 'runbook_ref')}, 'Readback target/Run Book changed.')
    if row.get('parent_identity'):
        require(identity == {'id': str(row['parent_identity']['learningItemId']), 'number': row['parent_identity']['learningItemNumber']},
                'Update receipt identifies a different parent.')
    reads.authorize({'row_id': row['row_id'], 'operation': 'read', 'inputs': {}, 'selector': {'id': identity['id']}, 'children': []}, {})
    parent = find(reads, {'id': identity['id']}, **administrative_context(row['intended_fields']))
    require(str(parent.get('learningItemNumber')) == identity['number'], 'Returned parent number differs from executor row result.')
    return assess_parent(row, identity, parent, reads)


def verify_current_state(row, reads):
    """Inspect one exact-title match without asserting executor provenance."""
    require(row.get('operation') in ('create', 'update') and row.get('status') in ('ready_for_preparation', 'no_op'),
            'Current-state inspection requires a resolved parent operation.')
    require(row['binding'] == {k: getattr(reads, k) for k in ('host', 'environment', 'runbook_ref')},
            'Readback target/Run Book changed.')
    title = row.get('intended_fields', {}).get('learningItemTitle')
    require(isinstance(title, str) and bool(title.strip()), 'Exact requested title is required.')
    reads.authorize({'row_id': row['row_id'], 'operation': 'read', 'inputs': {},
                     'selector': {'title': title}, 'children': []}, {})
    # find enforces subtype, complete pagination, exact title and one match.
    parent = find(reads, {'title': title}, **administrative_context(row['intended_fields']))
    require(parent.get('learningItemId') is not None and bool(parent.get('learningItemNumber')),
            'Matched community has incomplete identity.')
    identity = {'id': str(parent['learningItemId']), 'number': str(parent['learningItemNumber'])}
    if row.get('parent_identity'):
        require(identity == {'id': str(row['parent_identity']['learningItemId']),
                             'number': str(row['parent_identity']['learningItemNumber'])},
                'Current-state match identifies a different update parent.')
    result = assess_parent(row, identity, parent, reads)
    result.update(verification_mode='current_state_by_exact_title',
                  load_correlation='unverified', identity_source='unique_exact_title_and_selected_subtype',
                  next_step='Current-state inspection only. It does not establish which load created this community; do not replay create.')
    if result['status'] == 'business_state_verified':
        result['status'] = 'current_state_verified'
    return result


def assess_parent(row, identity, parent, reads):
    expected_subtype = subtype(getattr(reads, 'task', TASK))
    differences = {k: {'expected': v, 'observed': parent.get(k)} for k, v in row['intended_fields'].items() if parent.get(k) != v}
    if parent.get('learningItemSubType') != expected_subtype or parent.get('learningItemStatus') != 'ORA_ACTIVE':
        differences['identity_or_status'] = {'expected': [expected_subtype, 'ORA_ACTIVE'],
                                             'observed': [parent.get('learningItemSubType'), parent.get('learningItemStatus')]}
    base = {'row_id': row['row_id'], 'identity': identity, 'parent_verified': not differences,
            'differences': differences, 'loader_outcome': 'not_assessed_here', 'write_eligible': False,
            'evidence_fingerprint': fingerprint(parent), 'binding': row['binding']}
    try:
        active = managers(reads, parent)
        creator = row.get('creator_person_id')
        verified = bool(active) and (row['operation'] != 'create' or
                    bool(creator) and any(str(r.get('userAccessPersonId')) == creator for r in active))
        base.update(manager_verified=verified, active_manager_count=len(active),
                    manager_evidence_fingerprint=fingerprint(active))
    except ValueError as exc:
        base.update(manager_verified=False, manager_reason=str(exc))
    base['status'] = 'business_state_verified' if base['parent_verified'] and base['manager_verified'] else 'partial' if base['parent_verified'] else 'failed_verification'
    base['next_step'] = ('Combine with the exact executor row outcome; this readback does not certify load success.'
                         if base['status'] == 'business_state_verified' else
                         'Preserve the parent result; inspect manager/field differences without replaying create or repairing automatically.')
    return base


def verify_batch(rows, identities, reads):
    """Preserve per-row outcomes; create identities must be correlated externally."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
    import catalog_parent_batch as B
    retained = {row['row_id']: row for row in rows}
    require(len(retained) == len(rows), 'Duplicate readback row references.')
    require(not set(identities) - set(retained), 'Unknown result row reference.')
    ids = [value.get('id') for value in identities.values()]
    require(len(ids) == len(set(ids)), 'Generated identity assigned to multiple input rows.')
    def check(ref):
        row = retained[ref]
        identity = identities.get(ref)
        if not identity and row.get('parent_identity'):
            identity = {'id': str(row['parent_identity']['learningItemId']),
                        'number': row['parent_identity']['learningItemNumber']}
        if not identity:
            return {'status': 'unresolved_identity', 'automatic_retry': False}
        return verify(row, identity, reads)
    return B.observe(list(retained), check)
