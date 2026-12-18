"""Task-local intake and immutable proposal; no I/O or execution authority."""
from copy import deepcopy
from datetime import date
import hashlib
import json
import re
from pathlib import Path

TASK = 'manage-official-communities'
SUBTYPE = 'ORA_OFFICIAL_COMMUNITY'
from community_create_resolver import TASKS, AREA

def subtype(task):
    require(task in TASKS, 'Unsupported community task.')
    return TASKS[task][2]
FIELDS = {'title': 'learningItemTitle', 'summary': 'learningItemDescription',
          'visibility': 'learningItemVisibility', 'member_contributions': 'allowMemberUploads',
          'featured_start': 'learningItemFeatureStartDate', 'featured_end': 'learningItemFeatureEndDate'}


class ContractError(ValueError):
    def __init__(self, message, failure_class='input_validation'):
        super().__init__(message)
        self.failure_class = failure_class


def require(value, message, failure_class='input_validation'):
    if not value:
        raise ContractError(message, failure_class)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def operation_contract(operation, task=TASK):
    document = json.loads((AREA / task / 'references/operation-contracts.json').read_text())
    require(document.get('task') == task and document.get('schemaVersion') == 1, 'Wrong operation inventory.')
    matches = [r for r in document['operations'] if r['operation'] == operation]
    require(len(matches) == 1, 'Operation has no unique task-local contract.')
    return matches[0]


