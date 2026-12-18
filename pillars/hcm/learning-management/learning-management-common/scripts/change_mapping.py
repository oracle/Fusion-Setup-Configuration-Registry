"""Pure binding and registered-column checks; no execution or access approval."""
import hashlib
import json


def text(value, label):
    if not isinstance(value, str) or not value.strip() or any(c in value for c in ('|', '\r', '\n', '\x00')):
        raise ValueError(label + ' requires nonempty literal text.')
    return value


def identifier(value, label):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(label + ' requires an exact positive decimal ID.')
    value = str(value)
    if not value.isascii() or not value.isdecimal() or len(value) > 18 or int(value) <= 0:
        raise ValueError(label + ' requires an exact positive decimal ID.')
    return value


def bind(intake, evidence, target):
    if not isinstance(target, dict) or not target.get('origin') or not target.get('environment'):
        raise ValueError('Require the selected target origin and environment.')
    requests = intake.get('change_requests')
    if not requests or not intake.get('source_sha256'):
        raise ValueError('Require a nonempty parsed Changes workbook and its digest.')
    if (evidence.get('target') != target or evidence.get('source_sha256') != intake['source_sha256']
            or not evidence.get('source_ref') or not evidence.get('checked_at')):
        raise ValueError('Resolution evidence must bind the exact workbook and current target.')
    rows = evidence.get('rows', {})
    if set(rows) != {str(r['row']) for r in requests}:
        raise ValueError('Resolve every source row exactly once, without stale or extra rows.')
    if len({r['row'] for r in requests}) != len(requests):
        raise ValueError('Source row references must be unique.')
    for request in requests:
        if request.get('action') != request['values'].get('Action'):
            raise ValueError('Request action differs from its source values.')
        if rows[str(request['row'])].get('input') != request['values']:
            raise ValueError('Resolved input differs from the spreadsheet row.')
    return requests, rows


def columns(schema, component, values, operation):
    section = schema.sections_by_discriminator.get(component)
    if not section or not set(values).issubset(section.attribute_names):
        raise ValueError('Requested loader fields are absent from current ' + component + ' template.')
    actions = schema.components.get(component, {}).get('SupportedActionsCode')
    if actions not in (('MERGE_DELETE',) if operation == 'DELETE' else ('MERGE', 'MERGE_DELETE')):
        raise ValueError('Current component does not support the requested loader operation.')
    for field, value in values.items():
        text(value, field)


def result(rows, **extra):
    return {'status': 'payload_prepared', 'loader_rows': rows,
            'payload_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
            'execution_approval_ready': False, 'submission_approved': False,
            'required_checks': ['fresh_identity_metadata_and_access', 'business_rules_and_impact',
                                'task_hook_and_exact_artifact_approval', 'terminal_status_and_readback'], **extra}
