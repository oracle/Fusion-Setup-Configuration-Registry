"""Prepare disclosed Events defaults and retained loader correlation, never execute."""
from copy import deepcopy
from uuid import uuid4


def apply_policies(request, event_row, activity_rows, qualified):
    """Merge freshly resolved business policies before capture, never into a session.

    Rows must already belong to this one event from event_workbook.group.
    Existing proposal values cannot be silently replaced.
    """
    from event_policy_mappings import map_values
    result = deepcopy(request)
    if result.get('task') != 'manage-events' or result.get('operation') != 'create':
        raise ValueError('EVT-POLICY: only new Event proposals are supported')
    event = result.get('inputs', {}).get('event', {})
    children = event.get('activities', [])
    parent = event_row.get('Event Reference (input only)')
    if (not parent or event.get('learningItemTitle') != event_row.get('Title')
            or len(children) != len(activity_rows)
            or any(r.get('Event Reference (input only)') != parent for r in activity_rows)):
        raise ValueError('EVT-POLICY: business rows differ from the normalized parent graph')
    def merge(target, values):
        if any(k in target and target[k] != v for k, v in values.items()):
            raise ValueError('EVT-POLICY: conflicting proposal values require correction and recapture')
        target.update(values)
    from event_detail_fields import map_text, unresolved
    from event_detail_references import map_values as map_references
    if event_row.get('Generate Fields'):
        raise ValueError('EVT-GENERATE: review generated text before preparing a load')
    remaining = unresolved(event_row, qualified)
    if remaining:
        raise ValueError('EVT-DETAIL: unresolved owner/media answers: ' + ', '.join(remaining))
    merge(event, map_text(event_row, qualified.get('event_details', {})))
    merge(event, map_references(event_row, qualified.get('event_references', {})))
    from event_media import selected_plans
    plans = selected_plans(event_row, qualified.get('event_media', {}))
    if plans:
        result['media_intent'] = plans
    merge(event, map_values('Events', event_row, qualified.get('Events', {})))
    for target, row in zip(children, activity_rows):
        if target.get('title') != row.get('Activity Title'):
            raise ValueError('EVT-POLICY: activity order/identity differs from business rows')
        merge(target, map_values('Activities', row, qualified.get('Activities', {})))
    if any(k in qualified for k in ('materials_intent', 'notifications_intent')):
        from event_extra_settings import apply
        result = apply(result, qualified)
    return result


def normalise(request, mapping=None):
    result = deepcopy(request)
    from event_extra_settings import notification_intent
    notification_intent(result.get('notifications_intent'))
    if result.get('task') != 'manage-events' or result.get('operation') != 'create':
        raise ValueError('EVT-INTAKE: one Event create proposal required')
    inputs = result.setdefault('inputs', {})
    event = inputs.setdefault('event', {})
    event.setdefault('learningItemVisibility', 'PUBLIC')
    event.setdefault('learningItemStatus', 'ORA_DRAFT')
    from event_audience import selections
    selections(result, complete=False)  # Preserve incomplete Private proposals; execution requires an audience.
    selected = event.get('learningItemCatalogProfileNumber') or result.get('cap_number')
    if not selected and not result.get('cap_name'):
        result.setdefault('cap_intent', 'system_default')
    if inputs.get('copy_event_title_to_activities') is True:
        for row in event.get('activities', []):
            if 'title' not in row:
                row['title'] = event.get('learningItemTitle')
    if 'loader_keys' not in inputs and mapping is not None:
        from event_activity_contract import IMPORT_KEYS
        if mapping.get('import_keys') != {k: list(v) for k, v in IMPORT_KEYS.items()}:
            raise ValueError('EVT-INTAKE: automatic numbering requires current registered key alternatives')
        inputs['loader_keys'] = {'EventImportKey': uuid4().hex.upper(),
            'EventActivityImportKeys': [uuid4().hex.upper() for _ in event.get('activities', [])]}
    return result
