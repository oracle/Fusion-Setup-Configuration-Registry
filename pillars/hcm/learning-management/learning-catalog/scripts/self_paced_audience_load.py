"""Continue verified SPL parents with one audience-only Core load session.

The host retains stdin/stdout while obtaining approval. No REST writes, saved
approvals, DAT/ZIP preparation or automatic resubmission are supported here.
"""
import argparse
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from catalog_access import fingerprint
from catalog_audience_loader import ROOT, CREATE_COLUMNS, validate_schema
from community_create_resolver import REPO, module
from self_paced_load_session import receipt_from_report
from self_paced_platform import acquire_lock, release_lock, run_configuration, retained_terminal
import self_paced_audience as audience
import self_paced_session_runner as host


def prepare(members, accepted, owner):
    """Re-read original receipts and parents; retain fresh plans only in memory."""
    import self_paced_readback as readback
    import self_paced_batch as batch
    if (not members or len(members) != len(accepted['submissions'])
            or accepted.get('batch_context') is not None
            and accepted['batch_context'] != batch.context(members, verify_content=False)):
        raise ValueError('SPL-AUDIENCE: original accepted membership differs')
    for m, sub in zip(members, accepted['submissions']):
        if readback.validate_submission(m['request'], m['evidence']['foundations'], sub) != accepted['receipt']:
            raise ValueError('SPL-AUDIENCE: original receipt differs')
    plans = []
    schema = None
    loads = owner.loads(members, accepted)
    for m, sub, load in zip(members, accepted['submissions'], loads):
        request = m['request']
        if not request.get('audience_intent'):
            continue
        observed = owner.observe(m, sub, load, upload_only=False)
        reads, envelope = owner.reads(request)
        current_schema = audience.read_loader_schema(reads)
        if schema is not None and validate_schema(current_schema) != validate_schema(schema):
            raise ValueError('SPL-AUDIENCE-REGISTRATION: batch registration changed')
        schema = current_schema
        plans.append(audience.plan(request, m['evidence']['foundations'], sub, load, observed,
                                   envelope, reads, schema=schema))
    if not plans:
        raise ValueError('SPL-AUDIENCE: original receipt has no selected audiences')
    targets = [{k: p['binding'][k] for k in ('host', 'environment', 'principal', 'runbook_ref')} for p in plans]
    if any(t != targets[0] for t in targets):
        raise ValueError('SPL-AUDIENCE: batch target or principal differs')
    rows = [row for p in plans for row in p['rows']]
    if len({tuple(sorted(r.items())) for r in rows}) != len(rows):
        raise ValueError('SPL-AUDIENCE: duplicate associations across batch members')
    return {'plans': plans, 'rows': rows, 'schema': schema,
            'warnings': list(dict.fromkeys(w for p in plans for w in p['warnings'])),
            'expires_at': min(p['expires_at'] for p in plans)}


def source_csv(prepared):
    """A private CSV input only. Core serializes DAT/ZIP after its approval."""
    validate_schema(prepared['schema'])
    columns = [c for c in prepared['schema'].sections_by_discriminator[ROOT].attribute_names if c in CREATE_COLUMNS]
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator='\n')
    writer.writeheader()
    writer.writerows(prepared['rows'])
    return output.getvalue()


def require_no_legacy_uncertainty(project, accepted):
    """An old REST reservation is evidence to reconcile, never a load approval."""
    directory = Path(project) / 'state/manage-self-paced-learning/audience-attempts'
    if directory.is_symlink():
        raise ValueError('SPL-AUDIENCE: unsafe legacy journal path')
    receipts = {fingerprint(s['receipt']) for s in accepted['submissions']}
    for path in directory.glob('*.json'):
        if path.is_symlink():
            raise ValueError('SPL-AUDIENCE: unsafe legacy journal')
        record = json.loads(path.read_text())
        if record.get('parent_receipt_fingerprint') in receipts and record.get('status') == 'submission_uncertain':
            raise ValueError('SPL-AUDIENCE: reconcile the uncertain legacy REST association before preparing missing audience rows')


