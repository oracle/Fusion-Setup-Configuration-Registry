"""Resumable bulk Learning maintenance, preserving one-resource live approvals.

No direct mutation, multi-row archive, disk approval or uncertain-write replay.
"""
import argparse
from learning_resources_console import configure_console_output
from collections import Counter
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import queue
import sys
import threading
from types import SimpleNamespace

import bulk_update_intake as intake
import classroom_maintenance as classroom
import instructor_maintenance as instructor
import supplier_maintenance as supplier

shared = classroom.shared
bridge = shared.task_hook
MODULES = {'supplier': supplier, 'classroom': classroom, 'instructor': instructor}
CLASSROOM_FIELDS = {'title': 'classroomTitle', 'description': 'classroomDescription',
                    'capacity': 'classroomCapacity', 'status': 'classroomStatus'}
RESOURCE_NAMES = {'supplier': 'learningTrainingSuppliers', 'classroom': 'learningClassrooms',
                  'instructor': 'learningInstructors'}
ATTEMPTED = {'submitting', 'submitted', 'succeeded', 'verified', 'failed', 'cancelled',
             'uncertain', 'verification_failed'}


def failure_class(error):
    stage = str(getattr(error, 'stage', '')).lower()
    if 'auth' in stage:
        return 'auth_authz'
    if getattr(error, 'http_status', None) is not None:
        return 'fusion_api'
    if any(word in stage for word in ('transport', 'connection')):
        return 'transport_environment'
    if any(word in stage for word in ('metadata', 'schema', 'task-validation')):
        return 'catalog_mismatch'
    return 'artifact_persistence' if isinstance(error, OSError) else 'input_validation'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def child_request(row, state, directory):
    """Resolve business references with the same existing read-only providers."""
    if row['resource'] != 'classroom':
        return {'operation': 'update', 'target': row['target'], 'changes': row['changes']}
    changes, references = {}, {}
    for field, spec in row['changes'].items():
        value = spec['value']
        if field in CLASSROOM_FIELDS:
            changes[CLASSROOM_FIELDS[field]] = value
        elif field == 'supplier':
            found = instructor.Services(state, directory).resolve_supplier(value)
            changes['trainingSupplierId'] = str(found['trainingSupplierId'])
        elif field == 'contact':
            found = supplier.Services(state, directory).resolve_contact(value)
            changes['contactPersonId'] = str(found['PersonId'])
            references['contactPersonNumber'] = found['PersonNumber']
    return {'changes': changes, 'references': references}


def outcome(flow):
    stage = flow.state.get('stage')
    root = flow.state.get('root', {}).get('stage')
    if root == 'verified' and stage == 'complete':
        return 'verified'
    if stage == 'no_changes':
        return 'no_change'
    if root in ATTEMPTED:
        return root
    return 'ready' if stage == 'prepared' else 'blocked'


