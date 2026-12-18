"""Evaluate captured CAP PATCH rows using the existing update policy.

The host supplies current, independently established evidence in memory. This
module reads rule guidance only; no load-source reread, payload generation, approval or upload.
Evidence attribution remains the host's responsibility, as in the old handoff.
"""
from pathlib import Path
import sys

import cap_update_validation as policy
import cap_update_handoff as handoff
import cap_workflow

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import catalog_import


def evaluate(event, *, evidence, fingerprint, config, run_id, now=None):
    """Return complete ordered rule findings; never grant write eligibility."""
    plan = event.get('taskValidation', {})
    policy._require(plan.get('taskCode') == cap_workflow.CODE
                    and plan.get('taskName') == cap_workflow.TASK
                    and plan.get('skillPath') == str(handoff.SKILL.relative_to(handoff.REPO)) + '/SKILL.md'
                    and plan.get('taskValidationStatus') == 'ready', 'CAP session task mismatch')
    policy.validate_evidence(evidence, fingerprint, now=now)
    policy.verify_environment(evidence, config, run_id)
    policy._require(bool(evidence['intendedFields']), 'No changed fields; cancel without a load')
    sections = []
    for record in event.get('records', []):
        sections.extend(record.get('sections', []))
    for record in event.get('nativeSources', []):
        sections.extend(catalog_import.native_sections(record.get('text')))
    policy._require(len(sections) == 1, 'Exactly one CAP root section is required')
    section = sections[0]
    headers = section.get('headers', [])
    expected = policy.expected_row(evidence)
    policy._require(set(headers) == set(expected) and len(headers) == len(expected),
                    'Captured headers differ from the sparse update contract')
    catalog_import.compare_captured(event, task_code=cap_workflow.CODE,
        expected_sections=[{'discriminator': policy.CONTRACT['businessObject'],
                            'headers': headers, 'rows': [[expected[h] for h in headers]]}])
    source_plan = cap_workflow.shared_plan()
    trace = handoff._update_trace(source_plan['task'], set(handoff.UPDATE_NODES[:-1]))
    resources = plan.get('ruleResources', [])
    sys.path.insert(0, str(handoff.REPO / 'core/data-loader/task-validator/scripts'))
    from task_rule_execution import resolve_task_rules
    current_resources = resolve_task_rules(repository_root=handoff.REPO,
        skill_path=plan['skillPath'], task_name=cap_workflow.TASK,
        task_code=cap_workflow.CODE)['ruleResources']
    policy._require(resources == current_resources, 'Session rules changed; restart validation')
    executed = set(handoff.UPDATE_NODES[:-1])
    results = []
    for resource in resources:
        covered = [n['id'] for n in resource['nodes'] if n['id'] in executed]
        issues = [{'severity': 'info', 'message': 'Evaluated: ' + ', '.join(covered)}] if covered else []
        if 'CAP-UPDATE-EVIDENCE' in covered and evidence['checks']['privileges']['status'] == 'assessed':
            issues.append({'severity': 'warning', 'message': 'Write grants remain unverified; Fusion enforces upload and update authorization. No known denial.'})
        if 'CAP-UPDATE-DESIGN' in covered:
            issues.append({'severity': 'warning', 'message': 'Sparse last-writer-wins update; same-field concurrent edits can be overwritten. Processing and independent readback remain separate.'})
            if policy.qualification_mode(evidence):
                issues.append({'severity': 'warning', 'message': 'Disposable qualification: adapter mapping and omitted-field preservation remain unverified.'})
        results.append({'source': resource['file'], 'status': 'passed' if covered else 'not_applicable',
                        'issues': issues, 'changes': []})
    return {'ruleResults': results, 'trace': trace, 'write_eligible': False}


def batch_plan(evidences, *, row_ids, fingerprint, config, run_id, now=None):
    import catalog_parent_batch as B
    policy._require(isinstance(evidences, list) and len(evidences) == len(row_ids),
                    'Each source row requires its own update evidence.')
    descriptors = []
    for ref, evidence in zip(row_ids, evidences):
        policy.validate_evidence(evidence, fingerprint, now=now)
        policy.verify_environment(evidence, config, run_id)
        policy._require(bool(evidence['intendedFields']), f'{ref}: no changed fields.')
        descriptors.append({'row_id': ref, 'task': 'manage-catalog-administration-profiles',
            'operation': 'update', 'identity': str(evidence['baseline'][policy.CONTRACT['identityField']]),
            'binding': {'host': config['host'], 'environment': config['environment'], 'runbook_ref': str(run_id)},
            'fields': policy.expected_row(evidence)})
    return B.plan(descriptors)


def evaluate_batch(event, *, evidences, row_ids, fingerprint, config, run_id, now=None):
    import catalog_parent_batch as B
    planned = batch_plan(evidences, row_ids=row_ids, fingerprint=fingerprint,
                         config=config, run_id=run_id, now=now)
    policy._require(len(planned['batches']) == 1 and planned['batches'][0]['row_ids'] == row_ids,
                    'Select one compatible group; differing sparse fields require separate sessions.')
    results = []
    for ref, captured, evidence in zip(row_ids, B.row_events(event, len(row_ids)), evidences):
        try:
            results.append(evaluate(captured, evidence=evidence, fingerprint=fingerprint,
                                    config=config, run_id=run_id, now=now))
        except ValueError as exc:
            raise ValueError(f'{ref}: {exc}') from exc
    return B.combine(results, row_ids)


def verify_batch(evidences, row_ids, reader):
    """Reader supplies complete target-bound profile observations per record.

    These are state observations, not evidence that a particular load caused them.
    """
    import catalog_parent_batch as B
    policy._require(len(evidences) == len(row_ids), 'Evidence count differs.')
    retained = dict(zip(row_ids, evidences))
    def verify(ref):
        evidence = retained[ref]
        observation = reader(ref, evidence)
        policy._require(observation['environment'] == evidence['environment']
                        and str(observation['run_id']) == str(evidence['runbook']['runID']),
                        'Readback target/Run Book changed.')
        return policy.verify_readback(evidence, observation['profiles'], complete=observation['complete'])
    return B.observe(row_ids, verify)
