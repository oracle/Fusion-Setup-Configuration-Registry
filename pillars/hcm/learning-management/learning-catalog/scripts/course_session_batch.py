"""Course queue: creates, scalar updates and activations join combined sessions."""
from copy import deepcopy
from pathlib import Path

from catalog_access import binding, fingerprint
import course_run_state as state
import course_submission as submission


def plan(rows, previous=None):
    """Each row has request and a unique session checkpoint; preserve input order."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError('CRS-BATCH: select 1..100 independent Course requests')
    ids = [state.safe_id(r['request']['row_id']) for r in rows]
    destinations = [str(Path(r['checkpoint']).resolve()) for r in rows]
    if len(set(ids)) != len(ids) or len(set(destinations)) != len(rows):
        raise ValueError('CRS-BATCH: unique row IDs and checkpoints required')
    prior = (previous or {}).get('rows', [])
    if prior and [r['row_id'] for r in prior] != ids:
        raise ValueError('CRS-BATCH: retained row order differs')
    keys = []
    for row in rows:
        req = row['request']; submission.mode(req); binding(req)
        inputs = req['inputs']
        keys.append({(req['host'], req['environment'], kind, value) for kind, value in (
            ('title', inputs.get('learningItemTitle') if req['operation'] == 'create' else None),
            ('number', req.get('object_key') or inputs.get('learningItemNumber')))
            if isinstance(value, str) and value})
    answer = {'version': 1, 'rows': [], 'automaticRetry': False}
    for index, row in enumerate(rows):
        identity = fingerprint({'request': row['request'], 'checkpoint': destinations[index]})
        if prior:
            if prior[index]['fingerprint'] != identity:
                raise ValueError('CRS-BATCH: retained business intent changed; use a new batch')
            item = deepcopy(prior[index])
        else:
            collided = any(keys[index] & other for i, other in enumerate(keys) if i != index)
            item = {'row_id': ids[index], 'fingerprint': identity,
                    'status': 'blocked_collision' if collided else 'pending', 'checkpoint': destinations[index],
                    'creation': row['request'].get('operation') == 'create'}
        item['creation'] = row['request'].get('operation') == 'create'
        item['batch_operation'] = submission.mode(row['request'])
        if Path(destinations[index]).exists() and item['status'] == 'pending':
            item['status'] = 'reconcile'
        answer['rows'].append(item)
    return answer


def next_action(entry):
    if entry['status'] == 'pending':
        if entry.get('creation'):
            return 'join_combined_creation_session'
        if entry.get('batch_operation') in ('update', 'activate'):
            return 'join_combined_maintenance_session'
        return 'start_separate_live_session'
    if entry['status'] in ('accepted', 'submission_uncertain', 'attempted', 'reconcile'):
        return 'resume_verification_or_reconcile'
    return 'stop'


def attempt(plan_value, row_id, save):
    """Durably reserve a row before opening its session. Failure prevents dispatch."""
    value = deepcopy(plan_value)
    selected = [r for r in value['rows'] if r['row_id'] == row_id]
    if len(selected) != 1 or next_action(selected[0]) != 'start_separate_live_session':
        raise ValueError('CRS-NO-REPLAY: row is not new work')
    selected[0]['status'] = 'attempted'
    save(value)
    return value


def block(plan_value, request, report, save):
    """Retain a pre-dispatch validation rejection without inventing an attempt."""
    import re
    value = deepcopy(plan_value)
    selected = [r for r in value['rows'] if r['row_id'] == request['row_id']]
    if len(selected) != 1:
        raise ValueError('CRS-BATCH: exact pending row required')
    item = selected[0]
    if (item['status'] != 'pending' or Path(item['checkpoint']).exists()
            or fingerprint({'request': request, 'checkpoint': item['checkpoint']}) != item['fingerprint']
            or report.get('binding') != binding(request) or report.get('retained_request') != request
            or report.get('execution_approval_ready') is not False or not report.get('blockers')):
        raise ValueError('CRS-BATCH: only an unattempted, request-bound rejected row can be blocked')
    reasons = [{'requirement': r['requirement'], 'status': r['status']} for r in report['blockers']
               if isinstance(r, dict) and re.fullmatch(r'[A-Za-z0-9_.-]+', str(r.get('requirement', '')))
               and r.get('status') in ('missing', 'unverified', 'unsupported', 'denied', 'failed')]
    if not reasons:
        raise ValueError('CRS-BATCH: named blocking findings required')
    item.update(status='blocked_validation', blockers=reasons, report_fingerprint=fingerprint(report))
    save(value)
    return value


def record(plan_value, request, checkpoint, save):
    value = deepcopy(plan_value)
    selected = [r for r in value['rows'] if r['row_id'] == request['row_id']]
    if len(selected) != 1 or selected[0]['status'] != 'attempted' or checkpoint.get('binding') != binding(request):
        raise ValueError('CRS-BATCH: attempt binding differs')
    item = selected[0]
    if fingerprint({'request': request, 'checkpoint': item['checkpoint']}) != item['fingerprint']:
        raise ValueError('CRS-BATCH: result request differs from the reserved row')
    if checkpoint.get('status') == 'accepted':
        item.update(status='accepted', receipt=submission.validate(request, checkpoint['submission']))
    else:
        item['status'] = 'submission_uncertain'
    save(value)
    return value
