"""Read-only Communicate Plan Copy monitoring without a workbook or ZIP."""
from dataclasses import replace
import argparse
import contextlib
import json
from pathlib import Path
import sys

import plan_copy_session as adapter


class ReadOnlyTransport:
    def __init__(self, transport):
        self.transport = transport
        self.props = transport.props

    def request(self, method, *args, **kwargs):
        if method != 'GET':
            raise ValueError('Monitoring permits GET requests only.')
        return self.transport.request(method, *args, **kwargs)


def monitor(importer, transport, contract, args):
    readonly = ReadOnlyTransport(transport)
    path = contract.operations['parent'].replace('{plCopyId}', str(args.pl_copy_id))
    parent = readonly.request('GET', path, expected={200}, stage='monitor-identity').body
    if not isinstance(parent, dict) or parent.get('Name') != args.import_name:
        raise ValueError('Plan Copy ID does not match the retained Communicate import name.')
    if not args.import_name.startswith('COMM_ELIG_'):
        raise ValueError('Monitoring requires a Communicate import identity.')
    return importer.resume_import_after_mapping(
        session=readonly, contract=contract, pl_copy_id=args.pl_copy_id,
        mapping_request_id=args.mapping_request_id, wait_seconds=args.wait_seconds,
        poll_interval=args.poll_interval)


def parse_args(argv, sessions):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pl-copy-id', type=int, required=True)
    parser.add_argument('--mapping-request-id', type=int, required=True)
    parser.add_argument('--import-name', required=True)
    parser.add_argument('--task-context', type=Path, required=True)
    parser.add_argument('--sequence', type=int, required=True)
    parser.add_argument('--run-config', type=Path, default=sessions.loader.DEFAULT_RUN_CONFIG)
    parser.add_argument('--wait-seconds', type=int, default=300)
    parser.add_argument('--poll-interval', type=int, default=10)
    sessions.metadata.add_oauth_arguments(parser)
    parser.set_defaults(open_browser=False)
    args = parser.parse_args(argv)
    if min(args.pl_copy_id, args.mapping_request_id, args.sequence) < 1:
        parser.error('Import IDs and sequence must be positive.')
    if args.wait_seconds < 0 or not 1 <= args.poll_interval <= 60:
        parser.error('Wait must be nonnegative and polling interval must be 1–60 seconds.')
    if not args.import_name.startswith('COMM_ELIG_'):
        parser.error('--import-name must be the retained COMM_ELIG_ import name.')
    return args


def execute(args, sessions):
    config = sessions.loader.read_config(args.properties, **sessions.metadata.oauth_kwargs(args))
    hook = sessions.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    run_id = sessions.metadata.read_run_id(args.run_config)
    if str(run_id) != binding['workerJourneyId'] or hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/'):
        raise ValueError('Selected project does not match the configured environment and Run Book.')
    plan = hook.data_load(args.task_context, adapter.TASK_NAME, args.sequence, False)['taskValidation']
    if plan.get('taskCode') != adapter.TASK_CODE or plan.get('skillPath') != str(adapter.SKILL.relative_to(adapter.ROOT) / 'SKILL.md'):
        raise ValueError('Monitoring requires the Communicate task context.')
    importer = adapter.module_at('communicate_monitor_parent', adapter.PARENT / 'scripts/eligibility.py').plan_copy_import
    try:
        contract = replace(importer.load_openapi_contract(adapter.PARENT / 'references/plan-copy.openapi.json'), base_url=config['host'])
        try:
            transport = importer.FusionSession(config['auth'].properties, args)
        except Exception as exc:
            raise importer.PlanCopyImportError('auth/authz', 'oauth-login', 'Unable to obtain OAuth authorization.') from exc
        result = monitor(importer, transport, contract, args)
        return {'state': 'success', 'environment': config['host'], 'recovery': result}, 0
    except importer.PlanCopyImportError as exc:
        return {'state': 'failure', 'failureClass': exc.failure_class, 'stage': exc.stage,
                'environment': config['host'], 'recovery': exc.identifiers}, 1


def main(argv=None):
    sessions = adapter.load_core_sessions()
    args = parse_args(argv, sessions)
    try:
        with contextlib.redirect_stdout(sys.stderr):
            event, code = execute(args, sessions)
    except (ValueError, OSError, sessions.Error):
        event, code = {'state': 'failure', 'failureClass': 'input_validation',
                       'stage': 'monitor-preflight', 'message': 'Monitoring preflight failed; verify target, task context and retained import identity.'}, 1
    print(json.dumps(event))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
