#!/usr/bin/env python3
"""Audited pillar-local Run Book reconciliation. No network calls or creation POSTs."""
import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[5]
STATE = 'state/project-state.json'
PLAN = 'artifacts/shared/runbook/current/runbook-plan.json'
AUDIT = 'artifacts/pillars/hcm/hcm-tool/profile-types-and-content-section-configuration/runbook-recovery'
SHA = re.compile(r'^[a-f0-9]{64}$')


class RecoveryError(ValueError):
    """A safe, static recovery-contract diagnostic."""


def require(condition, message):
    if not condition:
        raise RecoveryError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(root, relative, *, exists=True):
    require(isinstance(relative, str) and relative.strip(), 'Project-relative path required')
    path = Path(relative)
    require(not path.is_absolute() and all(p not in ('.', '..') for p in path.parts), 'Unsafe project-relative path')
    candidate = root / path
    require(not any(p.is_symlink() for p in [candidate, *candidate.parents] if p != root.parent), 'Symlink paths are not accepted')
    resolved = candidate.resolve()
    require(root in resolved.parents, 'Path must remain inside selected project')
    if exists:
        require(resolved.is_file() and resolved.stat().st_size <= 4 * 1024 * 1024, 'Evidence must be a bounded project file')
    return resolved


def read_json(path):
    value = json.loads(path.read_bytes())
    require(isinstance(value, dict), 'JSON object required')
    return value


def timestamp(value):
    require(isinstance(value, str), 'UTC timestamp required')
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(parsed.tzinfo is not None, 'Timezone required')
    return parsed.astimezone(timezone.utc)


def reconciliation_outcome(value, evidence_paths, *, original_attempt_at, now=None):
    """Classify evidence without network calls or equating empty search with absence.

    The routed agent supplies facts from retained Core/UI receipts. This validates
    structure, freshness and source bindings, not remote truth or ownership.
    """
    fields = {'known_ids', 'no_id_evidence_reference', 'ui',
              'positive_evidence_found', 'checked_at'}
    require(isinstance(value, dict) and set(value) == fields,
            'Direct-ID and UI reconciliation receipts are required')
    checked = timestamp(value['checked_at'])
    now = now or datetime.now(timezone.utc)
    require(timestamp(original_attempt_at) <= checked <= now
            and now - checked <= timedelta(minutes=15),
            'Reconciliation must follow the original attempt and be within 15 minutes')
    require(type(value['positive_evidence_found']) is bool,
            'Positive evidence must be explicitly recorded')
    candidates = value['known_ids']
    require(isinstance(candidates, list), 'Known candidate IDs must be an array')
    seen = set()
    for candidate in candidates:
        require(isinstance(candidate, dict)
                and set(candidate) == {'journey_id', 'status', 'source_reference'},
                'Each known ID requires a direct retrieval receipt')
        journey_id = candidate['journey_id']
        require(isinstance(journey_id, str) and journey_id.isascii()
                and journey_id.isdigit() and 0 < int(journey_id) <= 9223372036854775807
                and int(journey_id) not in seen, 'Invalid or repeated candidate journey ID')
        seen.add(int(journey_id))
    if candidates:
        require(value['no_id_evidence_reference'] is None,
                'Do not claim no ID when a candidate ID is available')
    else:
        require(value['no_id_evidence_reference'] in evidence_paths,
                'Retain inspection evidence when no candidate ID is available')
    ui = value['ui']
    require(isinstance(ui, dict) and set(ui) == {'status', 'source_reference'},
            'UI reconciliation outcome or access limitation is required')
    checks = [*candidates, ui]
    for check in checks:
        require(check['status'] in ('found', 'not_found', 'unavailable'),
                'Record a performed check or its actual access limitation')
        require(check['source_reference'] in evidence_paths,
                'Reconciliation receipt must be bound to source evidence')
    found = value['positive_evidence_found'] or any(c['status'] == 'found' for c in checks)
    return {'status': 'candidate_found' if found else 'unresolved',
            'positive_evidence_found': found,
            'checks_unavailable': any(c['status'] == 'unavailable' for c in checks),
            'absence_proven': False, 'creation_authorized': False,
            'next_action': 'Verify and reconcile the existing candidate; do not create another.'
            if found else 'Use original not-sent evidence or obtain explicit one-retry consent with duplicate-risk disclosure.'}


