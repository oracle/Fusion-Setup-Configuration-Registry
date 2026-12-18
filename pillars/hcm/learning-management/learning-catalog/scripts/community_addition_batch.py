"""Consolidate resolved Community additions within one task and Run Book.

Only private, in-memory preparation. Core captures the source and every selected
row is checked again by its existing owner before the one load approval.
"""
from copy import deepcopy
from pathlib import Path
import community_workbook_sessions as S
from community_parent_proposal import require


def seal(value):
    value.pop('sha256', None)
    return {**value, 'sha256': S.batch.digest(value)}


def select(prepared, batch_id, project):
    S.batch.intact(prepared)
    S._manifest(prepared['manifest'], project)
    require(prepared['status'] == 'prepared', 'Resolve all addition errors and dependencies first.')
    chosen = [b for b in prepared['batches'] if b['batch_id'] == batch_id]
    require(len(chosen) == 1, 'Select one consolidated addition batch.')
    return chosen[0]


def manager_expansion_disclosure(prepared, batch_id, project):
    """Describe only snapshot Managers included in this exact load preview."""
    selected = select(prepared, batch_id, project)
    row_ids = set(selected['row_ids'])
    no_ops = set(prepared['no_op_unit_ids'])
    included, groups = set(), []
    for expansion in prepared.get('manager_expansions', []):
        members = set(expansion['member_unit_ids'])
        loaded = members & row_ids
        if not loaded:
            continue
        included.update(loaded)
        groups.append({key: deepcopy(expansion[key]) for key in
                       ('unit_id', 'sources', 'group', 'community_number', 'participant_count')})
        groups[-1].update(manager_rows_in_this_load=len(loaded),
                          already_manager_count=len(members & no_ops),
                          manager_rows_in_other_loads=len(members - row_ids - no_ops))
    if not included:
        return None
    return {'mode': 'one_time_individual_expansion', 'manager_row_count': len(included),
            'groups': groups, 'automatic_group_sync': False, 'automatic_withdrawal': False,
            'creates_group_criterion': False,
            'summary': 'Add the selected current group participants as individual Managers once. '
                       'Later group changes will not add or remove Managers. Overlapping groups '
                       'share one Manager row per person and community.'}


