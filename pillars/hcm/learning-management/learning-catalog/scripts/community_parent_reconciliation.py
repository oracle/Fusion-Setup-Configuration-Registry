"""Explicit staged current-state reconciliation; never infer executor attribution."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

import community_combined_create_readback as discovery
import community_parent_completion as completion
import community_parent_operations as O
import community_parent_proposal as P
import community_create_handoff as H

ROOT = '/hcmRestApi/resources/latest/dataLoaderDataSets'


def binding(reads):
    return {k: str(getattr(reads, k)) for k in ('environment', 'host', 'runbook_ref')}


def authorize_read(row, reads):
    reads.authorize({'row_id': row['row_id'], 'operation': 'read', 'inputs': {},
                     'selector': {'title': row['intended_fields']['learningItemTitle']}, 'children': []}, {})


def capture_baseline(row, reads):
    P.require(row.get('operation') == 'create' and row.get('status') == 'ready_for_preparation',
              'Staged reconciliation requires a resolved parent create.')
    authorize_read(row, reads)
    return discovery.candidates(row, reads)


def context(manifest, unit):
    """Bind the complete baseline to the exact staged intent before preview approval."""
    row = unit['proposal']['rows'][0]
    return {'schema_version': 1, 'unit_id': unit['unit_id'], 'task': unit['task'],
            'manifest_fingerprint': manifest['fingerprint'], 'row_id': row['row_id'],
            'binding': deepcopy(row['binding']), 'readback_baseline': deepcopy(unit['readback_baseline']),
            'intended_fields_fingerprint': P.fingerprint(row['intended_fields'])}


def validate_context(value, row, reads, *, recheck=False):
    P.require(isinstance(value, dict) and value.get('schema_version') == 1
              and value.get('task') == reads.task and value.get('row_id') == row['row_id']
              and value.get('binding') == binding(reads)
              and value.get('intended_fields_fingerprint') == P.fingerprint(row['intended_fields'])
              and isinstance(value.get('unit_id'), str) and bool(value['unit_id'])
              and isinstance(value.get('manifest_fingerprint'), str) and bool(value['manifest_fingerprint']),
              'Staged readback context differs from the selected create.', 'approval blocker')
    baseline = value.get('readback_baseline')
    P.require(isinstance(baseline, list) and all(isinstance(r, dict) and set(r) == {'id', 'number'}
              and all(isinstance(v, str) and bool(v.strip()) for v in r.values()) for r in baseline),
              'A complete approved candidate baseline is required.', 'catalog mismatch')
    P.require(len({r['id'] for r in baseline}) == len(baseline)
              and len({r['number'] for r in baseline}) == len(baseline),
              'Candidate baseline contains duplicate identities.', 'catalog mismatch')
    if recheck:
        P.require(capture_baseline(row, reads) == baseline,
                  'Candidate baseline changed before preparation; reconcile without replaying create.', 'approval blocker')


def prepared_context(prepared):
    P.require(isinstance(prepared, dict) and prepared.get('status') == 'awaiting_exact_load_approval',
              'Supply the original prepared parent preview.')
    final = prepared.get('preview', {}).get('finalData', {})
    value = final.get('stagedReadback')
    P.require(isinstance(value, dict) and final.get('restAction') == 'POST'
              and final.get('businessObject') == 'learningCommunities',
              'This preview has no frozen staged parent baseline.', 'catalog mismatch')
    path = Path(prepared.get('archivePath', ''))
    P.require(path.is_file() and path.resolve() == Path(final.get('archivePath', '')).resolve()
              and H.digest(path) == prepared.get('archiveSha256') == final.get('archiveSha256'),
              'Prepared creation archive changed.', 'approval blocker')
    with ZipFile(path) as archive:
        P.require(archive.namelist() == ['learningCommunities.dat']
                  and archive.getinfo('learningCommunities.dat').file_size <= 1024 * 1024,
                  'Staged receipt reconciliation requires one parent DAT.', 'catalog mismatch')
        lines = archive.read('learningCommunities.dat').decode('utf-8').splitlines()
    P.require(len(lines) == 2, 'Staged receipt reconciliation requires exactly one parent row.', 'catalog mismatch')
    header, record = (line.split('|') for line in lines)
    P.require(header[:2] == ['METADATA', 'learningCommunities'] and record[:2] == ['MERGE', 'learningCommunities']
              and len(header) == len(record) and len(set(header[2:])) == len(header[2:])
              and dict(zip(header[2:], record[2:])) == final.get('intendedFields')
              and final['intendedFields'].get('RestAction') == 'POST',
              'Archive is not the exact single-parent POST in the preview.', 'approval blocker')
    return final, value


def capture_submission_binding(prepared):
    """Persist this local evidence BEFORE calling the unchanged core uploader."""
    final, value = prepared_context(prepared)
    result = {'schema_version': 1, 'source': 'local_pre_upload_binding',
              'captured_at': datetime.now(timezone.utc).isoformat(),
              'prepared_fingerprint': P.fingerprint(prepared),
              'archive_sha256': prepared['archiveSha256'],
              'staged_context_fingerprint': P.fingerprint(value),
              'binding': {'environment': final['environment'], 'host': final['host'],
                          'runbook_ref': str(final['runID'])}}
    result['fingerprint'] = P.fingerprint(result)
    return result


def complete_creation_receipt(submission_binding, initiation_result):
    """Retain the unmodified actual core result; archive hashes are local evidence."""
    intact_submission_binding(submission_binding)
    validate_initiation(initiation_result)
    return {'schema_version': 1, 'submission_binding': deepcopy(submission_binding),
            'initiation_result': deepcopy(initiation_result)}


def intact_submission_binding(value):
    P.require(isinstance(value, dict) and value.get('schema_version') == 1
              and value.get('source') == 'local_pre_upload_binding'
              and value.get('fingerprint') == P.fingerprint({k: v for k, v in value.items() if k != 'fingerprint'}),
              'Supply the retained pre-upload local binding.', 'approval blocker')


def positive(value):
    return isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).isascii() \
        and str(value).isdigit() and int(value) > 0


def validate_initiation(result):
    P.require(isinstance(result, dict) and result.get('uploadStatus') == 'SUCCESS'
              and result.get('initiationStatus') == 'SUCCESS' and positive(result.get('RequestId'))
              and all(isinstance(result.get(k), str) and bool(result[k].strip())
                      for k in ('ContentId', 'dataSetName')),
              'Supply the actual successful core upload/initiation result; load success is checked separately.',
              'process failed')


class ExecutorResultReads:
    """Reuse core's selected auth/config and complete paginating GET helper."""
    def __init__(self, reads):
        self.reads = reads
        self.loader = H.shared('community_staged_loader_results', 'core/data-loader/scripts/get_data_load_info.py')
        self.config = learning_security.checked_config(self.loader.read_config(getattr(reads, 'properties', self.loader.DEFAULT_CONFIG),
            token_cache=str(getattr(reads, 'token_cache', None) or 'auto'),
            open_browser=False, callback_timeout=25))
        P.require(self.config['host'].rstrip('/') == reads.host
                  and self.config['environment'] == reads.environment,
                  'Core executor reader target differs from staged target.', 'approval blocker')

    def pages(self, path, query):
        P.require(path == ROOT or path.startswith(ROOT + '/') and path.endswith('/child/dataSetObjects'),
                  'Unexpected staged executor read path.')
        return self.loader._get_all_items_with_params(path, {**query, 'onlyData': 'true'}, self.config,
                                                     stage='community-staged-executor-results')


