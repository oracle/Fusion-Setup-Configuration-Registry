"""In-memory workbook child batches for existing Core sessions. Never submits.

The resolved manifest remains private. A batch is source preparation, not an
approval. Core captures it and the owning evaluator revalidates every row.
"""
from copy import deepcopy
from pathlib import Path
import community_workbook as X
import community_workbook_workflow as W
import community_relationship_session as R
import community_membership_live as M
import community_parent_completion as completion
import catalog_parent_batch as batch


def _manifest(manifest, project):
    X.intact(manifest)
    X.require(manifest.get('status') == 'resolved' and not manifest.get('errors')
              and manifest['project'] == str(Path(project).resolve()),
              'Resolve the complete workbook in this project before preparing child batches.')


def group_intent(unit, project):
    """Preserve explicit selectors; resolve only generic consultant group inputs."""
    intent = deepcopy(unit['request']['intent'])
    modes = [source.get('group_reference_mode') for source in unit['sources']]
    X.require(all(mode in (None, 'name_or_number') for mode in modes), 'Unknown User Group reference mode.')
    if any(mode is not None for mode in modes):
        X.require(all(mode == 'name_or_number' for mode in modes), 'Conflicting User Group source selectors.')
        import community_group_membership_live as G
        intent['group'] = G.resolve_reference(project, unit['task'], intent['group']['value'])
    return intent


def _plan(descriptors):
    groups = {}
    for row in descriptors:
        key = (row['task'], row['parent'], row['operation'], row['component'],
               X.digest(row['binding']), tuple(sorted(row['fields'])), tuple(row['depends_on']))
        groups.setdefault(key, []).append(row)
    batches = []
    for rows in groups.values():
        for offset in range(0, len(rows), batch.LIMIT):
            selected = rows[offset:offset+batch.LIMIT]; first = selected[0]
            headers = sorted(first['fields'])
            batches.append({'batch_id': 'child-'+str(len(batches)+1),
                'task': first['task'], 'parent': first['parent'], 'operation': first['operation'],
                'binding': first['binding'], 'depends_on': first['depends_on'],
                'row_ids': [r['ref'] for r in selected],
                'sources': {r['ref']: r['source'] for r in selected},
                'section': {'discriminator': first['component'], 'headers': headers,
                            'rows': [[r['fields'][h] for h in headers] for r in selected]},
                'write_eligible': False})
    value = {'batches': batches, 'automatic_retry': False}
    return {**value, 'sha256': batch.digest(value)}


def bind_dependencies(manifest, project, identities, factory=W.provider):
    """Resolve dependent links only after their parent records are verified."""
    _manifest(manifest, project)
    from community_hierarchy_session import graph
    graph(manifest)
    result = deepcopy(manifest)
    units = {u['unit_id']: u for u in result['units']}
    for unit in result['units']:
        if unit['kind'] not in ('dependent_association', 'dependent_content'): continue
        if not all(dep in identities for dep in unit['depends_on']):
            unit['status'] = 'awaiting_parent_identity'; continue
        selected = []
        for dep in unit['depends_on']:
            parent = units[dep]; reads = factory(project, parent)
            row = parent['proposal']['parent'] if parent['kind'] == 'combined' else parent['proposal']['rows'][0]
            verified = completion.verify(row, identities[dep], reads)
            X.require(verified['status'] == 'business_state_verified', 'Verify every dependent Community before adding its links.')
            selected.append(identities[dep]['number'])
        if unit['kind'] == 'dependent_content':
            reads = factory(project, unit)
            X.require(not unit.get('stage_binding') or unit['stage_binding'] == W.W.binding(Path(project).resolve(), reads),
                      'Dependent content environment or Run Book changed.')
            target = W.exact(reads, unit['request']['target_task'], unit['request']['target'])
            W.check_content_title(unit['sources'][0], target)
            W.retain_target_identity(unit, target)
            X.require(not unit.get('target_pin') or unit['target_pin'] == {
                k: str(target[k]) for k in ('learningItemId', 'learningItemNumber')},
                'Dependent learning item identity changed.')
            child_number = target['learningItemNumber']
        else:
            child_number = selected[1]
        child_row = {**unit['request'], 'target': {'number': child_number}}
        if unit['kind'] == 'dependent_content': child_row['add_by'] = 'number'
        request = {'task': unit['task'], 'parent': {'number': selected[0]},
                   'rows': [child_row]}
        reads = factory(project, unit)
        proposal = W.A.resolve(request, reads)
        X.require(all(r['status'] in ('ready_for_preparation', 'already_present') for r in proposal['rows']),
                  'Dependent Community association could not be resolved.')
        unit.update(kind='association', status='resolved', request=request, proposal=proposal, depends_on=[],
                    verified_dependency_ids=list(unit['depends_on']))
    return W.seal(result)


