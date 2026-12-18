"""Normalize explicit UI delivery answers without guessing account identities."""
from copy import deepcopy
from event_delivery import prepare_url, plan
from event_provider_contract import prepare as prepare_accounts


def prepare(request, rows, reads):
    result = deepcopy(request)
    activities = result.get('inputs', {}).get('event', {}).get('activities', [])
    if result.get('operation') != 'create' or not isinstance(rows, list) or len(rows) != len(activities):
        raise ValueError('EVT-VILT-INTAKE: matching explicit new activity answers required')
    accounts, delivery_intent = [], []
    for index, (activity, row) in enumerate(zip(activities, rows)):
        if row.get('Activity Title') != activity.get('title'):
            raise ValueError('EVT-VILT-INTAKE: activity order/title changed')
        mode, meeting = row.get('Delivery Mode'), row.get('Online Meeting')
        if mode not in ('In person', 'Virtual instructor-led', 'Mixed delivery'):
            raise ValueError('EVT-VILT-INTAKE: explicit delivery mode required')
        if (mode == 'In person' and meeting != 'None'
                or mode != 'In person' and meeting not in ('Meeting URL', 'Provider meeting')):
            raise ValueError('EVT-VILT-INTAKE: delivery and meeting choices conflict')
        classroom = activity.get('classrooms') or result['inputs']['event'].get('eventClassroomNumber')
        if (mode == 'Virtual instructor-led' and classroom
                or mode != 'Virtual instructor-led' and not classroom):
            raise ValueError('EVT-VILT-INTAKE: correct the classroom or explicitly choose mixed delivery')
        delivery_intent.append({'activity_index': index, 'delivery': {
            'In person': 'in_person', 'Virtual instructor-led': 'virtual', 'Mixed delivery': 'mixed'}[mode]})
        if meeting == 'Meeting URL':
            if row.get('Provider') or row.get('Provider Account'):
                raise ValueError('EVT-VILT-INTAKE: URL/account answers conflict')
            result = prepare_url(result, index, row.get('Meeting URL'), reads)
            activities = result['inputs']['event']['activities']
        elif meeting == 'Provider meeting':
            if row.get('Meeting URL'):
                raise ValueError('EVT-VILT-INTAKE: do not supply a URL for provider-generated meetings')
            instructor = row.get('Instructor Number')
            if not instructor or instructor not in activity.get('instructors', '').split(','):
                raise ValueError('EVT-VILT-INTAKE: first resolve the selected instructor on this activity')
            accounts.append({'activity_index': index, 'instructor_number': instructor,
                             'account_number': row.get('Provider Account'),
                             'provider_type': row.get('Provider')})
        elif (any(row.get(k) for k in ('Meeting URL', 'Provider', 'Provider Account'))
              or any(activity.get(k) for k in ('onlineMeetingType', 'virtualClassroomURL', 'providerType', 'providerInstructorAccountId'))):
            raise ValueError('EVT-VILT-INTAKE: meeting details conflict with None')
    # The parent subtype describes the event as a whole; a physical/mixed event
    # may also contain virtual-only activities. Never add a classroom to them.
    event = result['inputs']['event']
    event.setdefault('learningItemType', 'ORA_WEBINAR' if all(
        row['delivery'] == 'virtual' for row in delivery_intent) else 'ORA_IN_PERSON')
    if 'delivery_intent' in result and result['delivery_intent'] != delivery_intent:
        raise ValueError('EVT-VILT-INTAKE: preserve conflicting delivery choices for correction')
    result['delivery_intent'] = delivery_intent
    if accounts:
        result = prepare_accounts(result, accounts, reads)
    plan(result['inputs']['event'], result['delivery_intent'])
    return result