def verified_existing_binding(root, assessment, artifacts, plan, now):
    """Validate the routed agent's evidence-bound Core/UI binding receipt."""
    binding = assessment.get('binding')
    require(isinstance(binding, dict)
            and set(binding) == {'source_reference', 'journey_id', 'server_url'},
            'Existing binding requires a verification receipt, journey ID and target')
    require(binding['source_reference'] in artifacts, 'Binding receipt must be evidence-bound')
    receipt = read_json(safe_path(root, binding['source_reference']))
    fields = {'schema_version', 'checked_at', 'journey_id', 'server_url', 'title',
              'ownership_verified', 'original_attempt_match_verified', 'tasks_complete',
              'plan_details_verified', 'dashboard_selection_verified', 'tasks', 'evidence_references'}
    require(set(receipt) == fields and receipt['schema_version'] == '1.0',
            'Complete existing Run Book verification receipt required')
    checked = timestamp(receipt['checked_at'])
    require(timestamp(assessment['original_attempt_at']) <= checked <= now
            and now - checked <= timedelta(minutes=15), 'Binding verification must be fresh')
    for key in ('ownership_verified', 'original_attempt_match_verified', 'tasks_complete',
                'plan_details_verified', 'dashboard_selection_verified'):
        require(receipt[key] is True, 'Ownership, original attempt, full plan and Core dashboard must be verified')
    refs = receipt['evidence_references']
    require(isinstance(refs, list) and len(set(refs)) >= 2
            and all(ref in artifacts and ref != binding['source_reference'] for ref in refs),
            'Bind independent Core and identity/attempt evidence to the receipt')
    require(receipt['journey_id'] == binding['journey_id']
            and receipt['server_url'] == binding['server_url'], 'Binding target or ID differs from verified evidence')
    require(any(c['journey_id'] == binding['journey_id'] and c['status'] == 'found'
                for c in assessment['reconciliation']['known_ids']),
            'Selected Run Book must have a successful direct-ID retrieval')
    target = urlsplit(binding['server_url'])
    require(target.scheme == 'https' and target.hostname and not target.username
            and not target.password and not target.query and not target.fragment
            and target.path in ('', '/'), 'Binding requires a clean verified HTTPS Fusion origin')
    title = plan.get('project_id')
    require(isinstance(title, str) and title.strip() and receipt['title'] == title.strip(),
            'Existing Run Book title must match the canonical plan')
    expected, actual = plan.get('tasks'), receipt['tasks']
    require(isinstance(expected, list) and expected and isinstance(actual, list)
            and len(expected) == len(actual), 'Complete task count must match the canonical plan')
    def ordered(tasks):
        normalized = []
        for task in tasks:
            require(isinstance(task, dict), 'Invalid task verification entry')
            code, name, sequence = task.get('task_id'), task.get('name'), task.get('sequence')
            require(isinstance(code, str) and code.strip() and isinstance(name, str) and name.strip()
                    and type(sequence) is int and sequence > 0, 'Task identity and order must be verified')
            normalized.append((sequence, code, name))
        return [(code, name) for _, code, name in sorted(normalized, key=lambda row: row[0])]
    require(ordered(expected) == ordered(actual),
            'Existing task codes, names or relative order differ from the canonical plan')
    # The routed workflow checks groups, dependencies and business objects against
    # the bound raw Core receipts; they are not always returned in list-tasks.
    return {'status': 'active', 'active_runbook_ref': binding['journey_id'],
            'server_url': binding['server_url'].rstrip('/'),
            'created_at': checked.isoformat(), 'failure': None}


