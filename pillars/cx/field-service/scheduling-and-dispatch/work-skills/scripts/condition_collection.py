"""Local Conditions validation and comparison; collection writes are not enabled."""
from copy import deepcopy
import hashlib
import json

PATH = '/api/field-service/configuration/v1/workSkillConditions'
FUNCTIONS = {'in', 'notIn', 'contains', 'dContain', 'isNull', 'isNotNull', '>', '<', '>=', '<=', 'startsWith', 'dStartWith'}
REQUEST_FIELDS = frozenset({'internalId', 'label', 'requiredLevel', 'preferableLevel', 'conditions', 'dependencies'})
# Configuration API Conditions GET item metadata, verified in the supplied
# Configuration API reference. Strip these only at the response boundary;
# accepting them in authored requests would weaken the write contract.
RESPONSE_ONLY_FIELDS = frozenset({'status', 'created', 'createdBy', 'lastUpdated', 'lastUpdatedBy', 'lastUpdatedByLogin', 'links'})


def _integer(value, minimum, maximum, field):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f'Conditions {field} must be an integer in {minimum}..{maximum}.')
    return value


def _label(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 40 or value != value.strip() or any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError('Conditions labels must contain 1–40 characters without controls or surrounding whitespace.')
    return value


def validate(items):
    if not isinstance(items, list) or len(items) > 20000:
        raise ValueError('Conditions items must be a bounded list.')
    result = []
    ids = set()
    for item in items:
        if not isinstance(item, dict) or set(item) - REQUEST_FIELDS:
            raise ValueError('Conditions item contains unmapped fields.')
        item = deepcopy(item)
        identity = _integer(item.get('internalId'), 1, 9999999999, 'internalId')
        if identity in ids:
            raise ValueError('Conditions internalId values must be unique within the request.')
        ids.add(identity)
        _label(item.get('label'))
        _integer(item.get('requiredLevel'), 0, 100, 'requiredLevel')
        _integer(item.get('preferableLevel'), 1, 100, 'preferableLevel')
        for field in ('conditions', 'dependencies'):
            item.setdefault(field, [])
            if not isinstance(item[field], list):
                raise ValueError(f'Conditions {field} must be an array.')
        for condition in item['conditions']:
            if not isinstance(condition, dict) or set(condition) - {'label', 'function', 'value', 'valueList'}:
                raise ValueError('Conditions predicate contains unmapped fields.')
            _label(condition.get('label'))
            function = condition.get('function')
            if not isinstance(function, str) or function not in FUNCTIONS:
                raise ValueError('Conditions function is unsupported; use the documented API enum.')
            if function in {'in', 'notIn'}:
                values = condition.get('valueList')
                if not isinstance(values, list) or not values or not all(isinstance(v, str) for v in values) or 'value' in condition:
                    raise ValueError('Conditions in/notIn requires valueList, not a comma-separated value.')
            elif function in {'isNull', 'isNotNull'}:
                if 'value' in condition or 'valueList' in condition:
                    raise ValueError('Conditions null predicates take no values.')
            elif not isinstance(condition.get('value'), str) or 'valueList' in condition:
                raise ValueError('Conditions scalar predicate requires a string value.')
        for dependency in item['dependencies']:
            if not isinstance(dependency, dict) or set(dependency) != {'type', 'dependency'} or dependency['type'] not in {'selected', 'notSelected'}:
                raise ValueError('Conditions dependency must use selected/notSelected and dependency.')
            if not isinstance(dependency['dependency'], list) or not dependency['dependency']:
                raise ValueError('Conditions dependency requires target internal IDs.')
            for target in dependency['dependency']:
                if not isinstance(target, dict) or set(target) != {'internalId'}:
                    raise ValueError('Conditions dependency target must contain only internalId.')
                _integer(target['internalId'], 1, 9999999999, 'dependency.internalId')
        result.append(item)
    by_id = {item['internalId']: item for item in result}
    visited = set()
    visiting = set()
    def visit(identity, depth=0):
        if depth > 100:
            raise ValueError('Conditions dependency depth exceeds 100.')
        if identity not in by_id:
            raise ValueError('Conditions dependency refers to an unknown internalId.')
        if identity in visiting:
            raise ValueError('Conditions dependencies contain a cycle.')
        if identity in visited:
            return
        visiting.add(identity)
        for dep in by_id[identity]['dependencies']:
            for target in dep['dependency']:
                visit(target['internalId'], depth + 1)
        visiting.remove(identity)
        visited.add(identity)
    for identity in by_id:
        visit(identity)
    return result


def fingerprints(items):
    """Ignore server-reassigned IDs while retaining the dependency graph."""
    items = validate(items)
    by_id = {item['internalId']: item for item in items}
    cache = {}
    def fingerprint(identity):
        if identity not in cache:
            item = by_id[identity]
            semantic = {k: v for k, v in item.items() if k not in {'internalId', 'dependencies'}}
            semantic = deepcopy(semantic)
            for predicate in semantic['conditions']:
                if predicate['function'] in {'in', 'notIn'}:
                    predicate['valueList'] = sorted(set(predicate['valueList']))
            semantic['conditions'] = sorted(semantic['conditions'], key=lambda x: json.dumps(x, sort_keys=True))
            semantic['dependencies'] = sorted([
                {'type': d['type'], 'dependency': sorted(fingerprint(t['internalId']) for t in d['dependency'])}
                for d in item['dependencies']], key=lambda x: json.dumps(x, sort_keys=True))
            cache[identity] = hashlib.sha256(json.dumps(semantic, sort_keys=True).encode()).hexdigest()
        return cache[identity]
    return {identity: fingerprint(identity) for identity in by_id}


def collection(response):
    """Project a complete GET response to strictly validated writable items.

    Unknown item fields still block replacement: they may carry configuration
    that cannot safely be discarded. Neither response metadata nor its values
    are copied into a replacement body or exposed in validation errors.
    """
    if not isinstance(response, dict) or not isinstance(response.get('items'), list):
        raise ValueError('Conditions complete current-state collection is required; absence is not an empty baseline.')
    if len(response['items']) > 20000:
        raise ValueError('Conditions items must be a bounded list.')
    links = response.get('links', [])
    count = response.get('totalResults', len(response['items']))
    has_more = response.get('hasMore', False)
    offset = response.get('offset', 0)
    if (not isinstance(links, list) or any(not isinstance(link, dict) for link in links)
            or type(count) is not int or type(has_more) is not bool or type(offset) is not int):
        raise ValueError('Conditions baseline pagination metadata is malformed.')
    if has_more or offset != 0 or any(link.get('rel') == 'next' for link in links) or count != len(response['items']):
        raise ValueError('Conditions baseline is incomplete; resolve pagination before replacement.')
    projected = []
    for item in response['items']:
        if not isinstance(item, dict) or set(item) - REQUEST_FIELDS - RESPONSE_ONLY_FIELDS:
            raise ValueError('Conditions response item contains unmapped fields; refusing replacement.')
        projected.append({key: value for key, value in item.items() if key in REQUEST_FIELDS})
    return validate(projected)


def merge(baseline, additions):
    """Add semantically absent items, preserving every baseline predicate/link."""
    existing = collection(baseline)
    additions = validate(additions)
    old_fps = fingerprints(existing)
    new_fps = fingerprints(additions)
    if len(set(old_fps.values())) != len(old_fps) or len(set(new_fps.values())) != len(new_fps):
        raise ValueError('Conditions contain ambiguous semantic duplicates; reconcile before preview.')
    matching = {value: identity for identity, value in old_fps.items()}
    remap = {}
    next_id = max(old_fps, default=0) + 1
    for identity, value in new_fps.items():
        if value in matching:
            remap[identity] = matching[value]
        else:
            remap[identity] = next_id
            next_id += 1
    for item in additions:
        if new_fps[item['internalId']] in matching:
            continue
        item['internalId'] = remap[item['internalId']]
        for dependency in item['dependencies']:
            for target in dependency['dependency']:
                target['internalId'] = remap[target['internalId']]
        existing.append(item)
    return {'items': validate(existing)}
