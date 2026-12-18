"""Versioned business/receipt correlation, never an execution authorization."""
from copy import deepcopy
import re

from catalog_load_receipt import receipt, validate_receipt
from catalog_access import binding, fingerprint
from course_parent_readback import timestamp
import course_write_preflight as write

SOURCE = 'course_load_session.LiveSession.accept'
VERSION = 1
KEYS = {'source', 'version', 'binding', 'row_id', 'mode', 'baseline_fingerprint',
        'validated_at', 'accepted_at', 'receipt', 'expected_lines'}
FOLLOWUP_KEYS = {'captured_artifact_fingerprint', 'ess_followup_authorization'}


def mode(request):
    if write.field_update.applies(request):
        return 'update'
    if write.parent_only.applies(request):
        return 'create'
    if write.combined.applies(request):
        return 'combined'
    if write.activation.applies(request):
        return 'activate'
    if request.get('operation') == 'update' and write.association.children.association_requested(request):
        return 'association'
    raise ValueError('CRS-SESSION: operation has no Course session implementation')


def baseline(request, facts):
    selected = mode(request)
    return facts[{'create': 'parent_identity_recovery', 'update': 'field_update_snapshot',
                  'activate': 'activation_snapshot'}[selected]] if selected in ('create', 'update', 'activate') else facts


def create(request, facts, event, validated_at, accepted_at):
    value = write.checker_input(request, facts, timestamp(validated_at))
    record = {'source': SOURCE, 'version': VERSION, 'binding': binding(request), 'row_id': request['row_id'],
              'mode': mode(request), 'baseline_fingerprint': fingerprint(baseline(request, facts)),
              'validated_at': validated_at, 'accepted_at': accepted_at, 'receipt': receipt(event),
              'expected_lines': len(value['rows']) + len(value.get('activityRows', []))}
    validate(request, record)
    return record


def validate(request, record, selected_baseline=None):
    allowed = (KEYS, KEYS | {'batch_context'}, KEYS | FOLLOWUP_KEYS, KEYS | FOLLOWUP_KEYS | {'batch_context'})
    if (not isinstance(record, dict) or set(record) not in allowed or record['source'] != SOURCE
            or record['version'] != VERSION or request.get('artifact_sha256') is not None
            or record['binding'] != binding(request) or record['row_id'] != request.get('row_id')
            or record['mode'] != mode(request) or type(record['expected_lines']) is not int
            or record['expected_lines'] < 1 or timestamp(record['accepted_at']) < timestamp(record['validated_at'])
            or not re.fullmatch(r'[0-9a-f]{64}', str(record['baseline_fingerprint']))
            or selected_baseline is not None and record['baseline_fingerprint'] != fingerprint(selected_baseline)):
        raise ValueError('CRS-SUBMISSION: receipt, business intent or baseline binding differs')
    if FOLLOWUP_KEYS <= set(record):
        from course_post_import import owner
        consent = record['ess_followup_authorization']
        plan = owner().validate(consent['preview'])
        ctx = plan['context']
        if (request['operation'] != 'create' or ctx['task_code'] != 'CUSTOM_COURSES'
                or any(ctx[k] != request[k] for k in ('principal', 'runbook_ref', 'environment', 'host'))
                or ctx['setup_fingerprint'] != record['captured_artifact_fingerprint']
                or consent.get('decision') not in ('approve', 'defer') or not consent.get('approved_at')
                or consent.get('setup_receipt') != record['receipt']
                or consent.get('setup_receipt_sha256') != owner().digest(record['receipt'])):
            raise ValueError('CRS-ESS: retained authorization differs from this receipt')
    if 'batch_context' in record:
        from course_create_batch import validate_member
        validate_member(request, record)
    return deepcopy(validate_receipt(record['receipt']))
