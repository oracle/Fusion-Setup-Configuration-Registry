"""One Course load for creates, updates or activations over Core's live session."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading

from catalog_session_transport import read_event, Events, terminal_diagnostic
from catalog_access import binding
from catalog_foundations import FoundationReads
from community_create_handoff import REPO, shared, inside, read_json
import course_load_session as session
import course_write_handoff as handoff
import course_run_state as state
import course_workbook as workbook
from self_paced_session_runner import retained_terminal

MAX_EVENT = 40 * 1024 * 1024


def attempt_marker(request, path, project):
    """Reserve before the first possible write. Existing attempts never replay."""
    path = Path(path).resolve()
    if not inside(path, project) or path.exists():
        raise ValueError('CRS-NO-REPLAY: existing attempt or unsafe checkpoint')
    value = {'row_id': state.safe_id(request['row_id']), 'binding': binding(request),
             'status': 'submission_uncertain', 'started_at': datetime.now(timezone.utc).isoformat(),
             'automaticRetry': False}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as out:
        path.chmod(0o600)
        json.dump(value, out)
        out.write('\n')
        out.flush()
        import os
        os.fsync(out.fileno())
    return value


def command(args, request, project):
    _, _, task, runbook = handoff.selected(project, args.task_context, request)
    reads = FoundationReads(project, 'manage-courses', properties=args.properties)
    if any(str(getattr(reads, k)) != request[k] for k in ('host', 'environment', 'runbook_ref')):
        raise ValueError('CRS-TARGET: selected target differs from current evidence')
    metadata = shared('course_runner_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
    if str(metadata.read_run_id(args.run_config)) != runbook['workerJourneyId'] or task['sequence'] != args.sequence:
        raise ValueError('CRS-TARGET: exact Run Book and task sequence required')
    result = [sys.executable, '-B', str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
              '--interactive-session', str(args.source), '--task-context', str(args.task_context),
              '--task-name', task['task_name'], '--sequence', str(args.sequence),
              '--properties', str(args.properties), '--run-config', str(args.run_config)]
    if args.source.suffix.lower() in ('.xlsx', '.csv'):
        result += ['--business-object', 'learningCourses']
    if args.token_cache:
        result += ['--token-cache', str(args.token_cache)]
    if args.no_open_browser:
        result.append('--no-open-browser')
    return result


def run(core, request, evidence, checkpoint, project, *, input_stream=None, emit=None, staged_source=None, members=None):
    """Trusted host commands, same Core connection; cancel/EOF propagate during writes."""
    input_stream = input_stream or sys.stdin
    emit = emit or (lambda value: print(json.dumps(value), flush=True))
    adapter = attempt = None
    events = Events(core.stdout)
    inbox = queue.Queue(maxsize=8)
    disconnected = threading.Event()
    send_lock = threading.Lock()
    def write(value):
        with send_lock:
            core.stdin.write(json.dumps(value) + '\n')
            core.stdin.flush()
    def read_host():
        try:
            while True:
                line = input_stream.readline(1024 * 1024 + 1)
                if not line:
                    disconnected.set()
                    with send_lock:
                        core.stdin.close()
                    inbox.put(None)
                    return
                if len(line) > 1024 * 1024:
                    raise ValueError('Oversized command')
                value = json.loads(line)
                if value == {'command': 'cancel'}:
                    write(value)
                inbox.put_nowait(value)
        except (ValueError, OSError, queue.Full):
            disconnected.set()
            try:
                with send_lock:
                    core.stdin.close()
            except (ValueError, OSError):
                pass
    threading.Thread(target=read_host, daemon=True).start()
    try:
        first = events.next()
        if first.get('state') != 'awaiting_task_rules':
            emit(first)
            return 2
        if staged_source is not None:
            workbook.discard(staged_source)
            staged_source = None
        if members is not None:
            from course_create_batch import LiveBatchSession
            adapter = LiveBatchSession(core, members, first, project_id=project.name)
        else:
            adapter = session.LiveSession(core, request, evidence, first, project_id=project.name)
        write(adapter.rules_command(core))
        adapter.rules_accepted(core, events.next())
        write({'command': 'preview'})
        preview = events.next()
        adapter.preview(core, preview)
        summary = adapter.business_summary(core)
        if summary is not None:
            emit(summary)
        followups = adapter.followup_markdown(core)
        if followups is not None:
            emit({'state': 'conditional_ess_followups', 'markdown': followups})
        emit(preview)  # Exact Core Markdown; preview ID stays on this live channel.
        while not disconnected.is_set():
            try:
                incoming = inbox.get(timeout=1)
            except queue.Empty:
                if core.poll() is not None:
                    raise ValueError('CRS-SESSION: Core expired or exited; validate again')
                continue
            if incoming is None:
                break
            if incoming == {'command': 'cancel'}:
                emit(events.next())
                return 0
            if incoming == {'command': 'status'}:
                write(incoming)
                emit(events.next())
                continue
            if (not isinstance(incoming, dict)
                    or not {'command', 'previewId', 'user_authorized'} <= set(incoming)
                    or set(incoming) - {'command', 'previewId', 'user_authorized', 'include_followups'}
                    or incoming['command'] != 'approve' or incoming['previewId'] != adapter.preview_id):
                emit({'state': 'awaiting_approval', 'error': 'Use approve with current user_authorized, status, or cancel'})
                continue
            if incoming['user_authorized'] is not True:
                emit({'state': 'awaiting_approval', 'error': 'Explicit user approval required'})
                continue
            approval = adapter.approval_command(core, user_authorized=True,
                include_followups=incoming.get('include_followups', True))
            if members is not None:
                from course_create_batch import reserve
                attempt = reserve(project, checkpoint, members)
            else:
                attempt = attempt_marker(request, checkpoint, project)
            write(approval)
            answer = events.next()
            if answer.get('state') != 'success':
                attempt['diagnostic'] = terminal_diagnostic(answer)
                state.persist(checkpoint, attempt, project)
                emit(answer)
                return 2
            submission = adapter.accept(core, answer)
            attempt.update(status='accepted', **({'accepted': submission} if members is not None else {'submission': submission}))
            try:
                state.persist(checkpoint, attempt, project)
            except OSError:
                emit({'state': 'accepted_receipt_unpersisted', 'receipt': submission['receipt'],
                      'automaticRetry': False, 'failure_class': 'artifact_persistence',
                      'message': 'Submission accepted. Preserve these identifiers and reconcile the attempt checkpoint.'})
                return 2
            if members is not None:
                from course_create_batch import restore_rows
                restore_rows(project, submission, attempt['item_checkpoints'], members)
            emit({'state': 'accepted', 'receipt': submission['receipt'], 'checkpoint': str(checkpoint),
                  'markdown': answer['markdown']})
            return 0
        emit({'state': 'cancelled', 'automaticRetry': False,
              'message': 'Host connection closed; restart validation only if no attempt was made.'})
        return 2
    except Exception as exc:
        diagnostic = state.diagnostic(request, 'submit' if attempt is not None else 'preview', exc)
        if attempt is not None:
            attempt['diagnostic'] = diagnostic
            try:
                state.persist(checkpoint, attempt, project)
            except (OSError, ValueError):
                diagnostic['failure_class'] = 'artifact_persistence'
        accepted_batch = attempt.get('accepted') if attempt is not None and members is not None else None
        emit({'state': 'accepted_reconciliation_required' if accepted_batch else 'blocked' if attempt is None else 'submission_uncertain',
              **({'receipt': accepted_batch['receipt']} if accepted_batch else {}), 'automaticRetry': False,
              'diagnostic': diagnostic,
              'message': 'Course session did not complete. Retain any checkpoint and reconcile; never replay approval.'})
        return 2
    finally:
        try:
            try:
                if adapter is not None:
                    adapter.close(core)
            finally:
                if staged_source is not None:
                    workbook.discard(staged_source)
        finally:
            try:
                if not core.stdin.closed:
                    core.stdin.close()
            except (ValueError, OSError):
                pass
            try:
                core.wait(timeout=5)
            except subprocess.TimeoutExpired:
                core.terminate()
                core.wait(timeout=5)
            core.stdout.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'task-context', 'properties', 'run-config', 'checkpoint'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--request', type=Path)
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--batch-manifest', type=Path, help='All Course requests and evidence in one create, update or activation load')
    parser.add_argument('--sequence', required=True, type=int)
    parser.add_argument('--token-cache', type=Path)
    parser.add_argument('--no-open-browser', action='store_true')
    parser.add_argument('--staged-source', action='store_true', help='Discard only a Course adapter-owned temporary workbook after capture')
    args = parser.parse_args(argv)
    try:
        context = args.task_context.resolve(strict=True)
        project = REPO / 'project' / context.relative_to(REPO / 'project').parts[0]
        if not inside(args.checkpoint, project) or args.checkpoint.exists():
            raise ValueError('CRS-NO-REPLAY: use selected project evidence and a new attempt checkpoint')
        members = None
        if args.batch_manifest:
            if args.request or args.evidence:
                raise ValueError('CRS-BATCH: choose manifest or one request/evidence pair')
            from course_create_batch import read_members, item_paths
            members = read_members(project, args.batch_manifest)
            if any(p.exists() for p in item_paths(project, members)):
                raise ValueError('CRS-NO-REPLAY: retained Course attempts require reconciliation')
            request, evidence = members[0]['request'], members[0]['evidence']
        else:
            if not args.request or not args.evidence or any(not inside(p, project) for p in (args.request, args.evidence)):
                raise ValueError('CRS-SESSION: selected project request and evidence required')
            request, evidence = read_json(args.request), read_json(args.evidence)
        no_change = session.fields.no_change_result(request, evidence) if members is None else None
        if no_change is not None:
            if args.staged_source:
                workbook.discard(args.source)
            print(json.dumps(no_change))
            return 0
        if members is not None:
            from self_paced_monitor import exclusive_checkpoint
            args.checkpoint.parent.mkdir(parents=True, exist_ok=True)
            (project/'state/manage-courses').mkdir(parents=True, exist_ok=True)
            # Serialize new batch sessions; stable row journals block overlapping replay.
            with exclusive_checkpoint(project/'state/manage-courses/creation-session'):
                if args.checkpoint.exists() or any(p.exists() for p in item_paths(project, members)):
                    raise ValueError('CRS-NO-REPLAY: retained Course attempts require reconciliation')
                core = subprocess.Popen(command(args, request, project), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        text=True, bufsize=1)
                with retained_terminal(sys.stdin):
                    return run(core, request, evidence, args.checkpoint, project, members=members,
                               staged_source=args.source if args.staged_source else None)
        core = subprocess.Popen(command(args, request, project), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                text=True, bufsize=1)
        with retained_terminal(sys.stdin):
            return run(core, request, evidence, args.checkpoint, project,
                       staged_source=args.source if args.staged_source else None)
    except Exception as exc:
        if args.batch_manifest and 'project' in locals():
            diagnostic = state.diagnostic(locals().get('request', {'row_id': 'unresolved', 'operation': 'create'}), 'prepare', exc)
            try:
                state.persist(project/'state/manage-courses/diagnostics/batch-preflight.json', diagnostic, project)
            except (ValueError, OSError):
                pass
        if args.staged_source:
            try:
                workbook.discard(args.source)
            except (OSError, ValueError):
                pass
        print(json.dumps({'state': 'blocked', 'message': 'Resolve Course project, target and input preflight. No load started.',
                          'failure_class': 'artifact_persistence' if isinstance(exc, OSError) else 'input_validation',
                          'automaticRetry': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