def validate_capture(prepared, event):
    task_code, task_name = (('CUSTOM_COURSES', 'Manage Courses')
                            if prepared.get('task') == 'manage-courses'
                            else ('CUSTOM_SELF_PACED_LEARNING', 'Manage Self-Paced Learning'))
    if (event.get('state') != 'awaiting_task_rules' or event.get('nativeSources')
            or event.get('taskValidation', {}).get('taskCode') != task_code
            or event['taskValidation'].get('taskName') != task_name):
        raise ValueError('SPL-AUDIENCE: exact Core audience task capture required')
    records = event.get('records', [])
    if len(records) != 1 or len(records[0].get('sections', [])) != 1:
        raise ValueError('SPL-AUDIENCE: one standalone audience section required')
    section = records[0]['sections'][0]
    headers = section.get('headers', [])
    expected_headers = [c for c in prepared['schema'].sections_by_discriminator[ROOT].attribute_names if c in CREATE_COLUMNS]
    values = section.get('rows', [])
    if (not prepared['rows'] or section.get('discriminator') != ROOT or list(headers) != expected_headers
            or any(len(row) != len(headers) for row in values)
            or [dict(zip(headers, row)) for row in values] != prepared['rows']
            or section.get('directives') not in (None, ['MERGE'] * len(values), ('MERGE',) * len(values))):
        raise ValueError('SPL-AUDIENCE: captured audience rows differ from the verified missing associations')
    return True


class LiveSession:
    """Bind task capture and assent to one retained Core process handle."""
    def __init__(self, handle, prepared, event):
        validate_capture(prepared, event)
        self.handle, self.prepared = handle, deepcopy(prepared)
        self._plan_fingerprint = fingerprint(self.prepared['plans'])
        self.stage, self.preview_id = 'validated', None

    def __getstate__(self):
        raise TypeError('Audience approval and source state must remain in memory')

    def require(self, handle, stage):
        if handle is None or handle is not self.handle or self.stage != stage:
            raise ValueError('SPL-AUDIENCE: lost session or invalid command order; validate again')

    def rules(self, handle, event):
        self.require(handle, 'validated')
        if event != {'state': 'awaiting_task_rules', 'rulesAccepted': True}:
            raise ValueError('SPL-AUDIENCE: Core must accept the complete Task Hook evaluation')
        self.stage = 'rules_accepted'

    def preview(self, handle, event):
        self.require(handle, 'rules_accepted')
        import re
        if (set(event) != {'state', 'previewId', 'markdown'} or event['state'] != 'awaiting_approval'
                or not re.fullmatch('[0-9a-f]{32}', str(event['previewId'])) or not isinstance(event['markdown'], str)):
            raise ValueError('SPL-AUDIENCE: current Core preview required')
        self.preview_id, self.stage = event['previewId'], 'awaiting_approval'
        return event['markdown']

    def approve(self, handle, refresh, *, user_authorized=False, now=None):
        self.require(handle, 'awaiting_approval')
        from course_parent_readback import timestamp
        if user_authorized is not True:
            raise ValueError('SPL-AUDIENCE: explicit current Core load approval required')
        if fingerprint(self.prepared['plans']) != self._plan_fingerprint:
            raise ValueError('SPL-AUDIENCE: captured audience plan changed; validate again')
        if (now or datetime.now(timezone.utc)) >= timestamp(self.prepared['expires_at']):
            raise ValueError('SPL-AUDIENCE: audience preview evidence expired; validate again')
        current = refresh()
        if (now or datetime.now(timezone.utc)) >= timestamp(self.prepared['expires_at']):
            raise ValueError('SPL-AUDIENCE: audience evidence expired during final checks')
        keys = ('binding', 'parent_receipt_fingerprint', 'parent_number', 'rows', 'schema_fingerprint',
                'metadata_fingerprint', 'references_fingerprint', 'access_assessment', 'warnings',
                'registration_requalification')
        if self.prepared.get('task') == 'manage-courses':
            keys += ('parent_identity_fingerprint', 'existing', 'expected')
        stable = lambda p: [{k: v[k] for k in keys} for v in p['plans']]
        if stable(current) != stable(self.prepared):
            raise ValueError('SPL-AUDIENCE: parent, audience, access or registration changed; obtain a fresh preview')
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}