def associations(manifest, project):
    _manifest(manifest, project)
    rows, entries, excluded = [], {}, []
    for unit in manifest['units']:
        # Feature/removal and combined creation retain their existing routes.
        if unit['kind'] != 'association' or unit.get('stage'):
            excluded.append(unit['unit_id']); continue
        proposal = unit['proposal']
        for i, row in enumerate(proposal['rows']):
            if row['operation'] != 'add' or row['status'] != 'ready_for_preparation':
                excluded.append(unit['unit_id']); continue
            X.require(row['capability']['route'] == 'data_loader', 'Only Data Loader additions may be batched.')
            ref = unit['unit_id']+':'+row['row_id']
            X.require(ref not in entries, 'Duplicate association reference.')
            entries[ref] = {'proposal': proposal, 'row_id': row['row_id'], 'unit_id': unit['unit_id']}
            rows.append({'ref': ref, 'task': unit['task'], 'parent': row['parent']['learningItemNumber'],
                'operation': 'add', 'component': R.A.C.CHILD, 'fields': R.A.C.loader_values(row),
                'binding': row['binding'], 'depends_on': unit['depends_on'], 'source': unit['sources'][i]})
    return {'plan': _plan(rows), 'entries': entries, 'separate_unit_ids': sorted(set(excluded)),
            'manifest': manifest, 'write_eligible': False}


def evaluate_associations(event, prepared, batch_id, project, factory=W.provider, *, refresh_observation=False):
    """Check dependency readback and every captured row using the original validator."""
    manifest = prepared['manifest']; _manifest(manifest, project)
    batch.intact(prepared['plan'])
    selected = [b for b in prepared['plan']['batches'] if b['batch_id'] == batch_id]
    X.require(len(selected) == 1, 'Select one planned child batch.')
    selected = selected[0]; units = {u['unit_id']: u for u in manifest['units']}
    results = []
    for event_row, ref in zip(batch.row_events(event, len(selected['row_ids'])), selected['row_ids']):
        entry = prepared['entries'][ref]; unit = units[entry['unit_id']]
        X.require(unit['proposal'] == entry['proposal'] and unit['task'] == selected['task'], 'Association source changed.')
        for dep in unit['depends_on']:
            parent = units[dep]; row = parent['proposal']['rows'][0]
            identity = row['parent_identity']
            observed = W.P.verify(row, {'id': str(identity['learningItemId']), 'number': identity['learningItemNumber']}, factory(project, parent))
            X.require(observed['status'] == 'business_state_verified', 'Verify the parent update before child additions.')
        reads = factory(project, unit)
        results.append(R.association(event_row, proposal=entry['proposal'], row_id=entry['row_id'],
                                     provider=reads, refresh_observation=refresh_observation))
    return batch.combine(results, selected['row_ids'])


def verify_associations(prepared, batch_id, project, factory=W.provider):
    """Independent row results; no aggregate load count implies association success."""
    _manifest(prepared['manifest'], project); batch.intact(prepared['plan'])
    selected = [b for b in prepared['plan']['batches'] if b['batch_id'] == batch_id]
    X.require(len(selected) == 1, 'Select one child batch.')
    units = {u['unit_id']: u for u in prepared['manifest']['units']}
    def verify(ref):
        entry = prepared['entries'][ref]; unit = units[entry['unit_id']]
        X.require(unit['proposal'] == entry['proposal'] and unit['task'] == selected[0]['task'], 'Association source changed.')
        row = next(r for r in entry['proposal']['rows'] if r['row_id'] == entry['row_id'])
        reads = factory(project, unit)
        preview = R.A.sealed({'task': unit['task'], 'row': row, 'request': entry['proposal']['request'], 'approval_instance': None, 'runbook': R.A.binding(Path(project).resolve(), reads)})
        return R.A.verify(preview, project, reads, reconcile_attempt=False)
    return batch.observe(selected[0]['row_ids'], verify)


