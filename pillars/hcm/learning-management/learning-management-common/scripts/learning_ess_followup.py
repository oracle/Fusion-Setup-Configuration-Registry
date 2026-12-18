"""Learning-owned conditional ESS consent; no transport or inferred approval.

Only a trusted live host may call approve after displaying the exact plan.
Prerequisite observations come from the selected task's independent verifier.
Core owns submission and polling; reserve before dispatch to prevent replay.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

CONTEXT = {'skill_id', 'task_name', 'task_code', 'project_id', 'principal',
           'runbook_ref', 'environment', 'host', 'operation_ref', 'setup_fingerprint'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def prepare(context, jobs):
    if (set(context) != CONTEXT or any(not isinstance(v, str) or not v.strip() for v in context.values())
            or not context['skill_id'].startswith('hcm.learning-management.')
            or not re.fullmatch(r'[a-f0-9]{64}', context['setup_fingerprint'])):
        raise ValueError('Exact Learning task, target and immutable setup binding required')
    from urllib.parse import urlsplit
    host = urlsplit(context['host'])
    if (host.scheme != 'https' or not host.hostname or host.username or host.password
            or host.path or host.query or host.fragment):
        raise ValueError('Exact HTTPS target origin required')
    if not isinstance(jobs, list) or not jobs:
        raise ValueError('At least one task-qualified follow-up required')
    seen, payloads = set(), set()
    for job in jobs:
        if (set(job) != {'id', 'purpose', 'scope', 'trigger', 'after', 'payload'}
                or any(not isinstance(job[k], str) or not job[k].strip()
                       for k in ('id', 'purpose', 'scope', 'trigger'))
                or job['id'] in seen or not isinstance(job['after'], list)
                or any(key not in seen for key in job['after'])):
            raise ValueError('Unique ordered jobs with explicit scope and prerequisites required')
        payload = job['payload']
        if (not isinstance(payload, dict) or not payload.get('jobDefinitionId')
                or not payload.get('application') or not isinstance(payload.get('requestParameters'), list)
                or any(k in payload for k in ('schedule', 'scheduleId', 'startTime', 'endTime', 'callbackSubscription'))
                or payload.get('retries', 0) != 0 or digest(payload) in payloads):
            raise ValueError('Distinct exact one-time payloads without automatic retries required')
        seen.add(job['id']); payloads.add(digest(payload))
    plan = {'contract': 'learning.ess-followup.v1', 'context': deepcopy(context),
            'jobs': deepcopy(jobs), 'execution_options': {'wait_seconds': 1800, 'poll_interval_seconds': 30}}
    return {'plan': plan, 'plan_sha256': digest(plan)}


def validate(preview):
    plan = preview['plan']
    if preview != prepare(plan['context'], plan['jobs']):
        raise ValueError('Follow-up plan changed since preview')
    return plan


def preview_markdown(preview):
    plan = validate(preview)
    lines = ['## Conditional ESS follow-ups', '',
             'Approval covers this load and the listed conditional ESS jobs.',
             'Choose load only to defer processing. Polling: every 30 seconds, up to 30 minutes per job; say stop to pause checks and remaining jobs.',
             '', 'Target: ' + plan['context']['environment'] + ' (' + plan['context']['host'] + ')']
    for job in plan['jobs']:
        lines += ['', '### ' + job['purpose'], '', 'Scope: ' + job['scope'],
                  'Run when: ' + job['trigger'], 'After: ' + (', '.join(job['after']) or 'verified setup'),
                  '', '```json', json.dumps(job['payload'], ensure_ascii=False, indent=2), '```']
    return '\n'.join(lines)


def approve(preview, *, user_authorized=False, include_followups=True):
    validate(preview)
    if user_authorized is not True or type(include_followups) is not bool:
        raise ValueError('Explicit response to the displayed combined preview required')
    return {'preview': deepcopy(preview), 'decision': 'approve' if include_followups else 'defer',
            'approved_at': datetime.now(timezone.utc).isoformat()}


def bind(approval, setup_receipt, context):
    plan = validate(approval['preview'])
    if plan['context'] != context or not isinstance(setup_receipt, dict) or not setup_receipt:
        raise ValueError('Accepted setup receipt must match approved operation context')
    if approval.get('decision') not in ('approve', 'defer') or not approval.get('approved_at'):
        raise ValueError('Retained host consent required')
    return {**deepcopy(approval), 'setup_receipt': deepcopy(setup_receipt),
            'setup_receipt_sha256': digest(setup_receipt)}


def handoff(record, context, setup_receipt, jobs, job_id, prerequisites, *, completed=(),
            existing_request_id=None, submission_state=None, stopped=False):
    """Consume host-owned consent and task-owned verification, never caller input files."""
    current = prepare(context, jobs)
    if (record.get('preview') != current or record.get('setup_receipt') != setup_receipt
            or record.get('setup_receipt_sha256') != digest(setup_receipt)):
        raise ValueError('Target, operation, receipt or approved jobs changed; new approval required')
    plan = validate(current)
    job = next((j for j in jobs if j['id'] == job_id), None)
    if job is None:
        raise ValueError('Job was not included in approval')
    if stopped or record.get('decision') != 'approve':
        return {'status': 'deferred'}
    if existing_request_id is not None:
        if not re.fullmatch(r'[1-9][0-9]*', str(existing_request_id)):
            raise ValueError('Retained Core request ID required')
        return {'status': 'resume_tracking', 'request_id': str(existing_request_id)}
    if submission_state not in (None, 'not_submitted'):
        return {'status': 'blocked', 'reason': 'Reconcile reserved/uncertain/completed submission; never replay'}
    if (prerequisites.get('setup_outcome') not in ('verified', 'server_verified_warning')
            or prerequisites.get('job_ready') is not True or not prerequisites.get('evidence_ref')
            or prerequisites.get('duplicate_check') != 'clear'
            or not set(job['after']) <= set(completed)):
        return {'status': 'blocked', 'reason': 'Verify setup, job conditions, predecessors and duplicate check'}
    payload = deepcopy(job['payload'])
    envelope = {'contract_version': '1.0', 'stage': 'approved_submission',
        'task': {k: context[k] for k in ('task_name', 'task_code')},
        'fusion_environment_context': {'environment': context['environment'], 'restBaseUrl': context['host']},
        'execution_options': deepcopy(plan['execution_options']),
        'approval': {'explicit_submission_approval': True, 'approved_payload_sha256': digest(payload)},
        'job_contract': {'job_definition_id': payload['jobDefinitionId'], 'application': payload['application']},
        'request_payload': payload,
        'audit_context': {'approval_source': 'combined_learning_preview', 'approved_at': record['approved_at'],
            'plan_sha256': current['plan_sha256'], 'setup_receipt': deepcopy(setup_receipt),
            'context': deepcopy(context), 'job_id': job_id, 'scope': job['scope'],
            'prerequisites': deepcopy(prerequisites)}}
    return {'status': 'ready_for_core_submission', 'ess_delegation_contract': envelope}


def reserve(journal_directory, envelope):
    """Exclusive intent before Core dispatch; existence always blocks a new POST.

    The owner validates the envelope schema and confines the directory to the
    selected project. Never delete an uncertain reservation to implement retry.
    """
    audit = envelope['audit_context']
    key = digest({'plan': audit['plan_sha256'], 'receipt': audit['setup_receipt'], 'job': audit['job_id']})
    directory = Path(journal_directory).resolve(strict=True)
    path = directory / (key + '.json')
    with path.open('x', encoding='utf-8') as stream:
        json.dump({'status': 'submission_reserved', 'reserved_at': datetime.now(timezone.utc).isoformat(),
                   'envelope': envelope, 'automatic_retry': False}, stream, indent=2)
        stream.write('\n')
    return path