def monitor(record, read_status, verify, save, *, emit=lambda event: None,
            clock=lambda: datetime.now(timezone.utc), monotonic=time.monotonic, sleep=time.sleep):
    """Bounded status and independent association reads; never initiate a load."""
    receipt = record['receipt']
    end = monotonic() + 1800
    started = clock()
    try:
        while monotonic() < end:
            raw = read_status(receipt)
            rows = raw.get('dataSets')
            if (str(raw.get('RequestId')) != str(receipt['RequestId']) or not isinstance(rows, list)
                    or raw.get('dataSetCount') != len(rows)):
                raise ValueError('SPL-AUDIENCE: status is not bound to the accepted audience receipt')
            if len(rows) == 1:
                row = rows[0]
                if (str(row.get('DataSetRequestId')) != str(receipt['RequestId'])
                        or row.get('UcmContentId') != receipt['ContentId'] or row.get('DataSetName') != receipt['dataSetName']
                        or list(map(str, raw.get('queriedDataSetIds', []))) != [str(row.get('DataSetId'))]
                        or not str(row.get('DataSetId', '')).isdecimal()):
                    raise ValueError('SPL-AUDIENCE: audience data set attribution differs')
                record['last_status'] = row.get('DataSetStatus')
                for target, source in (('total', 'ObjectTotalCount'), ('loaded', 'ObjectLoadedCount'), ('failed', 'ObjectErrorCount')):
                    from self_paced_load_result import integer
                    record[target] = integer(row.get(source))
                # Error content stays in Core's restricted diagnostic logs.
                record['diagnostic_log_count'] = len(raw.get('nonFsmErrorLogs', []))
                if record['last_status'] in ('ORA_SUCCESS', 'ORA_IN_ERROR', 'ORA_WARNING', 'ORA_CANCELLED'):
                    record['associations_verified'] = verify()
                    clean = (record['last_status'] == 'ORA_SUCCESS' and record['failed'] == 0
                             and record['total'] == record['loaded'] == record['association_count']
                             and raw.get('errorCount') == 0 and raw.get('dataSetErrors') == []
                             and raw.get('nonFsmErrorLogs') == [] and raw.get('nonFsmErrorLogErrors') == [])
                    record['status'] = ('verified' if clean and record['associations_verified'] else 'reconciliation_required')
                    if record['status'] != 'verified':
                        record['failure_class'] = 'process_failed' if record['last_status'] != 'ORA_SUCCESS' else 'fusion_api'
                        record.setdefault('errors', []).append({'stage': 'audience_readback', 'failure_class': record['failure_class'],
                            'message': 'Audience load status and exact association readback require reconciliation.',
                            'recommended_action': 'Resume this receipt before a separately approved missing-link recovery.'})
                    save(record); emit({k: record[k] for k in ('status', 'receipt', 'last_status', 'associations_verified')})
                    return 0 if record['status'] == 'verified' else 2
            elif rows or raw.get('queriedDataSetIds') != []:
                raise ValueError('SPL-AUDIENCE: one exact audience data set required')
            record['status'] = 'monitoring'; save(record)
            emit({'state': 'audience_load_in_progress', 'receipt': receipt, 'last_status': record.get('last_status')})
            deadline = min(end, monotonic() + 30)
            while monotonic() < deadline:
                sleep(min(1, deadline - monotonic()))
        record.update(status='timed_out', failure_class='process_timeout')
    except KeyboardInterrupt:
        record['status'] = 'interrupted'
    except Exception as error:
        from self_paced_diagnostics import diagnostic
        detail = diagnostic(error, 'audience_monitor', submission_possible=True)
        record.update(status='reconciliation_required', diagnostic=detail, failure_class=detail['failure_class'])
        record.setdefault('errors', []).append(detail)
    record.update(elapsed_wait_seconds=max(0, (clock() - started).total_seconds()),
                  next_action='Resume read-only checks for this same audience receipt. Never replay the parent or an uncertain audience load.')
    save(record); emit(deepcopy(record))
    return 2


