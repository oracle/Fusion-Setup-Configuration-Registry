"""Explicit update intent for one existing instructor; no creation defaults."""
import re

FIELDS = {'supplier': 'trainingSupplierId', 'status': 'instructorStatus'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize(request):
    require(isinstance(request, dict) and set(request) == {'operation', 'target', 'changes'},
            'Use operation, target and changes only')
    require(request['operation'] == 'update', 'An explicit update operation is required')
    target = request['target']
    require(isinstance(target, dict) and target and not set(target) - {'number', 'id', 'personId'},
            'Use an instructor number or resolved personId, with optional matching instructor id')
    require('number' in target or 'personId' in target, 'Instructor number or resolved personId is required')
    clean = {}
    for key, value in target.items():
        require(isinstance(value, str) and value.strip(), 'Target identifiers must be nonblank text')
        value = value.strip()
        require(bool(re.fullmatch(r'[1-9][0-9]*' if key != 'number' else r'[A-Za-z0-9_-]+', value)),
                'Invalid stable instructor identifier')
        clean[key] = value
    changes = request['changes']
    require(isinstance(changes, dict) and not set(changes) - set(FIELDS),
            'This root adapter supports only Training Supplier and Status; VILT associations need a separate verified workflow, and person, name, Set and DFF changes are unsupported here')
    result = {}
    for field, spec in changes.items():
        require(isinstance(spec, dict) and not set(spec) - {'action', 'value'}, 'Use action and optional value')
        action = spec.get('action', 'keep')
        require(action in {'keep', 'replace', 'clear'}, 'Use keep, replace or clear')
        if action == 'replace':
            value = spec.get('value')
            require(isinstance(value, str) and value.strip(), 'Replacement requires nonblank text')
            value = value.strip()
            if field == 'status':
                require(value in {'ORA_ACTIVE', 'ORA_INACTIVE'}, 'Status must be ORA_ACTIVE or ORA_INACTIVE')
            require(not any(c in value for c in ('|', '\n', '\r', '\x00')), 'Unsupported DAT controls or delimiter')
            result[field] = {'action': 'replace', 'value': value}
        else:
            require('value' not in spec, 'Keep and clear cannot contain a value')
            if action == 'clear':
                result[field] = {'action': 'clear'}
    return {'operation': 'update', 'target': clean, 'changes': result}
