"""Optional workbook plan/resolve/prepare bridge. No submission or approval command."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import re

import community_workbook as X
import community_parent_workflow as P
import community_parent_operations as O
import community_association_operations as A
import community_association_workflow as W
import community_combined_create_contract as C
import community_combined_create_resolver as R
import community_combined_create_workflow as B
import community_workbook_storage as S
import community_parent_reconciliation as Q
import community_target_search as target_search
import community_learning_target as targets


def provider(project, unit):
    return R.Provider(project, unit['task']) if unit['kind'] == 'combined' else A.Provider(project, unit['task'])


def seal(value):
    value.pop('fingerprint', None)
    value['fingerprint'] = X.digest(value)
    return value


def initialize(plan):
    X.intact(plan)
    X.require(plan['status'] == 'planned', 'Correct all workbook errors before initialization.')
    from community_hierarchy_session import graph
    graph(plan)
    value = deepcopy(plan)
    for unit in value['units']:
        if unit['kind'] == 'combined':
            pending = any('title' in row['target'] or row['target_task'] == 'discover-learning-item'
                          for row in unit['request']['rows'])
            unit['request'] = C.initialize(unit['request'], defer_target_resolution=pending)
    value['status'] = 'initialized'
    return seal(value)


def learning_candidates(provider, task, selector):
    """Use advertised exact searches; retain bounded pagination and ambiguity checks."""
    X.require(set(selector) in ({'title'}, {'number'}), 'Select one learning item title or number.')
    value = next(iter(selector.values()))
    X.require(isinstance(value, str) and value.strip() and all(ord(c) >= 32 for c in value),
              'Supply a nonempty learning item title or number.')
    if task == 'manage-self-paced-learning' and 'title' in selector:
        return target_search.self_paced_candidates(provider, value)
    resource = A.V.TARGETS[task][0]
    root = f'/hcmRestApi/resources/{O.R.VERSION}/{resource}'
    metadata = O.R.resource(provider.get(root + '/describe'), resource)
    field = 'learningItemTitle' if 'title' in selector else 'learningItemNumber'
    collection = metadata.get('collection', {})
    finders = [f for f in collection.get('finders', []) if f.get('name') == 'findByLearningItemNumber'
               and any(a.get('name') == 'learningItemNumber' for a in f.get('attributes', []))]
    attrs = [a for a in metadata.get('attributes', []) if a.get('name') == field]
    query = None
    if field == 'learningItemNumber' and len(finders) == 1:
        # Finder parameters use their own delimiter syntax, not ADF q literals.
        X.require(re.fullmatch(r'[A-Za-z0-9_-]+', value), 'Supply a supported exact learning item number.')
        query = {'finder': 'findByLearningItemNumber;learningItemNumber=' + value}
    elif (len(attrs) == 1 and attrs[0].get('queryable') is True
          and any(a.get('method') == 'GET' for a in collection.get('actions', []))):
        query = {'q': field + '=' + O.quote(value)}
    # Older metadata may not advertise a search. Preserve the existing complete
    # collection route in that case; incomplete reads never establish absence.
    rows = provider.pages(root, query)
    if query:
        X.require(all(r.get(field) == value for r in rows), 'Catalog search did not honor exact selection.')
    return [r for r in rows if r.get(field) == value]


def exact(provider, task, selector):
    """Authorized exact candidate search, then ordinary owner identity/eligibility resolution."""
    if task == 'discover-learning-item':
        matches = []
        for owner in ('manage-courses', 'manage-self-paced-learning', 'manage-learning-paths'):
            A.V.authorize(provider, owner, next(iter(selector.values())))
            matches.extend((owner, r) for r in learning_candidates(provider, owner, selector))
        X.require(len(matches) == 1 and matches[0][1].get('learningItemNumber'),
                  'Learning item must resolve exactly once across supported owners; specify its type/number to disambiguate.')
        owner, item = matches[0]
        target = provider.find_target({'target_task': owner, 'target': {'number': item['learningItemNumber']}})
        field = 'learningItemTitle' if 'title' in selector else 'learningItemNumber'
        X.require(target.get(field) == next(iter(selector.values())), 'Learning identity changed during resolution.')
        return {**target, '_target_task': owner}
    A.V.authorize(provider, task, next(iter(selector.values())))
    if task == 'self-service-community':
        if 'title' not in selector:
            return provider.find_target({'target_task': task, 'target': selector})
        rows = provider.pages(O.R.ROOT, {'q': 'learningItemTitle=' + O.quote(selector['title'])
            + ' AND learningItemSubType=' + O.quote(targets.COMMUNITY_SUBTYPES[task])})
        X.require(len(rows) == 1 and rows[0].get('learningItemTitle') == selector['title']
                  and rows[0].get('learningItemSubType') == targets.COMMUNITY_SUBTYPES[task]
                  and rows[0].get('learningItemNumber'),
                  'Self-service Community title must resolve exactly once; use its number when names repeat.')
        item = provider.find_target({'target_task': task, 'target': {'number': rows[0]['learningItemNumber']}})
        X.require(item.get('learningItemTitle') == selector['title']
                  and str(item.get('learningItemId')) == str(rows[0].get('learningItemId')),
                  'Self-service Community identity changed during resolution.')
        return item
    if task in X.TASKS.values():
        item = O.find(provider, selector, task=task)
        if task in targets.COMMUNITIES and task != provider.task:
            # O.find already follows the exact returned owner item link.
            # Validate that read without another identical collection/item pair.
            targets.validate_owner(task, item)
            X.require(item.get('learningItemStatus') == 'ORA_ACTIVE', 'Target must be Active.')
        return item
    if 'title' not in selector:
        return provider.find_target({'target_task': task, 'target': selector})
    X.require(task in A.V.TARGETS, 'Unsupported learning owner.')
    candidates = learning_candidates(provider, task, selector)
    X.require(len(candidates) == 1 and candidates[0].get('learningItemNumber'),
              'Learning item name must have exactly one match; use its number when names repeat.')
    item = provider.find_target({'target_task': task, 'target': {'number': candidates[0]['learningItemNumber']}})
    X.require(item.get('learningItemTitle') == selector['title'], 'Learning item name changed during resolution.')
    return item


def check_content_title(source, target):
    if source.get('expected_content_title'):
        X.require(target.get('learningItemTitle') == source['expected_content_title'],
                  'The supplied learning item number and title do not identify the same item.')


def retain_target_identity(container, target):
    """Keep the owner format/title across stages; old two-key pins remain readable."""
    identity = {k: target.get(k) for k in (*A.IDENTITY, 'learningItemTitle')}
    X.require(not container.get('target_identity') or container['target_identity'] == identity,
              'Target identity, title or format changed; resolve the remaining request again.')
    container['target_identity'] = deepcopy(identity)


def resolve(plan, project, factory=provider):
    X.intact(plan)
    X.require(plan['status'] == 'initialized', 'Initialize and persist the plan once before live resolution.')
    result = deepcopy(plan); result['units'] = []
    errors, identities, mutations, updates = [], {}, set(), {}
    for source in plan['units']:
        unit = deepcopy(source)
        try:
            if unit['kind'] == 'dependent_content':
                # Validate the complete workbook before creating its parents.
                # Binding later rechecks this exact identity and eligibility.
                reads = factory(project, unit)
                target = exact(reads, unit['request']['target_task'], unit['request']['target'])
                check_content_title(unit['sources'][0], target)
                pin = {k: str(target[k]) for k in ('learningItemId', 'learningItemNumber')}
                key = ('dependent_content', tuple(unit['depends_on']), pin['learningItemId'])
                X.require(key not in mutations, 'Duplicate resolved dependent learning item; consolidate its rows.')
                mutations.add(key)
                X.require(not unit.get('target_pin') or unit['target_pin'] == pin,
                          'Dependent learning item identity changed.')
                unit['target_pin'] = pin
                retain_target_identity(unit, target)
                unit['request']['target'] = {'number': pin['learningItemNumber']}
                unit['stage_binding'] = W.binding(Path(project).resolve(), reads)
            if unit['kind'] in ('membership', 'group_membership', 'manager_group_expansion', 'dependent_association', 'dependent_content'):
                unit['status'] = ('awaiting_group_resolution' if unit['kind'] in ('group_membership', 'manager_group_expansion') else
                                  'awaiting_membership_resolution' if unit['kind'] == 'membership' else 'awaiting_parent_identity')
                result['units'].append(unit)
                continue
            reads = factory(project, unit)
            request = unit['request']
            if unit.get('stage_binding'):
                X.require(unit['stage_binding'] == W.binding(Path(project).resolve(), reads),
                          'Staged target environment or Run Book changed.')
            if unit.get('pending_children'):
                unit['stage_binding'] = W.binding(Path(project).resolve(), reads)
                child_ids = set()
                for child in unit['pending_children']:
                    target = exact(reads, child['row']['target_task'], child['row']['target'])
                    check_content_title(child['source'], target)
                    child['row']['target_task'] = target.pop('_target_task', child['row']['target_task'])
                    pin = {k: str(target[k]) for k in ('learningItemId', 'learningItemNumber')}
                    X.require(pin['learningItemId'] not in child_ids, 'Duplicate resolved pending child.')
                    X.require(not child.get('target_pin') or child['target_pin'] == pin, 'Pending child identity changed.')
                    child_ids.add(pin['learningItemId']); child['target_pin'] = pin
                    retain_target_identity(child, target)
                    child['row']['target'] = {'number': pin['learningItemNumber']}

            if unit['kind'] == 'parent':
                row = request['rows'][0]
                if row['operation'] == 'update':
                    item = exact(reads, unit['task'], row['selector'])
                    key = ('parent', str(item['learningItemId']))
                    X.require(key not in mutations, 'Multiple rows resolve to the same update parent.')
                    mutations.add(key); identities[unit['unit_id']] = {'number': item['learningItemNumber']}
                    updates[str(item['learningItemId'])] = unit['unit_id']
                    row['selector'] = identities[unit['unit_id']]
                proposal = P.resolve(request, reads)
                states = [r['status'] for r in proposal['rows']]
                ready = all(s in ('ready_for_preparation', 'no_op') for s in states)
                if ready and unit.get('stage') == 'create_parent':
                    unit['readback_baseline'] = Q.capture_baseline(proposal['rows'][0], factory(project, unit))
            else:
                if unit['kind'] == 'association':
                    if unit['depends_on']:
                        X.require(unit['depends_on'][0] in identities, 'Parent update has not resolved.')
                        request['parent'] = identities[unit['depends_on'][0]]
                    item = exact(reads, unit['task'], request['parent'])
                    request['parent'] = {'number': item['learningItemNumber']}
                    parent_id = str(item['learningItemId'])
                    X.require(not unit.get('parent_pin') or unit['parent_pin'] == {
                        k: str(item[k]) for k in ('learningItemId', 'learningItemNumber')}, 'Staged parent identity changed.')
                    if parent_id in updates:
                        unit['depends_on'] = [updates[parent_id]]
                else:
                    parent_id = unit['unit_id']
                targets = set()
                for index, row in enumerate(request['rows']):
                    target = exact(reads, row['target_task'], row['target'])
                    check_content_title(unit['sources'][index + (1 if unit['kind'] == 'combined' else 0)], target)
                    X.require(not unit.get('target_pin') or unit['target_pin'] == {
                        k: str(target[k]) for k in ('learningItemId', 'learningItemNumber')}, 'Staged child identity changed.')
                    if unit.get('target_pin'):
                        retain_target_identity(unit, target)
                    row['target_task'] = target.pop('_target_task', row['target_task'])
                    key = (parent_id, str(target['learningItemId']))
                    X.require(key not in mutations and key not in targets, 'Duplicate or conflicting resolved association.')
                    targets.add(key); mutations.add(key)
                    row['target'] = {'number': target['learningItemNumber']}
                # Use a fresh read budget for the complete owning resolver.
                reads = factory(project, unit)
                proposal = R.resolve(request, reads) if unit['kind'] == 'combined' else A.resolve(request, reads)
                ready = proposal['status'] == 'ready_for_preparation' if unit['kind'] == 'combined' else all(r['status'] in ('ready_for_preparation', 'already_present', 'already_absent', 'no_op') for r in proposal['rows'])
                if unit['kind'] == 'association':
                    X.require(all(r.get('capability', {}).get('route') == 'data_loader' for r in proposal['rows'] if r['status'] == 'ready_for_preparation'), 'Workbook association requests require the Data Loader route.')
            unit.update(proposal=proposal, status='resolved' if ready else 'blocked')
            X.require(ready, 'Owning workflow blocked this unit; inspect its proposal and correct the workbook or prerequisite.')
        except (ValueError, O.R.ResolutionError) as exc:
            unit['status'] = 'blocked'
            # Only intake-controlled messages are copied into the summary.
            errors.append({'unit_id': unit['unit_id'], 'sources': unit['sources'],
                           'failure_class': getattr(exc, 'failure_class', 'input_validation'),
                           'message': str(exc) if isinstance(exc, X.IntakeError) else 'Owning workflow could not resolve this unit; inspect its diagnostics.'})
        result['units'].append(unit)
    result.update(status='blocked' if errors else 'resolved', errors=errors,
                  project=str(Path(project).resolve()), write_eligible=False, approval=None)
    return seal(result)


def prepare(manifest, unit_id, project, output, factory=provider):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and catalog_session_plan.plan in the same interactive session. Saved previews cannot authorize execution.')
    X.intact(manifest)
    X.require(manifest['status'] == 'resolved' and not manifest['errors'], 'Every included unit must resolve before any preview is prepared.')
    X.require(manifest['project'] == str(Path(project).resolve()), 'Selected project changed; resolve again.')
    units = {u['unit_id']: u for u in manifest['units']}
    X.require(unit_id in units, 'Select an exact unit ID from the manifest.')
    unit = units[unit_id]
    for dep in unit['depends_on']:
        parent = units[dep]; row = parent['proposal']['rows'][0]
        identity = row['parent_identity']
        checked = P.verify(row, {'id': str(identity['learningItemId']), 'number': identity['learningItemNumber']}, factory(project, parent))
        X.require(checked['status'] == 'business_state_verified', 'Verify the parent update before preparing its content changes.')
    reads = factory(project, unit)
    if unit.get('stage_binding'):
        X.require(unit['stage_binding'] == W.binding(Path(project).resolve(), reads), 'Staged target environment or Run Book changed.')
    proposal = unit['proposal']
    if unit['kind'] == 'combined':
        fresh = R.resolve(proposal['request'], reads)
        X.require(fresh['status'] == 'ready_for_preparation' and B.comparable(fresh) == B.comparable(proposal),
                  'Combined request changed or is already created; inspect current state without replaying creation.')
        proposal = fresh; reads = factory(project, unit)
        result = B.prepare(proposal, project, output, reads)
    elif unit['kind'] == 'parent':
        request = {'rows': [proposal['rows'][0]['retained_row']]}
        fresh = P.resolve(request, reads)
        X.require(fresh['rows'][0]['status'] in ('ready_for_preparation', 'no_op'), 'Current parent assessment is blocked.')
        old_identity = proposal['rows'][0].get('parent_identity')
        X.require(fresh['rows'][0].get('parent_identity') == old_identity, 'Selected parent identity changed.')
        proposal = fresh; reads = factory(project, unit)
        if proposal['rows'][0]['status'] == 'no_op':
            return {'unit_id': unit_id, 'sources': unit['sources'], 'status': 'no_op', 'write_eligible': False, 'approval': None}
        context, _ = W.task_context(Path(project), unit['task'])
        options = ({'staged_readback_context': Q.context(manifest, unit)}
                   if unit.get('stage') == 'create_parent' else {})
        result = P.prepare(proposal, proposal['rows'][0]['row_id'], project, context, output, reads, **options)
    else:
        # Other approved units can legitimately change the association baseline.
        # Reassess this exact numbered request, retaining the identity binding.
        fresh = A.resolve(proposal['request'], reads)
        X.require(fresh['status'] != 'blocked', 'Current association assessment is blocked; resolve the workbook again.')
        before, after = proposal['rows'][0], fresh['rows'][0]
        for key in ('parent', 'target'):
            X.require(str(before[key]['learningItemId']) == str(after[key]['learningItemId']), 'Resolved identity changed; resolve the workbook again.')
        if after['status'] in ('already_present', 'already_absent', 'no_op'):
            return {'unit_id': unit_id, 'sources': unit['sources'], 'status': after['status'], 'write_eligible': False, 'approval': None}
        X.require(after.get('capability', {}).get('route') == 'data_loader', 'Only Data Loader previews are supported.')
        proposal = fresh
        reads = factory(project, unit)
        result = W.prepare(proposal, proposal['rows'][0]['row_id'], project, output, reads)
        X.require(result['route'] == 'data_loader', 'Only a Data Loader preview may be handed off.')
    return {'unit_id': unit_id, 'sources': unit['sources'], 'manifest_fingerprint': manifest['fingerprint'],
            'status': result['status'], 'result': result, 'write_eligible': False, 'approval': None}


def verify(manifest, unit_id, project, preview=None, identity=None, factory=provider):
    """Map existing business readback to source cells; core owns load receipt checking."""
    X.intact(manifest)
    X.require(manifest['status'] == 'resolved' and manifest['project'] == str(Path(project).resolve()), 'Use the resolved manifest in its original project.')
    selected = [u for u in manifest['units'] if u['unit_id'] == unit_id]
    X.require(len(selected) == 1, 'Select one exact unit.')
    unit = selected[0]; reads = factory(project, unit)
    if unit['kind'] == 'parent':
        result = P.verify(unit['proposal']['rows'][0], identity, reads)
    else:
        X.require(isinstance(preview, dict), 'Supply the existing immutable preview for readback.')
        actual = preview['proposal']['request'] if unit['kind'] == 'combined' else preview['request']
        X.require(actual == unit['proposal']['request'], 'Preview belongs to a different workbook unit.')
        result = B.verify(preview, project, reads) if unit['kind'] == 'combined' else W.verify(preview, project, reads)
    return {'unit_id': unit_id, 'sources': unit['sources'], 'status': result['status'],
            'result': result, 'load_receipt': 'Check the exact core Data Loader receipt separately.', 'write_eligible': False}


def continue_stages(manifest, unit_id, project, preview=None, identity=None, factory=provider,
                    creation_receipt=None, result_factory=Q.executor_result_provider):
    """Read back one stage and retain its remaining intent; never submit or replay creates."""
    X.intact(manifest)
    X.require(manifest['status'] == 'resolved' and manifest['project'] == str(Path(project).resolve()),
              'Use the resolved manifest in its original project.')
    selected = [u for u in manifest['units'] if u['unit_id'] == unit_id]
    X.require(len(selected) == 1, 'Select one exact staged unit.')
    unit = selected[0]
    X.require(unit.get('stage') in ('create_parent', 'add_child'), 'This unit has no pending stage.')
    X.require(creation_receipt is None or unit['kind'] == 'parent', 'Creation receipts apply only to the parent stage.')
    reads = factory(project, unit)
    X.require(unit['stage_binding'] == W.binding(Path(project).resolve(), reads),
              'Staged target environment or Run Book changed.')
    if unit['kind'] == 'parent':
        if creation_receipt is not None:
            X.require(identity is None and preview is not None,
                      'Supply the parent preview and creation receipt instead of executor identity arguments.')
            checked = Q.reconcile(manifest, unit, preview, creation_receipt, reads, result_factory)
            identity = checked['identity']
        else:
            checked = verify(manifest, unit_id, project, identity=identity, factory=factory)
            X.require(checked['status'] == 'business_state_verified', 'Parent readback must pass before adding children.')
        parent_pin = {'learningItemId': str(identity['id']), 'learningItemNumber': identity['number']}
        pending = unit['pending_children']
    else:
        # Resolve the exact pinned edge even for already-present/no-op stages with no ZIP.
        fresh = A.resolve(unit['request'], reads)
        X.require(fresh['status'] != 'blocked' and len(fresh['rows']) == 1,
                  'Association readback is blocked.')
        observed = fresh['rows'][0]
        retain_target_identity(unit, observed['target'])
        for key in ('parent', 'target'):
            X.require(unit[key+'_pin'] == {k: str(observed[key][k]) for k in ('learningItemId', 'learningItemNumber')},
                      'Staged association identity changed.')
        X.require(observed['status'] == 'already_present', 'Verify the added association before featuring it.')
        X.require(preview is not None or unit['proposal']['rows'][0]['status'] == 'already_present',
                  'Supply the approved Add preview to verify its baseline and release its pending attempt.')
        if preview is not None:
            checked = verify(manifest, unit_id, project, preview=preview, factory=factory)
            X.require(checked['status'] == 'state_verified', 'Association readback must pass.')
        parent_pin = unit['parent_pin']
        pending = [{'row': {**unit['request']['rows'][0], **unit.get('pending_dates', {})},
                    'source': unit['sources'][0], 'target_pin': unit['target_pin'],
                    'target_identity': unit['target_identity']}]
    units = []
    for child in pending:
        row = deepcopy(child['row'])
        dates = {k: row.pop(k) for k in ('featured_start', 'featured_end') if k in row}
        if unit['kind'] != 'parent' and not dates:
            continue
        stage = 'add_child' if unit['kind'] == 'parent' else 'feature_child'
        row['operation'] = 'add' if stage == 'add_child' else 'feature'
        if stage == 'add_child':
            # The parent now exists: use the verified distinct parent/target
            # number mapping, subject to the association adapter's live gates.
            row['add_by'] = 'number'
        else:
            row.pop('add_by', None)
            row.update(dates)
        units.append({'unit_id': stage+'-'+row['row_id'], 'kind': 'association', 'stage': stage,
                      'task': unit['task'], 'request': {'task': unit['task'],
                          'parent': {'number': parent_pin['learningItemNumber']}, 'rows': [row]},
                      'sources': [child['source']], 'depends_on': [],
                      'parent_pin': parent_pin, 'target_pin': child['target_pin'],
                      **({'target_identity': child['target_identity']} if child.get('target_identity') else {}),
                      'stage_binding': unit['stage_binding'], 'pending_dates': dates if stage == 'add_child' else {}})
    result = {'version': manifest['version'], 'workbook_sha256': manifest['workbook_sha256'],
                 'status': 'planned' if units else 'empty', 'units': units, 'errors': [],
                 'continued_from': {'manifest_fingerprint': manifest['fingerprint'], 'unit_id': unit_id},
                 'load_correlation': 'not_asserted', 'write_eligible': False, 'approval': None}
    if creation_receipt is not None:
        result.update(parent_reconciliation=checked, load_correlation='unverified')
    return seal(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('write-spreadsheet', 'plan', 'initialize', 'resolve', 'batches', 'prepare', 'verify', 'continue-stages'))
    parser.add_argument('--input', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--node-runtime', type=Path)
    parser.add_argument('--node-modules', type=Path)
    parser.add_argument('--summary', type=Path, help='Optional new redacted summary inside the selected project.')
    parser.add_argument('--project-root', type=Path)
    parser.add_argument('--unit-id')
    parser.add_argument('--preview', type=Path)
    parser.add_argument('--creation-receipt', type=Path,
                        help='Structured core receipt with retained pre-upload binding for explicit staged current-state reconciliation.')
    parser.add_argument('--parent-id')
    parser.add_argument('--parent-number')
    parser.add_argument('--group-evaluation', choices=('Once', 'Continuous'),
                        help='Explicit user choice for group rows with no evaluation; plan only.')
    parser.add_argument('--group-withdraw', choices=('Yes', 'No'),
                        help='Explicit removal choice for Continuous evaluation; plan only.')
    args = parser.parse_args()
    try:
        X.require(not (args.group_evaluation or args.group_withdraw) or args.action == 'plan',
                  'Group evaluation choices apply only while planning the workbook.')
        X.require(not args.creation_receipt or args.action == 'continue-stages',
                  '--creation-receipt applies only to continue-stages.')
        if args.summary:
            X.require(args.project_root and args.summary.resolve().is_relative_to(args.project_root.resolve())
                      and not args.summary.exists() and not args.summary.is_symlink(), 'Use a new summary path inside the selected project.')
        if args.action == 'write-spreadsheet':
            X.require(args.output_dir is not None, 'Template delivery requires --output-dir.')
            X.require(not args.input and not args.output and not args.summary,
                      'Template delivery uses --output-dir; input, output and summary apply to request processing.')
            if args.project_root:
                from community_workbook_template import write_project_spreadsheet
                result = write_project_spreadsheet(args.output_dir, args.project_root, args.node_runtime, args.node_modules, args.dry_run)
            else:
                result = S.write_spreadsheet(args.output_dir, args.dry_run)
            print(json.dumps(result))
            if args.project_root and not args.dry_run:
                W.record_run(args.project_root, 'workbook_template', result['status'], [])
            return 0
        X.require(not args.dry_run, '--dry-run applies to write-spreadsheet; plan is already offline.')
        X.require(args.input is not None and args.output is not None, 'Supply --input and --output.')
        S.private_path(args.input)
        X.require(not args.output.exists(), 'Use a new output path; artifacts are never overwritten.')
        if args.action != 'prepare':
            S.private_path(args.output)
        if args.action == 'plan':
            result = X.plan(X.group_evaluation_choice(X.read(args.input),
                            args.group_evaluation, args.group_withdraw))
        else:
            data = S.read_json(args.input)
            if args.action == 'initialize':
                result = initialize(data)
            else:
                X.require(args.project_root is not None, 'Select an active project and Run Book first.')
                if args.action == 'prepare':
                    X.require(args.output.resolve().is_relative_to(args.project_root.resolve()), 'Permitted core preview artifacts must belong to the selected project.')
                if args.action == 'resolve':
                    result = resolve(data, args.project_root)
                elif args.action == 'batches':
                    from community_execution_batches import prepare as execution_batches
                    result = execution_batches(data, args.project_root)
                elif args.action == 'prepare':
                    result = prepare(data, args.unit_id, args.project_root, args.output)
                else:
                    action = continue_stages if args.action == 'continue-stages' else verify
                    extra = ({'creation_receipt': json.loads(args.creation_receipt.read_text())}
                             if args.creation_receipt else {})
                    result = action(data, args.unit_id, args.project_root,
                                    json.loads(args.preview.read_text()) if args.preview else None,
                                    {'id': args.parent_id, 'number': args.parent_number}
                                    if args.parent_id or args.parent_number else None, **extra)
        destination = args.output / 'workbook-handoff.json' if args.action == 'prepare' else args.output
        if args.action == 'prepare':
            # Core already persists its permitted immutable execution artifacts.
            # Do not duplicate the raw intake/proposals in project bookkeeping.
            destination.parent.mkdir(parents=True, exist_ok=True)
            with os.fdopen(os.open(destination, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600), 'w') as stream:
                json.dump(S.summarize(result), stream, indent=2); stream.write('\n')
        else:
            S.write_json(destination, result)
        if args.summary:
            args.summary.parent.mkdir(parents=True, exist_ok=True)
            with os.fdopen(os.open(args.summary, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600), 'w') as stream:
                json.dump(S.summarize(result), stream, indent=2); stream.write('\n')
        if args.project_root:
            W.record_run(args.project_root, 'workbook_'+args.action, result['status'], [str(args.summary)] if args.summary else [])
        print(json.dumps({'status': result['status'], 'output': str(destination), 'write_eligible': False}))
        return 2 if result['status'] in ('blocked', 'partial', 'failed_verification', 'unverified') else 0
    except Exception as exc:
        message = str(exc) if isinstance(exc, X.IntakeError) else 'Workflow failed; inspect the owning workflow diagnostics. No upload was performed.'
        failure = getattr(exc, 'failure_class', 'artifact persistence' if isinstance(exc, OSError) else 'input_validation')
        if args.project_root and not args.dry_run:
            project = args.project_root.resolve()
            if project.is_relative_to(S.REPO/'project') and (project/'state/project-state.json').is_file():
                try:
                    W.record_run(project, 'workbook_'+args.action, 'blocked', [], failure,
                                 'Workbook stage blocked. Inspect private diagnostics and resume the declared workflow.')
                except OSError:
                    pass  # The stdout failure remains available when durable storage fails.
        print(json.dumps({'status': 'blocked', 'message': message, 'failure_class': failure}))
        return 2


def parent_batches(manifest, project, factory=provider):
    """Compatible parent batch view used by the default workbook schedule.

    Other units are returned for their existing workflows, never silently omitted
    from a submitted source. No submission or saved preview is produced here.
    """
    import community_update_session as session
    X.intact(manifest)
    X.require(not manifest.get('errors'), 'Correct all workbook intake errors before batching.')
    grouped, separate = {}, []
    for unit in manifest['units']:
        if unit['kind'] != 'parent' or unit.get('stage') or unit.get('pending_children') or unit.get('depends_on'):
            separate.append(unit['unit_id']); continue
        row = unit['request']['rows'][0]
        if {'featured_start', 'featured_end'} & set(row.get('inputs', {})):
            separate.append(unit['unit_id']); continue
        grouped.setdefault(unit['task'], []).append(unit)
    results = []
    for task, units in grouped.items():
        reads = factory(project, units[0])
        requests, provenance = [], {}
        for unit in units:
            row = deepcopy(unit['request']['rows'][0])
            row['row_id'] = unit['unit_id']
            X.require(row['row_id'] not in provenance, 'Duplicate workbook parent reference.')
            provenance[row['row_id']] = deepcopy(unit['sources'])
            requests.append(row)
        proposal = P.resolve({'rows': requests}, reads)
        planned = session.batch_plan(proposal, provider=reads)
        results.append({'task': task, 'proposal': proposal, 'plan': planned, 'sources': provenance})
    return {'parent_groups': results, 'separate_unit_ids': separate,
            'write_eligible': False, 'automatic_retry': False}


if __name__ == '__main__':
    raise SystemExit(main())
