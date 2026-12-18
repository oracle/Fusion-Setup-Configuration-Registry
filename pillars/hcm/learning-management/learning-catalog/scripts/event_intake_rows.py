"""Pure readable Event/activity/audience grouping; no workbook dependencies."""
from copy import deepcopy
EVENTS = ('Event Reference (input only)', 'Title', 'Summary', 'Description')
ACTIVITIES = ('Event Reference (input only)', 'Activity Reference (input only)', 'Activity Title',
              'Delivery Mode', 'Start', 'End', 'Time Zone', 'Classroom', 'Meeting URL')
AUDIENCE = ('Event Reference (input only)', 'Audience Type', 'Reference Type', 'Audience Reference')


def group(events, activities, audiences=()):
    """Group readable business rows without inventing defaults, resources or dates."""
    result = {}
    for row in events:
        key = row.get(EVENTS[0])
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError('EVT-INTAKE: each Event needs a unique input reference')
        if not isinstance(row.get('Title'), str) or not row['Title'].strip():
            raise ValueError('EVT-INTAKE: Event Title is required')
        result[key] = {'event': deepcopy(row), 'activities': []}
    seen = set()
    for row in activities:
        key, activity = row.get(ACTIVITIES[0]), row.get(ACTIVITIES[1])
        if key not in result or not isinstance(activity, str) or not activity.strip() or (key, activity) in seen:
            raise ValueError('EVT-INTAKE: missing/conflicting parent or activity reference')
        seen.add((key, activity))
        result[key]['activities'].append(deepcopy(row))
    for row in audiences:
        if not isinstance(row, dict) or set(row) != set(AUDIENCE) or row[AUDIENCE[0]] not in result:
            raise ValueError('EVT-INTAKE: Audience needs an exact Event reference and business columns')
        key = row[AUDIENCE[0]]
        result[key].setdefault('audience_intent', []).append({'type': row['Audience Type'],
            'reference': {'kind': row['Reference Type'], 'value': row['Audience Reference']}})
    from event_audience import selections
    for item in result.values():
        visibility = item['event'].get('Visibility') or 'Public'
        if visibility not in ('Public', 'Private'):
            raise ValueError('EVT-INTAKE: choose Public or Private visibility')
        selections({'operation': 'create', 'inputs': {'event': {'learningItemVisibility': visibility.upper()}},
                    'audience_intent': item.get('audience_intent', [])})
    return result