def inspect(project_root, assessment_path, *, now=None):
    supplied = Path(project_root).absolute()
    require(not supplied.is_symlink(), 'Project symlink is not accepted')
    root = supplied.resolve(strict=True)
    require(root.parent == (REPO / 'project').resolve() and root.name != '_template', 'Use an initialized direct repository project workspace')
    state_path = safe_path(root, STATE)
    plan_path = safe_path(root, PLAN)
    source = safe_path(root, assessment_path)
    require(source not in (state_path, plan_path), 'Assessment cannot be project state or plan')
    assessment_bytes = source.read_bytes()
    assessment = json.loads(assessment_bytes)
    fields = {'schema_version', 'resolution', 'state_sha256', 'plan_sha256', 'source_artifacts',
              'target_and_principal_verified', 'transport', 'search', 'continuation_request_reference',
              'original_attempt_at', 'retry_authorization', 'reconciliation'}
    if isinstance(assessment, dict) and assessment.get('schema_version') == '1.2':
        fields.add('binding')
    require(isinstance(assessment, dict) and set(assessment) == fields, 'Assessment fields are incomplete or unsupported')
    require(assessment['schema_version'] in ('1.1', '1.2'), 'Unsupported assessment version; refresh reconciliation evidence')
    state_bytes = state_path.read_bytes()
    state = json.loads(state_bytes)
    require(isinstance(state, dict), 'Project state object required')
    state_hash, plan_hash = digest(state_bytes), digest(plan_path.read_bytes())
    require(assessment['state_sha256'] == state_hash and assessment['plan_sha256'] == plan_hash, 'State or plan changed; prepare a new assessment')
    plan = read_json(plan_path)
    control = state.get('runbook_control')
    require(isinstance(control, dict) and control.get('status') in ('unknown', 'failed')
            and control.get('active_runbook_ref') in (None, '')
            and control.get('created_at') is None and control.get('server_url') is None,
            'Recovery requires an unbound failed/unknown initial creation')
    require(assessment['target_and_principal_verified'] is True, 'Same authenticated target and principal must be verified through Core')
    refs = assessment['source_artifacts']
    require(isinstance(refs, list) and len(refs) >= 3, 'Original failure, Core identity/search and user-request evidence are required')
    artifacts = {}
    for ref in refs:
        require(isinstance(ref, dict) and set(ref) == {'path', 'sha256'}, 'Evidence requires path and sha256')
        path = safe_path(root, ref['path'])
        require(path.suffix in ('.json', '.md', '.txt', '.log') and path not in (source, state_path, plan_path), 'Use independent sanitized evidence files')
        require(ref['path'] not in artifacts and isinstance(ref['sha256'], str) and SHA.fullmatch(ref['sha256']), 'Duplicate or invalid evidence reference')
        require(digest(path.read_bytes()) == ref['sha256'], 'Source evidence changed')
        artifacts[ref['path']] = ref['sha256']
    require(assessment['continuation_request_reference'] in artifacts, 'Retained continuation request must be evidence-bound')
    reconciliation = reconciliation_outcome(assessment['reconciliation'], artifacts,
        original_attempt_at=assessment['original_attempt_at'], now=now)
    resolution = assessment['resolution']
    authorization = assessment['retry_authorization']
    now = now or datetime.now(timezone.utc)
    binding_control = None
    if resolution == 'verified_existing':
        require(assessment['schema_version'] == '1.2' and reconciliation['positive_evidence_found'],
                'Existing binding requires positive reconciliation evidence')
        require(authorization is None and assessment['transport'] is None and assessment['search'] is None,
                'Existing binding does not retry creation or rely on negative search')
        binding_control = verified_existing_binding(root, assessment, artifacts, plan, now)
    else:
        require(assessment.get('binding') is None, 'Binding is only valid for verified-existing recovery')
        require(not reconciliation['positive_evidence_found'],
                'Existing candidate evidence overrides negative search; reconcile it without another creation')
    search = assessment['search']
    if binding_control is None:
        require(isinstance(search, dict) and set(search) == {'complete','all_statuses','matching_count','checked_at'}, 'Complete Core search receipt required')
        require(search['complete'] is True and search['all_statuses'] is True
            and type(search['matching_count']) is int and search['matching_count'] == 0, 'Search must be complete, all statuses, and have zero matches')
        checked = timestamp(search['checked_at'])
        require(timestamp(assessment['original_attempt_at']) <= checked <= now
            and now - checked <= timedelta(minutes=15), 'Search must follow original attempt and be within 15 minutes')
    if resolution == 'confirmed_not_sent':
        require(assessment['transport'] == {'exception': 'SSLCertVerificationError',
                'phase': 'initial_tls_handshake', 'http_request_sent': False,
                'prior_dispatch_or_redirect': False}, 'Original trace must establish an initial TLS failure before HTTP send')
        require(assessment['transport']['http_request_sent'] is False
                and assessment['transport']['prior_dispatch_or_redirect'] is False, 'Transport flags must be explicit booleans')
        require(authorization is None, 'No new retry authorization is needed for confirmed not-sent recovery')
    elif binding_control is None:
        require(resolution == 'negative_search_explicit_retry', 'Unsupported recovery resolution')
        require(assessment['transport'] is None, 'Do not invent not-sent evidence for an unknown outcome')
        require(isinstance(authorization, dict) and set(authorization) == {'source_reference', 'one_retry_explicitly_authorized', 'duplicate_risk_disclosed', 'authorized_at', 'based_on_search_at'}, 'Explicit single-retry authorization required')
        require(authorization['source_reference'] in artifacts
                and authorization['one_retry_explicitly_authorized'] is True
                and authorization['duplicate_risk_disclosed'] is True, 'User must explicitly authorize one retry after duplicate-risk disclosure')
        consent_search = timestamp(authorization['based_on_search_at'])
        require(timestamp(assessment['original_attempt_at']) <= consent_search <= checked
                and consent_search <= timestamp(authorization['authorized_at']) <= now,
                'Retry consent must follow its bound negative search')
    recovery_id = digest((state_hash + plan_hash).encode())
    audit_dir = safe_path(root, AUDIT, exists=False)
    intent = safe_path(root, AUDIT + '/' + recovery_id + '-intent.json', exists=False)
    result = safe_path(root, AUDIT + '/' + recovery_id + '-result.json', exists=False)
    require(not intent.exists() and not result.exists(), 'This state/plan recovery was already attempted; inspect its audit instead of replaying')
    consent_hash = artifacts[authorization['source_reference']] if authorization else None
    if consent_hash and audit_dir.exists():
        for previous in audit_dir.glob('*-intent.json'):
            previous = safe_path(root, previous.relative_to(root).as_posix())
            require(read_json(previous).get('retry_consent_sha256') != consent_hash, 'Retry authorization was already consumed')
    updated = dict(state)
    updated['runbook_control'] = dict(control, **binding_control) if binding_control else dict(control, status='pending')
    updated_bytes = (json.dumps(updated, indent=2) + '\n').encode()
    report = {'schema_version': assessment['schema_version'], 'status': 'local_recovery_preview', 'resolution': resolution,
              'assessment_sha256': digest(assessment_bytes), 'state_before_sha256': state_hash,
              'state_after_sha256': digest(updated_bytes), 'plan_sha256': plan_hash,
              'previous_status': control['status'], 'next_status': updated['runbook_control']['status'],
              'source_artifacts': refs, 'retry_consent_sha256': consent_hash,
              'reconciliation': reconciliation,
              'network_calls': 0, 'creation_submitted': False,
              'recorded_at': now.isoformat(), 'recovery_id': recovery_id}
    return root, state_path, updated_bytes, intent, result, report


