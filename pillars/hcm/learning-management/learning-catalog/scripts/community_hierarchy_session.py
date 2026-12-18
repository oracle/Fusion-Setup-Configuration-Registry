"""Read-only continuation of session-created Community parents.

The context is private host state, not a load approval or a replay mechanism.
Core owns capture, validation, preview, approval and submission. This adapter
consumes its actual accepted receipts and status, then verifies business state.
"""
from copy import deepcopy
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "learning-management-common/scripts"))

import community_workbook as X
import community_learning_target as targets
import community_workbook_workflow as W
import community_parent_completion as completion
import community_parent_reconciliation as baseline
import community_combined_create_readback as discovery
import catalog_parent_batch as batches


def graph(manifest):
    """Validate every edge before any parent load; do not silently drop a branch."""
    units = {u['unit_id']: u for u in manifest['units']}
    X.require(len(units) == len(manifest['units']), 'Duplicate hierarchy unit reference.')
    visiting, visited = set(), set()
    def visit(ref):
        X.require(ref in units, 'Unknown hierarchy dependency: '+ref)
        X.require(ref not in visiting, 'Cyclic Community dependencies.')
        if ref in visited: return
        visiting.add(ref)
        deps = units[ref].get('depends_on', [])
        X.require(isinstance(deps, list) and len(deps) == len(set(deps)), 'Duplicate dependency edge.')
        for dep in deps: visit(dep)
        visiting.remove(ref); visited.add(ref)
    for ref, unit in units.items():
        visit(ref)
        if unit['kind'] == 'dependent_content':
            deps = unit.get('depends_on', [])
            X.require(len(deps) == 1 and unit['task'] in targets.CHILDREN
                      and units[deps[0]]['task'] == unit['task']
                      and units[deps[0]]['kind'] in ('parent', 'combined')
                      and unit['request']['operation'] == 'add'
                      and unit['request']['target_task'] in targets.CHILDREN[unit['task']]
                      and not {'featured_start', 'featured_end'} & set(unit['request']),
                      'Dependent content requires a same-type parent and a supported existing child; featuring retains its staged route.')
        if unit['kind'] == 'dependent_association':
            deps = unit.get('depends_on', [])
            X.require(len(deps) == 2 and unit['task'] == 'manage-categories'
                      and unit['request']['target_task'] == 'manage-topics'
                      and [units[d]['task'] for d in deps] == ['manage-categories', 'manage-topics']
                      and all(units[d]['kind'] in ('parent', 'combined') for d in deps),
                      'Hierarchy requires a Category parent and a Topic child in that order.')
    return units


def parent_row(unit):
    X.require(unit['kind'] in ('parent', 'combined'), 'Select a parent creation unit.')
    return unit['proposal']['parent'] if unit['kind'] == 'combined' else unit['proposal']['rows'][0]


def prepare(manifest, project, factory=W.provider):
    """Capture candidate baselines before Core submission; no external writes."""
    X.intact(manifest)
    X.require(manifest['status'] == 'resolved' and not manifest.get('errors')
              and manifest['project'] == str(Path(project).resolve()), 'Resolve the complete hierarchy in this project.')
    units = graph(manifest); parents = {}
    for ref, unit in units.items():
        if unit['kind'] not in ('parent', 'combined'): continue
        row = parent_row(unit)
        if row['operation'] != 'create': continue
        physical = 1 + (sum(r['status'] == 'resolved' for r in unit['proposal']['rows'])
                        if unit['kind'] == 'combined' else 0)
        X.require(physical <= batches.LIMIT,
                  'This continuation supports at most 20 physical rows per load; retain larger combined creates on their existing route.')
        reads = factory(project, unit)
        X.require(row['binding'] == baseline.binding(reads), 'Parent target or Run Book changed.')
        parents[ref] = {'unit': deepcopy(unit), 'row': deepcopy(row),
                        'baseline': baseline.capture_baseline(row, reads)}
    X.require(bool(parents), 'No new Community parents in this request.')
    return W.seal({'version': 1, 'project': str(Path(project).resolve()),
        'manifest_fingerprint': manifest['fingerprint'], 'parents': parents,
        'receipts': [], 'identities': {}, 'identity_pins': {}, 'automatic_retry': False, 'write_eligible': False})


