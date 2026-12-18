"""Offline PATCH completion from a bound receipt, loader status and CAP readback.

Inputs come from the selected shared status/read workflows. This helper neither
fetches evidence nor changes approval, retries, locks or processing readiness.
Legacy receipts without artifact binding remain unverified, not rewritten.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import cap_create_handoff as common
from cap_completion import count, require
import cap_update_validation as validation


def assess(*, retained, receipt, load_result, load_target, read_result):
    preview = retained['preview']
    digest = common._digest(preview)
    require(digest == retained.get('previewSha256'), 'Retained update preview changed')
    final = preview['finalData']
    evidence = final['updateEvidence']
    require(preview.get('taskCode') == common.cap_workflow.CODE
            and preview.get('executionRoute') == 'data-loader'
            and final.get('operation') == evidence.get('operation') == 'update'
            and final.get('environment') == evidence.get('environment')
            and final.get('baseline') == evidence.get('baseline')
            and final.get('inputs') == evidence.get('intendedFields')
            and final.get('evidenceSha256') == common._digest(evidence), 'Update evidence binding differs')
    fields = evidence['intendedFields']
    require(isinstance(fields, dict) and bool(fields)
            and set(fields) <= set(validation.CONTRACT['allowedFields']), 'Sparse basic update required')
    number = evidence['baseline']['learningCatalogProfileNumber']
    target = evidence['environment']
    require(final.get('profileNumber') == number and target == load_target
            and read_result.get('environment') == target['name']
            and read_result.get('host') == target['host'], 'Verification target differs')
    require(receipt.get('status') == 'submitted' and receipt.get('operation') == 'update'
            and receipt.get('previewSha256') == digest
            and receipt.get('archiveSha256') == final.get('archiveSha256')
            and re.fullmatch(r'[0-9a-f]{64}', receipt.get('archiveSha256', ''))
            and receipt.get('environment') == target and receipt.get('profileNumber') == number,
            'An artifact-bound update receipt is required; reconcile legacy receipts separately')
    request = str(receipt.get('RequestId', ''))
    content = receipt.get('ContentId', '')
    require(re.fullmatch(r'[1-9][0-9]*', request) and re.fullmatch(r'UCMFA[0-9]+', content)
            and str(load_result.get('RequestId')) == request, 'Loader request does not match receipt')
    rows = load_result.get('dataSets')
    require(type(load_result.get('dataSetCount')) is int and load_result['dataSetCount'] == 1
            and isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            'One complete update dataset required')
    row = rows[0]
    require(str(row.get('DataSetRequestId')) == request and row.get('UcmContentId') == content,
            'Dataset identity differs')
    dataset_id = str(row.get('DataSetId', ''))
    require(re.fullmatch(r'[1-9][0-9]*', dataset_id)
            and load_result.get('queriedDataSetIds') == [dataset_id], 'Complete error lookup required')
    errors_complete = all(load_result.get(k) == [] for k in
                          ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors'))
    loader_ok = (row.get('DataSetStatus') == 'ORA_SUCCESS'
                 and count(row.get('ObjectTotalCount')) == 1
                 and count(row.get('ObjectLoadedCount')) == 1
                 and count(row.get('ObjectErrorCount')) == 0
                 and type(load_result.get('errorCount')) is int
                 and load_result['errorCount'] == 0 and errors_complete)
    comparison = validation.verify_readback(evidence, read_result.get('matches'),
        complete=read_result.get('pagination_completed') is True and read_result.get('status') == 'matched')
    root_ok = comparison['status'] == 'verified_observed_fields'
    return {'status': 'verified_observed_fields' if loader_ok and root_ok else 'incomplete',
            'loaderCompletionVerified': loader_ok, 'rootReadbackStatus': comparison['status'],
            'changedFields': sorted(fields), 'comparedFields': comparison.get('comparedFields', []),
            'missingFields': comparison.get('missingFields', []),
            'mismatchFields': [item['field'] for item in comparison.get('mismatches', [])],
            'baselineMissingFields': comparison.get('baselineMissingFields', []),
            'processingComplete': False, 'personaAccessVerified': False,
            'allSettingsPreserved': False, 'writeEligible': False, 'retryAllowed': False,
            'evidenceOrigin': 'caller_supplied_workflow_observations',
            'scope': 'Declared root fields only; no child/default/certificate or concurrency certification'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request-stdin', action='store_true', required=True)
    parser.parse_args()
    try:
        result = assess(**json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({'status': 'unverified', 'writeEligible': False, 'retryAllowed': False,
                          'nextAction': 'Reconcile the original receipt and declared read/status evidence.'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'verified_observed_fields' else 2


if __name__ == '__main__':
    raise SystemExit(main())
