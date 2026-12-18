"""Explicit, read-only Course receipt monitoring. Never initiates or retries loads."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import signal
import time

from catalog_foundations import FoundationReads
from community_create_handoff import shared, read_json, inside
from course_parent_readback import timestamp
from self_paced_monitor import exclusive_checkpoint
import course_load_result as result
import course_run_state as state
import course_submission as submission
import course_write_handoff as handoff


def start(request, record, *, submit_only=False):
    return state.start(request, record['receipt'], record['accepted_at'], submission=record, submit_only=submit_only)


def run(request, monitor, reader, save, *, clock=lambda: datetime.now(timezone.utc),
        sleep=time.sleep, monotonic=time.monotonic, stopped=lambda: False):
    current = deepcopy(monitor)
    submission.validate(request, current['submission'])
    end = monotonic() + min(state.DEADLINE, max(0, (timestamp(current['deadline']) - clock()).total_seconds()))
    try:
        while current['status'] == 'monitoring':
            if stopped():
                current = state.stop(request, current); break
            action = state.next_step(request, current, clock())
            if action['action'] == 'stop' or monotonic() >= end:
                current = state.stop(request, current, 'timed_out'); break
            if action['action'] == 'wait':
                sleep(min(1, action['seconds'], end - monotonic())); continue
            current['last_dispatch'] = clock().isoformat()
            save(current)  # Persistence failure blocks the read too.
            load = reader(current['receipt'])
            if stopped():
                current = state.stop(request, current); break
            current = state.record(request, current, load, clock().isoformat())
            save(current)
    except KeyboardInterrupt:
        current = state.stop(request, current, 'interrupted')
    except Exception as exc:
        current = state.stop(request, current, 'interrupted')
        current['diagnostic'] = state.diagnostic(request, 'monitor', exc)
    save(current)
    return current


def check_once(request, monitor, reader, save, *, clock=lambda: datetime.now(timezone.utc)):
    current = deepcopy(monitor)
    try:
        current['last_dispatch'] = clock().isoformat()
        save(current)
        load = reader(current['receipt'])
        current = state.record(request, current, load, clock().isoformat())
    except KeyboardInterrupt:
        current = state.stop(request, current, 'interrupted')
    except Exception as exc:
        current = state.stop(request, current, 'interrupted')
        current['diagnostic'] = state.diagnostic(request, 'monitor', exc)
    save(current)
    return current


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'request', 'checkpoint', 'task-context', 'properties', 'run-config'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--evidence', type=Path, help='Original preapproval evidence for optional post-processing qualification')
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--monitor', action='store_true', help='Start automatic monitoring after accepted initiation')
    choice.add_argument('--check-once', action='store_true')
    choice.add_argument('--resume', action='store_true', help='Explicitly request a new bounded monitoring window')
    args = parser.parse_args(argv)
    try:
        project = args.project.resolve(strict=True)
        if any(not inside(p, project) for p in (args.request, args.checkpoint, args.task_context)):
            raise ValueError('CRS-MONITOR: selected project evidence required')
        if args.evidence is not None and not inside(args.evidence, project):
            raise ValueError('CRS-MONITOR: original evidence must be in the selected project')
        with exclusive_checkpoint(args.checkpoint):
            request, attempt = read_json(args.request), read_json(args.checkpoint)
            _, _, _, runbook = handoff.selected(project, args.task_context, request)
            reads = FoundationReads(project, 'manage-courses', properties=args.properties)
            target = {k: str(getattr(reads, k)) for k in ('host', 'environment', 'runbook_ref')}
            metadata = shared('course_monitor_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
            if target != {k: request[k] for k in target} or str(metadata.read_run_id(args.run_config)) != runbook['workerJourneyId']:
                raise ValueError('CRS-MONITOR: target or Run Book differs')
            record = attempt['submission']  # Unresolved attempts need reconciliation first, never a new load.
            submission.validate(request, record)
            registration = (read_json(args.evidence).get('read_observations', {}).get('loader_registration')
                            if args.evidence is not None else None)
            current = attempt.get('monitor') or start(request, record, submit_only=args.check_once or args.resume)
            if args.monitor and current['status'] != 'monitoring':
                raise ValueError('CRS-MONITOR: initial monitoring already stopped; use --resume for this receipt')
            if args.resume:
                current = state.resume(request, current, datetime.now(timezone.utc))
            provider = shared('course_monitor_core', 'core/data-loader/scripts/get_data_load_info.py')
            def reader(receipt):
                raw = provider.get_data_load_info(receipt['RequestId'], config_path=args.properties,
                                                  auth_options={'open_browser': False})
                return result.observe(request, record, raw, datetime.now(timezone.utc).isoformat(),
                                      reader_target=target, registration_evidence=registration)
            def save(value):
                attempt['monitor'] = value
                state.persist(args.checkpoint, attempt, project)
            def interrupt(*_): raise KeyboardInterrupt()
            previous = signal.signal(signal.SIGTERM, interrupt)
            try:
                if args.check_once:
                    current = check_once(request, current, reader, save)
                else:
                    current = run(request, current, reader, save)
            finally:
                signal.signal(signal.SIGTERM, previous)
            print(json.dumps({'state': current['status'], 'receipt': current['receipt'],
                'last_check': current['last_check'], 'business_verified': False, 'automaticRetry': False}))
            return 0 if current['last_load'] and result.completed(request, record, current['last_load']) else 2
    except Exception:
        print(json.dumps({'state': 'blocked', 'message': 'Resolve Course receipt, target, diagnostics or persistence; never resubmit.',
                          'automaticRetry': False}))
        return 2


if __name__ == '__main__': raise SystemExit(main())
