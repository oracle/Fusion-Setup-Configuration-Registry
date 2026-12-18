#!/usr/bin/env python3
"""Attached Community membership host for the public Core Data Loader session.

The same host serves Official, Topic and Category additions. Captured content and
explicit approval exist only in this process. Requested role identities may be
retained in a private 0600 recovery manifest outside the repository; project
checkpoints contain hashes, bindings, accepted receipts and redacted outcomes.
Core owns serialization, load approval, authentication and external transport.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
import argparse
import json
import os
import catalog_platform as platform_support
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid
from self_paced_platform import acquire_lock, release_lock

import community_membership_processing as processing
import community_execution_review as execution_review
import community_membership_live as membership_live
import community_relationship_session as relationships
from community_create_resolver import REPO, module
from community_parent_proposal import fingerprint, require

COMMON = Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'
sys.path.insert(0, str(COMMON))
import catalog_import

MAX_EVENT_BYTES = 16 * 1024 * 1024
SOURCE = 'community_membership_session_runner.accept'


def now():
    return datetime.now(timezone.utc).isoformat()


def read_event(stream):
    """Skip Core's one progress event, retaining all terminal/failure events."""
    for index in range(2):
        line = stream.readline(MAX_EVENT_BYTES + 1)
        require(line and line.endswith('\n') and len(line.encode('utf-8')) <= MAX_EVENT_BYTES,
                'Lost or oversized session event; retain the receipt and do not replay.')
        event = json.loads(line)
        require(isinstance(event, dict), 'Expected a session command object.')
        if index == 0 and event == {'state': 'validating'}:
            continue
        return event
    raise ValueError('Core capture unavailable.')


class CoreSessionStopped(Exception):
    """Keep Core's terminal report in memory instead of masking its cause."""
    def __init__(self, event):
        super().__init__('Core Data Loader session stopped.')
        self.event = deepcopy(event)


def read_core_event(stream):
    event = read_event(stream)
    if event.get('state') in ('failure', 'expired', 'cancelled'):
        raise CoreSessionStopped(event)
    return event


def capture_digest(event, binding):
    """Bind both workbook records and native DAT bytes to resolved intent."""
    require(event.get('state') == 'awaiting_task_rules'
            and event.get('sourceContentIsUntrusted') is True,
            'Use Core captured input from the current task session.')
    return fingerprint({'records': event.get('records', []),
                        'nativeSources': event.get('nativeSources', []),
                        'taskValidation': event.get('taskValidation'),
                        'membership_binding': binding})


def accepted_receipt(event):
    """Parse the exact successful single-load public Core initiation report."""
    require(set(event) == {'state', 'markdown'} and event['state'] == 'success',
            'A successful same-session Core receipt is required.')
    report = event['markdown']
    require(isinstance(report, str) and len(report) <= 32768, 'Invalid Core receipt report.')
    pairs = re.findall(r'^\| Content ID \(Request ID\) \| (UCMFA[0-9]+) \(([1-9][0-9]*)\) \|$', report, re.M)
    names = re.findall(r'^\| Data Set Name \| ([^|\r\n]+) \|$', report, re.M)
    require(len(pairs) == len(names) == 1 and report.count('| Content ID (Request ID) |') == 1
            and report.count('| Data Set Name |') == 1
            and re.fullmatch(r'[A-Za-z0-9_. :+\-]+\.zip', names[0]) and '..' not in names[0],
            'Missing, ambiguous or unsafe Core receipt identifiers.')
    return {'ContentId': pairs[0][0], 'RequestId': pairs[0][1], 'dataSetName': names[0]}


def _integer(value):
    require(type(value) is int and value >= 0 or isinstance(value, str)
            and value.isascii() and value.isdecimal(), 'Missing or invalid load count.')
    return int(value)


