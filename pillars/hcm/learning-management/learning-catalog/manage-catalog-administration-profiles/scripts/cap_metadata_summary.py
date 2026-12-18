"""Sanitized metadata facts, never privilege or execution evidence."""
import re

NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]{0,127}')


def summarize(description):
    if not isinstance(description, dict) or not isinstance(description.get('attributes'), list):
        raise ValueError('Malformed resource metadata')
    fields = {}
    for attr in description['attributes']:
        if not isinstance(attr, dict) or not isinstance(attr.get('name'), str) or not NAME.fullmatch(attr['name']):
            raise ValueError('Malformed attribute name')
        name = attr['name']
        if name in fields:
            raise ValueError('Duplicate metadata attribute')
        facts = {}
        for key in ('type', 'allowChanges'):
            value = attr.get(key)
            if isinstance(value, str) and NAME.fullmatch(value):
                facts[key] = value
        for key in ('required', 'updatable', 'queryable', 'key'):
            if type(attr.get(key)) is bool:
                facts[key] = attr[key]
        maximum = attr.get('maxLength')
        if type(maximum) is int and maximum > 0:
            facts['maxLength'] = maximum
        elif isinstance(maximum, str) and re.fullmatch(r'[1-9][0-9]{0,8}', maximum):
            facts['maxLength'] = int(maximum)
        fields[name] = facts
    methods, actions = {}, {}
    for section in ('collection', 'item'):
        container = description.get(section, {})
        if not isinstance(container, dict) or not isinstance(container.get('actions', []), list):
            raise ValueError('Malformed method metadata')
        methods[section], actions[section] = [], []
        for action in container.get('actions', []):
            if not isinstance(action, dict):
                raise ValueError('Malformed action metadata')
            method, name = action.get('method'), action.get('name')
            if method in ('GET', 'POST', 'PATCH', 'DELETE', 'PUT'):
                if method not in methods[section]: methods[section].append(method)
            if isinstance(name, str) and NAME.fullmatch(name) and name not in actions[section]:
                actions[section].append(name)
    return {'attributes': fields, 'advertised_methods': methods, 'advertised_actions': actions,
            'write_eligible': False, 'privileges_verified': False,
            'limitation': 'Metadata advertises shape, not writable business semantics, grants or loader mapping'}