def expand_manager_groups(manifest, project, identities=None, factory=W.provider, group_inspect=None):
    """Freeze current participants as individual Manager intent, never a criterion.

    The snapshot and generated manifest are private preparation evidence. Core
    approval covers exact captured people, not future group membership changes.
    """
    import community_group_membership_live as G
    _manifest(manifest, project)
    group_inspect = group_inspect or G.inspect
    identities = identities or {}
    result = deepcopy(manifest)
    units = {u['unit_id']: u for u in manifest['units']}
    result['units'] = [deepcopy(u) for u in manifest['units'] if u['kind'] != 'manager_group_expansion']
    summaries, pending, errors, seen = [], [], [], {}
    for unit in manifest['units']:
        if unit['kind'] != 'manager_group_expansion':
            continue
        try:
            intent = deepcopy(unit['request']['intent'])
            X.require(intent.get('mode') == 'one_time_individual_expansion' and intent['role'] == 'Manager'
                      and intent['evaluation'] == 'Once' and intent['withdraw'] == '',
                      'Manager group expansion is one-time only, without automatic withdrawal.')
            reads = factory(project, unit)
            if unit['depends_on']:
                X.require(len(unit['depends_on']) == 1, 'Manager expansion requires one parent dependency.')
                dep = units[unit['depends_on'][0]]
                row = dep['proposal']['parent'] if dep['kind'] == 'combined' else dep['proposal']['rows'][0]
                old = row.get('parent_identity')
                identity = ({'id': str(old['learningItemId']), 'number': old['learningItemNumber']}
                            if old else identities.get(dep['unit_id']))
                if identity is None:
                    pending.append({'unit_id': unit['unit_id'], 'status': 'awaiting_parent_identity'})
                    continue
                checked = completion.verify(row, identity, reads)
                X.require(checked['status'] == 'business_state_verified', 'Verify parent before Manager expansion.')
                number = identity['number']
            else:
                number = W.exact(reads, unit['task'], unit['request']['parent'])['learningItemNumber']
            intent = group_intent(unit, project)
            snapshot = group_inspect(project, unit['task'], intent['group'])
            X.require(snapshot.get('complete') is True and snapshot.get('task') == unit['task']
                      and snapshot.get('binding') == M.W.binding(Path(project).resolve(), reads),
                      'Use a complete group snapshot in this project, task and environment.')
            X.require(snapshot.get('snapshot_fingerprint') == G.fingerprint({k: v for k, v in snapshot.items()
                      if k not in ('snapshot_fingerprint', 'task', 'binding', 'environment')}),
                      'Group snapshot changed.')
            field = 'title' if intent['group']['kind'] == 'name' else 'learningOrganizationNumber'
            X.require(snapshot['group'].get(field) == intent['group']['value'], 'Group selection changed.')
            people = snapshot['participant_ids']
            X.require(len(people) == len(set(people)) and all(G.identifier(p) == p for p in people),
                      'Invalid or repeated participant identity.')
            member_unit_ids = []
            for person in people:
                key = (unit['task'], number, person)
                if key in seen:
                    seen[key]['sources'].extend(deepcopy(unit['sources']))
                    member_unit_ids.append(seen[key]['unit_id'])
                    continue
                generated = {'unit_id': 'manager-'+X.digest(list(key))[:24], 'kind': 'membership',
                    'task': unit['task'], 'status': 'awaiting_membership_resolution', 'depends_on': [],
                    'sources': deepcopy(unit['sources']), 'request': {'parent': {'number': number},
                    'rows': [{'row_id': 'manager-'+person, 'person': {'kind': 'person_id', 'value': person},
                              'role': 'manager'}]}}
                seen[key] = generated
                result['units'].append(generated)
                member_unit_ids.append(generated['unit_id'])
            summaries.append({'unit_id': unit['unit_id'], 'sources': deepcopy(unit['sources']),
                'task': unit['task'], 'community_number': number, 'group': deepcopy(intent['group']),
                'member_unit_ids': member_unit_ids,
                'participant_count': len(people), 'snapshot_fingerprint': snapshot['snapshot_fingerprint'],
                'mode': 'one_time_individual_expansion', 'automatic_group_sync': False,
                'status': 'expanded' if people else 'empty_group_no_op'})
        except ValueError as exc:
            errors.append({'unit_id': unit['unit_id'], 'sources': unit['sources'], 'message': str(exc)})
    return {'manifest': W.seal(result), 'expansions': summaries, 'pending': pending, 'errors': errors}


