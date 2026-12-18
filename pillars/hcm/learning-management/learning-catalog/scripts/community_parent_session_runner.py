#!/usr/bin/env python3
"""Create one Community through Core, then verify its receipt-bound continuation.

The first input is {"command":"start","request":<reviewed parent intent>}.
Core's exact preview needs a later {"command":"approve","user_authorized":true}.
--resume performs only accepted-receipt reads. It cannot create or approve.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
from self_paced_platform import acquire_lock, release_lock

import community_parent_session as S
from community_parent_session import H, Q, W, require, fingerprint
from community_membership_ess_lookup import diagnostic
import catalog_import
import catalog_intake_source

REPO = W.R.REPO


def parser():
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument('--project', type=Path, required=True)
    value.add_argument('--task', choices=tuple(Q.P.TASKS), required=True)
    value.add_argument('--task-context', type=Path, required=True)
    value.add_argument('--sequence', type=int, required=True)
    value.add_argument('--properties', type=Path, required=True)
    value.add_argument('--run-config', type=Path, required=True)
    value.add_argument('--output', type=Path, required=True)
    value.add_argument('--resume', action='store_true')
    value.add_argument('--dry-run', action='store_true', help='Resolve and qualify baseline reads without starting Core or submitting.')
    value.add_argument('--poll-seconds', type=int, default=30)
    value.add_argument('--wait-seconds', type=int, default=1800)
    return value


def target(args):
    provider = W.LiveProvider(args.project, task=args.task)
    require(args.properties.resolve() == provider.properties.resolve(),
            'Parent host must use the selected provider properties.')
    guard = W.H.shared('community_parent_session_guard', 'core/runbook/scripts/runbook_guard.py')
    bound = guard.require_project_runbook(args.project)
    require(bound['serverUrl'] == provider.host and str(bound['workerJourneyId']) == provider.runbook_ref,
            'Parent provider and active Run Book differ.', 'approval blocker')
    metadata = W.H.shared('community_parent_session_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
    require(str(metadata.read_run_id(args.run_config)) == provider.runbook_ref,
            'Load run config differs from the active Run Book.', 'approval blocker')
    return provider, bound


def core_arguments(args, source):
    return SimpleNamespace(source=[source], task_context=args.task_context,
        task_name=Q.P.TASKS[args.task][0], sequence=args.sequence, properties=args.properties,
        run_config=args.run_config, business_object=None, path_number_override=[],
        ignore_path_numbers=False, mapping_edit=[], accept_mapping_review=False,
        token_cache=Path('auto'), no_open_browser=True, waive_task_readiness=False)


def monitor(args, adapter, checkpoint, *, emit, clock=time.monotonic, pause=time.sleep):
    loader = W.H.shared('community_parent_session_status', 'core/data-loader/scripts/get_data_load_info.py')
    start = clock()
    emit({'state': 'monitoring', 'receipt': checkpoint['receipt'],
          'message': 'Checking the accepted load and parent every 30 seconds. Stop monitoring at any time; resume never resubmits.'})
    while True:
        args._stage = 'accepted_parent_readback'
        # Fresh bounded read scope, same selected target; no evidence timestamp reset.
        provider, _ = target(args)
        adapter = S.ParentSession.restore(adapter.saved, provider=provider)
        raw = loader.get_data_load_info(checkpoint['receipt']['RequestId'], config_path=args.properties,
            auth_options={'token_cache': 'auto', 'open_browser': False, 'callback_timeout': 25})
        result = adapter.observe(raw)
        H.persist(args.output, {**checkpoint, 'status': result['status'], 'result': result})
        emit({'state': result['status'], 'result': result})
        if result['status'] not in ('load_pending', 'pending_parent_readback'):
            return 0 if result['status'] == 'current_state_verified_for_continuation' else 2
        elapsed = clock() - start
        if elapsed >= args.wait_seconds:
            result = {**checkpoint, 'status': 'readback_timeout', 'failure_class': 'process timeout',
                      'stage': args._stage, 'last_result': result, 'elapsed_wait_seconds': round(elapsed, 2),
                      'next_action': 'Resume this accepted receipt; never replay create.'}
            H.persist(args.output, result); emit(result)
            return 2
        pause(min(args.poll_seconds, args.wait_seconds - elapsed))


def execute(args, *, incoming, emit):
    H.processing.runtime_preflight()
    require(0 < args.poll_seconds <= 60 and 0 < args.wait_seconds <= 1800,
            'Use bounded monitoring intervals and wait budget.')
    require(not (args.resume and args.dry_run), 'Choose resume or dry-run.')
    args._stage = 'parent_preflight'
    provider, binding = target(args)
    if args.resume:
        require(args.output.is_file(), 'An accepted parent checkpoint is required.')
        checkpoint = json.loads(args.output.read_text())
        require(checkpoint.get('source') == S.SOURCE and isinstance(checkpoint.get('receipt'), dict),
                'Uncertain parent submission requires reconciliation, not replay.')
        saved = H.private_manifest(checkpoint['private_state_path'])
        require(fingerprint(saved) == checkpoint['private_state_sha256']
                and saved['receipt'] == checkpoint['receipt']
                and saved['context']['binding'] == checkpoint['binding']
                and saved['context']['task'] == checkpoint['task'], 'Parent recovery evidence differs.')
        adapter = S.ParentSession.restore(saved, provider=provider)
        return monitor(args, adapter, checkpoint, emit=emit)
    require(not args.output.exists(), 'Attempt already exists; resume its accepted receipt.')
    for path in args.output.parent.glob('*.json'):
        if path.name.endswith('.diagnostic.json'):
            continue
        require(not path.is_symlink() and path.stat().st_size <= H.MAX_EVENT_BYTES, 'Unsafe parent checkpoint.')
        prior = json.loads(path.read_text())
        require(prior.get('status') == 'current_state_verified_for_continuation',
                'Reconcile the previous parent attempt before a new create.', 'approval blocker')
    first = H.read_event(incoming)
    require(set(first) == {'command', 'request'} and first['command'] == 'start',
            'Start with reviewed parent intent, not saved evidence.')
    proposal = W.resolve(first['request'], provider)
    require(len(proposal['rows']) == 1, 'Select one parent create per continuation session.')
    row = W.selected(proposal, proposal['rows'][0]['row_id'], args.task)
    require(row['operation'] == 'create', 'This host supports single-parent creation.')
    # Qualify read access and complete candidate discovery before starting Core.
    baseline = Q.capture_baseline(row, W.parent_scope(provider))
    S.qualify_registration(row, provider)
    if args.dry_run:
        emit({'state': 'ready_for_session_capture', 'task': args.task, 'binding': Q.binding(provider),
              'candidate_count': len(baseline), 'external_mutations': False,
              'message': 'Local intent and live baseline checks passed; Core capture and exact approval remain required.'})
        return 0
    fields = row['loader_fields']
    source = catalog_intake_source.stage(args.task, [{'discriminator': 'learningCommunities',
        'headers': list(fields), 'rows': [list(fields.values())]}], directory=Path(tempfile.gettempdir()).resolve())
    core = None
    try:
        core = subprocess.Popen(catalog_import.build_command(core_arguments(args, source)),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        def send(value):
            core.stdin.write(json.dumps(value) + '\n'); core.stdin.flush()
            return H.read_core_event(core.stdout)
        event = H.read_core_event(core.stdout)
        while event.get('state') == 'validating':
            event = H.read_core_event(core.stdout)
        require(event.get('state') == 'awaiting_task_rules', 'Expected Core captured task input.')
        catalog_intake_source.discard(source); source = None
        adapter = S.ParentSession(core, event, proposal=proposal, row_id=row['row_id'],
                                  provider=W.parent_scope(provider), runbook_binding=binding)
        require(adapter.context['baseline'] == baseline, 'Candidate state changed during capture; cancel and resolve again.')
        adapter.rules_accepted(core, send(adapter.rules_command()))
        emit(adapter.preview(core, send({'command': 'preview'})))
        command = H.read_event(incoming)
        if command == {'command': 'cancel'}:
            emit(send(command)); return 0
        args._stage = 'parent_approval'
        # Recheck project/config binding at the last boundary before dispatch.
        current, current_binding = target(args)
        require(Q.binding(current) == adapter.context['binding'] and current_binding == binding,
                'Project target changed before approval.', 'approval blocker')
        approve = adapter.approval_command(core, command)
        folder = Path(tempfile.mkdtemp(prefix='community-parent-'))
        private = folder / 'readback.json'
        pending = {'source': S.SOURCE, 'context': adapter.context,
                   'context_sha256': adapter.context_sha, 'receipt': None, 'accepted_at': None}
        H.persist(private, pending, create=True)
        recovery = {'private_state_path': str(private), 'private_state_sha256': fingerprint(pending)}
        H.persist(args.output, {**adapter.redacted('submission_uncertain'), **recovery}, create=True)
        args._stage = 'parent_submission'
        answer = send(approve)
        checkpoint = adapter.accept(core, answer)
        emit({'state': 'accepted', 'receipt': checkpoint['receipt'], 'markdown': answer['markdown']})
        # Record acceptance before private persistence; failures never permit replay.
        H.persist(args.output, {**checkpoint, **recovery})
        H.persist(private, adapter.saved)
        checkpoint.update(private_state_path=str(private), private_state_sha256=fingerprint(adapter.saved))
        H.persist(args.output, checkpoint)
        return monitor(args, adapter, checkpoint, emit=emit)
    finally:
        if source is not None:
            catalog_intake_source.discard(source)
        if core is not None:
            if core.stdin: core.stdin.close()
            try: core.wait(timeout=5)
            except subprocess.TimeoutExpired: core.terminate()
            if core.stdout: core.stdout.close()


def run(args, *, incoming, emit):
    project = args.project.resolve(strict=True)
    require(project.is_relative_to((REPO / 'project').resolve()), 'Select an existing project workspace.')
    directory = project / 'state/community-parent/attempts'
    candidate = args.output.absolute()
    require(not any(p.is_symlink() for p in (candidate, *candidate.parents)), 'Unsafe parent checkpoint path.')
    require(candidate.resolve().parent == directory, 'Use project/state/community-parent/attempts for checkpoints.')
    directory.mkdir(parents=True, exist_ok=True)
    args.project, args.output = project, candidate.resolve()
    args._validated_output = args.output
    lock_path = directory.parent / 'session.lock'
    require(not lock_path.is_symlink(), 'Unsafe parent session lock.')
    with lock_path.open('a') as lock:
        acquire_lock(lock)
        try: return execute(args, incoming=incoming, emit=emit)
        finally: release_lock(lock)


def main(argv=None):
    args = parser().parse_args(argv)
    emit = lambda value: print(json.dumps(value), flush=True)
    try:
        return run(args, incoming=sys.stdin, emit=emit)
    except H.CoreSessionStopped as error:
        emit(error.event)
        save_diagnostic(args, error.event)
        return 0 if error.event.get('state') == 'cancelled' else 2
    except (Exception, KeyboardInterrupt) as error:
        detail = diagnostic(error, getattr(args, '_stage', 'parent_preflight'))
        result = {'state': 'monitoring_stopped' if isinstance(error, KeyboardInterrupt) else 'blocked', **detail,
                  'message': 'Retain the accepted receipt. Resume only its readback; never replay a successful or uncertain create.'}
        save_diagnostic(args, result)
        emit(result)
        return 2


def save_diagnostic(args, value):
    output = getattr(args, '_validated_output', None)
    if output is not None:
        try:
            H.persist(output.with_suffix('.diagnostic.json'), value)
        except Exception:
            # Best-effort reporting must not replace the original failure.
            # Do not serialize the persistence exception: it may contain private data.
            value['diagnostic_persistence'] = 'failed'


if __name__ == '__main__':
    raise SystemExit(main())
