#!/usr/bin/env python3
"""Read an existing SRC ESS request using core services; never submit a job."""
import argparse
import json
from pathlib import Path
import re
import sys
from copy import deepcopy
import ess_outcome
import identity_binding
from runtime_safety import import_helper, load_helper, reject_links

ROOT = Path(__file__).resolve().parents[6]
ESS = ROOT / 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py'


class MonitoringCheckpointError(RuntimeError):
    """The observed request is retained even when its checkpoint cannot be saved."""


def load_core():
    return load_helper('src_status_core', ESS)


def track(args, core, progress=None):
    props = core.read_properties(Path(args.properties))
    if props.get('environment') != args.environment:
        raise ValueError('Selected environment does not match the properties profile')
    core.require_props(props, ['environment', 'restBaseUrl'])
    expected_target = getattr(args, 'submission_target', None)
    if expected_target:
        guard = import_helper('runbook_guard', ROOT / 'core/runbook/scripts/runbook_guard.py')
        if guard.server_identity(props['restBaseUrl']) != expected_target:
            raise ValueError('Monitoring target differs from the saved SRC submission')
    expected_profile = getattr(args, 'submission_profile', None)
    if expected_profile and identity_binding.profile_digest(props) != expected_profile:
        raise ValueError('Monitoring OAuth profile differs from the saved SRC submission')
    auth = argparse.Namespace(access_token=None, redirect_url=None, auth_code=None,
                              open_browser=True, callback_timeout=300, token_cache='auto', force_login=False)
    token = identity_binding.acquire(props, auth, getattr(args, 'expected_subject', None), provider=core.get_token)
    return ess_outcome.monitor(core, props, token, args.request_id,
        wait_seconds=args.wait_seconds, poll_interval=args.poll_interval, progress=progress,
        refresh_token=lambda: identity_binding.acquire(props, auth, getattr(args, 'expected_subject', None),
                                                       provider=core.get_token, force_login=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--properties', default=str(ROOT / 'core/auth/fusionEnv.properties'))
    parser.add_argument('--environment', required=True)
    parser.add_argument('--expected-subject', help='Optional subject context; preserve it when recorded on submission')
    parser.add_argument('--request-id', type=int, required=True)
    parser.add_argument('--wait-seconds', type=int, default=0)
    parser.add_argument('--poll-interval', type=int, default=10)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--run-directory', type=Path, help='Fresh project state/runs directory for resumed monitoring evidence')
    parser.add_argument('--submission-evidence', type=Path, help='Saved SRC submission/checkpoint for context continuity')
    args = parser.parse_args()
    if not 0 < args.request_id < 2**63 or args.wait_seconds < 0 or args.poll_interval < 1:
        raise ValueError('Require positive request ID and polling interval, nonnegative wait')
    if args.dry_run:
        print(json.dumps({'status': 'preview', 'environment': args.environment,
                          'requestId': args.request_id, 'fields': ['@full'], 'submitted': False}))
        return 0
    journal = None
    context = {}
    saved = {}
    if args.submission_evidence:
        saved = json.loads(reject_links(args.submission_evidence).read_text())
        execution = saved.get('execution_result', saved)
        context = saved.get('submission_context', saved.get('upload_job_update', saved))
        if (str(execution.get('requestId', context.get('requestId'))) != str(args.request_id)
                or context.get('environment') != args.environment):
            raise ValueError('Saved submission context differs from the selected request/environment')
        if context.get('expected_subject') is not None and context['expected_subject'] != args.expected_subject:
            raise ValueError('Monitoring principal differs from the saved submission subject')
        args.submission_target = (context.get('runbook') or {}).get('serverUrl')
        args.submission_profile = context.get('profileFingerprint')
        context = {key: context[key] for key in ('requestId', 'uploadId', 'preparationContractVersion')
                   if type(context.get(key)) is int and 0 < context[key] < 2**63}
        source = saved.get('submission_context', saved.get('upload_job_update', saved))
        for key in ('environment', 'workflowCode', 'zip_sha256', 'compiledContractSha256', 'profileFingerprint'):
            value = source.get(key)
            if isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9._-]{1,128}', value):
                context[key] = value
        if getattr(args, 'submission_target', None):
            guard = import_helper('runbook_guard', ROOT / 'core/runbook/scripts/runbook_guard.py')
            target = guard.server_identity(args.submission_target)
            if not target.startswith('https://'):
                raise ValueError('Monitoring requires a saved HTTPS submission target')
            context['runbook'] = {'serverUrl': target}
        if source.get('expected_subject') is not None:
            context['expected_subject'] = identity_binding.require_subject({}, args.expected_subject)
    last_result = ess_outcome.annotate({
        'execution_result': {'requestId': args.request_id, 'terminal': False, 'success': None,
                             **ess_outcome.safe_execution(saved.get('execution_result', {}))},
        'diagnostics': {key: saved['diagnostics'][key]
                        for key in ('elapsed_wait_seconds', 'wait_seconds', 'poll_interval', 'timed_out_waiting')
                        if type(saved.get('diagnostics', {}).get(key)) in (int, float, bool)},
        'submission_context': context}, args.environment, args.request_id)

    def record_failure(result, stage, failure_class):
        result.setdefault('diagnostics', {}).update(stage=stage, failure_class=failure_class,
            recommended_action='Preserve this known request/result; repair local evidence or resume monitoring without resubmitting')
        result.setdefault('errors', []).append({'stage': stage, 'failure_class': failure_class})
        if not result['execution_result'].get('terminal'):
            result['ess_outcome']['message'] = 'ESS job is submitted; monitoring was interrupted. Resume the same request.'

    def persist(result):
        if journal:
            try:
                journal.save(result)
            except Exception:
                record_failure(result, 'ess_checkpoint', 'artifact_persistence')
                return False
        return True

    if args.run_directory:
        if not args.submission_evidence:
            raise ValueError('Durable monitoring requires the saved submission evidence')
        from deployment_journal import Journal
        journal = Journal(args.run_directory)
        if not persist(last_result):
            print(json.dumps(last_result, indent=2))
            return 1
    def progress(result):
        nonlocal last_result
        result['submission_context'] = context
        last_result = deepcopy(result)
        if not persist(last_result):
            raise MonitoringCheckpointError('Monitoring checkpoint could not be saved')
        print(json.dumps({'progress': result['ess_outcome']}), file=sys.stderr, flush=True)
    try:
        result = track(args, load_core(), progress)
    except Exception as exc:
        result = last_result
        if not isinstance(exc, MonitoringCheckpointError):
            record_failure(result, 'ess_tracking', 'transport_or_environment')
            persist(result)
        print(json.dumps(result, indent=2))
        return 1
    result['submission_context'] = context
    persisted = persist(result)
    print(json.dumps(result, indent=2))
    if not persisted:
        return 1
    if result['execution_result']['terminal'] and result['execution_result']['success'] is False:
        return 4
    return 3 if result['diagnostics']['timed_out_waiting'] else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        print(json.dumps({'status': 'failed', 'stage': 'ess_tracking',
                          'recommended_action': 'Inspect core diagnostics and resume the same request ID; never resubmit'}))
        raise SystemExit(1)