def memberships(manifest, project, identities=None, factory=W.provider, inspect=M.inspect, group_inspect=None):
    """Prepare individual additions and their runner intents; defer new-parent dependencies.

    identities must come from the accepted parent load's normal reconciliation.
    Parent field/creator-manager readback is performed again before child intake.
    Returned DATs and person selectors stay in memory/private storage only.
    """
    _manifest(manifest, project)
    expanded = expand_manager_groups(manifest, project, identities, factory, group_inspect)
    if expanded['errors'] or expanded['pending']:
        return {'status': 'blocked' if expanded['errors'] else 'awaiting_dependencies', 'groups': [],
                'pending': expanded['pending'], 'errors': expanded['errors'],
                'manager_expansions': expanded['expansions'], 'write_eligible': False}
    manifest = expanded['manifest']
    units = {u['unit_id']: u for u in manifest['units']}
    groups, pending, errors = {}, [], []
    identities = identities or {}
    for unit in manifest['units']:
        if unit['kind'] != 'membership': continue
        try:
            reads = factory(project, unit)
            if unit['depends_on']:
                dep = units[unit['depends_on'][0]]
                row = dep['proposal']['parent'] if dep['kind'] == 'combined' else dep['proposal']['rows'][0]
                old = row.get('parent_identity')
                identity = ({'id': str(old['learningItemId']), 'number': old['learningItemNumber']}
                            if old else identities.get(dep['unit_id']))
                if identity is None:
                    pending.append({'unit_id': unit['unit_id'], 'dependency': dep['unit_id'], 'status': 'awaiting_parent_identity'})
                    continue
                checked = completion.verify(row, identity, reads)
                parent = {'learningItemNumber': identity['number']}
                X.require(checked['status'] == 'business_state_verified', 'Verify parent fields and creator-manager before memberships.')
            else:
                parent = W.exact(reads, unit['task'], unit['request']['parent'])
            number = parent['learningItemNumber']; row = unit['request']['rows'][0]
            operation = 'add_manager' if row['role'] == 'manager' else 'add_member'
            groups.setdefault((unit['task'], number, operation), []).append(unit)
        except ValueError as exc:
            errors.append({'unit_id': unit['unit_id'], 'sources': unit['sources'], 'message': str(exc)})
    output, seen = [], set()
    for (task, number, operation), selected in groups.items():
        for offset in range(0, len(selected), batch.LIMIT):
            members = selected[offset:offset+batch.LIMIT]
            people = [u['request']['rows'][0]['person'] for u in members]
            roles = [u['request']['rows'][0]['role'] for u in members]
            types = 'manager' if operation == 'add_manager' else roles
            try:
                reads, observed = inspect(project, task, number, people, types, operation)
                X.require(len(observed['rows']) == len(members), 'Membership observation lost source rows.')
                ready, no_ops, descriptors = [], [], []
                for unit, row in zip(members, observed['rows']):
                    key = (task, number, operation, row['person_id'])
                    X.require(key not in seen, 'Duplicate resolved person in this membership request; consolidate rows.')
                    seen.add(key)
                    if row['status'] == 'no_op':
                        no_ops.append(unit['unit_id']); continue
                    X.require(row['status'] == 'candidate', 'Membership row is not ready.')
                    component, fields = M.P.mapped_values(row, {'parent': {'number': number}}, observed['mapping'])
                    ready.append(unit)
                    descriptors.append({'ref': unit['unit_id'], 'source': unit['sources'][0], 'task': task,
                        'parent': number, 'operation': operation, 'component': component,
                        'binding': observed['binding'], 'depends_on': [], 'fields': fields})
                intent = ({'operation': operation, 'people': [u['request']['rows'][0]['person'] for u in ready]}
                    if operation == 'add_manager' else {'operation': operation, 'members': [
                        {'person': u['request']['rows'][0]['person'], 'member_type': u['request']['rows'][0]['role']} for u in ready]})
                output.append({'task': task, 'number': number, 'intent': intent, 'plan': _plan(descriptors),
                    'no_op_unit_ids': no_ops, 'write_eligible': False})
            except ValueError as exc:
                errors.append({'unit_ids': [u['unit_id'] for u in members], 'message': str(exc)})
    return {'status': 'blocked' if errors else 'awaiting_dependencies' if pending else 'prepared',
            'groups': output, 'pending': pending, 'errors': errors, 'write_eligible': False,
            'manager_expansions': expanded['expansions'],
            'next_step': 'Core capture and membership runner validation, preview, combined approval and conditional Expansion.'}


