"""Read-only SPL executor diagnostics. Observed keys never authorize recovery.

The loader's dataSetObjects view contains top logical objects, not necessarily
every serialized child. Its discriminator *names* are UI labels in the inspected
source. Preserve them and require registered labels before classifying a row.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import binding, fingerprint
from course_parent_readback import timestamp
import self_paced_readback as readback
import self_paced_state as state
from self_paced_load_result import integer

ROOT = '/hcmRestApi/resources/latest/dataLoaderDataSets'
ROW_FIELDS = ('LogicalLineId', 'DataSetId', 'SurrogateId', 'ValidatedLoadedStatus',
              'TopDiscriminatorName', 'ChildDiscriminatorName')
SET_FIELDS = ('DataSetId', 'DataSetRequestId', 'UcmContentId', 'DataSetName', 'RunId',
              'DataSetStatus', 'ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount')


def result_reads(project, **auth_options):
    """Use the existing Core-backed reader; grant only this extra GET root."""
    from catalog_foundations import FoundationReads
    reads = FoundationReads(project, 'manage-self-paced-learning', **auth_options)
    reads.read_roots += (ROOT,)
    return reads


def _start(request, facts, submission, evidence, reads, now):
    receipt = readback.validate_submission(request, facts, submission)
    state.require_reads(request, evidence, reads, now)
    if request.get('operation') != 'create':
        raise ValueError('SPL-EXECUTOR: creation receipt required')
    return receipt, {
        'version': 1, 'source': 'self_paced_executor_results', 'binding': binding(request),
        'submission_fingerprint': fingerprint(submission),
        'registration_fingerprint': fingerprint(facts['self_paced_snapshot']['loaderContract']),
        'baseline_fingerprint': submission['baseline_fingerprint'],
        'receipt': {k: receipt[k] for k in ('RequestId', 'ContentId', 'dataSetName')},
        'generated_number_qualified': False, 'load_correlation': 'unverified',
        'write_eligible': False, 'replay_allowed': False,
    }


def classify(rows, dataset_id, schema=None):
    """Classify only current registered UI labels; retain string keys verbatim.

    No single-row assumption, integer coercion of keys, or inference that a
    successful row's surrogate came from the REST response rather than input.
    """
    labels = {}
    if schema is not None:
        for section, component in schema.components.items():
            label = component.get('UIName') if isinstance(component, dict) else None
            if isinstance(label, str) and label.strip():
                if label in labels:
                    raise ValueError('SPL-EXECUTOR: ambiguous registered labels')
                labels[label] = section
    result, seen = [], set()
    for row in rows:
        ident = state.item_id(row.get('LogicalLineId'))
        if ident in seen or str(row.get('DataSetId')) != str(dataset_id):
            raise ValueError('SPL-EXECUTOR: repeated or misattributed logical row')
        seen.add(ident)
        key = row.get('SurrogateId')
        if key is not None and (type(key) not in (str, int) or
                isinstance(key, str) and (not key.strip() or any(ord(c) < 32 for c in key))):
            raise ValueError('SPL-EXECUTOR: malformed raw surrogate key')
        top, child = (labels.get(row.get(k)) for k in ('TopDiscriminatorName', 'ChildDiscriminatorName'))
        role = 'unqualified'
        if labels:
            if top != state.ROOT or child not in (state.ROOT, 'content'):
                raise ValueError('SPL-EXECUTOR: row does not match registered parent/content labels')
            role = 'parent' if child == state.ROOT else 'content'
        result.append({**{k: deepcopy(row.get(k)) for k in ROW_FIELDS}, 'role': role,
                       'key_origin': 'unqualified',
                       'key_status': 'missing' if key is None else 'observed_unqualified',
                       'row_loaded': row.get('ValidatedLoadedStatus') == 'LOADED_SUCCESS'})
    return result


def collect(request, facts, submission, evidence, reads, now=None, *, schema=None):
    """Complete receipt-bound GETs; not a settlement or seven-dimension verifier.

    Invalid bindings and incomplete pagination raise before any identity can be
    accepted. The caller retains the failed diagnostic and never retries a write.
    """
    receipt, result = _start(request, facts, submission, evidence, reads, now)
    sets = state.page_items(state.pages(reads, ROOT, {
        'q': 'DataSetRequestId=' + state.item_id(receipt['RequestId']),
        'fields': ','.join(SET_FIELDS), 'onlyData': 'true'}))
    if len(sets) != 1:
        raise ValueError('SPL-EXECUTOR: exact receipt must resolve one data set')
    ds = sets[0]
    if (str(ds.get('DataSetRequestId')) != str(receipt['RequestId'])
            or ds.get('UcmContentId') != receipt['ContentId']
            or ds.get('DataSetName') != receipt['dataSetName']
            or str(ds.get('RunId')) != str(request['runbook_ref'])):
        raise ValueError('SPL-EXECUTOR: receipt or Run Book mismatch')
    dataset_id = state.item_id(ds.get('DataSetId'))
    total, loaded, failed = (integer(ds.get(k)) for k in
                            ('ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount'))
    if ds.get('DataSetStatus') != 'ORA_SUCCESS' or total < 1 or loaded != total or failed:
        raise ValueError('SPL-EXECUTOR: successful creation counts required')
    pages = state.pages(reads, ROOT + '/' + dataset_id + '/child/dataSetObjects',
                        {'fields': ','.join(ROW_FIELDS), 'onlyData': 'true'})
    rows = classify(state.page_items(pages), dataset_id, schema)
    result.update(data_set={k: deepcopy(ds.get(k)) for k in SET_FIELDS}, rows=rows,
                  page_observations=[{k: v for k, v in p.items() if k != 'items'} for p in pages],
                  complete=True, status='rows_observed_unqualified' if rows else 'successful_rows_unavailable',
                  identity_recovery={
                      'status': 'blocked',
                      'reason': 'key_origin_unqualified' if rows else 'created_identity_not_exposed',
                      'required_contract': 'Receipt and logical-row attribution to the SPL number or ID returned by REST creation',
                      'next_action': 'Data Loader owner must qualify a supported result reader; do not substitute a custom number, infer identity from title, or replay the load'},
                  checked_at=(now or datetime.now(timezone.utc)).isoformat())
    return result


def discover(request, facts, submission, evidence, reads, title, start, end, now=None):
    """Learning Paths-style bounded public discovery, never load attribution.

    start/end are a reviewed server-operation window, not a title uniqueness
    claim. Even a unique, fully read candidate stays correlation-unverified.
    """
    _, result = _start(request, facts, submission, evidence, reads, now)
    left, right = timestamp(start), timestamp(end)
    if (left > right or not isinstance(title, str) or not title.strip()
            or right > (now or datetime.now(timezone.utc))):
        raise ValueError('SPL-DISCOVERY: exact title and valid past server-time window required')
    fields = ('learningItemNumber', 'learningItemId', 'learningItemTitle', 'learningItemCreationDate')
    pages = state.pages(reads, state.PATH, {'fields': ','.join(fields), 'onlyData': 'true'})
    candidates, seen = [], set()
    for row in state.page_items(pages):
        ident = state.item_id(row.get('learningItemId'))
        if ident in seen:
            raise ValueError('SPL-DISCOVERY: repeated identity across pages')
        seen.add(ident)
        if row.get('learningItemTitle') == title:
            created = timestamp(row.get('learningItemCreationDate'))
            if left <= created <= right:
                number = state.number(row.get('learningItemNumber'))
                exact = state.resolve(reads, number, ident)
                if (exact.get('learningItemTitle') != title or
                        timestamp(exact.get('learningItemCreationDate')) != created):
                    raise ValueError('SPL-DISCOVERY: candidate changed during independent read')
                snap = state.snapshot(reads, number, ident)
                if snap['parent'].get('learningItemTitle') != title:
                    raise ValueError('SPL-DISCOVERY: candidate changed during child reads')
                candidates.append({'creation_date': row['learningItemCreationDate'], **snap})
    result.update(status='unique_current_candidate' if len(candidates) == 1 else
                  'ambiguous' if candidates else 'no_candidate_inconclusive',
                  candidates=candidates, complete=True, window={'start': start, 'end': end},
                  checked_at=(now or datetime.now(timezone.utc)).isoformat())
    return result
