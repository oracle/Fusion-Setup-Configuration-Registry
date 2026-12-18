"""Attached, read-only SPL receipt monitor. No loader initiation or replay route."""
import argparse
from copy import deepcopy
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import signal
import time
import subprocess
import sys

from catalog_foundations import FoundationReads
from community_create_handoff import shared
from course_parent_readback import timestamp
import self_paced_run_state as state
import self_paced_load_result as result
from self_paced_load_session import validate_record
from community_create_resolver import REPO
from self_paced_platform import acquire_lock, release_lock


@contextmanager
def exclusive_checkpoint(path):
    """Reject another attached monitor for this receipt checkpoint, not just threads."""
    with Path(str(path) + '.monitor.lock').open('a') as lock:
        try:
            acquire_lock(lock)
        except BlockingIOError as exc:
            raise ValueError('SPL-MONITOR: this checkpoint already has an attached monitor') from exc
        try:
            yield
        finally:
            release_lock(lock)


def run(request, attempt, reader, save, *, clock=lambda: datetime.now(timezone.utc),
        sleep=time.sleep, monotonic=time.monotonic, stopped=lambda: False):
    """One synchronous read at a time; persist dispatch before transport.

    reader returns (receipt-bound load, optional qualified ESS hierarchy).
    In-flight Core reads retain their own transport timeout; no further reads
    are dispatched after the local deadline. SIGINT preserves the same receipt.
    """
    current = deepcopy(attempt)
    state.check_binding(request, current['monitor'])
    if current.get('submission'):
        if validate_record(request, current['submission']) != current['monitor']['receipt']:
            raise ValueError('SPL-MONITOR: checkpoint receipt differs from retained acceptance')
    remaining = max(0, (timestamp(current['monitor']['deadline']) - clock()).total_seconds())
    end = monotonic() + min(state.DEADLINE, remaining)
    try:
        while True:
            now = clock()
            if current['monitor']['status'] != 'monitoring':
                break
            if stopped():
                current['monitor'] = state.stop(request, current['monitor'], 'stopped')
                break
            action = state.next_step(request, current['monitor'], now)
            if action['action'] == 'stop':
                if action['reason'] == 'timed_out':
                    current['monitor'] = state.stop(request, current['monitor'], 'timed_out')
                break
            if monotonic() >= end:
                current['monitor'] = state.stop(request, current['monitor'], 'timed_out')
                break
            if action['action'] == 'wait':
                sleep(min(1, action['seconds'], end - monotonic()))
                continue
            dispatched = now.isoformat()
            poll = {'dispatched_at': dispatched, 'status': 'in_flight'}
            current.setdefault('polling_history', []).append(poll)
            save(current)  # durable dispatch even if the read is interrupted
            load, ess = reader(current['monitor']['receipt'])
            observed = clock().isoformat()
            current['monitor'] = state.record(request, current['monitor'], load, observed,
                                               ess=ess, dispatched_at=dispatched)
            poll.update(observed_at=observed, status=load['status'],
                        settlement=current['monitor']['execution_settlement'])
            save(current)
    except KeyboardInterrupt:
        current['monitor'] = state.stop(request, current['monitor'], 'interrupted')
    except Exception as exc:
        # Retain uncertainty; never store an arbitrary exception body or token.
        current['monitor'] = state.stop(request, current['monitor'], 'interrupted')
        current['monitor_error'] = {'class': type(exc).__name__, 'stage': 'monitor',
            'failure_class': 'auth/authz' if getattr(exc, 'http_status', None) in (401, 403)
                             else 'transport/environment' if isinstance(exc, (OSError, TimeoutError))
                             else 'catalog_mismatch',
            'next_action': 'Reconcile through Core readers and resume this receipt; never resubmit.'}
    save(current)
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--request', required=True, type=Path)
    parser.add_argument('--checkpoint', required=True, type=Path)
    parser.add_argument('--evidence', type=Path, help='Original preapproval evidence bound to the accepted session')
    parser.add_argument('--resume', action='store_true', help='Resume the same receipt; never submit')
    parser.add_argument('--check-once', action='store_true', help='One settlement read without restarting monitoring')
    parser.add_argument('--operator-inventory', type=Path, help='Attributed complete operator inventory; fresh Core states are read independently')
    args = parser.parse_args()
    project = args.project.resolve(strict=True)
    for path in (args.request, args.checkpoint, *([args.operator_inventory] if args.operator_inventory else []), *([args.evidence] if args.evidence else [])):
        path.resolve(strict=True).relative_to(project)
    with exclusive_checkpoint(args.checkpoint):
        code=execute(args, project)
        latest=json.loads(args.checkpoint.read_text())
        if (args.evidence and not args.check_once
                and latest.get('submission',{}).get('binding',{}).get('operation') in ('create', 'update')
                and latest.get('monitor',{}).get('status') not in ('monitoring','timed_out','interrupted','stopped')):
            from self_paced_session_runner import complete_single
            return complete_single(project,args.checkpoint,args.request,args.evidence)
        return code


