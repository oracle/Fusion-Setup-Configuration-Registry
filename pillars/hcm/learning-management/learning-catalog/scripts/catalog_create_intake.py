"""Pure create-intent preparation; persist its output before collecting evidence.

Course type proposals still require live validation. Event subtypes follow an
explicit delivery choice; the generic Describe default is not a valid subtype.
"""
from copy import deepcopy
from community_create_handoff import shared

AREA = 'pillars/hcm/learning-management/learning-catalog/'


def normalize(request):
    result = deepcopy(request)
    if result.get('operation') != 'create':
        return result
    inputs = result.setdefault('inputs', {})
    if not isinstance(inputs, dict):
        raise ValueError('LC-INTAKE: inputs must be an object')
    if result.get('task') == 'manage-courses':
        import course_visibility
        inputs = result['inputs'] = course_visibility.normalize(inputs)
        owner = shared('catalog_course_intake_owner', AREA + 'manage-courses/scripts/validate_course_contract.py')
        aliases = {alias for names in owner.ALIASES.values() for alias in names} | {owner.PLAIN}
        supplied = {k: v for k, v in inputs.items() if k in aliases}
        normalized = owner.description_values(supplied)
        for key in supplied:
            inputs.pop(key)
        inputs.update(normalized)
        inputs.setdefault('learningItemType', 'ORA_COURSE')
    elif result.get('task') == 'manage-events':
        parent = inputs.get('event')
        if not isinstance(parent, dict):
            raise ValueError('LC-INTAKE: retain the Event graph in inputs.event')
        modes = {'webinar': 'ORA_WEBINAR', 'in_person': 'ORA_IN_PERSON'}
        mode = result.get('delivery_mode')
        if mode is not None:
            if mode not in modes:
                raise ValueError('LC-INTAKE: select webinar or in_person delivery')
            if parent.get('learningItemType', modes[mode]) != modes[mode]:
                raise ValueError('LC-INTAKE: Event subtype conflicts with selected delivery')
            parent['learningItemType'] = modes[mode]
        for alias, field in (('title', 'learningItemTitle'), ('learningItemNumber', 'learningItemNumber')):
            if alias in inputs:
                if field in parent and parent[field] != inputs[alias]:
                    raise ValueError('LC-INTAKE: conflicting Event identity')
                parent[field] = inputs[alias]
        import event_intake
        result = event_intake.normalise(result)
    return result