def group_memberships(manifest, project, identities=None, factory=W.provider,
                      prepare=None, *, qualify_once_default=False):
    """Separate group sessions; preserve source rows and verified dependencies.

    Evaluation/withdrawal choices come from business input. The explicit Once
    qualification switch is a host choice, never a workbook cell or approval.
    """
    import community_group_membership_live as G
    _manifest(manifest, project)
    prepare = prepare or G.prepare_membership
    units = {u['unit_id']: u for u in manifest['units']}
    identities = identities or {}
    output, pending, errors, seen = [], [], [], set()
    for unit in manifest['units']:
        if unit['kind'] != 'group_membership': continue
        try:
            reads = factory(project, unit)
            if unit['depends_on']:
                X.require(len(unit['depends_on']) == 1, 'A group addition requires one parent dependency.')
                dep = units[unit['depends_on'][0]]
                row = dep['proposal']['parent'] if dep['kind'] == 'combined' else dep['proposal']['rows'][0]
                old = row.get('parent_identity')
                identity = ({'id': str(old['learningItemId']), 'number': old['learningItemNumber']}
                            if old else identities.get(dep['unit_id']))
                if identity is None:
                    pending.append({'unit_id': unit['unit_id'], 'dependency': dep['unit_id'],
                                    'status': 'awaiting_parent_identity'})
                    continue
                checked = completion.verify(row, identity, reads)
                X.require(checked['status'] == 'business_state_verified',
                          'Verify the parent before preparing its group membership.')
                number = identity['number']
            else:
                number = W.exact(reads, unit['task'], unit['request']['parent'])['learningItemNumber']
            intent = group_intent(unit, project)
            _, prepared = prepare(project, unit['task'], number, intent,
                                  qualify_once_default=qualify_once_default)
            key = (unit['task'], number, prepared['group']['group_id'], prepared['intent']['role'])
            X.require(key not in seen, 'Duplicate resolved User Group criterion; consolidate the rows.')
            seen.add(key)
            X.require(prepared['status'] in ('ready_for_session_validation', 'no_op'),
                      'Reconcile the existing pending group criterion before another load.')
            output.append({'unit_id': unit['unit_id'], 'sources': deepcopy(unit['sources']),
                'task': unit['task'], 'number': number, 'status': prepared['status'],
                'prepared': prepared, 'section': prepared['section'],
                'intent': {'intent': prepared['intent'], 'qualify_once_default': qualify_once_default},
                'write_eligible': False})
        except ValueError as exc:
            errors.append({'unit_id': unit['unit_id'], 'sources': unit['sources'], 'message': str(exc)})
    return {'status': 'blocked' if errors else 'awaiting_dependencies' if pending else 'prepared',
            'groups': output, 'pending': pending, 'errors': errors, 'write_eligible': False,
            'next_step': 'Separate --group-membership Core sessions; verify each criterion and expanded roles.'}