class Coordinator:
    def __init__(self, directory, factory=None):
        self.directory = Path(directory).resolve()
        self.path = self.directory / 'bulk-checkpoint.json'
        self.state = shared.read(self.path)
        self.factory = factory or (lambda resource, path: MODULES[resource].Maintenance(path))
        self.pending = {}

    def child_path(self, row):
        path = (self.directory / 'rows' / row['rowId']).resolve()
        intake.require(path.is_relative_to(self.directory / 'rows'), 'Unsafe child path')
        return path

    def flow(self, row):
        flow = self.factory(row['resource'], self.child_path(row))
        for key in ('project', 'environment', 'target', 'principal'):
            intake.require(flow.state[key] == self.state[key], 'Bulk/child context mismatch')
        identity = (str(flow.state['id']), flow.state['number'])
        intake.require(identity == (row['id'], row['number']), 'Bulk/child resource identity changed')
        intake.require(digest(flow.state['request']) == row['requestFingerprint'], 'Retained child request changed')
        return flow

    def save(self, event):
        # Atomic checkpoint plus fsynced event; no raw person values in bulk state.
        temporary = self.path.with_suffix('.tmp')
        with temporary.open('w', encoding='utf-8') as stream:
            json.dump(self.state, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, self.path)
        with (self.directory / 'bulk-events.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'event': event,
                                     'counts': dict(Counter(r['status'] for r in self.state['rows']))}) + '\n')
            stream.flush()
            os.fsync(stream.fileno())

    def summary(self):
        return {'environment': self.state['environment'], 'target': self.state['target'],
                'requestedCount': len(self.state['rows']),
                'notAttemptedRowIds': [r['rowId'] for r in self.state['rows']
                                       if r['status'] in {'pending', 'ready', 'blocked', 'deferred', 'not_attempted'}],
                'counts': dict(Counter(r['status'] for r in self.state['rows'])),
                'rows': [{k: r[k] for k in ('rowId', 'resource', 'status', 'requestId', 'failureClass', 'nextAction',
                                            'warnings', 'dependencyImpact', 'preservationVerification') if k in r}
                         for r in self.state['rows']], 'automaticRetry': False}

    def record_verification(self, row, flow):
        for key in ('warnings', 'dependencyImpact', 'preservationVerification'):
            row.pop(key, None)
        assessment = flow.state.get('inactivationAssessment') or {}
        if supplier.inactivation.is_inactivation_warning(assessment):
            row.update(warnings=assessment['warnings'], dependencyImpact='unverified')
        verification = flow.state.get('root', {}).get('preservationVerification')
        if verification is not None:
            row['preservationVerification'] = verification

    def record_activity(self, command):
        """Register a sanitized progress report and one run record per command."""
        project = Path(self.state['project'])
        index_path, state_path = project / 'artifacts/artifact-index.json', project / 'state/project-state.json'
        if not index_path.is_file() or not state_path.is_file():
            return  # Synthetic tests and incomplete project fixtures have no registry.
        sys.path.insert(0, str(shared.ROOT / 'core/project-mgmt/scripts'))
        import token_usage_logger
        stamp = datetime.now(timezone.utc)
        label = stamp.strftime('%Y%m%dT%H%M%S%fZ') + '-bulk-' + command
        skill = 'hcm.learning-management.learning-resources'
        report_path = project / 'artifacts/pillars/hcm/learning-management/learning-resources/bulk-progress' / ('report-' + label + '.json')
        report = self.summary()
        shared.write(report_path, report)
        report_ref = report_path.relative_to(shared.ROOT).as_posix()
        index = shared.read(index_path)
        index['artifacts'].append({'artifact_id': label, 'name': 'Bulk Learning Resources progress',
            'artifact_type': 'report', 'skill_id': skill, 'location': report_ref,
            'version': '1.0.0', 'status': 'draft', 'created_at': stamp.isoformat(), 'updated_at': stamp.isoformat(),
            'checksum': hashlib.sha256(report_path.read_bytes()).hexdigest()})
        index['updated_at'] = stamp.isoformat()
        shared.write(index_path, index)
        run_path = project / 'state/runs' / (label + '.json')
        completed = all(r['status'] in {'verified', 'no_change', 'deferred'} for r in self.state['rows'])
        usage_input, usage_output = len(json.dumps(self.summary())) // 4, report_path.stat().st_size // 4
        log = token_usage_logger.append_token_usage_log(project_id=project.name, skill_id=skill,
            task='Bulk Update ' + command, trigger='bulk_resource_update', activity_start_time=stamp.isoformat(),
            artifact_paths=[report_path], files_read=1, estimated_input_tokens=usage_input,
            estimated_output_tokens=usage_output, root=shared.ROOT,
            notes='Sanitized command report estimate; excludes credentials and person data; not billing usage')
        shared.write(run_path, {'run_id': label, 'skill_id': skill, 'started_at': stamp.isoformat(),
            'completed_at': stamp.isoformat(), 'status': 'completed' if completed else 'started',
            'inputs': ['Bulk row checkpoint'], 'outputs': ['Sanitized bulk progress report'],
            'artifact_refs': [report_ref], 'token_usage': {'estimation_method': 'chars/4 estimate',
                'estimated_input_tokens': usage_input, 'estimated_output_tokens': usage_output,
                'estimated_total_tokens': usage_input + usage_output, 'artifacts_written': 1, 'files_read': 1,
                'log_ref': log.relative_to(shared.ROOT).as_posix()}})
        state = shared.read(state_path)
        state['updated_at'] = stamp.isoformat()
        state['latest_run_ref'] = run_path.relative_to(shared.ROOT).as_posix()
        state['active_skill_path'] = ['router.implementation-router', skill]
        shared.write(state_path, state)

    def prepare(self, evidence, *, selected=None, reprepare=False):
        intake.require(isinstance(evidence, dict), 'Evidence must be keyed by row reference')
        identifiers = {r['rowId'] for r in self.state['rows']}
        intake.require(set(evidence) <= identifiers, 'Unknown foundation row reference')
        if selected is not None:
            intake.require(selected and set(selected) <= identifiers and len(selected) == len(set(selected)),
                           'Select explicit distinct existing rows')
        self.pending = {}
        selected = set(selected or identifiers)
        for row in self.state['rows']:
            if row['status'] in ATTEMPTED | {'no_change'}:
                continue
            if row['rowId'] not in selected:
                row['status'] = 'deferred'
                continue
            if row.get('initializationFailed'):
                row['status'] = 'blocked'
                continue
            try:
                flow = self.flow(row)
                intake.require(flow.state.get('root', {}).get('stage') not in ATTEMPTED,
                               'Attempted child requires read-only reconciliation')
                if flow.state['stage'] == 'prepared':
                    intake.require(reprepare, 'Pending approvals are process-local; explicitly reprepare after restart')
                    flow.revise()
                fields = evidence[row['rowId']]
                needed = {'context', 'assessment', 'evidenceRoot'} | ({'delivery'} if row['resource'] == 'supplier' else set())
                intake.require(set(fields) == needed, 'Provide exact task foundation evidence paths')
                arguments = [Path(fields[k]) for k in ('context', 'assessment', 'evidenceRoot')]
                if row['resource'] == 'supplier':
                    arguments.append(Path(fields['delivery']))
                proposal = flow.prepare(*arguments)
                row['status'] = outcome(flow)
                self.record_verification(row, flow)
                row.pop('failureClass', None)
                row.pop('nextAction', None)
                if row['status'] == 'ready':
                    self.pending[row['rowId']] = (flow, proposal)
            except (ValueError, OSError, KeyError, shared.loader.DataLoadError) as error:
                row.update(status='blocked', failureClass=failure_class(error), nextAction='Inspect child diagnostics and refresh applicable evidence')
            self.save('row_prepared')
        self.save('bulk_prepared')
        return self.summary()

    def previews(self):
        return [{'rowId': row['rowId'], 'resource': row['resource'], 'previewId': proposal['sha256'],
                 'proposal': proposal} for row in self.state['rows']
                if row['rowId'] in self.pending for _, proposal in [self.pending[row['rowId']]]]

    def approve(self, row_id, preview_id, *, monitor=True):
        intake.require(not any(r['status'] in {'blocked', 'failed', 'cancelled', 'uncertain', 'submitting',
                                              'verification_failed', 'submitted', 'succeeded'}
                               for r in self.state['rows']),
                       'Resolve failures or explicitly defer blocked rows before further submission')
        ready = next((r for r in self.state['rows'] if r['status'] == 'ready'), None)
        intake.require(ready is not None and ready['rowId'] == row_id and row_id in self.pending,
                       'Approve the next exact live row proposal in the displayed order')
        flow, proposal = self.pending[row_id]
        intake.require(proposal.get('sha256') == preview_id, 'Approve the exact displayed preview')
        # Check disk context/intent without replacing the memory-owned live session.
        self.flow(ready)
        ready['status'] = 'submitting'
        self.save('row_submission_started')
        try:
            flow.submit(preview_id)
            ready['status'] = outcome(flow)
            if flow.state.get('root', {}).get('requestId'):
                ready['requestId'] = flow.state['root']['requestId']
            self.save('row_submission_returned')
            if monitor:
                flow.resume(interval=15, timeout=1800)
                ready['status'] = outcome(flow)
            self.record_verification(ready, flow)
            return self.summary()
        except BaseException:
            root = flow.state.get('root', {}).get('stage')
            ready.update(status='verification_failed' if root == 'succeeded' else
                         root if root in {'failed', 'cancelled', 'verification_failed', 'uncertain'} else 'uncertain',
                         failureClass='execution_or_readback')
            if flow.state.get('root', {}).get('requestId'):
                ready['requestId'] = flow.state['root']['requestId']
            raise
        finally:
            self.record_verification(ready, flow)
            self.pending.pop(row_id, None)
            self.save('row_execution_stopped')

    def resume(self, *, once=True, interval=15, timeout=1800):
        """Only child roots whose write boundary was crossed may be reconciled."""
        for row in self.state['rows']:
            if row.get('initializationFailed') or row['status'] in {'no_change', 'verified', 'deferred'}:
                continue
            flow = None
            try:
                flow = self.flow(row)
                root = flow.state.get('root', {})
                if root.get('stage') not in ATTEMPTED:
                    row['status'] = 'not_attempted'
                    continue  # In particular, never recover an approval file into a new write.
                if root['stage'] in {'submitting', 'uncertain'} and not (root.get('requestId') or root.get('contentId')):
                    row.update(status='uncertain', nextAction='Manual reconciliation; no known external ID')
                    continue
                flow.resume(monitor=not once, interval=interval, timeout=timeout)
                row['status'] = outcome(flow)
                if flow.state.get('root', {}).get('requestId'):
                    row['requestId'] = flow.state['root']['requestId']
            except (ValueError, OSError, KeyError, shared.loader.DataLoadError):
                row.update(status='verification_failed' if row['status'] in {'succeeded', 'verification_failed'}
                           else 'uncertain', failureClass='reconciliation')
            finally:
                if flow is not None:
                    self.record_verification(row, flow)
                self.save('row_read_only_reconciliation')
        return self.summary()


