"""Events host for Core's live session. No direct writes or saved approval files."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
from datetime import datetime, timezone

from catalog_access import binding
from community_create_handoff import REPO, inside, read_json, shared
from catalog_session_transport import Events, terminal_diagnostic
import event_load_session as session


def command(args, request, project):
    context = shared('event_task_context', 'core/data-loader/task-validator/scripts/task_context.py')
    task = context.resolve_task_context(args.task_context, 'Manage Events', args.sequence)
    if task.get('task_code') != 'CUSTOM_EVENTS' or task.get('skill_path') != session.capture.SKILL:
        raise ValueError('EVT-TASK: exact Events task required')
    auth = shared('event_runner_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
    props = learning_security.checked_properties(auth.read_properties(args.properties))
    state = read_json(project / 'state/project-state.json')['runbook_control']
    metadata = shared('event_runner_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
    if (state.get('status') != 'active' or state.get('active_runbook_ref') != request['runbook_ref']
            or state.get('server_url', '').rstrip('/') != request['host']
            or props.get('restBaseUrl', '').rstrip('/') != request['host']
            or props.get('environment') != request['environment']
            or str(metadata.read_run_id(args.run_config)) != request['runbook_ref']):
        raise ValueError('EVT-TARGET: selected environment and active Run Book must agree')
    result = [sys.executable, '-B', str(REPO/'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
              '--interactive-session', str(args.source), '--task-context', str(args.task_context),
              '--task-name', 'Manage Events', '--sequence', str(args.sequence),
              '--properties', str(args.properties), '--run-config', str(args.run_config),
              '--business-object', 'learningItemAudiences' if request.get('phase')=='audience' else 'learningEvents']
    if args.token_cache:
        result += ['--token-cache', str(args.token_cache)]
    if args.no_open_browser:
        result.append('--no-open-browser')
    return result


def reserve(request, path, project):
    if not inside(path, project):
        raise ValueError('EVT-NO-REPLAY: checkpoint must belong to the selected project')
    record = {'row_id': request['row_id'], 'binding': binding(request), 'status': 'submission_uncertain',
              'started_at': datetime.now(timezone.utc).isoformat(), 'automaticRetry': False}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:
        json.dump(record, handle)
        handle.flush()
        import os
        os.fsync(handle.fileno())
    return record


def host_commands(input_stream):
    """Accept terminal CR/LF whitespace without ending a pending Core session.

    EOF and malformed/oversized commands still stop the host. Whitespace never
    becomes approval, and parsed values retain the existing exact-command checks.
    """
    while True:
        line = input_stream.readline(1024*1024+1)
        if not line:
            return
        if len(line) > 1024*1024:
            raise ValueError('Oversized host command')
        if not line.strip():
            continue
        yield json.loads(line)


def run(core, request, evidence, checkpoint, project, *, input_stream=None, emit=None, revalidate=None):
    input_stream = input_stream or sys.stdin
    emit = emit or (lambda event: print(json.dumps(event), flush=True))
    incoming = queue.Queue(maxsize=8)
    events = Events(core.stdout)
    disconnected = threading.Event()
    lock = threading.Lock()
    adapter = attempt = None
    stage = 'capture'
    def send(value):
        with lock:
            core.stdin.write(json.dumps(value)+'\n')
            core.stdin.flush()
    def host():
        try:
            for value in host_commands(input_stream):
                if value == {'command': 'cancel'}:
                    send(value)
                incoming.put_nowait(value)
        except (ValueError, OSError, queue.Full):
            pass
        finally:
            disconnected.set()
            with lock:
                core.stdin.close()
            try:
                incoming.put_nowait(None)
            except queue.Full:
                pass
    threading.Thread(target=host, daemon=True).start()
    try:
        captured = events.next()
        if captured.get('state') != 'awaiting_task_rules':
            emit(captured)
            return 2
        stage = 'events_validation'
        if request.get('phase')=='audience':
            import event_audience_session
            adapter=event_audience_session.LiveSession(core,request,evidence,captured,project_id=project.name)
        else:
            adapter = session.LiveSession(core, request, evidence, captured, project_id=project.name)
        stage = 'task_rules'
        send(adapter.rules_command(core))
        adapter.rules_accepted(core, events.next())
        stage = 'preview'
        send({'command': 'preview'})
        preview = events.next()
        adapter.preview(core, preview)
        business = adapter.business_summary(core)
        if business is not None:
            business={'environment':request['environment'],'host':request['host'],'operator':request['principal'],**business}
            emit({'state': 'business_context', 'summary': business})
        from event_approval_context import question,require_presented
        approval_question=question(preview['markdown'],business)
        followup = adapter.followup_markdown(core)
        if followup is not None:
            emit({'state': 'conditional_ess_context', 'markdown': followup})
        emit({**preview,'approvalQuestion':approval_question})
        while not disconnected.is_set():
            try:
                value = incoming.get(timeout=1)
            except queue.Empty:
                if core.poll() is not None:
                    raise ValueError('EVT-SESSION: Core exited; fresh validation required')
                continue
            if value is None:
                break
            if value == {'command': 'cancel'}:
                emit(events.next())
                return 0
            if value == {'command': 'status'}:
                send(value)
                emit(events.next())
                continue
            if value == {'command':'confirmation'}:
                adapter.require(core,'previewed')
                from event_approval_context import transport_chunks
                chunks=transport_chunks(approval_question)
                for chunk in chunks:emit({'confirmation_chunk':chunk})
                emit({'confirmation_chunks':len(chunks)})
                emit({'previewId':adapter.preview_id})
                emit({'state':'confirmation_complete'})
                continue
            if (not isinstance(value, dict) or set(value) not in ({'command', 'previewId', 'user_authorized','presented_context'},
                        {'command', 'previewId', 'user_authorized','presented_context','include_followups'})
                    or value['command'] != 'approve' or value['previewId'] != adapter.preview_id
                    or value['user_authorized'] is not True
                    or type(value.get('include_followups', True)) is not bool):
                emit({'state': 'awaiting_approval', 'error': 'Current preview, exact presented_context and explicit user approval required'})
                continue
            require_presented(approval_question,value['presented_context'])
            if request.get('phase') == 'audience' or request.get('operation') in ('update','activate'):
                if not callable(revalidate):
                    raise ValueError('EVT-SESSION: current owner state check required before existing-event or audience submission')
                revalidate(request,evidence)
            approval = adapter.approval_command(core, user_authorized=True,
                                                include_followups=value.get('include_followups', True))
            stage = 'submission'
            attempt = reserve(request, checkpoint, project)
            send(approval)
            result = events.next()
            if result.get('state') != 'success':
                attempt['diagnostic'] = terminal_diagnostic(result)
                checkpoint.write_text(json.dumps(attempt)+'\n', encoding='utf-8')
                emit(result)
                return 2
            stage = 'receipt'
            record = adapter.accept(core, result)
            attempt.update(status='accepted', submission=record)
            checkpoint.write_text(json.dumps(attempt)+'\n', encoding='utf-8')
            emit({'state': 'accepted', 'receipt': record['receipt'], 'markdown': result['markdown'],
                  'followup': 'Monitor load and verify exact Event/activities. Finish all requested actions, then ask whether the user wants UI visibility before offering OSCS. No UI verification.'})
            return 0
        emit({'state': 'cancelled', 'automaticRetry': False})
        return 2
    except Exception as error:
        detail = str(error) if str(error).startswith('EVT-') else 'Review the current Core result and dependency evidence'
        emit({'state': 'submission_uncertain' if attempt is not None else 'blocked',
              'stage': stage, 'exception': type(error).__name__, 'diagnostic': detail,
              'automaticRetry': False, 'message': 'Events session stopped. Reconcile any attempt; never replay approval.'})
        return 2
    finally:
        if adapter is not None:
            adapter.close(core)
        if not core.stdin.closed:
            core.stdin.close()
        try:
            core.wait(timeout=5)
        except subprocess.TimeoutExpired:
            core.terminate()
            core.wait(timeout=5)
        core.stdout.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'request', 'evidence', 'task-context', 'properties', 'run-config', 'checkpoint'):
        parser.add_argument('--'+name, required=True, type=Path)
    parser.add_argument('--sequence', required=True, type=int)
    parser.add_argument('--token-cache', type=Path)
    parser.add_argument('--no-open-browser', action='store_true')
    args = parser.parse_args(argv)
    try:
        context = args.task_context.resolve(strict=True)
        project = REPO/'project'/context.relative_to(REPO/'project').parts[0]
        if (args.checkpoint.exists() or any(not inside(p, project) for p in
                (args.request, args.evidence, args.checkpoint))):
            raise ValueError('EVT-SESSION: project-scoped inputs and new attempt checkpoint required')
        request, evidence = read_json(args.request), read_json(args.evidence)
        from event_runtime import require_timezones
        require_timezones(request)
        core = subprocess.Popen(command(args, request, project), cwd=REPO, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True, encoding='utf-8', bufsize=1)
        from self_paced_session_runner import retained_terminal
        def current_owner_state(selected,observations):
            from catalog_identity import collect as current_identity
            from catalog_foundations import FoundationReads
            current,identity=current_identity(selected,properties=args.properties,
                token_cache=args.token_cache or 'auto',no_proxy=True)
            if (binding(current)!=binding(selected) or identity.get('read_failures')
                    or identity.get('identity_failure') or identity.get('scim')!=observations.get('scim')):
                raise ValueError('EVT-SESSION: identity or access changed; refresh validation')
            reads=FoundationReads(project,'manage-events',properties=args.properties,token_cache=args.token_cache or 'auto')
            reads.begin_event_phase('pre-submit', selected['principal'], request=selected, evidence=identity)
            from event_submission_state import revalidate
            try:
                revalidate(reads,selected,observations)
            finally:
                reads.save_event_diagnostic()
        with retained_terminal(sys.stdin):
            return run(core, request, evidence, args.checkpoint, project,revalidate=current_owner_state)
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({'state': 'blocked', 'automaticRetry': False,
                          'message': str(error) if str(error).startswith('EVT-TIMEZONE:') else
                              'Select valid Events inputs, environment and active Run Book'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
