"""Retain optional Event settings without implying custom notifications exist."""
from copy import deepcopy


def notification_intent(value=None):
    if value in (None, '', 'defaults') or value == {'mode': 'defaults'}:
        return {'mode': 'defaults'}
    raise ValueError('EVT-NOTIFICATIONS: custom reminders, recipients, triggers and templates are not implemented; retain the request for owner qualification or explicitly choose existing defaults')


def collect(state, workspace):
    from event_related_materials import retain
    materials = state.get('related_materials', [])
    if not isinstance(materials, list):
        raise ValueError('EVT-MATERIAL: related_materials must be a list')
    plans = [retain(workspace, row) for row in materials]
    keys = [(p['kind'], p.get('filename', p['value'])) for p in plans]
    if len(keys) != len(set(keys)):
        raise ValueError('EVT-MATERIAL: duplicate filename or URL in intake')
    return {'materials_intent': deepcopy(plans),
            'notifications_intent': notification_intent(state.get('notifications'))}


def apply(request, readiness):
    """Copy retained sidecars into a derived request, outside inputs.event."""
    result = deepcopy(request)
    for key in ('materials_intent', 'notifications_intent'):
        value = readiness.get(key, [] if key == 'materials_intent' else {'mode': 'defaults'})
        if key in result and result[key] != value:
            raise ValueError('EVT-SETTINGS: conflicting retained settings require review')
        result[key] = deepcopy(value)
    notification_intent(result['notifications_intent'])
    return result