def _main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'parent-checkpoint', 'task-context'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--sequence', required=True, type=int)
    parser.add_argument('--batch-manifest', type=Path)
    parser.add_argument('--request', type=Path)
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--resume', action='store_true', help='Read-only monitoring of the same audience receipt')
    parser.add_argument('--recover', action='store_true', help='Reconcile a terminal partial load and prepare missing links for fresh Core approval')
    args = parser.parse_args(argv)
    from self_paced_batch_runner import project_file, read_members
    from self_paced_completion_owner import Owner
    from self_paced_evidence import EvidenceStore
    import self_paced_write_handoff as handoff
    project = args.project.resolve(strict=True); project.relative_to(REPO / 'project')
    if project == REPO / 'project' or args.sequence <= 0:
        parser.error('Select one project and its positive task sequence')
    parent = project_file(project, args.parent_checkpoint)
    saved = json.loads(parent.read_text())
    if args.batch_manifest:
        members, _ = read_members(project, args.batch_manifest, completing=True)
        accepted = saved['accepted']
    else:
        if not args.request or not args.evidence:
            parser.error('single-item continuation requires request and evidence')
        members = [{'request': json.loads(project_file(project, args.request).read_text()),
                    'evidence': EvidenceStore(project).load(project_file(project, args.evidence))}]
        accepted = {'receipt': saved['submission']['receipt'], 'submissions': [saved['submission']]}
    if saved.get('status') not in ('accepted', 'VERIFIED'):
        raise ValueError('SPL-AUDIENCE: an accepted original parent checkpoint is required')
    for member in members:
        _, context, task, _ = handoff.selected(project, args.task_context, member['request'])
        if task['sequence'] != args.sequence or ROOT not in task.get('business_objects', []):
            raise ValueError('SPL-AUDIENCE: refresh local task context through Core with both declared business objects and the original sequence')
        handoff.configured_target(project, member['request'])
    checkpoint = parent.with_name(parent.stem + '-audiences.json')
    if checkpoint.is_symlink():
        raise ValueError('SPL-AUDIENCE: unsafe audience checkpoint')
    owner = Owner(project, parent, saved, transient=True)
    emit = lambda e: print(json.dumps(e), flush=True)
    persist = lambda record: host.checkpoint(checkpoint, record)
    scope = {k: members[0]['request'][k] for k in ('host', 'environment', 'principal', 'runbook_ref')}
    previous = json.loads(checkpoint.read_text()) if checkpoint.exists() else None
    parent_binding = {'parent_receipt': accepted['receipt'], 'scope': scope,
                      'members': [fingerprint(m['request']) for m in members]}
    if previous is not None and any(previous.get(k) != v for k, v in parent_binding.items()):
        raise ValueError('SPL-AUDIENCE: audience checkpoint belongs to another parent or target')
    def finish_parent(code):
        if code:
            return code
        # Continue the original completion/ESS consent, never another parent load.
        from self_paced_monitor import exclusive_checkpoint
        with exclusive_checkpoint(parent):
            if args.batch_manifest:
                from self_paced_batch_runner import complete
                return complete(project, parent, members)
            return host.complete_single(project, parent, project_file(project, args.request), project_file(project, args.evidence))
    def verify():
        for m in members:
            if not m['request'].get('audience_intent'):
                continue
            r = m['request']; reads, e = owner.reads(r)
            # Observation binds generated numbers to the accepted parent receipt.
            i = members.index(m); sub = accepted['submissions'][i]
            load = owner.loads([m], {'receipt': accepted['receipt'], 'submissions': [sub]})[0]
            observed = owner.observe(m, sub, load, upload_only=False)
            if audience.readback(r, m['evidence']['foundations']['learner_audience'], reads, observed['parent'])['status'] != 'verified':
                return False
        return True
    status_core = module('spl_audience_status', 'core/data-loader/scripts/get_data_load_info.py')
    def read_status(receipt):
        handoff.configured_target(project, members[0]['request'])
        owner.reads(members[0]['request'])  # verify the original signed-in principal
        return status_core.get_data_load_info(receipt['RequestId'], auth_options={'open_browser': False})
    lock_path = project / 'state/manage-self-paced-learning/session.lock'
    if lock_path.is_symlink():
        raise ValueError('SPL-AUDIENCE: unsafe session lock')
    with lock_path.open('a') as lock:
        acquire_lock(lock)
        try:
            if args.resume:
                if previous is None or not previous.get('receipt'):
                    raise ValueError('SPL-AUDIENCE: no accepted audience receipt to resume')
                return finish_parent(monitor(previous, read_status, verify, persist, emit=emit))
            if previous and previous.get('submission_possible'):
                if not args.recover or previous.get('last_status') not in ('ORA_IN_ERROR', 'ORA_WARNING', 'ORA_CANCELLED'):
                    raise ValueError('SPL-AUDIENCE: reconcile the prior audience receipt with --resume; never replay an uncertain load')
                # Confirm terminal status again before preparing any recovery rows.
                monitor(previous, read_status, verify, persist, emit=emit)
                if previous.get('status') != 'reconciliation_required' or previous.get('last_status') not in ('ORA_IN_ERROR', 'ORA_WARNING', 'ORA_CANCELLED'):
                    return 2
            prepared = prepare(members, accepted, owner)
            if not prepared['rows']:
                emit({'state': 'audience_verified', 'submissions': 0}); return finish_parent(0)
            require_no_legacy_uncertainty(project, accepted)
            from self_paced_execution_manifest import source_snapshot, require_frozen
            frozen_source = source_snapshot(REPO, relevant_only=True)
            frozen_context = Path(context).read_bytes()
            with ExitStack() as stack:
                folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='spl-audience-')))
                source = folder / (ROOT + '.csv')
                source.write_text(source_csv(prepared), encoding='utf-8'); source.chmod(0o600)
                config = stack.enter_context(run_configuration(scope['runbook_ref']))
                command = [sys.executable, '-B', str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
                           '--interactive-session', str(source), '--task-context', str(context), '--task-name', 'Manage Self-Paced Learning',
                           '--sequence', str(args.sequence), '--run-config', config]
                core = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
                stack.callback(core.wait)
                stack.callback(core.terminate)
                stack.callback(core.stdin.close)
                first = host.read_core_event(core.stdout)
                session = LiveSession(core, prepared, first)
                emit({'state': 'audience_prepared', 'item_count': len(prepared['plans']), 'association_count': len(prepared['rows']),
                      'expires_at': prepared['expires_at'],
                      'warnings': prepared['warnings'], 'permission_note': 'Write privileges remain unverified unless audited. Fusion enforces the approved audience load.'})
                emit(first)
                record = {**parent_binding, 'status': 'validated', 'submission_possible': False,
                          'association_count': len(prepared['rows']), 'automatic_retry': False,
                          'registration_requalifications': [deepcopy(p['registration_requalification'])
                              for p in prepared['plans'] if p.get('registration_requalification')],
                          'history': (previous.get('history', []) + [{k: v for k, v in previous.items() if k != 'history'}]) if previous else []}
                def send(value):
                    core.stdin.write(json.dumps(value) + '\n'); core.stdin.flush()
                    return host.read_core_event(core.stdout)
                with retained_terminal(sys.stdin):
                    for line in sys.stdin:
                        incoming = json.loads(line)
                        if incoming.get('command') == 'rules' and set(incoming) == {'command', 'ruleResults'}:
                            answer = send(incoming); session.rules(core, answer); emit(answer)
                        elif incoming == {'command': 'preview'}:
                            answer = send(incoming); session.preview(core, answer); emit(answer)
                        elif incoming == {'command': 'approve', 'user_authorized': True}:
                            require_frozen(frozen_source, source_snapshot(REPO, relevant_only=True))
                            if Path(context).read_bytes() != frozen_context:
                                raise ValueError('SPL-AUDIENCE: task context changed after capture; validate again')
                            approval = session.approve(core, lambda: prepare(members, accepted, owner), user_authorized=True)
                            require_frozen(frozen_source, source_snapshot(REPO, relevant_only=True))
                            record.update(status='submission_uncertain', submission_possible=True)
                            persist(record)  # reserve before the first possible Core write
                            answer = send(approval); emit(answer)
                            if answer.get('state') != 'success':
                                record['diagnostic'] = host.terminal_diagnostic(answer); persist(record); return 2
                            record.update(status='accepted', receipt=receipt_from_report(answer), accepted_at=datetime.now(timezone.utc).isoformat())
                            persist(record)
                            return finish_parent(monitor(record, read_status, verify, persist, emit=emit))
                        elif incoming == {'command': 'cancel'}:
                            emit(send(incoming)); return 0
                        else:
                            raise ValueError('SPL-AUDIENCE: unsupported host command')
                return 2  # EOF cancels; saved assent is never replayed
        finally:
            release_lock(lock)


def main(argv=None):
    try:
        return _main(argv)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        from self_paced_diagnostics import diagnostic
        print(json.dumps({'state': 'blocked', 'diagnostic': diagnostic(error, 'audience_load'), 'automatic_retry': False}), flush=True)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
