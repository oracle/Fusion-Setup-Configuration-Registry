"""Private, non-executable direct-person desired-set preview.

No transport, file writes, approval or effective-access claim. Criterion identity
and person identity stay distinct. File/other sources are never implicitly removed.
"""
import hashlib
import json
import re


def person_id(value):
    if not isinstance(value, str) or not re.fullmatch(r'[1-9][0-9]{0,29}', value):
        raise ValueError('Canonical person ID must be a positive decimal string')
    return value


def preview(criteria, desired_person_ids, *, pagination_completed, source):
    if pagination_completed is not True:
        raise ValueError('Complete criteria baseline required')
    if not isinstance(criteria, list) or len(criteria) > 2000:
        raise ValueError('Invalid criteria collection')
    if not isinstance(desired_person_ids, list) or len(desired_person_ids) > 100:
        raise ValueError('Explicit desired set up to100 people required')
    if not isinstance(source, str) or not source.strip():
        raise ValueError('Explicit request provenance required')
    desired = [person_id(p) for p in desired_person_ids]
    if len(set(desired)) != len(desired):
        raise ValueError('Resolve duplicate person aliases before replacement')
    individual, retained, keys = {}, [], set()
    for row in criteria:
        if not isinstance(row, dict):
            raise ValueError('Invalid criterion row')
        key, kind = row.get('criteriaId'), row.get('sourceType')
        if not isinstance(key, str) or not key or len(key) > 2000 or any(ord(c) < 32 for c in key):
            raise ValueError('Actual criterion identity required; never use a person ID instead')
        if key in keys or not isinstance(kind, str) or not kind:
            raise ValueError('Duplicate or incomplete criterion baseline')
        keys.add(key)
        if kind == 'ORA_PERSON':
            pid = person_id(row.get('sourceId'))
            if pid in individual:
                raise ValueError('Duplicate individual sources require reconciliation')
            individual[pid] = key
        else:
            retained.append({'criteriaId': key, 'sourceType': kind})
    wanted = set(desired)
    adds = [{'personId': pid} for pid in desired if pid not in individual]
    removes = [{'criteriaId': key, 'personId': pid} for pid, key in individual.items() if pid not in wanted]
    kept = [{'criteriaId': individual[pid], 'personId': pid} for pid in desired if pid in individual]
    normalized = {'individual': sorted(individual.items()),
                  'other_sources': sorted((r['criteriaId'], r['sourceType']) for r in retained)}
    return {'status': 'no_op' if not adds and not removes else 'proposal_only',
            'scope': 'direct_person_criteria_only', 'source': source,
            'baseline_sha256': hashlib.sha256(json.dumps(normalized, sort_keys=True).encode()).hexdigest(),
            'add': adds, 'remove': removes, 'keep': kept, 'retain_other_sources': retained,
            'approval': None, 'write_eligible': False, 'executor_available': False,
            'effective_access': 'unverified',
            'limitations': ['Removing direct criteria does not prove loss of access through other sources or override',
                            'Each mutation needs separate current preparation and exact approval; processing is independently verified',
                            'Real person/criterion details must remain in private ephemeral storage']}


def replacement_steps(criteria, desired_person_ids, *, pagination_completed, source, order):
    """Plan explicit, separately approved direct-person actions; no atomic claim.

    Recompute after each verified action. Never preapprove the sequence or resume
    past an uncertain result. Preparation/execution belongs to cap_direct_person.
    """
    if order not in {'add_before_remove', 'remove_before_add'}:
        raise ValueError('Explicit replacement ordering required')
    result = preview(criteria, desired_person_ids, pagination_completed=pagination_completed, source=source)
    additions = [{'operation':'add_person', 'person':{'kind':'person_id','value':r['personId']}}
                 for r in result['add']]
    removals = [{'operation':'remove_person', 'criteria_id':r['criteriaId'],
                 'person':{'kind':'person_id','value':r['personId']}} for r in result['remove']]
    return {**result, 'order':order, 'steps':additions+removals if order=='add_before_remove' else removals+additions,
            'execution_route':'cap_direct_person', 'atomic':False,
            'next_step':'Reprepare first action against current target; exact approval required' if additions or removals else 'No change',
            'stop_on':['uncertain submission','failed readback','unexpected baseline change','unverified processing'],
            'limitation':'Sequence is a proposal, not permission to submit all steps. Other sources remain unchanged.'}