def initialize(args):
    directory, project = args.run_dir.resolve(), args.project.resolve()
    shared.require_maintenance_directory(directory, project, getattr(args, 'private_runtime_root', None))
    request = intake.read(args.request)
    workbook_baseline = None
    if getattr(args, 'workbook_baseline', None):
        import bulk_update_snapshot
        workbook_baseline = bulk_update_snapshot.validate_baseline(shared.read(args.workbook_baseline))
        intake.require({r['rowId'] for r in request['rows']} == {r['rowId'] for r in workbook_baseline['rows']},
                       'Workbook request must retain every exported resource row')
    binding = shared.require_project_runbook(project)
    intake.require(binding['serverUrl'].rstrip('/') == args.target.rstrip('/'), 'Run Book environment mismatch')
    state = {'schemaVersion': 1, 'project': str(project), 'environment': args.environment,
             'target': args.target.rstrip('/'), 'principal': args.principal,
             'properties': str(args.properties.resolve()), 'tokenCache': 'auto', 'rows': []}
    shared.CoreServices(state, directory).config()
    shared.CoreServices(state, directory).check_principal(args.principal)
    directory.mkdir(parents=True)
    shared.write(directory / 'inputs' / 'intent.json', request)
    shared.write(directory / 'bulk-checkpoint.json', state)
    coordinator = Coordinator(directory)
    identities = {}
    for row in request['rows']:
        record = {'rowId': row['rowId'], 'resource': row['resource'], 'status': 'pending'}
        coordinator.state['rows'].append(record)
        try:
            path = coordinator.child_path(record)
            # Inputs are retained privately by existing task contracts, never tracked.
            input_dir = directory / 'inputs'
            input_dir.mkdir(exist_ok=True)
            source = input_dir / (row['rowId'] + '.json')
            child = child_request(row, state, path)
            shared.write(source, child)
            child_args = SimpleNamespace(**vars(args))
            child_args.run_dir, child_args.request = path, source
            child_args.token_cache = Path('auto')
            child_args.id = row['target'].get('id')
            child_args.number = row['target']['number']
            MODULES[row['resource']].initialize(child_args)
            flow = MODULES[row['resource']].Maintenance(path)
            if workbook_baseline is not None:
                bulk_update_snapshot.assert_current(workbook_baseline, row, flow.state['baseline'], state)
            record.update(id=str(flow.state['id']), number=flow.state['number'],
                          requestFingerprint=digest(flow.state['request']))
            key = (row['resource'], record['id'])
            if key in identities:
                identities[key].update(status='blocked', initializationFailed=True, failureClass='duplicate_identity')
                record.update(status='blocked', initializationFailed=True, failureClass='duplicate_identity')
            else:
                identities[key] = record
                if not row['changes']:
                    record['status'] = 'no_change'
        except (ValueError, OSError, shared.loader.DataLoadError):
            record.update(status='blocked', initializationFailed=True, failureClass='identity_or_input',
                          nextAction='Inspect task diagnostics; preserve the original request and start corrected work in a new run')
        coordinator.save('row_initialized')
    coordinator.record_activity('init')
    return coordinator.summary()