def load_observation(raw, receipt, expected_count):
    """Interpret actual get_data_load_info output, never a caller's success flag."""
    require(isinstance(raw, dict) and str(raw.get('RequestId')) == receipt['RequestId'],
            'Load status belongs to another accepted request.')
    if raw.get('dataSets') == [] and raw.get('dataSetCount') == 0 and raw.get('queriedDataSetIds') == []:
        return {'status': 'pending', 'receipt': deepcopy(receipt), 'reason': 'Data set not available yet.'}
    rows = raw.get('dataSets')
    require(isinstance(rows, list) and len(rows) == 1 and raw.get('dataSetCount') == 1,
            'Accepted membership load must resolve exactly one data set.')
    row = rows[0]
    require(str(row.get('DataSetRequestId')) == receipt['RequestId']
            and row.get('UcmContentId') == receipt['ContentId']
            and row.get('DataSetName') == receipt['dataSetName']
            and re.fullmatch(r'[1-9][0-9]*', str(row.get('DataSetId', '')))
            and list(map(str, raw.get('queriedDataSetIds', []))) == [str(row['DataSetId'])],
            'Load data set and diagnostics differ from the accepted receipt.')
    result = {'status': 'pending', 'receipt': deepcopy(receipt), 'data_set_id': str(row['DataSetId']),
              'raw_status': row.get('DataSetStatus'), 'expected_rows': expected_count,
              'loaded': row.get('LineLoadedCount'), 'failed': row.get('LineErrorCount')}
    if row.get('DataSetStatus') == 'ORA_IN_ERROR':
        return {**result, 'status': 'failed', 'failure_class': 'process failed'}
    if row.get('DataSetStatus') != 'ORA_SUCCESS':
        return result
    require(all(isinstance(raw.get(k), list) for k in
                ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors'))
            and type(raw.get('errorCount')) is int, 'Complete Core diagnostics are required.')
    errors = bool(raw['errorCount'] or raw['dataSetErrors'] or raw['nonFsmErrorLogErrors'])
    for log in raw['nonFsmErrorLogs']:
        require(isinstance(log, dict), 'Invalid Core diagnostic record.')
        for key in ('failedLines', 'dataSetAllObjects', 'sectionErrors'):
            require(isinstance(log.get(key), list), 'Incomplete Core diagnostic sections.')
            errors = errors or bool(log[key])
    zero = ('ObjectErrorCount', 'FileLineImportErrorCount', 'LineErrorCount',
            'LineHeldCount', 'LineUnprocessedCount', 'UnprocessedCount', 'SkippedCount',
            'RollbackErrorCount', 'ImportErrorCount', 'MsgCount')
    complete = (not errors and row.get('SourceType') == 'ZIP_DAT_FILE'
                and all(row.get(k) == 'SUCCESS' for k in
                        ('TransferStatus', 'ImportedStatus', 'LoadedStatus'))
                # Successful Community loads may have no loader post-process.
                # Membership Expansion is a separate conditional ESS operation.
                and row.get('PostProcessStatus') in (None, 'SUCCESS')
                and all(_integer(row.get(k)) == 0 for k in zero)
                and all(_integer(row.get(k)) == expected_count for k in
                        ('FileLineTotalCount', 'FileLineImportSuccessCount', 'LineLoadedCount'))
                and _integer(row.get('ObjectTotalCount')) == _integer(row.get('ObjectLoadedCount'))
                and _integer(row.get('ObjectTotalCount')) > 0)
    return {**result, 'status': 'succeeded' if complete else 'failed',
            'failure_class': None if complete else 'process failed',
            'evidence_sha256': fingerprint(raw)}


class MembershipSession:
    """One live Core process; no deserialization or stored approval replay."""
    def __init__(self, handle, event, *, project, task, number, names, member_type='voluntary',
                 operation='add_member', evaluator=None, operation_ref=None):
        require(handle is not None and task in processing.TASKS
                and operation in ('add_member', 'add_manager'), 'This runner supports Community additions only.')
        self.handle, self.event = handle, deepcopy(event)
        self.intent = dict(project=project, task=task, number=number, names=names,
                           member_type=member_type, operation=operation)
        self.evaluator = evaluator or relationships.membership
        result = self.evaluator(event, **self.intent, return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        self.binding_sha256 = fingerprint(self.binding)
        require(self.binding.get('task') == task and self.binding.get('operation') == operation
                and self.binding.get('number') == number, 'Validated membership intent differs.')
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = capture_digest(event, self.binding)
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'], 'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.expected_roles = []
        for row in self.binding['rows']:
            require(row.get('status') == 'candidate' and row.get('operation') == operation,
                    'Only validated candidate additions may be submitted.')
            role = processing.ROLES['manager'] if operation == 'add_manager' else processing.ROLES[row['member_type']]
            self.expected_roles.append({'community_number': number, 'person_id': str(row['person_id']), 'role': role})
        processing.role_outcome(self.expected_roles, [], complete=True)
        self.operation_ref = operation_ref or 'community-membership-' + uuid.uuid4().hex
        self.plan = processing.preview(self.target, task, operation, self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval = 'validated', None, None
        self.validated_at = now()

    def __getstate__(self):
        raise TypeError('Membership session and approvals must stay in memory.')

    def _require(self, handle, stage):
        require(handle is self.handle and self.stage == stage,
                'Wrong process or session phase; do not replay approval.')

    def rules_command(self):
        return {'command': 'rules', 'ruleResults': deepcopy(self.rule_results)}

    def rules_accepted(self, handle, event):
        self._require(handle, 'validated')
        require(event == {'state': 'awaiting_task_rules', 'rulesAccepted': True}, 'Core did not accept task rules.')
        self.stage = 'rules_accepted'

    def preview(self, handle, event):
        self._require(handle, 'rules_accepted')
        require(set(event) == {'state', 'previewId', 'markdown'}
                and event['state'] == 'awaiting_approval'
                and re.fullmatch(r'[a-f0-9]{32}', str(event['previewId']))
                and isinstance(event['markdown'], str), 'Current Core preview required.')
        self.preview_id, self.stage = event['previewId'], 'awaiting_approval'
        # The Core markdown is byte-for-byte unchanged; ESS is a separate section.
        return {**event, 'conditional_processing': deepcopy(self.plan),
                'processing_summary': 'If the requested roles are not active after this successful load, '
                'track existing Process User Access processing or submit the approved Expansion request. '
                'It can process eligible pending Learning assignments across the environment; '
                'there is no community/person filter. Approve both, approve load only, or cancel.'}

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
                and command['command'] == 'approve' and command['user_authorized'] is True
                and command['ess_decision'] in ('approve', 'defer', 'load_only'),
                'Explicit current load approval and a conditional processing decision are required.')
        fresh = self.evaluator(self.event, **self.intent, return_binding=True)
        require(fresh['membership_binding'] == self.binding,
                'Validated membership state, mapping or target changed; prepare a new preview.')
        require(capture_digest(self.event, self.binding) == self.source_sha256, 'Captured content changed.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                         if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def accept(self, handle, event):
        self._require(handle, 'submission_uncertain')
        receipt = accepted_receipt(event)
        self.saved = {'source': SOURCE, 'target': deepcopy(self.target), 'task': self.intent['task'],
                      'runbook_ref': self.runbook_ref, 'operation': self.intent['operation'],
                      'operation_ref': self.operation_ref, 'source_sha256': self.source_sha256,
                      'binding_sha256': self.binding_sha256, 'expected_roles': deepcopy(self.expected_roles),
                      'receipt': receipt, 'accepted_at': now()}
        # Separate ESS consent, bound to the accepted load; never Core approval.
        self.saved['ess_authorization'] = {
            'decision': deepcopy(self.approval), 'proposal_sha256': self.plan['proposal_sha256'],
            'receipt_sha256': fingerprint(receipt), 'binding_sha256': self.binding_sha256,
            'runbook_ref': self.runbook_ref, 'approved_at': now()}
        self.stage, self.preview_id = 'accepted', None
        return self.redacted('accepted')

    def redacted(self, status):
        record = {'status': status, 'source': SOURCE, 'target': deepcopy(self.target),
                  'task': self.intent['task'], 'operation': self.intent['operation'],
                  'operation_ref': self.operation_ref, 'runbook_ref': self.runbook_ref,
                  'source_sha256': self.source_sha256, 'binding_sha256': self.binding_sha256,
                  'expected_count': len(self.expected_roles), 'automaticRetry': False}
        if hasattr(self, 'saved'):
            record.update(receipt=deepcopy(self.saved['receipt']), accepted_at=self.saved['accepted_at'])
        return record

    @classmethod
    def validate_recovery_roles(cls, saved):
        processing.role_outcome(saved['expected_roles'], [], complete=True)

    @classmethod
    def restore(cls, saved, *, task, number):
        """Read-only/processing recovery; cannot create another Core load approval."""
        require(saved.get('source') == SOURCE and saved.get('task') == task
                and saved.get('operation') in ('add_member', 'add_manager')
                and all(r.get('community_number') == number for r in saved.get('expected_roles', [])),
                'Recovery manifest differs from the selected Community intent.')
        cls.validate_recovery_roles(saved)
        value = cls.__new__(cls)
        value.handle, value.stage, value.approval = object(), 'accepted', None
        value.intent = {'task': task, 'operation': saved['operation'], 'number': number}
        value.saved, value.expected_roles = deepcopy(saved), deepcopy(saved['expected_roles'])
        for key in ('target', 'runbook_ref', 'operation_ref', 'source_sha256', 'binding_sha256'):
            setattr(value, key, deepcopy(saved[key]))
        value.plan = processing.preview(value.target, task, saved['operation'],
                                        value.operation_ref, value.source_sha256)
        execution_review.validate(saved, value.plan)
        consent = saved.get('ess_authorization')
        if consent is not None:
            require(consent.get('proposal_sha256') == value.plan['proposal_sha256']
                    and consent.get('receipt_sha256') == fingerprint(saved['receipt'])
                    and consent.get('binding_sha256') == value.binding_sha256
                    and consent.get('runbook_ref') == value.runbook_ref
                    and consent.get('approved_at'), 'ESS authorization binding changed.')
            decision = consent.get('decision')
            require(decision in ({'decision': 'approve', 'proposal_sha256': value.plan['proposal_sha256']},
                                 {'decision': 'decline'}), 'Invalid retained ESS decision.')
            value.approval = deepcopy(decision)
        return value

    def post_load(self, raw, *, reader_target, checkpoint_path, submit, track, readback,
                  lookup=None, coordinator_path=None):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref},
                'Core load reader target differs from the approved load.')
        observation = load_observation(raw, self.saved['receipt'], len(self.expected_roles))
        if observation['status'] != 'succeeded':
            return {'status': 'load_' + observation['status'], 'load': observation}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0,
                 'load_evidence': observation}
        return relationships.membership_post_load(saved, approval=self.approval,
            checkpoint_path=checkpoint_path, submit=submit, track=track, readback=readback,
            lookup=lookup, coordinator_path=coordinator_path)


