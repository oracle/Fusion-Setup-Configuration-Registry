"""Resolve an explicit CAP choice before request binding, using the CAP owner.

Selection is not CAP access evidence or write authorization. Missing intent
remains missing; a suggested default is never automatically accepted.
"""
from copy import deepcopy

FIELD = 'learningItemCatalogProfileNumber'
TASKS = {'manage-courses', 'manage-self-paced-learning', 'manage-events', 'manage-learning-paths'}
DEFAULT_ALIASES = {'system_default', 'default catalog', 'default cap'}


def owner_response(response, request, status):
    if (not isinstance(response, dict) or response.get('status') != status
            or response.get('pagination_completed') is not True
            or response.get('environment') != request['environment']
            or response.get('host') != request['host'] or response.get('side_effects') != []
            or response.get('validation_purpose') != 'retrieval_only'
            or response.get('outcomes', {}).get('CAP-R-GET') != 'complete'):
        raise ValueError('LC-CAP: complete target-matched CAP owner read required')


def default_profile(row):
    return (row.get('isSystemDefault') is True or row.get('isSystemDefault') == 'Y')


def resolve(request, reads):
    """Return a new request and exact owner response; bind evidence afterward."""
    result = deepcopy(request)
    if result.get('task') not in TASKS or result.get('operation') != 'create':
        return result, None
    inputs = result.get('inputs', {})
    if not isinstance(inputs, dict):
        raise ValueError('LC-CAP: inputs must be an object')
    parent = inputs.get('event', {}) if result['task'] == 'manage-events' else inputs.get('learning_path', {}) if result['task']=='manage-learning-paths' else inputs
    if not isinstance(parent, dict):
        raise ValueError('LC-CAP: Event parent must be an object')
    choice = result.get('cap_intent')
    use_default = isinstance(choice, str) and choice.casefold().strip() in DEFAULT_ALIASES
    if choice is not None and not use_default:
        raise ValueError('LC-CAP: unsupported CAP selection intent')
    number, name = result.get('cap_number'), result.get('cap_name')
    payload_number = parent.get(FIELD)
    for supplied, field in ((result, 'cap_number'), (result, 'cap_name'), (parent, FIELD)):
        if field == 'cap_number' and supplied.get(field) is None:
            continue  # Optional selector; default/name/parent may supply identity.
        if field in supplied and (not isinstance(supplied[field], str) or not supplied[field].strip()):
            raise ValueError('LC-CAP: explicit profile selectors must be nonblank text')
    if number and payload_number and number != payload_number:
        raise ValueError('LC-CAP: selected number conflicts with the parent CAP')
    number = number or payload_number
    if not (use_default or number or name):
        return result, None
    if use_default and name:
        raise ValueError('LC-CAP: default and named profile choices conflict')
    if use_default:
        listing = reads.caps()
        owner_response(listing, result, 'complete')
        rows = listing.get('items')
        if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
            raise ValueError('LC-CAP: complete profile listing required')
        defaults = [r for r in rows if default_profile(r)]
        if len(defaults) != 1:
            raise ValueError('LC-CAP: expected exactly one accessible system-default profile; resolve missing or ambiguous defaults')
        selected = defaults[0].get('learningCatalogProfileNumber')
        if number and number != selected:
            raise ValueError('LC-CAP: explicit profile differs from the selected system default')
        number = selected
    if number:
        if not isinstance(number, str) or not number.strip():
            raise ValueError('LC-CAP: exact text profile number required')
        response = reads.cap(number)
    elif name:
        response = reads.cap_named(name)
    else:
        raise ValueError('LC-CAP: default profile has no number')
    owner_response(response, result, 'matched')
    matches = response.get('matches')
    if not isinstance(matches, list) or len(matches) != 1 or not isinstance(matches[0], dict):
        raise ValueError('LC-CAP: one exact profile required')
    row = matches[0]
    resolved = row.get('learningCatalogProfileNumber')
    if (not isinstance(resolved, str) or not resolved.strip()
            or number and number != resolved or name and name != row.get('name')):
        raise ValueError('LC-CAP: exact profile selector disagrees with owner result')
    if row.get('status') != 'ORA_ACTIVE':
        raise ValueError('LC-CAP: selected profile is not active')
    if use_default and (not default_profile(row) or row.get('visibility') != 'ORA_EVERYONE'):
        raise ValueError('LC-CAP: system default must remain active and visible to everyone')
    result['cap_number'] = resolved
    if use_default:
        result['cap_intent'] = 'system_default'
    result.setdefault('inputs', {})
    if result['task'] == 'manage-events':
        result['inputs'].setdefault('event', {})[FIELD] = resolved
    elif result['task']=='manage-learning-paths':
        result['inputs'].setdefault('learning_path', {})[FIELD] = resolved
    else:
        result['inputs'][FIELD] = resolved
    return result, response
