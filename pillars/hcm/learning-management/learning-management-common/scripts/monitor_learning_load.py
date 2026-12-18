#!/usr/bin/env python3
"""Bounded Learning-owned monitoring of an accepted Core Data Loader request.

No upload, initiation or retry of a write is performed. Core owns status reads,
diagnostics and reports; the calling Learning skill owns configuration readback.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
import json
import sys
import time
from pathlib import Path


class TargetChanged(ValueError):
    failure_class = 'transport/environment'


def assess(result):
    rows = result.get('dataSets')
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('Core status response lacks dataSets')
    states = [str(row.get('DataSetStatus') or row.get('DataSetStatusMeaning') or '').strip().upper()
              for row in rows]
    failures = ('ERROR', 'FAIL', 'CANCEL', 'ABORT')
    warnings = ('WARN', 'PARTIAL')
    if any(any(marker in state for marker in failures + warnings) for state in states):
        return 'failed'
    if rows and all(state in ('ORA_SUCCESS', 'SUCCESS', 'SUCCEEDED', 'COMPLETED', 'COMPLETE') for state in states):
        # A completed request with failed rows is not successful configuration.
        if result.get('errorCount', 0) or result.get('dataSetErrors'):
            return 'failed'
        for row in rows:
            count = row.get('ObjectErrorCount')
            if count not in (None, '') and int(count) != 0:
                return 'failed'
            total, loaded = row.get('ObjectTotalCount'), row.get('ObjectLoadedCount')
            if total not in (None, '') and loaded not in (None, '') and int(total) != int(loaded):
                return 'failed'
        return 'loaded'
    return 'pending'  # Empty, missing and unknown statuses never imply success.


def monitor(get_status, *, interval=10, timeout=600, clock=time.monotonic,
            sleep=time.sleep, emit=lambda event: None):
    if not 1 <= interval <= 60 or not interval <= timeout <= 3600:
        raise ValueError('Use interval 1..60 and timeout interval..3600 seconds')
    start, last, previous, checks = clock(), None, None, 0
    while clock() - start < timeout:
        try:
            last = get_status()
            state = assess(last)
        except Exception as exc:
            # Core owns OAuth recovery. Do not retry an unknown read failure here.
            return {'status': 'blocked', 'failure_class': getattr(exc, 'failure_class', 'Fusion API'),
                    'checks': checks, 'elapsedSeconds': round(clock() - start, 3),
                    'nextAction': 'check_original_request', 'lastResult': last}
        checks += 1
        elapsed = round(clock() - start, 3)
        summary = {'status': state, 'checks': checks, 'elapsedSeconds': elapsed}
        fingerprint = (state, tuple((r.get('DataSetStatus'), r.get('DataSetStatusMeaning'),
                                      r.get('ObjectLoadedCount'), r.get('ObjectErrorCount'))
                                     for r in last['dataSets']))
        if fingerprint != previous:
            emit(summary)
            previous = fingerprint
        if state in ('loaded', 'failed'):
            return {**summary, 'nextAction': 'verify_configuration' if state == 'loaded'
                    else 'report_failure_and_diagnostics', 'lastResult': last}
        remaining = timeout - (clock() - start)
        if remaining > 0:
            sleep(min(interval, remaining))
    return {'status': 'timeout', 'failure_class': 'process timeout', 'checks': checks,
            'elapsedSeconds': round(clock() - start, 3), 'nextAction': 'check_original_request',
            'lastResult': last}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request-id', required=True)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--interval', type=int, default=10)
    parser.add_argument('--timeout', type=int, default=600)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    root = next(p for p in Path(__file__).resolve().parents if (p / 'core/data-loader/scripts').is_dir())
    stage = 'input validation'
    try:
        if not args.request_id.isdigit() or int(args.request_id) < 1:
            raise ValueError('Use the accepted initiation Request ID')
        project = args.project.resolve()
        if project.parent != (root / 'project').resolve() or project.name == '_template':
            raise ValueError('Use the active project workspace')
        if not 1 <= args.interval <= 60 or not args.interval <= args.timeout <= 3600:
            raise ValueError('Invalid polling interval or timeout')
        sys.path.insert(0, str(root / 'core/data-loader/scripts'))
        import get_data_load_info as core
        import data_loader_metadata as metadata
        state = json.loads((project / 'state/project-state.json').read_text())
        control = state['runbook_control']
        host = learning_security.checked_config(metadata.read_config())['host']
        def require_target():
            if control['status'] != 'active' or control['server_url'].rstrip('/') != learning_security.checked_config(metadata.read_config())['host'].rstrip('/') or host != learning_security.checked_config(metadata.read_config())['host']:
                raise TargetChanged('Project and configured target differ or changed during monitoring')
        require_target()
        if args.dry_run:
            print(json.dumps({'status': 'validated', 'externalCalls': False,
                              'requestId': args.request_id, 'interval': args.interval, 'timeout': args.timeout}))
            return 0
        def get_status():
            require_target()
            result = core.get_data_load_info(args.request_id)
            require_target()
            return result
        result = monitor(get_status, interval=args.interval, timeout=args.timeout,
                         emit=lambda event: print(json.dumps({'event': 'status_changed', **event}), flush=True))
        payload = result.pop('lastResult')
        if payload is not None:
            stage = 'artifact persistence'
            # Use existing Core log writers; never persist raw status snapshots.
            destination = project / 'exports' / ('load-status-' + args.request_id)
            for writer in (core.write_fsm_process_logs, core.write_fbdi_process_logs,
                           core.write_non_fsm_error_logs, core.write_cx_import_error_logs):
                writer(payload, destination)
            print(core.data_loader_report.render_status_report(payload, status_only=True), flush=True)
        print(json.dumps({**result, 'requestId': args.request_id, 'environmentOrigin': host}), flush=True)
        return 0 if result['status'] == 'loaded' else 2
    except Exception as exc:
        print(json.dumps({'status': 'blocked', 'requestId': args.request_id,
                          'failure_class': getattr(exc, 'failure_class', stage),
                          'message': 'Monitoring could not complete; use Core diagnostics for the original request. No load was resubmitted.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
