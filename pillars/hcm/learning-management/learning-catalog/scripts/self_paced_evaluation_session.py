#!/usr/bin/env python3
"""Retained Core Data Loader session for one existing-item Evaluation addition."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

from catalog_access import fingerprint
from catalog_foundations import FoundationReads
from community_create_resolver import REPO, module
from self_paced_platform import acquire_lock, retained_terminal
from self_paced_run_state import persist
from self_paced_session_runner import read_core_event
from self_paced_load_session import receipt_from_report
from self_paced_execution_manifest import source_snapshot, require_frozen
import self_paced_existing_evaluation as owner


def emit(value):
    print(json.dumps(value), flush=True)


def failure_class(error):
    text = str(error) if isinstance(error, ValueError) else ''
    if any(code in text for code in ('SPL-EVALUATION-COMPOSITE-KEY', 'SPL-EVALUATION-CATALOG', 'SPL-EVALUATION-KEY')):
        return 'catalog_or_metadata_mismatch'
    if 'SPL-EVALUATION-AUTH' in text:
        return 'auth/authz'
    if any(code in text for code in ('SPL-EVALUATION-APPROVAL', 'SPL-EVALUATION-EXPIRED', 'SPL-EVALUATION-DRIFT', 'SPL-SOURCE-DRIFT', 'SPL-EVALUATION-NO-REPLAY')):
        return 'approval_blocker'
    return getattr(error, 'failure_class', 'input_validation' if isinstance(error, ValueError) else 'transport_environment')


def safe_path(project, path, *, exists=False):
    if path.is_symlink():
        raise ValueError('SPL-EVALUATION-PATH: symlinks are not allowed')
    result = path.resolve(strict=exists)
    result.relative_to(project)
    if result == project:
        raise ValueError('SPL-EVALUATION-PATH: distinct project file required')
    return result


def require_clear(project, number):
    directory = project / 'state/manage-self-paced-learning/evaluations'
    for path in directory.glob('*.json'):
        if path.is_symlink() or path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('SPL-EVALUATION-JOURNAL: unsafe journal')
        prior = json.loads(path.read_text())
        if prior.get('number') == number and prior.get('status') not in ('verified', 'cancelled_before_submission'):
            raise ValueError('SPL-EVALUATION-NO-REPLAY: reconcile the existing journal before another load')


def observe_load(record):
    provider = module('spl_feedback_load_status', 'core/data-loader/scripts/get_data_load_info.py')
    receipt = record['receipt']
    raw = provider.get_data_load_info(receipt['RequestId'], auth_options={'open_browser': False})
    rows = raw.get('dataSets', [])
    if not rows:
        return {'status': 'pending', 'last_status': 'not_yet_visible'}
    if len(rows) != 1:
        raise ValueError('SPL-EVALUATION-RECEIPT: ambiguous original data set')
    row = rows[0]
    if (str(row.get('DataSetRequestId')) != receipt['RequestId']
            or row.get('UcmContentId') != receipt['ContentId']
            or row.get('DataSetName') != receipt['dataSetName']
            or list(map(str, raw.get('queriedDataSetIds', []))) != [str(row.get('DataSetId'))]
            or not isinstance(raw.get('dataSetErrors'), list)):
        raise ValueError('SPL-EVALUATION-RECEIPT: exact complete receipt-bound status required')
    state = row.get('DataSetStatus')
    keys = ('TransferStatus', 'ImportedStatus', 'LoadedStatus', 'ObjectTotalCount',
            'ObjectLoadedCount', 'ObjectErrorCount', 'FileLineImportErrorCount',
            'LineErrorCount', 'LineUnprocessedCount')
    result = {'last_status': state, 'fields': {k: row.get(k) for k in keys},
              'error_count': len(raw['dataSetErrors']),
              'diagnostic_log_count': len(raw.get('nonFsmErrorLogs', []))}
    terminal = state in ('ORA_SUCCESS', 'ORA_IN_ERROR', 'ORA_WARNING', 'ORA_CANCELLED')
    success = (state == 'ORA_SUCCESS' and str(row.get('ObjectTotalCount')) == '1'
               and str(row.get('ObjectLoadedCount')) == '1'
               and all(str(row.get(k)) == '0' for k in ('ObjectErrorCount', 'FileLineImportErrorCount', 'LineErrorCount', 'LineUnprocessedCount'))
               and not raw['dataSetErrors'] and not raw.get('nonFsmErrorLogErrors'))
    result['status'] = 'succeeded' if success else 'failed' if terminal else 'pending'
    return result


def monitor(project, journal, record, reads):
    if record.get('status') not in ('accepted', 'timed_out', 'reconciliation_required', 'verified'):
        raise ValueError('SPL-EVALUATION-NO-REPLAY: accepted original receipt required')
    request, plan = record['plan']['request'], record['plan']
    owner.authorize(request, reads)
    start = time.monotonic()
    while time.monotonic() - start < 1800:
        load = observe_load(record)
        record['load'] = load
        persist(journal, record, project)
        if load['status'] != 'pending':
            current = owner.baseline(reads, record['number'], allow_feedback=True)
            record['observed'] = current
            try:
                record['verification'] = owner.verify(plan, current)
                record['status'] = 'verified' if load['status'] == 'succeeded' else 'reconciliation_required'
            except ValueError as exc:
                record.update(status='reconciliation_required', diagnostic={'failure_class': 'fusion_api', 'message': str(exc)})
            persist(journal, record, project)
            emit({'status': record['status'], 'number': record['number'], 'receipt': record['receipt'],
                  'load': load, 'verification': record.get('verification'), 'journal': str(journal.relative_to(project))})
            return 0 if record['status'] == 'verified' else 2
        emit({'state': 'monitoring', 'request_id': record['receipt']['RequestId'], 'last_status': load['last_status']})
        time.sleep(30)
    record.update(status='timed_out', diagnostic={'failure_class': 'process_timeout',
                  'elapsed_seconds': round(time.monotonic() - start), 'next_action': 'Resume --verify-journal; never replay the load'})
    persist(journal, record, project)
    emit({'status': 'timed_out', 'environment': request['environment'], 'receipt': record['receipt'],
          'last_status': record['load']['last_status'], **record['diagnostic']})
    return 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--request', type=Path)
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--verify-journal', type=Path)
    parser.add_argument('--mapping-source', type=Path, help='Complete verified APEX source export directory')
    parser.add_argument('--publication-confirmation', type=Path, help='Target/source-bound explicit user publication confirmation')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    project = args.project.resolve(strict=True)
    project.relative_to(REPO / 'project')
    if project == REPO / 'project':
        parser.error('Select one existing project')
    if args.verify_journal:
        if args.dry_run:
            parser.error('--verify-journal performs receipt reads; omit --dry-run')
        journal = safe_path(project, args.verify_journal, exists=True)
        record = json.loads(journal.read_text())
        return monitor(project, journal, record, FoundationReads(project, 'manage-self-paced-learning'))
    if not args.request or not args.output_dir:
        parser.error('Preparation requires --request and a new --output-dir')
    request = json.loads(safe_path(project, args.request, exists=True).read_text())
    owner.intent(request)
    from self_paced_write_handoff import selected
    task_path = project / 'artifacts/shared/runbook/current/task-context.json'
    _, _, task, _ = selected(project, task_path, request)
    output = safe_path(project, args.output_dir)
    if output.exists():
        parser.error('Use a new attempt directory; existing source is immutable')
    if args.dry_run:
        emit({'status': 'local_inputs_validated', 'number': request['inputs']['learningItemNumber'], 'network_calls': 0, 'writes': 0})
        return 0
    lock_path = project / 'state/manage-self-paced-learning/session.lock'
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open('a') as lock:
        acquire_lock(lock)
        number = request['inputs']['learningItemNumber']
        require_clear(project, number)
        reads = FoundationReads(project, 'manage-self-paced-learning')
        mapping_options = {'mapping_source': args.mapping_source,
                           'publication_confirmation': args.publication_confirmation}
        plan, schema, describe = owner.collect(request, reads, **mapping_options)
        output.mkdir(parents=True)
        workbook = output / 'learningSelfPacedItems.xlsx'
        owner.prepare_workbook(schema, describe, plan['row'], workbook)
        source_hash = __import__('hashlib').sha256(workbook.read_bytes()).hexdigest()
        persist(output / 'qualification.json', plan, project)
        journal = project / 'state/manage-self-paced-learning/evaluations' / (output.name + '.json')
        record = {'version': 1, 'status': 'prepared', 'number': number, 'plan': plan,
                  'source_sha256': source_hash, 'automatic_retry': False}
        persist(journal, record, project)
        frozen = source_snapshot(REPO, relevant_only=True)
        command = [sys.executable, '-B', str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
                   '--interactive-session', str(workbook), '--task-context', str(task_path),
                   '--task-name', 'Manage Self-Paced Learning', '--sequence', str(task['sequence'])]
        core = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        def send(value):
            core.stdin.write(json.dumps(value) + '\n'); core.stdin.flush()
            return read_core_event(core.stdout)
        pending, rules_ok = None, False
        try:
            captured = read_core_event(core.stdout)
            owner.validate_capture(plan, captured)
            emit(captured)
            for line in sys.stdin:
                value = json.loads(line)
                if set(value) == {'command', 'ruleResults'} and value['command'] == 'rules':
                    answer = send(value)
                    rules_ok = answer == {'state': 'awaiting_task_rules', 'rulesAccepted': True}
                    emit(answer)
                elif value == {'command': 'preview'} and rules_ok:
                    answer = send(value)
                    pending = answer.get('previewId') if answer.get('state') == 'awaiting_approval' else None
                    if pending:
                        selection = plan['fact']['questionnaire']
                        details = (f"Add Evaluation to {number} — {plan['before']['title']}\n\n"
                                   f"Questionnaire: {selection['name']} ({selection['questionnaireCode']}), selected version {selection['questionnaireVersion']}. "
                                   "The feedback API binds the code, not a frozen version.\n\n"
                                   f"Required: {plan['row']['requireFeedback']}; availability: {request['inputs']['evaluation']['condition']}. "
                                   f"Target: {request['environment']} ({request['host']}).\n\n"
                                   f"Only one learnerFeedback {plan['row']['RestAction']}; parent, checklist, assets and related materials preserved. "
                                   "No indexing job is included.\n\n"
                                   f"Evidence deadline: {plan['expires_at']}\n\n")
                        answer['markdown'] = details + answer['markdown']
                    emit(answer)
                elif value == {'command': 'approve', 'user_authorized': True} and pending and rules_ok:
                    require_frozen(frozen, source_snapshot(REPO, relevant_only=True))
                    if __import__('hashlib').sha256(workbook.read_bytes()).hexdigest() != source_hash:
                        raise ValueError('SPL-EVALUATION-DRIFT: workbook changed')
                    require_clear_before_send = json.loads(journal.read_text())
                    if require_clear_before_send['status'] != 'prepared':
                        raise ValueError('SPL-EVALUATION-NO-REPLAY: journal is no longer prepared')
                    fresh, _, _ = owner.collect(request, reads, **mapping_options)
                    owner.unchanged(plan, fresh)
                    require_frozen(frozen, source_snapshot(REPO, relevant_only=True))
                    record.update(status='submission_uncertain', submitted_at=datetime.now(timezone.utc).isoformat())
                    persist(journal, record, project)
                    answer = send({'command': 'approve', 'previewId': pending})
                    # Store acceptance before parsing, preserving uncertain outcomes.
                    record['submission'] = answer
                    persist(journal, record, project)
                    if answer.get('state') != 'success':
                        emit({'status': 'submission_uncertain', 'journal': str(journal.relative_to(project))})
                        return 2
                    record.update(status='accepted', receipt=receipt_from_report(answer))
                    persist(journal, record, project)
                    emit({'state': 'accepted', 'receipt': record['receipt'], 'journal': str(journal.relative_to(project))})
                    return monitor(project, journal, record, reads)
                elif value == {'command': 'cancel'}:
                    answer = send(value)
                    record['status'] = 'cancelled_before_submission'
                    persist(journal, record, project)
                    emit(answer)
                    return 0
                else:
                    raise ValueError('SPL-EVALUATION-APPROVAL: use rules, preview, current approve or cancel')
            record['status'] = 'cancelled_before_submission'
            persist(journal, record, project)
            return 2
        finally:
            if core.poll() is None:
                core.stdin.close(); core.wait(timeout=15)
            if record['status'] == 'prepared':
                record.update(status='cancelled_before_submission', submission_attempts=0)
                persist(journal, record, project)


if __name__ == '__main__':
    try:
        with retained_terminal(sys.stdin):
            raise SystemExit(main())
    except Exception as error:
        emit({'status': 'blocked', 'stage': 'existing_evaluation',
              'failure_class': failure_class(error),
              'message': str(error) if isinstance(error, ValueError) else 'Core read/session failed; retain original journal and reconcile.',
              'automatic_retry': False})
        raise SystemExit(2)
