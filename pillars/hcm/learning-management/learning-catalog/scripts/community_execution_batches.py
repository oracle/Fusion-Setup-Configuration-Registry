"""Default workbook schedule over existing Community Core-session adapters.

No upload or approval authority. Independent stages remain explicit and new
parent identities must be verified before dependent additions are prepared.
"""
from copy import deepcopy
import community_workbook_sessions as S
import community_addition_batch as A
import community_group_membership_batch as G


def prepare(manifest, project, *, identities=None, factory=S.W.provider,
            inspect=S.M.inspect, group_prepare=None, group_inspect=None):
    S._manifest(manifest, project)
    parent = S.W.parent_batches(manifest, project, factory)
    schedule, accounted = [], set()
    for index, group in enumerate(parent['parent_groups']):
        for batch in group['plan']['batches']:
            schedule.append({'route': 'parent_batch', 'group_index': index,
                'batch_id': batch['batch_id'], 'task': group['task'],
                'unit_ids': deepcopy(batch['row_ids']), 'physical_rows': len(batch['row_ids']),
                'approval_count': 1, 'state': 'ready_for_capture'})
            accounted.update(batch['row_ids'])
    kinds = {u['kind'] for u in manifest['units']}
    additions = (A.prepare(manifest, project, identities=identities, factory=factory,
        inspect=inspect, group_inspect=group_inspect) if kinds &
        {'association', 'membership', 'manager_group_expansion'} else None)
    groups = (G.prepare(manifest, project, identities=identities, factory=factory,
        prepare=group_prepare) if 'group_membership' in kinds else None)
    errors, pending, no_ops = [], [], []
    for route, prepared in (('consolidated_additions', additions), ('group_membership_batch', groups)):
        if prepared is None:
            continue
        errors.extend(prepared['errors']); pending.extend(prepared['pending'])
        no_ops.extend(prepared['no_op_unit_ids']); accounted.update(prepared['no_op_unit_ids'])
        for batch in prepared['batches']:
            schedule.append({'route': route, 'batch_id': batch['batch_id'], 'task': batch['task'],
                'unit_ids': deepcopy(batch['row_ids']),
                'physical_rows': sum(len(s['rows']) for s in batch['sections']),
                'approval_count': 1, 'state': 'awaiting_dependencies' if route ==
                    'consolidated_additions' and prepared['status'] != 'prepared' else 'ready_for_capture'})
            accounted.update(batch['row_ids'])
        # Expanded Manager rows retain the original group unit through their disclosure.
        accounted.update(e['unit_id'] for e in prepared.get('manager_expansions', []))
    accounted.update(p['unit_id'] for p in pending if 'unit_id' in p)
    separate = []
    for unit in manifest['units']:
        if unit['unit_id'] in accounted:
            continue
        reason = ('Combined parent/content intent needs its existing combined session; '
                  'staging requires an explicit recovery choice.' if unit['kind'] == 'combined' else
                  'A generated parent or previous feature stage must be verified first.'
                  if unit.get('depends_on') or unit.get('stage') or unit.get('pending_children') else
                  'This operation retains its specialized session and readback.')
        separate.append({'unit_id': unit['unit_id'], 'task': unit['task'],
                         'kind': unit['kind'], 'sources': deepcopy(unit['sources']), 'reason': reason})
    if errors:
        for item in schedule:
            item['state'] = 'blocked_by_intake_errors'
    return A.seal({'status': 'blocked' if errors else 'prepared', 'schedule': schedule,
        'parent': parent, 'additions': additions, 'groups': groups,
        'no_op_unit_ids': no_ops, 'pending': pending, 'separate': separate, 'errors': errors,
        'ready_load_count': sum(s['state'] == 'ready_for_capture' for s in schedule), 'write_eligible': False,
        'automatic_retry': False,
        'next_step': 'Capture each ready batch in Core just before review; one approval per load. '
                     'Verify completed parents, then rebuild dependent stages without replaying accepted loads.'})