def accept(context, unit_ids, event, expected_count):
    """Bind the actual same-session Core acceptance; this never approves a load."""
    from community_membership_session_runner import accepted_receipt
    X.intact(context)
    X.require(isinstance(unit_ids, list) and unit_ids and len(unit_ids) == len(set(unit_ids))
              and set(unit_ids) <= set(context['parents']), 'Select exact parent unit references.')
    selected = [context['parents'][ref] for ref in unit_ids]
    X.require(len({p['unit']['task'] for p in selected}) == 1
              and len({X.digest(p['row']['binding']) for p in selected}) == 1,
              'Each accepted parent session has one task and target binding.')
    physical = sum(1 + (sum(r['status'] == 'resolved' for r in p['unit']['proposal']['rows'])
                        if p['unit']['kind'] == 'combined' else 0) for p in selected)
    X.require(type(expected_count) is int and expected_count == physical <= batches.LIMIT,
              'Accepted row count must include every parent and combined child.')
    receipt = accepted_receipt(event)
    result = deepcopy(context)
    for old in result['receipts']:
        if old['receipt'] == receipt and old['unit_ids'] == unit_ids and old['expected_count'] == expected_count:
            return result
        X.require(not set(old['unit_ids']) & set(unit_ids)
                  and old['receipt']['RequestId'] != receipt['RequestId'],
                  'An accepted parent cannot be submitted again; resume readback.')
    result['receipts'].append({'receipt': receipt, 'unit_ids': list(unit_ids), 'expected_count': expected_count})
    return W.seal(result)


def reconcile(context, results, factory=W.provider):
    """Recheck accepted loads and each parent; preserve successes of other branches.

results contains unmodified Core get_data_load_info responses by RequestId.
Exact load-to-generated-row attribution remains explicitly unverified.
"""
    X.intact(context)
    result = deepcopy(context); outcomes = {}; verified = {}
    for accepted in context['receipts']:
        receipt = accepted['receipt']; raw = results.get(str(receipt['RequestId']))
        for ref in accepted['unit_ids']:
            state = {'status': 'awaiting_load_status', 'automatic_retry': False}
            try:
                if raw is not None:
                    X.require(isinstance(raw, dict), 'Incomplete Core load status response.')
                    load = batches.load_summary(raw, receipt, accepted['expected_count'])
                    state = {'status': load['status'], 'load': load, 'automatic_retry': False}
                    if load['status'] == 'loaded':
                        saved = context['parents'][ref]; row = saved['row']
                        reads = factory(context['project'], saved['unit'])
                        X.require(row['binding'] == baseline.binding(reads), 'Parent readback binding changed.')
                        ds = raw['dataSets'][0]
                        X.require(str(ds.get('RunId')) == str(reads.runbook_ref), 'Dataset belongs to another Run Book.')
                        baseline.authorize_read(row, reads)
                        parent, found = discovery.reconcile({'parent': row, 'readback_baseline': saved['baseline']}, reads)
                        state.update(found)
                        if parent is not None:
                            identity = {'id': str(parent['learningItemId']), 'number': str(parent['learningItemNumber'])}
                            X.require(ref not in context['identity_pins'] or context['identity_pins'][ref] == identity,
                                      'Previously verified parent identity changed; do not relink automatically.')
                            check = completion.verify(row, identity, reads)
                            state.update(status=check['status'], readback=check)
                            if check['status'] == 'business_state_verified':
                                verified[ref] = identity
                                result['identity_pins'][ref] = identity
            except (ValueError, OSError) as exc:
                state.update(status='pending_verification', error_type=type(exc).__name__,
                             message=str(exc), automatic_retry=False)
            outcomes[ref] = state
    for ref in context['parents']:
        outcomes.setdefault(ref, {'status': 'awaiting_parent_submission', 'automatic_retry': False})
    result.update(identities=verified, outcomes=outcomes,
                  status='parents_verified' if len(verified) == len(context['parents']) else 'pending',
                  load_attribution_verified=False, write_eligible=False)
    return W.seal(result)


def bind(manifest, context, project, factory=W.provider):
    """Use only verified identities; existing owner checks run again at binding."""
    import community_workbook_sessions as sessions
    X.intact(context); X.intact(manifest)
    X.require(context['manifest_fingerprint'] == manifest['fingerprint']
              and context['project'] == str(Path(project).resolve()), 'Continuation belongs to another manifest/project.')
    return sessions.bind_dependencies(manifest, project, context['identities'], factory=factory)