def execute(args, project):
    """Read and update the checkpoint only while holding its exclusive lock."""
    request = json.loads(args.request.read_text())
    attempt = json.loads(args.checkpoint.read_text())
    reads = FoundationReads(project, 'manage-self-paced-learning')
    target = {k: str(getattr(reads, k)) for k in ('host', 'environment', 'runbook_ref')}
    if target != {k: request[k] for k in target}:
        raise ValueError('SPL-MONITOR: current target differs from receipt binding')
    provider = shared('spl_attached_status', 'core/data-loader/scripts/get_data_load_info.py')
    registration_evidence = None
    if getattr(args, 'evidence', None):
        from self_paced_evidence import EvidenceStore
        original = EvidenceStore(project).load(args.evidence)
        registration_evidence = original.get('read_observations', {}).get('loader_registration')
    attestation = None
    if args.operator_inventory:
        # The inventory never supplies state or authority. Verify the active
        # principal through the existing declared identity reader first.
        from catalog_identity import collect
        verified_request, identity = collect(request)
        if (state.binding(verified_request) != state.binding(request)
                or identity['identity'].get('userName') != request['principal']):
            raise ValueError('SPL-ESS: current principal differs from this request')
        attestation = json.loads(args.operator_inventory.read_text())
    def ess_reader(key):
        command = [sys.executable, '-B', str(REPO / 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py'),
                   '--request-id', key, '--wait-seconds', '0', '--full-status', '--no-open-browser', '--callback-timeout', '1']
        owner = subprocess.run(command, capture_output=True, text=True, timeout=75)
        if owner.returncode not in (0, 4):
            raise ValueError('SPL-ESS: Core individual status read unavailable; retain the receipt')
        return json.loads(owner.stdout)
    if args.resume:
        attempt['monitor'] = state.resume(request, attempt['monitor'], datetime.now(timezone.utc))
    def reader(receipt):
        raw = provider.get_data_load_info(receipt['RequestId'], auth_options={'open_browser': False})
        observed = datetime.now(timezone.utc).isoformat()
        load = result.observe(request, receipt, raw, observed, reader_target=target,
                              submission=attempt.get('submission'), registration_evidence=registration_evidence)
        state.persist(args.checkpoint.parent / 'load.json', load, project)
        execution = None
        if attestation is not None:
            execution = state.collect_operator_execution(request, attempt['monitor'], attestation, ess_reader,
                lambda: datetime.now(timezone.utc), reader_target={**target, 'principal': request['principal']})
            state.persist(args.checkpoint.parent / 'settlement-evidence.json', execution, project)
        return load, execution
    def save(value):
        state.persist(args.checkpoint, value, project)
        monitor = value['monitor']
        print(json.dumps({'state': monitor['status'], 'receipt': monitor['receipt'],
                          'last_dispatch': monitor.get('last_dispatch'),
                          'settlement': monitor.get('execution_settlement')}), flush=True)
    def interrupt(*_):
        raise KeyboardInterrupt()
    previous = signal.signal(signal.SIGTERM, interrupt)
    try:
        if args.check_once:
            dispatch = datetime.now(timezone.utc).isoformat()
            load, execution = reader(attempt['monitor']['receipt'])
            attempt['monitor'] = state.record(request, attempt['monitor'], load, datetime.now(timezone.utc).isoformat(),
                                              ess=execution, dispatched_at=dispatch)
            save(attempt)
            final = attempt
        else:
            final = run(request, attempt, reader, save)
    finally:
        signal.signal(signal.SIGTERM, previous)
    return 0 if final['monitor'].get('terminal_outcome') == 'succeeded' else 2


if __name__ == '__main__':
    raise SystemExit(main())
