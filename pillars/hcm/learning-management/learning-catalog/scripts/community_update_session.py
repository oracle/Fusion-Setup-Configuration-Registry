"""Community parent create/basic-update validation for the public core session.

Consumes captured input and a fresh proposal in memory. Reuses the declared
Community resolver and all access/subtype/metadata/manager checks. Never reads
load sources, generates execution files, approves, uploads, or retries writes.
"""
from copy import deepcopy
from pathlib import Path
import sys

import community_parent_workflow as W
from community_parent_proposal import TASKS, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import catalog_import
sys.path.insert(0, str(W.R.REPO / 'core/data-loader/task-validator/scripts'))
from learning_core import task_rules
resolve_task_rules = task_rules().resolve_task_rules


def evaluate(event, *, proposal, row_id, provider, runbook_binding):
    task = provider.task
    require(task in TASKS, 'Unsupported Community task.')
    name, code, _ = TASKS[task]
    path = str((W.R.AREA / task / 'SKILL.md').relative_to(W.R.REPO))
    plan = event.get('taskValidation', {})
    require(plan.get('taskName') == name and plan.get('taskCode') == code
            and plan.get('skillPath') == path and plan.get('taskValidationStatus') == 'ready',
            'Session and Community task differ.')
    current = resolve_task_rules(repository_root=W.R.REPO, skill_path=path,
                                 task_name=name, task_code=code)
    require(plan.get('ruleResources') == current['ruleResources'],
            'Session rules changed; restart validation.')
    require(runbook_binding.get('serverUrl') == provider.host
            and str(runbook_binding.get('workerJourneyId')) == provider.runbook_ref,
            'Current project Run Book differs from the selected session target.')
    row = W.selected(proposal, row_id, task)
    require(row['operation'] in {'create', 'update'}
            and all(c.get('status') in {'defer', 'exclude'} for c in row['children']),
            'Only a resolved parent operation with explicit child dispositions is supported.')
    fresh = W.resolve_row(row['retained_row'], provider)
    compare = ('status', 'intended_fields', 'loader_fields', 'state_fingerprint',
               'metadata_fingerprint', 'describe_fingerprint', 'binding',
               'creator_person_id', 'source_fingerprint')
    require(all(row[k] == fresh[k] for k in compare)
            and row['authorization']['request'] == fresh['authorization']['request'],
            'Parent, managers, principal, metadata or input changed; resolve again.')
    fields = fresh['loader_fields']
    require(fields.get('RestAction') == ('POST' if row['operation'] == 'create' else 'PATCH'),
            'Parent operation differs from captured action.')
    if row['operation'] == 'update':
        require(fields.get('effectiveOf') == 'RangeMode=UPDATE', 'PATCH requires effectiveOf.')
    sections = []
    for record in event.get('records', []):
        sections.extend(record.get('sections', []))
    for record in event.get('nativeSources', []):
        sections.extend(catalog_import.native_sections(record.get('text')))
    require(len(sections) == 1, 'Exactly one Community parent section is required.')
    headers = sections[0].get('headers', [])
    require(len(headers) == len(fields) and set(headers) == set(fields), 'Unexpected captured columns.')
    catalog_import.compare_captured(event, task_code=code, expected_sections=[{
        'discriminator': 'learningCommunities', 'headers': headers,
        'rows': [[fields[h] for h in headers]]}])
    readiness = W.preflight.assess(fresh['authorization']['request'],
                                   deepcopy(fresh['authorization']['evidence']))
    blockers = [b for b in readiness['blockers'] if b['requirement'] != 'final_artifact']
    require(not blockers, 'Community readiness failed: ' + '; '.join(b['requirement'] for b in blockers))
    # The old final-artifact rule compared a disk ZIP. The public core session
    # owns serialization after approval; compare every retained source value now.
    results = [{'source': r['file'], 'status': 'passed', 'changes': [],
                'issues': [{'severity': 'info', 'message':
                    'Parent operation: current resolver checks and exact captured-row comparison passed.'}]
                    + [{'severity': 'warning', 'message': message} for message in fresh.get('warnings', [])]}
               for r in current['ruleResources']]
    return {'ruleResults': results, 'write_eligible': False,
            'status': 'ready_for_session_preview', 'serialization_owner': 'core.data-loader',
            'readback_required': True,
            'identity_continuation_ready': False,
            'continuation_host': 'community_parent_session_runner' if row['operation'] == 'create' else None}


def batch_plan(proposal, *, provider):
    """Plan every resolved parent; blocked/no-op rows need explicit correction."""
    import catalog_parent_batch as B
    descriptors = []
    for candidate in proposal['rows']:
        row = W.selected(proposal, candidate['row_id'], provider.task)
        require(row['operation'] in ('create', 'update') and not row['children'],
                'Bulk parent operations exclude child/staged operations.')
        require(not {'learningItemFeatureStartDate', 'learningItemFeatureEndDate'} & set(row['intended_fields']),
                'Keep featuring on its existing qualified flow.')
        identity = (str(row['parent_identity']['learningItemId']) if row['operation'] == 'update'
                    else row['intended_fields']['learningItemTitle'])
        descriptors.append({'row_id': row['row_id'], 'task': provider.task,
            'operation': row['operation'], 'identity': identity, 'binding': row['binding'],
            'fields': row['loader_fields']})
    return B.plan(descriptors)


def evaluate_batch(event, *, proposal, row_ids, provider, runbook_binding):
    """One captured DAT; run the unchanged per-parent checks for every row."""
    import catalog_parent_batch as B
    require(isinstance(row_ids, list) and row_ids and len(set(row_ids)) == len(row_ids),
            'Select unique parent row references.')
    # Planning the whole request detects cross-group duplicates before submission.
    planned = batch_plan(proposal, provider=provider)
    require(any(b['row_ids'] == row_ids for b in planned['batches']),
            'Select exactly one compatible planned batch; no silent row omission.')
    events = B.row_events(event, len(row_ids))
    results = []
    for ref, captured in zip(row_ids, events):
        try:
            results.append(evaluate(captured, proposal=proposal, row_id=ref,
                                    provider=W.parent_scope(provider), runbook_binding=runbook_binding))
        except ValueError as exc:
            raise ValueError(f'{ref}: {exc}') from exc
    return B.combine(results, row_ids)