def persist(path, value, *, create=False):
    """Atomic redacted checkpoint, never a saved approval or people roster."""
    path = Path(path)
    require(path.parent.is_dir() and not path.is_symlink(), 'Unsafe checkpoint path.')
    fd, temporary = tempfile.mkstemp(prefix='.membership-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as handle:
            platform_support.protect_new_file(temporary)
            json.dump(value, handle, indent=2)
            handle.write('\n'); handle.flush(); os.fsync(handle.fileno())
        if create:
            os.link(temporary, path)
        else:
            platform_support.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def parser():
    value = catalog_import.learning_import.parser()
    value.description = __doc__
    value.add_argument('--project', type=Path, required=True)
    value.add_argument('--task', choices=tuple(processing.TASKS), required=True)
    value.add_argument('--community-number')
    value.add_argument('--consolidated-additions', action='store_true',
                       help='One task-bound source with validated content/member/manager additions.')
    value.add_argument('--group-membership', action='store_true',
                       help='One existing User Group criterion, with separate expanded-role readback.')
    value.add_argument('--group-membership-batch', action='store_true',
                       help='Compatible User Group criteria in one load, with per-criterion readback.')
    value.add_argument('--file-membership', action='store_true',
                       help='One native CSV criterion and its linked person attachment.')
    value.add_argument('--native-membership', action='store_true',
                       help='One qualified native filtered-list criterion with population readback.')
    value.add_argument('--analysis-membership', action='store_true',
                       help='Use a native Analysis report criterion and exact server-audience readback.')
    value.add_argument('--mixed-membership', action='store_true',
                       help='Combine qualified non-CSV sources for one Community in one load.')
    value.add_argument('--hierarchy-membership', action='store_true',
                       help='One native Directs or hierarchy criterion with server-audience readback.')
    value.add_argument('--checkpoint', type=Path, required=True)
    value.add_argument('--resume', action='store_true', help='Read the same accepted receipt; never submit another load.')
    value.add_argument('--review-processing', action='store_true',
                       help='With --resume, review deferred or execution-blocked processing; does not authorize submission.')
    value.add_argument('--record-execution-review-denial', action='store_true',
                       help='With --resume, record a host-observed denial locally; no Fusion calls or submission.')
    value.add_argument('--load-wait-seconds', type=int, default=1800)
    value.add_argument('--processing-wait-seconds', type=int, default=1800)
    value.add_argument('--poll-seconds', type=int, default=30)
    for action in value._actions:
        if action.dest == 'source':
            action.required = False
    return value


def private_manifest(path):
    """Only user-owned private temp files can supply saved role identities."""
    selected = Path(path)
    require(selected.is_absolute() and not selected.is_symlink(), 'Unsafe recovery manifest.')
    resolved = selected.resolve(strict=True)
    resolved.relative_to(Path(tempfile.gettempdir()).resolve())
    require(not resolved.is_relative_to(REPO), 'Recovery identities must remain outside the repository.')
    info = resolved.stat()
    require(platform_support.owned(resolved, private=True) and info.st_size <= MAX_EVENT_BYTES,
            'Recovery manifest must be user-owned, bounded and private.')
    value = json.loads(resolved.read_text())
    require(isinstance(value, dict) and not any(k in value for k in ('approval', 'previewId', 'records', 'nativeSources')),
            'Saved approval or captured source replay is prohibited.')
    return value


def retain_processing_decision(adapter, accepted, output, decision):
    """Retain fresh, receipt-bound ESS consent before any processing dispatch.

    A new private version keeps the old checkpoint recoverable if publishing its
    replacement fails. Execution-review records report the trusted host's
    observed outcome; they never change policy or grant execution permission.
    """
    adapter._require(adapter.handle, 'accepted')
    command = decision.get('command')
    denied = command == 'execution_review_denied'
    prior_review = execution_review.validate(adapter.saved, adapter.plan)
    keys = {'command', 'user_authorized'}
    if denied:
        keys |= {'proposal_sha256', 'reason_code'}
    elif prior_review and prior_review['status'] == 'denied' and command == 'approve_processing':
        keys.add('execution_review')
        execution_review.permitted_resolution(decision, adapter.plan)
    require(set(decision) == keys
            and command in ('approve_processing', 'defer_processing', 'execution_review_denied')
            and decision['user_authorized'] is True, 'Current ESS decision required.')
    require(adapter.saved.get('file_case', {}).get('file_stage') != 'criterion',
            'Criterion creation cannot authorize processing before the file is attached.')
    plan = processing.preview(adapter.target, adapter.intent['task'], adapter.saved['operation'],
                              adapter.operation_ref, adapter.source_sha256)
    require(adapter.plan == plan, 'Processing proposal changed; prepare a fresh preview.')
    if denied:
        require(decision['proposal_sha256'] == plan['proposal_sha256']
                and decision['reason_code'] in execution_review.REASONS,
                'Execution denial must identify the exact proposal and a supported reason code.')
        journal = Path(output).with_name(Path(output).stem + '.processing.json')
        require(not journal.exists(),
                'A processing reservation or receipt exists; reconcile it before reporting a pre-dispatch denial.')
    previous = private_manifest(accepted['private_state_path'])
    require(fingerprint(previous) == accepted.get('private_state_sha256')
            and previous == adapter.saved
            and all(previous.get(k) == accepted.get(k) for k in
                    ('receipt', 'source_sha256', 'binding_sha256', 'target', 'task',
                     'operation', 'operation_ref', 'runbook_ref', 'accepted_at')),
            'Private recovery state changed before the processing decision.')
    approval = ({'decision': 'approve', 'proposal_sha256': plan['proposal_sha256']}
                if command in ('approve_processing', 'execution_review_denied') else {'decision': 'decline'})
    saved = {**deepcopy(previous), 'ess_authorization': {
        'decision': approval, 'proposal_sha256': plan['proposal_sha256'],
        'receipt_sha256': fingerprint(previous['receipt']),
        'binding_sha256': adapter.binding_sha256, 'runbook_ref': adapter.runbook_ref,
        'approved_at': now()}}
    if denied or (prior_review and prior_review['status'] == 'denied' and command == 'approve_processing'):
        saved['execution_review'] = {
            **execution_review.binding(saved, plan), 'source': execution_review.SOURCE,
            'status': 'denied' if denied else 'approved', 'recorded_at': now(),
            'reason_code': decision['reason_code'] if denied else None}
    private_path = Path(accepted['private_state_path']).resolve().with_name('processing-' + uuid.uuid4().hex + '.json')
    persist(private_path, saved, create=True)
    updated = {**accepted, 'private_state_path': str(private_path),
               'private_state_sha256': fingerprint(saved), 'status': 'processing_decision_recorded',
               'processing': {'status': 'pending_recheck', 'processing_status': 'not_run'}}
    if denied:
        updated.update(status='execution_review_blocked',
                       processing={**accepted.get('processing', {}),
                                   **execution_review.blocked(saved, plan, approval)})
    persist(output, updated)
    accepted.clear(); accepted.update(updated)
    adapter.saved, adapter.approval = saved, deepcopy(approval)


def monitor_accepted(args, adapter, accepted, *, output, emit, incoming, resumed=False):
    """Bounded load/ESS continuation shared by immediate and receipt-only resume."""
    project = args.project.resolve(strict=True)
    monitor = module('community_membership_core_monitor', 'core/data-loader/scripts/get_data_load_info.py')
    auth = module('community_membership_core_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
    run_metadata = module('community_membership_core_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
    def assert_target():
        props = learning_security.checked_properties(auth.read_properties(args.properties))
        target = {'environment': props.get('environment'), 'origin': props.get('restBaseUrl', '').rstrip('/')}
        require(target == adapter.target and str(run_metadata.read_run_id(args.run_config)) == adapter.runbook_ref,
                'Configured target or Run Book changed after approval.')
        reads = membership_live.O.LiveProvider(project, task=args.task)
        membership_live.W.binding(project, reads)
        require(reads.environment == adapter.target['environment'] and reads.host.rstrip('/') == adapter.target['origin']
                and str(reads.runbook_ref) == adapter.runbook_ref, 'Current project binding changed.')
        return props, reads
    assert_target()
    load_deadline = time.monotonic() + args.load_wait_seconds
    while True:
        args._stage = 'load_status'
        assert_target()
        raw = monitor.get_data_load_info(accepted['receipt']['RequestId'], config_path=args.properties,
                                        auth_options={'open_browser': False, 'callback_timeout': 1})
        observation = load_observation(raw, accepted['receipt'],
                                       getattr(adapter, 'load_row_count', len(adapter.expected_roles)))
        emit({'state': 'load_' + observation['status'], 'load': observation})
        if observation['status'] != 'pending':
            break
        if time.monotonic() >= load_deadline:
            timeout = {'state': 'load_timeout', 'failure_class': 'process timeout', 'receipt': accepted['receipt'],
                       'elapsed_wait_seconds': args.load_wait_seconds, 'load': observation,
                       'next_action': 'Use --resume for this accepted receipt; do not submit another load.'}
            persist(output, {**accepted, 'status': 'load_timeout', 'load': observation, 'diagnostic': timeout})
            emit(timeout)
            return 2
        time.sleep(min(args.poll_seconds, max(0, load_deadline - time.monotonic())))
    if observation['status'] != 'succeeded':
        result = {**accepted, 'status': 'load_failed', 'load': observation}
        if hasattr(adapter, 'reconcile_failed_load'):
            try:
                _, reads = assert_target()
                result['readback'] = adapter.reconcile_failed_load(reads)
            except Exception as error:
                result['readback'] = {'status': 'pending_verification', 'error_type': type(error).__name__}
            emit({'state': 'partial_load_reconciliation', 'readback': result['readback']})
        persist(output, result)
        return 2
    def ess_bridge():
        # Roles may already be active, especially managers. Do not make ESS
        # authentication/discovery a prerequisite for that successful outcome.
        args._stage = 'processing_authentication'
        props, _ = assert_target()
        with redirect_stdout(sys.stderr):
            token = auth.get_access_token(props, open_browser=False, callback_timeout=1)
        return processing.CoreESS(props, token, adapter.plan)
    import community_membership_readback as readback_adapter
    def readback():
        _, current = assert_target()
        if hasattr(adapter, 'observe_roles'):
            return adapter.observe_roles(current)
        return readback_adapter.observe(current, task=args.task, number=args.community_number,
            expected_roles=adapter.expected_roles, operation_ref=adapter.operation_ref,
            operation=adapter.intent['operation'])
    checkpoint = output.with_name(output.stem + '.processing.json')
    coordinator_dir = REPO / '.tmp/community-processing'
    coordinator_dir.mkdir(parents=True, exist_ok=True)
    coordinator = coordinator_dir / (fingerprint({'target': adapter.target, 'job': processing.JOB}) + '.json')
    def track(request_id):
        # Processing validates an operation/shared checkpoint or full lookup
        # before this callback. This is identity provenance, never submission authority.
        bridge = ess_bridge()
        bridge.remember_receipt(request_id)
        return bridge.track(request_id)
    processing_deadline = time.monotonic() + args.processing_wait_seconds
    if (resumed and getattr(args, 'review_processing', False)
            and adapter.approval == {'decision': 'decline'}):
        # Explicitly review a prior load-only choice. The flag grants no assent;
        # the successful-load, role, duplicate and fresh-preview gates still run.
        adapter.approval = None
    while True:
        args._stage = 'processing_continuation'
        result = adapter.post_load(raw, reader_target={**adapter.target, 'runbook_ref': adapter.runbook_ref},
            checkpoint_path=checkpoint, submit=lambda envelope: ess_bridge().submit(envelope),
            track=track, readback=readback, lookup=lambda: ess_bridge().lookup(), coordinator_path=coordinator)
        updated = {**accepted, 'status': result['status'], 'load': observation, 'processing': result}
        persist(output, updated)
        accepted.clear(); accepted.update(updated)
        emit({'state': result['status'], 'processing': result})
        if resumed and (result['status'] == 'approval_required' or
                        result['status'] == 'execution_review_blocked' and getattr(args, 'review_processing', False)):
            # Valid retained ESS consent continues automatically. Only missing
            # consent, an explicitly reopened deferral, or a recorded runtime
            # denial reaches this preview. Chat assent cannot clear a denial.
            review_event = {'state': 'awaiting_processing_approval', 'conditional_processing': adapter.plan}
            if result['status'] == 'execution_review_blocked':
                review_event.update(state='awaiting_execution_review',
                                    execution_review_recovery=execution_review.guidance())
            emit(review_event)
            decision = read_event(incoming)
            args._stage = 'processing_consent_persistence'
            retain_processing_decision(adapter, accepted, output, decision)
            if decision['command'] == 'execution_review_denied':
                emit({'state': 'execution_review_blocked', 'processing': accepted['processing']})
                return 2
            resumed = False
            continue
        if result['status'] != 'pending':
            return 0 if result['status'] == 'complete' else 2
        if time.monotonic() >= processing_deadline:
            timeout = {**result, 'status': 'processing_timeout', 'failure_class': 'process timeout',
                       'elapsed_wait_seconds': args.processing_wait_seconds,
                       'next_action': 'Resume this checkpoint read-only; never resubmit the load or retained ESS request.'}
            persist(output, {**accepted, 'status': 'processing_timeout', 'load': observation, 'processing': timeout})
            emit({'state': 'processing_timeout', 'processing': timeout})
            return 2
        time.sleep(min(args.poll_seconds, max(0, processing_deadline - time.monotonic())))


def _execute(args, *, emit, incoming):
    args._stage = "runtime_preflight"
    processing.runtime_preflight()
    args._stage = "session_preflight"
    require(0 < args.poll_seconds <= 60 and 0 < args.load_wait_seconds <= 1800
            and 0 < args.processing_wait_seconds <= 1800, 'Use bounded, interruptible monitoring.')
    require(not getattr(args, 'review_processing', False) or args.resume,
            'Processing review requires --resume of the accepted load; it never creates another load.')
    require(not getattr(args, 'record_execution_review_denial', False) or
            args.resume and not getattr(args, 'review_processing', False),
            'Local denial reporting requires --resume without --review-processing.')
    require(sum(bool(getattr(args, name, False)) for name in
                ('group_membership', 'consolidated_additions', 'group_membership_batch', 'file_membership', 'native_membership', 'hierarchy_membership', 'analysis_membership', 'mixed_membership')) <= 1,
            'Select one membership session route.')
    project = args.project.resolve(strict=True)
    project.relative_to(REPO / 'project')
    context, selected = membership_live.W.task_context(project, args.task)
    require(args.task_context.resolve() == context.resolve() and args.sequence == selected['sequence']
            and args.task_name == selected['task_name'], 'Use the active exact Community Run Book task.')
    require(args.properties.resolve() == (REPO / 'core/auth/fusionEnv.properties').resolve(),
            'Community reads require the configured Core Fusion properties.')
    require(not args.token_cache, 'Use the same environment-scoped Core token cache for all Community reads.')
    candidate = args.checkpoint.absolute()
    require(not any(p.is_symlink() for p in (candidate, *candidate.parents)), 'Symlinked checkpoints are not allowed.')
    output = candidate.resolve()
    expected_directory = project / 'state/community-membership/attempts'
    require(output.parent == expected_directory, 'Use project/state/community-membership/attempts.')
    expected_directory.mkdir(parents=True, exist_ok=True)
    args._validated_output = output
    if args.resume:
        require(output.is_file(), 'A retained accepted load checkpoint is required for resume.')
        accepted = json.loads(output.read_text())
        require(accepted.get('source') == SOURCE and isinstance(accepted.get('receipt'), dict),
                'Uncertain load has no accepted receipt; reconcile it without resubmission.')
        saved = private_manifest(accepted['private_state_path'])
        require(fingerprint(saved) == accepted.get('private_state_sha256')
                and all(saved.get(k) == accepted.get(k) for k in
                        ('receipt', 'source_sha256', 'binding_sha256', 'target', 'task',
                         'operation', 'operation_ref', 'runbook_ref', 'accepted_at')),
                'Private recovery manifest differs from the accepted load checkpoint.')
        if saved.get('batch_contract') == 'community_mixed_membership_v1':
            from community_mixed_membership import MixedSession
            require(getattr(args, 'mixed_membership', False), 'Resume with --mixed-membership.')
            adapter = MixedSession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_analysis_membership_v1':
            from community_analysis_session import AnalysisSession
            require(getattr(args, 'analysis_membership', False), 'Resume with --analysis-membership.')
            adapter = AnalysisSession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_hierarchy_membership_v1':
            from community_hierarchy_membership_session import HierarchySession
            require(getattr(args, 'hierarchy_membership', False), 'Resume with --hierarchy-membership.')
            adapter = HierarchySession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_native_membership_v1':
            from community_native_membership_session import NativeSession
            require(getattr(args, 'native_membership', False), 'Resume with --native-membership.')
            adapter = NativeSession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_file_membership_v2':
            from community_file_membership_session import FileSession
            require(getattr(args, 'file_membership', False), 'Resume with --file-membership.')
            adapter = FileSession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_group_membership_batch_v1':
            from community_group_batch_session import GroupBatchSession
            require(getattr(args, 'group_membership_batch', False), 'Resume with --group-membership-batch.')
            adapter = GroupBatchSession.restore(saved, task=args.task)
        elif saved.get('batch_contract') == 'community_group_membership_v1':
            from community_group_membership_session import GroupSession
            require(getattr(args, 'group_membership', False), 'Resume with --group-membership.')
            adapter = GroupSession.restore(saved, task=args.task, number=args.community_number)
        elif saved.get('batch_contract') == 'community_additions_v1':
            from community_addition_session import AdditionSession
            require(getattr(args, 'consolidated_additions', False) and not getattr(args, 'group_membership', False),
                    'Resume with --consolidated-additions.')
            adapter = AdditionSession.restore(saved, task=args.task, project=project)
        else:
            require(not any(getattr(args, n, False) for n in
                        ('consolidated_additions', 'group_membership', 'group_membership_batch', 'file_membership', 'native_membership', 'hierarchy_membership', 'analysis_membership', 'mixed_membership')),
                    'Use the original membership route.')
            adapter = MembershipSession.restore(saved, task=args.task, number=args.community_number)
        if getattr(args, 'record_execution_review_denial', False):
            decision = read_event(incoming)
            require(decision.get('command') == 'execution_review_denied',
                    'Local denial reporting cannot approve or dispatch processing.')
            args._stage = 'processing_consent_persistence'
            retain_processing_decision(adapter, accepted, output, decision)
            emit({'state': 'execution_review_blocked', 'processing': accepted['processing']})
            return 2
        emit({'state': 'resuming', 'receipt': accepted['receipt'],
              'message': 'Read the accepted load and memberships; no load is resubmitted; only receipt-bound ESS consent can be recovered.'})
        return monitor_accepted(args, adapter, accepted, output=output, emit=emit, incoming=incoming, resumed=True)
    require(not output.exists(), 'Attempt already exists; use --resume for an accepted receipt.')
    require(args.source, 'Select an existing native DAT or workbook for a new load.')
    # A lost acceptance response must be reconciled before another load starts.
    for prior in expected_directory.glob('*.json'):
        require(not prior.is_symlink() and prior.stat().st_size <= MAX_EVENT_BYTES, 'Unsafe attempt checkpoint.')
        record = json.loads(prior.read_text())
        require(record.get('status') not in ('submission_uncertain', 'submission_intent'),
                'Reconcile the previous uncertain membership submission before another load.')
    command = catalog_import.build_command(args)
    start = read_event(incoming)
    require(start.get('command') == 'start', 'First command must provide membership intent.')
    intent = {k: v for k, v in start.items() if k != 'command'}
    consolidated = getattr(args, 'consolidated_additions', False)
    grouped = getattr(args, 'group_membership', False)
    group_batch = getattr(args, 'group_membership_batch', False)
    file_membership = getattr(args, 'file_membership', False)
    native_membership = getattr(args, 'native_membership', False)
    hierarchy_membership = getattr(args, 'hierarchy_membership', False)
    analysis_membership = getattr(args, 'analysis_membership', False)
    mixed_membership = getattr(args, 'mixed_membership', False)
    if consolidated or group_batch:
        require(set(intent) == {'prepared', 'batch_id'}, 'Supply the complete private prepared addition plan.')
    elif mixed_membership:
        from community_mixed_membership import normalize
        require(args.community_number and set(intent) == {'entries'}, 'Supply one exact Community and its sources.')
        normalize(intent['entries'])
    elif analysis_membership:
        from community_selection_contract import normalize
        require(args.community_number and set(intent) == {'intent'}, 'Supply one exact Community and Analysis intent.')
        normalized, _ = normalize(intent['intent'])
        require(normalized['method'] == 'Analysis report', 'Select Analysis report.')
    elif hierarchy_membership:
        from community_selection_contract import normalize, HIERARCHY_METHODS
        require(args.community_number and set(intent) == {'intent'}, 'Supply one exact Community and hierarchy intent.')
        normalized, _ = normalize(intent['intent'])
        require(normalized['method'] in HIERARCHY_METHODS, 'Select Directs or Hierarchy manager.')
    elif native_membership:
        from community_native_membership import C, READERS
        require(args.community_number and set(intent) == {'intent'}, 'Supply one exact Community and native intent.')
        normalized, _ = C.normalize(intent['intent'])
        require(normalized['method'] in READERS, 'Select a qualified native membership method.')
    elif file_membership:
        from community_selection_contract import normalize
        require(args.community_number and {'intent', 'file_path', 'person_kind'} <= set(intent)
                and set(intent) <= {'intent', 'file_path', 'person_kind', 'criterion_checkpoint',
                                    'existing_file_checkpoints'},
                'Supply one exact Community, CSV intent, explicitly selected file and identifier kind.')
        normalized, _ = normalize(intent['intent'])
        require(normalized['method'] == 'CSV', 'The file route accepts CSV only.')
    elif grouped:
        from community_group_membership_contract import normalize
        require(args.community_number and set(intent) <= {'intent', 'qualify_once_default'} and 'intent' in intent
                and type(intent.get('qualify_once_default', False)) is bool,
                'Supply one exact Community, User Group intent and explicit qualification choice.')
        normalize(intent['intent'])
    else:
        require(args.community_number, 'Select an exact Community number for a membership-only session.')
        names, member_type, operation = membership_live.intake(intent)
        require(operation in ('add_member', 'add_manager'), 'This host does not process removals or type changes.')
    core = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    adapter = None
    def send(value):
        core.stdin.write(json.dumps(value) + '\n'); core.stdin.flush()
        return read_core_event(core.stdout)
    try:
        first = read_core_event(core.stdout)
        if mixed_membership:
            from community_mixed_membership import MixedSession
            adapter = MixedSession(core, first, project=project, task=args.task,
                                   number=args.community_number, **intent)
        elif analysis_membership:
            from community_analysis_session import AnalysisSession
            adapter = AnalysisSession(core, first, project=project, task=args.task,
                                      number=args.community_number, **intent)
        elif hierarchy_membership:
            from community_hierarchy_membership_session import HierarchySession
            adapter = HierarchySession(core, first, project=project, task=args.task,
                                       number=args.community_number, **intent)
        elif native_membership:
            from community_native_membership_session import NativeSession
            adapter = NativeSession(core, first, project=project, task=args.task,
                                    number=args.community_number, **intent)
        elif file_membership:
            from community_file_membership_session import FileSession
            adapter = FileSession(core, first, project=project, task=args.task,
                                  number=args.community_number, **intent)
        elif group_batch:
            from community_group_batch_session import GroupBatchSession
            adapter = GroupBatchSession(core, first, project=project, task=args.task, **intent)
        elif consolidated:
            from community_addition_session import AdditionSession
            adapter = AdditionSession(core, first, project=project, task=args.task, **intent)
        elif grouped:
            from community_group_membership_session import GroupSession
            adapter = GroupSession(core, first, project=project, task=args.task,
                                   number=args.community_number, **intent)
        else:
            adapter = MembershipSession(core, first, project=project, task=args.task,
                number=args.community_number, names=names, member_type=member_type, operation=operation)
        adapter.rules_accepted(core, send(adapter.rules_command()))
        emit(adapter.preview(core, send({'command': 'preview'})))
        approval = read_event(incoming)
        if approval == {'command': 'cancel'}:
            emit(send(approval)); return 0
        args._stage = 'load_approval'
        approved = adapter.approval_command(core, approval)
        metadata = module('community_membership_pre_submit_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
        require(str(metadata.read_run_id(args.run_config)) == adapter.runbook_ref,
                'Load run config differs from the validated active Run Book.')
        persist(output, adapter.redacted('submission_uncertain'), create=True)
        args._stage = 'load_submission'
        answer = send(approved)
        accepted = adapter.accept(core, answer)
        # Expose the accepted receipt immediately, including persistence failure.
        emit({'state': 'accepted', 'receipt': accepted['receipt'], 'markdown': answer['markdown']})
        persist(output, accepted)
        private_dir = Path(tempfile.mkdtemp(prefix='community-membership-'))
        private_path = private_dir / 'recovery.json'
        persist(private_path, adapter.saved, create=True)
        accepted.update(private_state_path=str(private_path), private_state_sha256=fingerprint(adapter.saved))
        persist(output, accepted)
        return monitor_accepted(args, adapter, accepted, output=output, emit=emit, incoming=incoming)
    finally:
        if core.stdin: core.stdin.close()
        try:
            core.wait(timeout=5)
        except subprocess.TimeoutExpired:
            core.terminate()
        if core.stdout: core.stdout.close()


def _main(args, *, emit, incoming):
    project = args.project.resolve(strict=True)
    project.relative_to(REPO / 'project')
    directory = project / 'state/community-membership'
    require(not any(p.is_symlink() for p in (directory, *directory.parents)), 'Unsafe project session directory.')
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory / 'session.lock'
    require(not lock_path.is_symlink(), 'Unsafe session lock.')
    with lock_path.open('a') as lock:
        acquire_lock(lock)
        try:
            return _execute(args, emit=emit, incoming=incoming)
        finally:
            release_lock(lock)


def main(argv=None):
    args = parser().parse_args(argv)
    emit = lambda value: print(json.dumps(value), flush=True)
    try:
        return _main(args, emit=emit, incoming=sys.stdin)
    except CoreSessionStopped as error:
        # Core owns the public error report. Do not turn a validation/auth
        # failure into a task-rule mismatch or treat it as a successful receipt.
        # Any dispatch checkpoint remains uncertain for explicit reconciliation.
        emit(error.event)
        return 0 if error.event['state'] == 'cancelled' else 2
    except (Exception, KeyboardInterrupt) as error:
        from community_membership_ess_lookup import diagnostic
        detail = diagnostic(error, getattr(args, '_stage', 'session_preflight'))
        if isinstance(error, OSError) and getattr(args, '_stage', None) == 'processing_consent_persistence':
            detail.update(failure_class='artifact persistence', error_category='persistence_failure')
        result = {'state': 'monitoring_stopped' if isinstance(error, KeyboardInterrupt) else 'blocked', **detail,
                  'message': 'Membership session stopped at the reported stage. Retain the accepted receipt '
                             'and use --resume after resolving authentication, environment or state errors. '
                             'If no receipt exists after dispatch, reconcile the uncertain load before another submission.'}
        if isinstance(error, KeyboardInterrupt):
            result.update(failure_class=None, message='Monitoring stopped. Fusion requests were not cancelled. '
                          'Use --resume with the retained checkpoint to continue read-only tracking.')
        output = getattr(args, '_validated_output', None)
        if output:
            try:
                diagnostic_path = output.with_suffix('.diagnostic.json')
                persist(diagnostic_path, result)
                result['diagnostic_path'] = str(diagnostic_path)
            except Exception:
                # Preserve the original result without exposing persistence details.
                result['diagnostic_persistence'] = 'failed'
        emit(result)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