def serve(coordinator, input_stream=None, output_stream=None):
    """One live connection; independent exact approval for each prepared child."""
    input_stream, output_stream = input_stream or sys.stdin, output_stream or sys.stdout
    messages, closed = queue.Queue(), threading.Event()
    def reader():
        try:
            for line in input_stream:
                if len(line) > 1024 * 1024:
                    break
                try:
                    if json.loads(line) == {'command': 'cancel'}:
                        for entry in list(bridge._pending.values()):
                            entry['session'].request_cancel()
                except ValueError:
                    pass
                messages.put(line)
        finally:
            closed.set()
            messages.put(None)
    threading.Thread(target=reader, daemon=True).start()
    for entry in bridge._pending.values():
        entry['session'].connection_alive = lambda: not closed.is_set()
    def emit(value):
        print(json.dumps(value), file=output_stream, flush=True)
    emit({'state': 'awaiting_approval', 'summary': coordinator.summary(), 'previews': coordinator.previews()})
    try:
        while coordinator.pending:
            try:
                line = messages.get(timeout=1800)
            except queue.Empty:
                emit({'state': 'expired'})
                return
            if line is None or closed.is_set():
                emit({'state': 'cancelled'})
                return
            command = json.loads(line)
            if command == {'command': 'cancel'}:
                emit({'state': 'cancelled'})
                return
            if command == {'command': 'status'}:
                emit({'state': 'awaiting_approval', 'summary': coordinator.summary()})
                continue
            intake.require(set(command) == {'command', 'rowId', 'previewId'} and command['command'] == 'approve',
                           'Use exact rowId/previewId approval, status, or cancel')
            try:
                result = coordinator.approve(command['rowId'], command['previewId'])
            except (ValueError, OSError, shared.loader.DataLoadError):
                emit({'state': 'stopped', 'summary': coordinator.summary()})
                return
            emit({'state': 'row_result', 'summary': result})
            if any(r['status'] in ATTEMPTED - {'verified'} for r in coordinator.state['rows']):
                return
        emit({'state': 'complete', 'summary': coordinator.summary()})
    finally:
        for key, entry in list(bridge._pending.items()):
            entry['session'].request_cancel()
            if entry['session'].state not in bridge.core.TERMINAL:
                entry['session'].finish('cancelled')
            bridge._pending.pop(key, None)