def normalize(request, task=TASK):
    subtype(task)
    require(isinstance(request, dict) and not set(request) - {'rows', 'operation', 'inputs', 'selector', 'children'},
            'Use a guided row or rows array; unknown request fields are not dropped.')
    if 'rows' in request:
        require(set(request) == {'rows'}, 'Do not mix guided input and rows.')
        rows = deepcopy(request['rows'])
    else:
        rows = [{'row_id': 'parent-1', **deepcopy(request)}]
    require(isinstance(rows, list) and 0 < len(rows) <= 100, 'Supply 1–100 parent rows.')
    seen = set()
    for row in rows:
        require(isinstance(row, dict) and not set(row) - {'row_id', 'operation', 'inputs', 'selector', 'children'},
                'Unknown parent row fields; retain and correct the request.')
        key = row.get('row_id')
        require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', key), 'A stable row_id is required.')
        require(key not in seen, 'Duplicate row_id: ' + key)
        seen.add(key)
        row.setdefault('inputs', {})
        row.setdefault('selector', {})
        row.setdefault('children', [])
        require(isinstance(row['inputs'], dict) and isinstance(row['selector'], dict), 'inputs/selector must be objects.')
        require(isinstance(row['children'], list), 'children must be a list.')
        child_ids = set()
        for child in row['children']:
            require(isinstance(child, dict) and not set(child) - {'row_id', 'operation', 'inputs', 'required', 'disposition'},
                    'Child rows require explicit identity, operation, inputs and disposition.')
            cid = child.get('row_id')
            require(isinstance(cid, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', cid) and cid not in child_ids,
                    'Each child needs a unique stable row_id within its parent.')
            child_ids.add(cid)
            require(isinstance(child.get('operation'), str) and child['operation'].strip(), 'Child operation is required.')
            require(isinstance(child.get('inputs', {}), dict), 'Child inputs must be an object.')
            child.setdefault('required', False)
            child.setdefault('disposition', 'include')
            require(type(child['required']) is bool and child['disposition'] in ('include', 'defer', 'exclude'),
                    'Use a boolean required flag and include/defer/exclude disposition.')
    return {'task': task, 'rows': rows}


def validate_row(row, task=TASK):
    op, values, selector = row['operation'], row['inputs'], row['selector']
    require(op in ('read', 'create', 'update'), 'Only parent read/create/update is implemented; lifecycle and child writes remain blocked.')
    require(operation_contract(op, task)['implementation'] in ('implemented_read_adapter', 'implemented_preparation_adapter'),
            'Operation is not implemented in this delivery.')
    require(not set(values) - (set(FIELDS) | {'require_redwood_summary_equivalence', 'generate_summary'}),
            'Unsupported parent fields must remain separate child operations.')
    require('generate_summary' not in values or op == 'create', 'Summary generation applies only to creation.')
    require(task != 'manage-categories' or 'member_contributions' not in values,
            'Categories do not support a member contribution setting.')
    if 'require_redwood_summary_equivalence' in values:
        require(type(values['require_redwood_summary_equivalence']) is bool, 'UI parity choice must be boolean.')
    require(not selector or (len(selector) == 1 and set(selector) <= {'id', 'number', 'title'}),
            'Select one exact ID, number or title.')
    for key, value in selector.items():
        require(isinstance(value, str) and bool(value.strip()) and not any(ord(c) < 32 for c in value),
                'Selector must be nonempty text without control characters.')
        if key == 'id':
            require(value.isascii() and value.isdecimal(), 'ID must be a decimal string.')
    if op == 'create':
        require(not selector, 'Create does not accept an existing-object selector.')
        require(isinstance(values.get('title'), str) and bool(values['title'].strip()), 'A user-provided title is required.')
    elif op == 'update':
        require(bool(selector) and bool(set(values) & set(FIELDS)), 'Update requires exact selection and changed business fields.')
    else:
        require(not values, 'Read does not accept proposed parent fields.')
    for key, value in values.items():
        if key in ('member_contributions', 'require_redwood_summary_equivalence', 'generate_summary'):
            require(type(value) is bool, key + ' must be boolean.')
        elif value is None:
            require(op == 'update' and key in ('summary', 'featured_start', 'featured_end'),
                    'Null is a clear request only for update summary/featured dates.')
        else:
            require(isinstance(value, str) and bool(value.strip()), key + ' must be nonempty text.')
            if key.startswith('featured_'):
                require(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', value)), 'Featured dates use YYYY-MM-DD.')
                date.fromisoformat(value)


def desired_fields(row, current=None, task=TASK):
    values = row['inputs']
    result = {FIELDS[k]: ('Y' if v else 'N') if k == 'member_contributions' else v
              for k, v in values.items() if k in FIELDS}
    if row['operation'] == 'create':
        result.update(learningItemType='ORA_COMMUNITY', learningItemSubType=subtype(task),
                      learningItemStatus='ORA_ACTIVE')
        result.setdefault('learningItemVisibility', 'Open')
        if task != 'manage-categories':
            result.setdefault('allowMemberUploads', 'N')
    combined = {**(current or {}), **result}
    start, end = combined.get('learningItemFeatureStartDate'), combined.get('learningItemFeatureEndDate')
    require(not end or bool(start), 'Featured end requires start, including retained current dates.')
    require(not (start and end) or start <= end, 'Featured start must not follow end.')
    return result


def child_results(row):
    return [{**deepcopy(c), 'parent_row_id': row['row_id'],
             'status': 'blocked' if c['disposition'] == 'include' or c['required'] else c['disposition'],
             'reason': 'Child execution is outside steps 1–3; retained for its own capability/approval flow.'}
            for c in row['children']]


def build(request, resolve=None, task=TASK):
    normalized = normalize(request, task)
    results = []
    for row in normalized['rows']:
        result = {'row_id': row['row_id'], 'operation': row.get('operation'), 'retained_row': row,
                  'children': child_results(row), 'write_eligible': False}
        try:
            require('operation' in row, 'operation is required.')
            validate_row(row, task)
            detail = resolve(row) if resolve else {'status': 'needs_target_evidence', 'intended_fields': desired_fields(row, task=task)}
            result.update(detail)
        except Exception as exc:
            # Provider exceptions may contain HTTP bodies. Keep failures row-local
            # without copying those bodies into a persisted proposal.
            known = isinstance(exc, ContractError) or type(exc).__name__ == 'ResolutionError'
            result.update(status='blocked', reason=str(exc) if known else
                          'Input or provider assessment failed; inspect the owning workflow and retained row.',
                          failure_class=getattr(exc, 'failure_class', 'input_validation' if isinstance(exc, ValueError) else 'transport/environment'))
        result['parent_status'] = result['status']
        if any(c['status'] == 'blocked' for c in result['children']):
            result.update(status='blocked', reason='Included or required child remains unresolved; explicitly defer/exclude optional work before parent handoff.')
        results.append(result)
    targets = {}
    for result in results:
        identity = result.get('parent_identity')
        if result['operation'] == 'update' and identity:
            targets.setdefault(str(identity['learningItemId']), []).append(result)
    for same in targets.values():
        if len(same) > 1:
            for result in same:
                result.update(status='blocked', reason='Multiple rows target the same parent; consolidate updates before approval.')
    out = {'task': task, 'request_fingerprint': fingerprint(normalized), 'rows': results,
           'write_eligible': False, 'approval': None,
           'status': 'blocked' if any(r['status'] == 'blocked' for r in results) else 'proposal',
           'limitations': ['No live mutation is performed.', 'Fingerprints do not provide atomic concurrency.']}
    out['proposal_fingerprint'] = fingerprint(out)
    return out


def verify_fingerprint(proposal):
    require(proposal.get('proposal_fingerprint') == fingerprint({k: v for k, v in proposal.items() if k != 'proposal_fingerprint'}),
            'Proposal content changed; rebuild before handoff.', 'approval blocker')