def executor_result_provider(reads):
    return ExecutorResultReads(reads)


def successful_parent_load(receipt, prepared, reads, result_factory=executor_result_provider):
    final, value = prepared_context(prepared)
    P.require(isinstance(receipt, dict) and receipt.get('schema_version') == 1,
              'Supply the structured creation receipt, not a success flag.')
    local = receipt.get('submission_binding'); intact_submission_binding(local)
    result = receipt.get('initiation_result'); validate_initiation(result)
    P.require(local.get('prepared_fingerprint') == P.fingerprint(prepared)
              and local.get('archive_sha256') == prepared['archiveSha256']
              and local.get('staged_context_fingerprint') == P.fingerprint(value)
              and local.get('binding') == binding(reads)
              and final.get('environment') == reads.environment and final.get('host') == reads.host
              and str(final.get('runID')) == str(reads.runbook_ref),
              'Creation receipt, preview or target binding differs.', 'approval blocker')
    if 'archiveSha256' in result:
        P.require(result['archiveSha256'] == prepared['archiveSha256'], 'Core result archive digest differs.', 'approval blocker')
    P.require(result['dataSetName'] == Path(prepared['archivePath']).name
              and result.get('fileName', result['dataSetName']) == result['dataSetName'],
              'Core initiation names a different prepared archive.', 'approval blocker')
    registration = (final.get('resolution', {}).get('authorization', {}).get('evidence', {})
                    .get('read_observations', {}).get('loader_registration', {}).get('registration', {}))
    outcome = successful_parent_row(result, reads, registration, result_factory)
    return {**outcome, 'archive_binding_source': 'local_pre_upload_binding',
            'receipt_fingerprint': P.fingerprint(receipt)}


