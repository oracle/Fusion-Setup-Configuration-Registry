"""Add people and groups to one Private Course through a retained Core session.

--resume only monitors the saved receipt. It never resubmits a load.
"""
import argparse
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from uuid import uuid4

from catalog_access import fingerprint
from catalog_foundations import FoundationReads
from catalog_identity import collect as identity
from community_create_resolver import REPO, module
from self_paced_audience_load import source_csv, LiveSession, monitor
from self_paced_load_session import receipt_from_report
from self_paced_platform import acquire_lock, release_lock, run_configuration, retained_terminal
from self_paced_execution_manifest import source_snapshot, require_frozen
from self_paced_session_runner import read_core_event, checkpoint
from self_paced_batch_runner import project_file
import course_audience as audience
import course_write_handoff as handoff


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'request', 'task-context'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, help='Optional exact per-Course journal path')
    parser.add_argument('--evidence', type=Path, help='Optional current independently collected access audit')
    parser.add_argument('--properties', type=Path, default=REPO / 'core/auth/fusionEnv.properties')
    parser.add_argument('--sequence', type=int, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--resume', action='store_true')
    mode.add_argument('--check-only', action='store_true', help='Qualify references and report counts without a load session')
    args = parser.parse_args(argv)
    emit = lambda value: print(json.dumps(value), flush=True)
    stage, request, project, submission_possible = 'project_preflight', None, None, False
    try:
        project = args.project.resolve(strict=True)
        project.relative_to(REPO / 'project')
        if project == REPO / 'project':
            raise ValueError('Select an initialized project')
        request_path = project_file(project, args.request)
        context = project_file(project, args.task_context)
        request = json.loads(request_path.read_text())
        audience.validate(request)
        _, _, task, _ = handoff.selected(project, context, request)
        if task['sequence'] != args.sequence or 'learningItemAudiences' not in task.get('business_objects', []):
            raise ValueError('Refresh Course task context through the Core planner with both business objects')
        key = fingerprint({'course': request['object_key'], **{k: request[k] for k in
                          ('host', 'environment')}})
        guard = project / 'state/manage-courses/audience-loads' / (key + '.json')
        if any(part.is_symlink() for part in (project/'state', project/'state/manage-courses', guard.parent)):
            raise ValueError('Unsafe Course audience journal directory')
        guard.resolve().relative_to(project)
        guard.parent.mkdir(parents=True, exist_ok=True)
        # One authoritative per-course journal prevents a changed checkpoint
        # filename from bypassing an accepted or uncertain submission.
        journal = guard
        if args.checkpoint is not None and args.checkpoint.resolve() != guard.resolve():
            raise ValueError('Use state/manage-courses/audience-loads/' + key + '.json as checkpoint')
        def reads(*, for_submission=False):
            current, envelope = identity(request, properties=args.properties)
            if current != request:
                raise ValueError('Principal changed')
            if args.evidence:
                from catalog_access import validate_envelope
                supplied = json.loads(project_file(project, args.evidence).read_text())
                fresh = validate_envelope(request, supplied)
                if not fresh and for_submission:
                    raise ValueError('Current request-bound audit required')
                for k in ('access_audit', 'knownDenial', 'read_failures'):
                    if fresh and k in supplied:
                        envelope[k] = supplied[k]
            return FoundationReads(project, 'manage-courses', properties=args.properties), envelope
        def prepare():
            reader, envelope = reads(for_submission=True)
            return audience.prepare(request, envelope, reader)
        def verify(prepared):
            reader, envelope = reads()
            return audience.verify(request, prepared, envelope, reader)
        def save(record):
            classes = {'fusion_api': 'fusion_api_error', 'catalog_mismatch': 'catalog_or_metadata_mismatch',
                       'auth_authz': 'authorization_or_privilege', 'transport_environment': 'transport_or_environment'}
            for detail in [record, record.get('diagnostic', {}), *record.get('errors', [])]:
                if detail.get('failure_class') in classes:
                    detail['failure_class'] = classes[detail['failure_class']]
            checkpoint(journal, record)
        status_core = module('course_audience_status', 'core/data-loader/scripts/get_data_load_info.py')
        def status(receipt):
            reads()
            return status_core.get_data_load_info(receipt['RequestId'], config_path=args.properties,
                                                 auth_options={'open_browser': False})
        lock_path = guard.with_suffix('.lock')
        if guard.is_symlink() or lock_path.is_symlink():
            raise ValueError('Unsafe Course audience journal')
        with lock_path.open('a') as lock:
            acquire_lock(lock)
            try:
                previous = json.loads(guard.read_text()) if guard.exists() else None
                if previous and previous.get('binding') != fingerprint(request) and previous.get('status') != 'verified':
                    raise ValueError('Reconcile existing Course audience journal before changing selections')
                if args.resume:
                    if previous and previous.get('binding') != fingerprint(request):
                        raise ValueError('Resume requires the original request')
                    if not previous or not previous.get('receipt'):
                        raise ValueError('No attributable audience receipt to resume')
                    stage, submission_possible = 'monitor', True
                    return monitor(previous, status, lambda: verify(previous['verification']), save, emit=emit)
                if previous and previous.get('submission_possible') and previous.get('status') != 'verified':
                    raise ValueError('Resume the existing receipt; never replay an uncertain audience load')
                stage = 'audience_preparation'
                prepared = prepare()
                if not prepared['rows']:
                    emit({'state': 'audience_verified', 'submissions': 0})
                    return 0
                if args.check_only:
                    emit({'state': 'qualified', 'association_count': len(prepared['rows']), 'warnings': prepared['warnings']})
                    return 0
                frozen = source_snapshot(REPO)
                frozen_context = context.read_bytes()
                with ExitStack() as stack:
                    folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='course-audience-')))
                    source = folder / 'learningItemAudiences.csv'
                    source.write_text(source_csv(prepared)); source.chmod(0o600)
                    config = stack.enter_context(run_configuration(request['runbook_ref']))
                    core = subprocess.Popen([sys.executable, '-B', str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
                        '--interactive-session', str(source), '--task-context', str(context), '--task-name', 'Manage Courses',
                        '--sequence', str(args.sequence), '--properties', str(args.properties), '--run-config', config],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
                    stack.callback(core.wait); stack.callback(core.terminate); stack.callback(core.stdin.close)
                    stage = 'source_capture'
                    first = read_core_event(core.stdout)
                    session = LiveSession(core, prepared, first)
                    emit({'state': 'audience_prepared', 'association_count': len(prepared['rows']),
                          'expires_at': prepared['expires_at'], 'warnings': prepared['warnings']})
                    emit(first)
                    def send(value):
                        core.stdin.write(json.dumps(value) + '\n'); core.stdin.flush()
                        return read_core_event(core.stdout)
                    with retained_terminal(sys.stdin):
                        for line in sys.stdin:
                            incoming = json.loads(line)
                            if incoming.get('command') == 'rules' and set(incoming) == {'command', 'ruleResults'}:
                                stage = 'task_rules'
                                answer = send(incoming); session.rules(core, answer); emit(answer)
                            elif incoming == {'command': 'preview'}:
                                stage = 'preview'
                                answer = send(incoming); session.preview(core, answer); emit(answer)
                            elif incoming == {'command': 'approve', 'user_authorized': True}:
                                stage = 'approval_refresh'
                                require_frozen(frozen, source_snapshot(REPO))
                                if context.read_bytes() != frozen_context:
                                    raise ValueError('Course task context changed')
                                approval = session.approve(core, prepare, user_authorized=True)
                                require_frozen(frozen, source_snapshot(REPO))
                                # Verification retains IDs and expected membership,
                                # never execution rows, schemas, or approval IDs.
                                verification = {'plans': [{k: deepcopy(v) for k, v in prepared['plans'][0].items()
                                                            if k in ('binding', 'parent_identity_fingerprint', 'expected')}]}
                                record = {'binding': fingerprint(request), 'status': 'submission_uncertain',
                                          'submission_possible': True, 'association_count': len(prepared['rows']),
                                          'verification': verification, 'automatic_retry': False,
                                          'history': ([previous] if previous else [])}
                                save(record)
                                stage, submission_possible = 'submission', True
                                answer = send(approval); emit(answer)
                                if answer.get('state') != 'success':
                                    from self_paced_session_runner import terminal_diagnostic
                                    record['diagnostic'] = terminal_diagnostic(answer)
                                    save(record)
                                    return 2
                                record.update(status='accepted', receipt=receipt_from_report(answer),
                                              accepted_at=datetime.now(timezone.utc).isoformat())
                                save(record)
                                stage = 'monitor'
                                return monitor(record, status, lambda: verify(verification), save, emit=emit)
                            elif incoming == {'command': 'cancel'}:
                                emit(send(incoming)); return 0
                            else:
                                raise ValueError('Unsupported Course audience session command')
                    return 2
            finally:
                release_lock(lock)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        detail = audience.diagnostic(error, stage, request, submission_possible=submission_possible)
        if project is not None and project != REPO/'project' and project.is_relative_to(REPO/'project'):
            try:
                directory = project/'artifacts/pillars/hcm/learning-management/learning-catalog/audience-diagnostics'
                directory.resolve().relative_to(project)
                directory.mkdir(parents=True, exist_ok=True)
                destination = directory/(uuid4().hex + '.json')
                detail['artifact_refs'] = [str(destination.relative_to(project))]
                checkpoint(destination, detail, create=True)
            except (ValueError, OSError):
                detail['diagnostic_persistence'] = 'failed'
        emit({'state': 'blocked', 'diagnostic': detail, 'automatic_retry': False})
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