def main(argv=None):
    configure_console_output()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir', required=True, type=Path)
    commands = p.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('--private-runtime-root', type=Path,
                      help='Explicit private storage root outside the repository/project for customer runtime data')
    for field in ('project', 'properties', 'request'):
        init.add_argument('--' + field, required=True, type=Path)
    for field in ('environment', 'target', 'principal'):
        init.add_argument('--' + field, required=True)
    init.add_argument('--workbook-baseline', type=Path,
                      help='Trusted export baseline; required for requests produced by populated workbook comparison')
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--evidence', required=True, type=Path)
    prepare.add_argument('--row', action='append', help='Explicit ready subset; other unattempted rows are deferred')
    prepare.add_argument('--reprepare', action='store_true')
    prepare.add_argument('--interactive-session', action='store_true')
    commands.add_parser('status')
    resume = commands.add_parser('resume')
    resume.add_argument('--monitor', action='store_true')
    resume.add_argument('--interval', type=int, default=15)
    resume.add_argument('--timeout', type=int, default=1800)
    args = p.parse_args(argv)
    try:
        if args.command == 'init':
            result = initialize(args)
        else:
            with shared.exclusive(args.run_dir), ExitStack() as locks:
                coordinator = Coordinator(args.run_dir)
                if args.command in {'prepare', 'resume'}:
                    for row in coordinator.state['rows']:
                        if not row.get('initializationFailed'):
                            locks.enter_context(shared.exclusive(coordinator.child_path(row)))
                if args.command == 'prepare':
                    result = coordinator.prepare(shared.read(args.evidence), selected=args.row, reprepare=args.reprepare)
                    if args.interactive_session and coordinator.pending:
                        try:
                            serve(coordinator)
                        finally:
                            coordinator.record_activity('execute')
                        return 0 if all(r['status'] in {'verified', 'no_change', 'deferred'}
                                        for r in coordinator.state['rows']) else 1
                elif args.command == 'resume':
                    result = coordinator.resume(once=not args.monitor, interval=args.interval, timeout=args.timeout)
                else:
                    result = coordinator.summary()
                if args.command != 'status':
                    coordinator.record_activity(args.command)
        print(json.dumps(result, indent=2))
        return 1 if any(r['status'] in {'blocked', 'failed', 'cancelled', 'uncertain', 'verification_failed'}
                       for r in result['rows']) else 0
    except (ValueError, OSError, KeyError, TypeError, shared.loader.DataLoadError):
        print(json.dumps({'status': 'blocked', 'automaticRetry': False,
                          'nextAction': 'Inspect private row checkpoints; never replay an uncertain submission'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