def prepare(manifest, project, *, identities=None, factory=S.W.provider, inspect=S.M.inspect, group_inspect=None):
    """Combine compatible existing-parent Add rows; preserve excluded work explicitly."""
    expansions = []
    if any(u['kind'] == 'manager_group_expansion' for u in manifest['units']):
        expanded = S.expand_manager_groups(manifest, project, identities, factory, group_inspect)
        expansions = expanded['expansions']
        if expanded['errors'] or expanded['pending']:
            return seal({'status': 'blocked' if expanded['errors'] else 'awaiting_dependencies',
                'manifest': manifest, 'entries': {}, 'batches': [], 'no_op_unit_ids': [],
                'separate_unit_ids': [], 'manager_expansions': expansions,
                'pending': expanded['pending'], 'errors': expanded['errors'], 'automatic_retry': False})
        manifest = expanded['manifest']
    content = S.associations(manifest, project)
    members = S.memberships(manifest, project, identities, factory, inspect)
    entries, no_ops, separate = {}, [], []
    units = {u['unit_id']: u for u in manifest['units']}
    # Association proposals bind host/environment/runbook; membership proposals
    # retain the full project Run Book record. Verify both, then group by the
    # same authoritative project binding rather than comparing unlike shapes.
    bindings = {}
    def binding(task):
        if task not in bindings:
            reads = factory(project, {'task': task, 'kind': 'association'})
            bindings[task] = (S.R.A.binding(Path(project), reads), reads)
        return bindings[task]
    for b in content['plan']['batches']:
        bound, reads = binding(b['task'])
        require(b['binding'] == {k: getattr(reads, k) for k in ('host', 'environment', 'runbook_ref')},
                'Association target differs from this project.')
        for ref, values in zip(b['row_ids'], b['section']['rows']):
            entry = content['entries'][ref]
            entries[ref] = dict(kind='association', task=b['task'], parent=b['parent'],
                binding=bound, depends_on=b['depends_on'], component=b['section']['discriminator'],
                fields=dict(zip(b['section']['headers'], values)), source=b['sources'][ref],
                association=entry)
    for group in members['groups']:
        no_ops.extend(group['no_op_unit_ids'])
        for b in group['plan']['batches']:
            bound, _ = binding(b['task'])
            require(b['binding'] == bound, 'Membership target differs from this project.')
            for ref, values in zip(b['row_ids'], b['section']['rows']):
                row = units[ref]['request']['rows'][0]
                require(ref not in entries, 'Duplicate source reference.')
                entries[ref] = dict(kind='membership', task=group['task'], parent=group['number'],
                    binding=b['binding'], depends_on=[], component=b['section']['discriminator'],
                    fields=dict(zip(b['section']['headers'], values)), source=b['sources'][ref],
                    sources=deepcopy(units[ref]['sources']),
                    operation=group['intent']['operation'], person=row['person'], member_type=row['role'])
    for uid in content['separate_unit_ids']:
        unit = units[uid]
        if unit['kind'] == 'membership':
            continue
        if (unit['kind'] == 'association' and not unit.get('stage') and
                all(r['operation'] == 'add' and r['status'] == 'already_present'
                    for r in unit['proposal']['rows'])):
            no_ops.append(uid)
        else:
            separate.append(uid)
    groups = {}
    for ref, entry in entries.items():
        require(entry['fields'].get('RestAction') == 'POST', 'Only additions may be consolidated.')
        # Different parents/components may share a load. Never cross a task,
        # complete Run Book binding, dependency stage, or conflicting header shape.
        key = (entry['task'], S.batch.digest(entry['binding']), tuple(entry['depends_on']))
        groups.setdefault(key, []).append(ref)
    batches = []
    for refs in groups.values():
        chunks, current, shapes = [], [], {}
        for ref in refs:
            e = entries[ref]; shape = tuple(sorted(e['fields'])); component = e['component']
            if len(current) == S.batch.LIMIT or component in shapes and shapes[component] != shape:
                chunks.append(current); current, shapes = [], {}
            current.append(ref); shapes[component] = shape
        if current: chunks.append(current)
        for refs in chunks:
            sections, section_refs = [], []
            for component in dict.fromkeys(entries[r]['component'] for r in refs):
                selected = [r for r in refs if entries[r]['component'] == component]
                headers = sorted(entries[selected[0]]['fields'])
                sections.append({'discriminator': component, 'headers': headers,
                    'rows': [[entries[r]['fields'][h] for h in headers] for r in selected]})
                section_refs.append(selected)
            first = entries[refs[0]]
            batches.append({'batch_id': 'additions-'+str(len(batches)+1), 'task': first['task'],
                'binding': first['binding'], 'depends_on': first['depends_on'],
                'row_ids': [r for group in section_refs for r in group],
                'section_refs': section_refs, 'sections': sections, 'write_eligible': False})
    return seal({'status': members['status'], 'manifest': manifest, 'entries': entries,
        'manager_expansions': expansions,
        'batches': batches, 'no_op_unit_ids': no_ops, 'separate_unit_ids': separate,
        'pending': members['pending'], 'errors': members['errors'], 'automatic_retry': False})


def project_event(event, sections):
    result = deepcopy(event)
    result['nativeSources'] = []
    result['records'] = [{'source': 'core-captured-addition-subset', 'sections': deepcopy(sections)}]
    return result


def sections_for(entries, refs):
    first = entries[refs[0]]; headers = sorted(first['fields'])
    require(all(entries[r]['component'] == first['component'] and
                sorted(entries[r]['fields']) == headers for r in refs), 'Incompatible component fields.')
    return [{'discriminator': first['component'], 'headers': headers,
             'rows': [[entries[r]['fields'][h] for h in headers] for r in refs]}]


