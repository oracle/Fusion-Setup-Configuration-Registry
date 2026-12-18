"""Compatible User Group criteria share a Core load, with per-criterion validation.

Preparation is private data, not load authorization. Existing single-group
qualification and independent readback remain the owners of each row.
"""
from copy import deepcopy

import community_addition_batch as A
import community_group_membership_session as G
import community_workbook_sessions as S
from community_parent_proposal import require

CONTRACT = 'community_group_membership_batch_v1'


def pack(group_plan):
    """Partition prepared criteria by task, full binding and exact column shape."""
    entries, partitions, no_ops = {}, {}, []
    for group in group_plan['groups']:
        ref = group['unit_id']
        require(ref not in entries and ref not in no_ops, 'Duplicate group source reference.')
        if group['status'] == 'no_op':
            no_ops.append(ref)
            continue
        require(group['status'] == 'ready_for_session_validation', 'Group criterion is not ready.')
        case = G.stable(group['prepared'])
        section = case['section']
        require(len(section['rows']) == 1 and section['discriminator'] == 'membershipCriteria',
                'One native criterion row per group is required.')
        entries[ref] = {'case': case, 'sources': deepcopy(group['sources']),
                        'qualification': group['intent'].get('qualify_once_default', False)}
        key = (case['task'], case['environment'], S.batch.digest(case['binding']),
               tuple(section['headers']))
        partitions.setdefault(key, []).append(ref)
    batches = []
    seen = set()
    for refs in partitions.values():
        for ref in refs:
            case = entries[ref]['case']
            key = (S.batch.digest(case['binding']), case['task'], case['number'],
                   case['group']['group_id'], case['intent']['role'])
            require(key not in seen, 'Duplicate resolved group criterion; consolidate the input rows.')
            seen.add(key)
        for offset in range(0, len(refs), S.batch.LIMIT):
            selected = refs[offset:offset + S.batch.LIMIT]
            first = entries[selected[0]]['case']
            section = deepcopy(first['section'])
            section['rows'] = [deepcopy(entries[r]['case']['section']['rows'][0]) for r in selected]
            batches.append({'batch_id': 'groups-' + str(len(batches) + 1), 'task': first['task'],
                'binding': first['binding'], 'environment': first['environment'],
                'row_ids': selected, 'sections': [section], 'write_eligible': False})
    return A.seal({'contract': CONTRACT, 'status': group_plan['status'], 'entries': entries,
        'batches': batches, 'pending': deepcopy(group_plan['pending']),
        'errors': deepcopy(group_plan['errors']), 'no_op_unit_ids': no_ops,
        'write_eligible': False, 'automatic_retry': False})


def prepare(manifest, project, **kwargs):
    result = pack(S.group_memberships(manifest, project, **kwargs))
    result['manifest'] = deepcopy(manifest)
    return A.seal(result)


def select(prepared, batch_id, project):
    S.batch.intact(prepared)
    require(prepared.get('contract') == CONTRACT and not prepared['errors'],
            'Resolve all group intake errors before capture.')
    S._manifest(prepared['manifest'], project)
    selected = [b for b in prepared['batches'] if b['batch_id'] == batch_id]
    require(len(selected) == 1, 'Select one group criteria batch.')
    chosen = selected[0]
    refs = chosen['row_ids']
    require(1 <= len(refs) <= S.batch.LIMIT and len(set(refs)) == len(refs),
            'Select between one and twenty distinct criterion rows.')
    cases = [prepared['entries'][ref]['case'] for ref in refs]
    require(all(c['task'] == chosen['task'] and c['binding'] == chosen['binding']
                and c['environment'] == chosen['environment'] for c in cases),
            'Group criteria differ from the selected batch target.')
    section = deepcopy(cases[0]['section'])
    require(all(c['section']['headers'] == section['headers']
                and c['section']['discriminator'] == section['discriminator']
                and len(c['section']['rows']) == 1 for c in cases), 'Group column shapes differ.')
    section['rows'] = [deepcopy(c['section']['rows'][0]) for c in cases]
    require(chosen['sections'] == [section], 'Batch source differs from its retained criteria.')
    return chosen


def evaluate(event, *, prepared, batch_id, project, return_binding=False, evaluator=G.evaluate):
    selected = select(prepared, batch_id, project)
    S.R.S.compare(event, selected['task'], [(s['discriminator'],
        [dict(zip(s['headers'], row)) for row in s['rows']]) for s in selected['sections']])
    results, cases = [], []
    for ref in selected['row_ids']:
        entry = prepared['entries'][ref]
        old = entry['case']
        result = evaluator(A.project_event(event, [old['section']]), project=project,
            task=selected['task'], number=old['number'], intent=old['intent'],
            qualify_once_default=entry['qualification'], return_binding=True)
        require(result['membership_binding'] == old,
                'Group participants, criterion, parent or mapping changed; prepare a new batch.')
        results.append(result)
        cases.append(deepcopy(old))
    combined = S.batch.combine(results, selected['row_ids'])
    if return_binding:
        combined['membership_binding'] = {'contract': CONTRACT, 'task': selected['task'],
            'environment': selected['environment'], 'binding': deepcopy(selected['binding']),
            'cases': cases, 'row_ids': deepcopy(selected['row_ids'])}
    return combined


def expected_roles(cases):
    """Overlapping criteria may lead to the same active role; retain it once."""
    result, seen = [], set()
    for case in cases:
        for person in case['group']['participant_ids']:
            role = G.C.ROLES[case['intent']['role']]
            key = (case['number'], person, role)
            if key not in seen:
                result.append(dict(community_number=key[0], person_id=key[1], role=key[2]))
                seen.add(key)
    return result