def successful_parent_row(result, reads, registration, result_factory=executor_result_provider):
    """Read the exact accepted single-parent result, independent of serialization.

    The caller owns its pre-submission context and actual receipt. This helper
    cannot manufacture either, approve a load or map an unknown surrogate key.
    Both the legacy wrapper and current session use these same result checks.
    """
    P.require(positive(result.get('RequestId')) and all(
        isinstance(result.get(k), str) and result[k].strip() for k in ('ContentId', 'dataSetName')),
        'Supply the actual accepted Core receipt.', 'catalog mismatch')
    executor = result_factory(reads)
    sets = executor.pages(ROOT, {'q': 'DataSetRequestId=' + str(result['RequestId'])})
    P.require(isinstance(sets, list) and len(sets) == 1 and isinstance(sets[0], dict),
              'Expected exactly one receipt-correlated data set.', 'catalog mismatch')
    ds = sets[0]
    P.require(str(ds.get('DataSetRequestId')) == str(result['RequestId'])
              and ds.get('UcmContentId') == result['ContentId'] and ds.get('DataSetName') == result['dataSetName']
              and str(ds.get('RunId')) == str(reads.runbook_ref) and positive(ds.get('DataSetId')),
              'Live data set differs from the exact creation receipt.', 'catalog mismatch')
    P.require(ds.get('DataSetStatus') == 'ORA_SUCCESS' and str(ds.get('ObjectTotalCount')) == '1'
              and str(ds.get('ObjectLoadedCount')) == '1' and str(ds.get('ObjectErrorCount')) == '0',
              'Staged continuation requires one loaded parent and zero failed rows.', 'process failed')
    rows = executor.pages(ROOT + '/' + str(ds['DataSetId']) + '/child/dataSetObjects',
        {'fields': 'LogicalLineId,DataSetId,SurrogateId,ValidatedLoadedStatus,TopDiscriminatorName,ChildDiscriminatorName'})
    P.require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
              'Expected exactly one successful logical parent row.', 'catalog mismatch')
    row = rows[0]
    P.require(str(row.get('DataSetId')) == str(ds['DataSetId']) and positive(row.get('LogicalLineId'))
              and row.get('ValidatedLoadedStatus') == 'LOADED_SUCCESS',
              'Logical parent row is not an exact loaded success.', 'process failed')
    parent_names = {None, '', 'learningCommunities'}
    # The status API can return the registered display name rather than the
    # DAT discriminator. Use only metadata frozen in this approved preview.
    if (registration.get('BusObjFileDiscriminator') == 'learningCommunities'
            and registration.get('BusObjTopDiscriminator') == 'learningCommunities'
            and isinstance(registration.get('UIName'), str) and registration['UIName'].strip()):
        parent_names.add(registration['UIName'])
    P.require(row.get('TopDiscriminatorName') in parent_names
              and row.get('ChildDiscriminatorName') in parent_names,
              'Logical row does not identify the Community parent.', 'catalog mismatch')
    P.require(row.get('SurrogateId') in (None, ''),
              'Executor returned a key; resolve its registered meaning through the executor identity route.', 'catalog mismatch')
    return {'status': 'exact_single_parent_success', 'request_id': str(result['RequestId']),
            'content_id': result['ContentId'], 'data_set_id': str(ds['DataSetId']),
            'logical_line_id': str(row['LogicalLineId'])}


def reconcile(manifest, unit, prepared, receipt, reads, result_factory=executor_result_provider):
    final, value = prepared_context(prepared)
    expected = context(manifest, unit)
    P.require(value == expected, 'Parent preview belongs to a different staged manifest or unit.', 'approval blocker')
    row = unit['proposal']['rows'][0]
    validate_context(value, row, reads)
    P.require(final.get('intendedFields') == row['loader_fields'], 'Prepared parent fields differ from staged intent.', 'approval blocker')
    outcome = successful_parent_load(receipt, prepared, reads, result_factory)
    authorize_read(row, reads)
    parent, resolution = discovery.reconcile({'parent': row, 'readback_baseline': value['readback_baseline']}, reads)
    P.require(parent is not None, 'Exactly one new parent candidate is required; reconcile without replaying creation.', 'catalog mismatch')
    identity = {'id': str(parent['learningItemId']), 'number': str(parent['learningItemNumber'])}
    checked = completion.assess_parent(row, identity, parent, reads)
    P.require(checked['status'] == 'business_state_verified',
              'New candidate fields or creator-manager do not match; do not continue.', 'catalog mismatch')
    return {'status': 'current_state_verified_for_continuation', 'identity': identity,
            'identity_source': resolution['identity_source'], 'load_correlation': 'unverified',
            'load_outcome': outcome, 'verification': checked, 'automatic_retry': False,
            'write_eligible': False}