def evaluate(event, *, prepared, batch_id, project, factory=S.W.provider,
             membership_evaluator=S.R.membership, return_binding=False):
    selected = select(prepared, batch_id, project)
    # Compare the entire captured source first; projecting a subset must never
    # hide an extra row, component, reordered identity or changed value.
    S.R.S.compare(event, selected['task'], [(s['discriminator'],
        [dict(zip(s['headers'], row)) for row in s['rows']]) for s in selected['sections']])
    entries = prepared['entries']; results, refs, groups, bindings = [], [], {}, []
    for ref in selected['row_ids']:
        entry = entries[ref]
        if entry['kind'] == 'membership':
            groups.setdefault((entry['parent'], entry['operation'], tuple(sorted(entry['fields']))), []).append(ref)
            continue
        # Reuse dependency and association validation, with exactly one captured row.
        sub = {'batch_id': 'one', 'task': selected['task'], 'row_ids': [ref]}
        plan = seal({'batches': [sub]})
        original = {'manifest': prepared['manifest'], 'entries': {ref: entry['association']}, 'plan': plan}
        result = S.evaluate_associations(project_event(event, sections_for(entries, [ref])),
            original, 'one', project, factory, refresh_observation=True)
        results.append(result); refs.append(ref)
    for (number, operation, _), selected_refs in groups.items():
        rows = [entries[r] for r in selected_refs]
        result = membership_evaluator(project_event(event, sections_for(entries, selected_refs)),
            project=project, task=selected['task'], number=number, names=[r['person'] for r in rows],
            member_type='manager' if operation == 'add_manager' else [r['member_type'] for r in rows],
            operation=operation, return_binding=True)
        binding = result['membership_binding']
        require(binding['binding'] == selected['binding'], 'Mixed project/Run Book binding.')
        bindings.append({**binding, 'source_refs': selected_refs})
        results.append(result); refs.append(','.join(selected_refs))
    result = S.batch.combine(results, refs)
    result.update(row_ids=selected['row_ids'], row_count=len(selected['row_ids']))
    if return_binding:
        result['membership_binding'] = {'task': selected['task'], 'binding': selected['binding'],
            'memberships': bindings, 'plan_sha256': prepared['sha256'], 'batch_id': batch_id}
    return result


def content_cases(prepared, batch_id, project):
    """Read-only identity/baseline cases for accepted-load recovery; no DAT or payload."""
    selected = select(prepared, batch_id, project); output = []
    for ref in selected['row_ids']:
        entry = prepared['entries'][ref]
        if entry['kind'] != 'association': continue
        original = entry['association']
        row = next(r for r in original['proposal']['rows'] if r['row_id'] == original['row_id'])
        target = {k: row['target'][k] for k in S.R.A.A.IDENTITY if k in row['target']}
        from community_learning_target import catalog_identity
        target = catalog_identity(row['request_row']['target_task'], target)
        output.append({'case': ref, 'task': selected['task'], 'target_task': row['request_row']['target_task'],
            'parent': {k: row['parent'][k] for k in S.R.A.A.IDENTITY if k in row['parent']},
            'target': target,
            'retained': row['retained_associations'],
            **({'target_retained': deepcopy(row['target_retained'])} if 'target_retained' in row else {})})
    return output


def verify_content(cases, project, binding):
    """Independent link and preserved-state checks through the declared owner reads."""
    outcomes = []
    for case in cases:
        try:
            reads = S.R.A.V.Reads(Path(project), case)
            require(S.R.A.binding(Path(project), reads) == binding, 'Content readback binding changed.')
            S.R.A.V.validate_case(case)
            parent = reads.parent(case); target = reads.target(case); rows = reads.associations(parent)
            matches = [r for r in rows if all(str(r.get(k)) == str(case['target'][k])
                       for k in ('learningItemId', 'learningItemNumber'))]
            related = [r for r in rows if any(str(r.get(k)) == str(case['target'][k])
                       for k in ('learningItemId', 'learningItemNumber'))]
            checks = {'parent_preserved': bool(parent), 'target_preserved': bool(target),
                'association_effect': len(matches) == len(related) == 1,
                'unrelated_links_preserved': all(any(S.R.A.V.matches(r, old) for r in rows)
                                                for old in case['retained'])}
            if 'target_retained' in case:
                current = S.R.A.V.community_children(reads, target)
                checks['child_content_preserved'] = all(any(S.R.A.V.matches(r, old) for r in current)
                                                        for old in case['target_retained'])
            outcomes.append({'row_id': case['case'], 'status': 'state_verified' if all(checks.values())
                             else 'failed_verification', 'checks': checks})
        except Exception as exc:
            outcomes.append({'row_id': case['case'], 'status': 'pending_verification',
                'error_type': type(exc).__name__, 'failure_class': getattr(exc, 'failure_class', 'transport/environment')})
    return {'status': 'verified' if all(r['status'] == 'state_verified' for r in outcomes)
            else 'pending_verification', 'rows': outcomes, 'automatic_retry': False}