def recover(project_root, assessment_path, *, apply=False, assessment_sha256=None, now=None):
    root, state_path, updated, intent, result, report = inspect(project_root, assessment_path, now=now)
    if not apply:
        return report
    require(assessment_sha256 == report['assessment_sha256'], 'Apply requires the reviewed assessment fingerprint')
    intent.parent.mkdir(parents=True, exist_ok=True)
    lock = safe_path(root, AUDIT + '/recovery.lock', exists=False)
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    temp = None
    try:
        os.close(fd)
        # Recheck all bindings under the local recovery lock before any state mutation.
        _, _, updated, intent, result, current = inspect(root, assessment_path, now=now)
        require(current['assessment_sha256'] == assessment_sha256, 'Assessment changed before apply')
        with intent.open('x', encoding='utf-8') as handle:
            json.dump(dict(current, status='intent_recorded',
                           previous_runbook_control=read_json(state_path)['runbook_control']), handle, indent=2)
        with tempfile.NamedTemporaryFile(dir=state_path.parent, prefix='.runbook-recovery-', delete=False) as handle:
            temp = Path(handle.name)
            handle.write(updated)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, state_path.stat().st_mode & 0o777)
        require(digest(state_path.read_bytes()) == current['state_before_sha256']
                and digest(safe_path(root, PLAN).read_bytes()) == current['plan_sha256'], 'State or plan changed before replacement')
        os.replace(temp, state_path)
        temp = None
        current['status'] = ('local_existing_runbook_bound' if current['next_status'] == 'active'
                             else 'local_pending_state_restored')
        with result.open('x', encoding='utf-8') as handle:
            json.dump(current, handle, indent=2)
        return current
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', required=True)
    parser.add_argument('--assessment', required=True)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--assessment-sha256')
    args = parser.parse_args()
    try:
        report = recover(args.project_root, args.assessment, apply=args.apply, assessment_sha256=args.assessment_sha256)
    except (ValueError, OSError, TypeError, KeyError) as exc:
        # Do not emit raw errors or source contents: paths and failure text may contain secrets.
        print(json.dumps({'status': 'blocked', 'failure_class': 'local_recovery_validation',
                          'error_type': type(exc).__name__, 'creation_submitted': False,
                          'message': str(exc) if isinstance(exc, RecoveryError) else 'Unreadable or malformed recovery input; inspect retained local evidence.',
                          'next_action': 'Review local assessment bindings, evidence, prior recovery audit and file permissions; no creation POST was sent.'}))
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
