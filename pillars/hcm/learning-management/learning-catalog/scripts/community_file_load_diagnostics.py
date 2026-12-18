#!/usr/bin/env python3
"""Read an accepted native CSV load without replaying setup or processing.

Only receipt-bound Data Loader status and logical-object GETs are selected.
Logical objects are not physical staging rows or evidence of an emitted POST.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re

import community_file_membership_session as F
import community_membership_session_runner as H
import community_parent_reconciliation as R
from community_membership_ess_lookup import diagnostic

require, fingerprint = H.require, H.fingerprint
FIELDS = ('LogicalLineId', 'DataSetId', 'SurrogateId', 'ValidatedLoadedStatus',
          'TopDiscriminatorName', 'ChildDiscriminatorName')
COUNTS = ('ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount',
          'FileLineTotalCount', 'FileLineImportSuccessCount', 'FileLineImportErrorCount',
          'LineLoadedCount', 'LineErrorCount')
BINDINGS = ('receipt', 'source_sha256', 'binding_sha256', 'target', 'task',
            'operation', 'operation_ref', 'runbook_ref', 'accepted_at')


def validated_checkpoint(accepted, saved, reads, number):
    require(accepted.get('source') == H.SOURCE and saved.get('source') == H.SOURCE
            and fingerprint(saved) == accepted.get('private_state_sha256')
            and all(saved.get(k) == accepted.get(k) for k in BINDINGS),
            'Accepted checkpoint and private recovery state differ.')
    case = saved.get('file_case', {})
    require(saved.get('batch_contract') == F.CONTRACT
            and fingerprint(case) == saved.get('binding_sha256')
            and (case.get('file_stage'), saved.get('load_row_count')) in
                (('criterion', 1), ('attachment', 2)),
            'Use an accepted native Data Loader CSV attempt, not a deferred transfer.')
    require(case.get('task') == reads.task == saved.get('task')
            and case.get('number') == number
            and saved.get('target') == {'environment': reads.environment, 'origin': reads.host}
            and str(saved.get('runbook_ref')) == str(reads.runbook_ref)
            and case.get('binding') == H.membership_live.W.binding(reads.project, reads),
            'Diagnostic target differs from the accepted Community attempt.')
    receipt = saved.get('receipt', {})
    require(R.positive(receipt.get('RequestId'))
            and re.fullmatch(r'UCMFA[0-9]+', str(receipt.get('ContentId', '')))
            and re.fullmatch(r'[A-Za-z0-9_. :+\-]+\.zip', str(receipt.get('dataSetName', '')))
            and '..' not in receipt['dataSetName'], 'Invalid accepted Core receipt.')
    return {'receipt': deepcopy(receipt), 'target': deepcopy(saved['target']),
            'runbook_ref': str(saved['runbook_ref']), 'task': saved['task'],
            'community_number': number, 'file_stage': case['file_stage'],
            'expected_physical_rows': saved['load_row_count'],
            'checkpoint_sha256': fingerprint(accepted)}


def match_dataset(rows, selected):
    require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            'The accepted request must resolve exactly one Data Loader dataset.', 'catalog mismatch')
    row, receipt = rows[0], selected['receipt']
    require(str(row.get('DataSetRequestId')) == str(receipt['RequestId'])
            and row.get('UcmContentId') == receipt['ContentId']
            and row.get('DataSetName') == receipt['dataSetName']
            and str(row.get('RunId')) == selected['runbook_ref']
            and R.positive(row.get('DataSetId')) and row.get('SourceType') == 'ZIP_DAT_FILE',
            'Dataset identity, Run Book or import route differs from the accepted attempt.', 'catalog mismatch')
    return row


def safe_value(value):
    """Retain only bounded diagnostic codes/labels; never arbitrary response text."""
    if value is None or type(value) is int:
        return value
    require(isinstance(value, str) and len(value) <= 160
            and re.fullmatch(r'[A-Za-z0-9_ .:-]*', value),
            'Unexpected logical-object diagnostic value.', 'catalog mismatch')
    return value


def collect(selected, executor, status_reader):
    dataset = match_dataset(executor.pages(R.ROOT,
        {'q': 'DataSetRequestId=' + selected['receipt']['RequestId']}), selected)
    # Correlate the dataset before selecting Core's complete diagnostics route.
    raw = status_reader(selected['receipt']['RequestId'])
    fresh = match_dataset(raw.get('dataSets'), selected)
    require(str(fresh['DataSetId']) == str(dataset['DataSetId']),
            'Dataset identity changed during diagnostics.', 'catalog mismatch')
    load = H.load_observation(raw, selected['receipt'], selected['expected_physical_rows'])
    rows = executor.pages(R.ROOT + '/' + str(dataset['DataSetId']) + '/child/dataSetObjects',
                          {'fields': ','.join(FIELDS)})
    require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows),
            'Incomplete logical-object diagnostics.', 'catalog mismatch')
    require(all(str(r.get('DataSetId')) == str(dataset['DataSetId'])
                and R.positive(r.get('LogicalLineId')) for r in rows)
            and len({str(r['LogicalLineId']) for r in rows}) == len(rows),
            'Duplicate or foreign logical-object rows.', 'catalog mismatch')
    counts = {key: H._integer(fresh.get(key)) for key in COUNTS}
    complete = len(rows) == counts['ObjectTotalCount']
    return {**selected, 'status': 'diagnostics_collected' if complete else 'incomplete_diagnostics',
            'checked_at': H.now(), 'failure_class': None if complete else 'catalog mismatch',
            'data_set_id': str(dataset['DataSetId']), 'load': load, 'counts': counts,
            'logical_objects': [{k: safe_value(r.get(k)) for k in FIELDS} for r in rows],
            'logical_object_count': len(rows), 'diagnostics_sha256': fingerprint(raw),
            'physical_mapping_verified': False, 'emitted_request_verified': False,
            'attachment_verified': False, 'memberships_verified': False,
            'load_submitted': False, 'ess_submitted': False,
            'next_action': 'Correlate server physical-row mappings and the emitted child request/response; '
                           'verify saved file bytes separately. This report does not authorize a retry.'}


def no_post(*args, **kwargs):
    require(False, 'This diagnostic route permits GET operations only.')


def failure(error):
    result = diagnostic(error, 'native_csv_load_diagnostics')
    # Core DataLoadError exposes http_status/stage, unlike the ESS exception.
    status = getattr(error, 'http_status', None)
    if type(status) is int:
        result.update(http_status=status, failure_class='auth/authz' if status in (401, 403) else 'Fusion API')
    if getattr(error, 'stage', None) == 'authentication':
        result.update(failure_class='auth/authz', error_category='authentication')
    elif getattr(error, 'stage', None) == 'configuration':
        result.update(failure_class='input validation', error_category='configuration')
    return {'status': 'diagnostic_failed', **result,
            'message': 'Read-only diagnostics stopped; retain the original attempt and do not resubmit.',
            'load_submitted': False, 'ess_submitted': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--community-number', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true', help='Validate local bindings; perform no network reads.')
    args = parser.parse_args(argv)
    output = None
    try:
        project = args.project.resolve(strict=True)
        project.relative_to(H.REPO / 'project')
        for path in (args.checkpoint.absolute(), args.output.absolute()):
            require(not any(p.is_symlink() for p in (path, *path.parents)), 'Symlinked diagnostic paths are not allowed.')
        checkpoint = args.checkpoint.resolve(strict=True)
        require(checkpoint.parent == project / 'state/community-membership/attempts'
                and checkpoint.stat().st_size <= H.MAX_EVENT_BYTES, 'Use a bounded project attempt checkpoint.')
        candidate = args.output.resolve()
        require(candidate.parent == project / 'state/runs' and candidate.parent.is_dir()
                and not candidate.exists() and candidate.suffix == '.json', 'Use a new JSON diagnostic in project/state/runs.')
        output = candidate
        accepted = json.loads(checkpoint.read_text())
        reads = H.membership_live.O.LiveProvider(project, task='manage-official-communities')
        H.membership_live.W.task_context(project, reads.task)
        saved = H.private_manifest(accepted['private_state_path'])
        selected = validated_checkpoint(accepted, saved, reads, args.community_number)
        if args.dry_run:
            result = {**selected, 'status': 'local_diagnostic_preflight_passed', 'external_calls': 0}
        else:
            executor = R.ExecutorResultReads(reads)
            result = collect(selected, executor, lambda request: executor.loader.get_data_load_info(
                request, config_path=reads.properties,
                auth_options={'open_browser': False, 'callback_timeout': 1}, poster=no_post))
        H.persist(output, result, create=True)
        print(json.dumps(result))
        return 0 if result['status'] != 'incomplete_diagnostics' else 2
    except Exception as error:
        result = failure(error)
        if output is not None and not output.exists():
            H.persist(output, result, create=True)
        print(json.dumps(result))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
