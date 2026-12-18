"""VILT delivery qualification shared by preparation, capture and activation.

Catalog design specification v16 section 2.0; previously observed target Describe/meeting LOV, 2026-11-06.
Provider meetings are owned by event_provider_contract, never a meeting API.
"""
from copy import deepcopy
from urllib.parse import urlsplit

from catalog_access import validate_envelope
from community_create_resolver import resource, attributes

SOURCE = 'event_delivery.collect'
URL_TYPE = 'ORA_MEETING_URL'
ACCOUNT_TYPE = 'ORA_INSTRUCTOR_ACCOUNT'
PROVIDERS = frozenset({'ORA_MSTEAMS', 'ORA_ZOOM'})
FIELDS = frozenset({'onlineMeetingType', 'virtualClassroomURL', 'providerType',
                    'providerInstructorAccountId'})
ADVANCED_PROFILE = 'ORA_WLF_ENABLE_ADVANCED_MEETING_OPTIONS'


def applies(request):
    event = request.get('inputs', {}).get('event', {})
    return event.get('learningItemType') == 'ORA_WEBINAR' or any(
        FIELDS & row.keys() for row in event.get('activities', []) if isinstance(row, dict))


def https_url(value):
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 for c in value):
        raise ValueError('EVT-DELIVERY: a valid HTTPS meeting URL is required')
    try:
        parsed = urlsplit(value)
        if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
                or parsed.password or parsed.netloc.endswith(':')):
            raise ValueError()
        parsed.port  # Validate malformed/out-of-range ports too.
    except ValueError as error:
        raise ValueError('EVT-DELIVERY: a valid HTTPS meeting URL without credentials is required') from error
    return value


def plan(event, intent=None):
    """Validate explicit delivery choices without defaults or resource substitution."""
    kind = event.get('learningItemType')
    if kind not in ('ORA_IN_PERSON', 'ORA_WEBINAR'):
        raise ValueError('EVT-DELIVERY: choose In-person or Webinar explicitly')
    rows = []
    for index, activity in enumerate(event.get('activities', [])):
        meeting = activity.get('onlineMeetingType')
        classroom = activity.get('classrooms') or event.get('eventClassroomNumber')
        if kind == 'ORA_WEBINAR' and classroom:
            raise ValueError('EVT-DELIVERY: confirm mixed delivery instead of silently retaining a Webinar classroom')
        if meeting is None:
            if kind == 'ORA_WEBINAR' or any(activity.get(k) for k in FIELDS - {'onlineMeetingType'}):
                raise ValueError('EVT-DELIVERY: virtual delivery requires an explicit meeting type')
            if not classroom:
                raise ValueError('EVT-DELIVERY: an activity without an online meeting requires a classroom')
            rows.append({'activity_index': index, 'mode': 'classroom', 'delivery': 'in_person'})
            continue
        if activity.get('activityType') != 'ORA_ILT_ACTIVITY':
            raise ValueError('EVT-DELIVERY: online meeting fields apply only to ILT activities')
        if meeting == URL_TYPE:
            https_url(activity.get('virtualClassroomURL'))
            if any(activity.get(k) for k in ('providerType', 'providerInstructorAccountId')):
                raise ValueError('EVT-DELIVERY: supplied URL and provider account are mutually exclusive')
            mode = 'meeting_url'
        elif meeting == ACCOUNT_TYPE:
            if (activity.get('providerType') not in PROVIDERS
                    or not activity.get('providerInstructorAccountId') or not activity.get('instructors')):
                raise ValueError('EVT-DELIVERY: select a Teams/Zoom instructor account; other providers need a template/behavior contract')
            # Generated URLs on persisted provider activities are preserved;
            # the provider create adapter independently rejects supplied URLs.
            if activity.get('virtualClassroomURL'):
                https_url(activity['virtualClassroomURL'])
            mode = 'provider_account'
        else:
            raise ValueError('EVT-DELIVERY: unsupported online meeting type')
        if activity.get('enableBreakoutRooms') == 'Y' and (
                meeting != ACCOUNT_TYPE or activity.get('providerType') != 'ORA_MSTEAMS'):
            raise ValueError('EVT-DELIVERY: breakout rooms require a Microsoft Teams instructor account')
        rows.append({'activity_index': index, 'mode': mode,
                     'delivery': 'mixed' if classroom else 'virtual', 'meeting_type': meeting})
    if not rows:
        raise ValueError('EVT-DELIVERY: at least one activity is required')
    if intent is not None:
        expected = [{'activity_index': row['activity_index'], 'delivery': row['delivery']} for row in rows]
        if intent != expected:
            raise ValueError('EVT-DELIVERY: activity resources differ from the explicit delivery choices')
    return rows


def prepare_url(request, activity_index, url, reads):
    from event_live_values import enabled_code
    result = deepcopy(request)
    if result.get('operation') != 'create':
        raise ValueError('EVT-DELIVERY: existing meeting changes require their own update contract')
    rows = result['inputs']['event']['activities']
    if type(activity_index) is not int or not 0 <= activity_index < len(rows):
        raise ValueError('EVT-DELIVERY: select one activity')
    values = {'onlineMeetingType': enabled_code(reads, 'ORA_WLF_ONLINE_MEETING_TYPE', URL_TYPE),
              'virtualClassroomURL': https_url(url)}
    row = rows[activity_index]
    if (any(k in row and row[k] != v for k, v in values.items())
            or any(row.get(k) for k in ('providerType', 'providerInstructorAccountId'))):
        raise ValueError('EVT-DELIVERY: conflicting meeting selection; preserve it for correction')
    row.update(values)
    return result


def advanced_profile(reads):
    # Declared Apps Common profileValues read; this is current-session evidence,
    # never an assertion that another user's effective value or Site is Y.
    from community_create_resolver import VERSION
    rows = reads.pages('/fscmRestApi/resources/' + VERSION + '/profileValues',
                       {'q': "ProfileOptionName='" + ADVANCED_PROFILE + "'"})
    if len(rows) != 1 or rows[0].get('ProfileOptionName') != ADVANCED_PROFILE:
        raise ValueError('EVT-DELIVERY: exact effective advanced meeting profile is unavailable')
    return {'code': ADVANCED_PROFILE, 'effective': rows[0].get('ProfileOptionValue'),
            'source': 'apps-common.profileValues', 'scope': 'current_session'}


def collect(request, envelope, reads, schema, describe):
    if not validate_envelope(request, envelope) or request.get('operation') not in ('create', 'activate'):
        raise ValueError('EVT-DELIVERY: fresh create/activation evidence required; meeting updates are separate')
    event = request['inputs']['event']
    planned = plan(event, request.get('delivery_intent'))
    child = resource(describe, 'learningEvents')['children']['activities']
    meta = attributes(child)
    columns = list(schema.sections_by_discriminator['activities'].attribute_names)
    from event_live_values import enabled_code
    for code in {a.get('onlineMeetingType') for a in event['activities']} - {None}:
        if enabled_code(reads, 'ORA_WLF_ONLINE_MEETING_TYPE', code) != code:
            raise ValueError('EVT-DELIVERY: meeting lookup changed')
    for activity in event['activities']:
        for field in FIELDS & activity.keys():
            attr = meta.get(field, {})
            if (columns.count(field) != 1 or attr.get('updatable') is not True
                    or attr.get('allowChanges') not in ('always', 'inCreate')):
                raise ValueError('EVT-DELIVERY: unregistered or nonwritable delivery field: ' + field)
            limit = attr.get('maxLength')
            if limit is not None and len(activity[field]) > int(limit):
                raise ValueError('EVT-DELIVERY: delivery value exceeds target length: ' + field)
    advanced = None
    if any(a.get('enableBreakoutRooms') == 'Y' for a in event['activities']):
        advanced = advanced_profile(reads)
        if advanced.get('effective') != 'Y':
            raise ValueError('EVT-DELIVERY: breakout rooms require verified effective advanced meeting options; use the profile owner to resolve')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'plan': planned, 'advanced_meeting_profile': advanced,
            'operation': request['operation'], 'mapping_qualified': True}


def require_execution(request, facts, now=None):
    if not applies(request):
        return
    fact = facts.get('event_delivery', {})
    if (request.get('operation') not in ('create', 'activate')
            or not validate_envelope(request, fact, now) or fact.get('source') != SOURCE
            or fact.get('operation') != request.get('operation')
            or fact.get('mapping_qualified') is not True
            or fact.get('plan') != plan(request['inputs']['event'], request.get('delivery_intent'))):
        raise ValueError('EVT-DELIVERY: fresh exact delivery qualification required')
    if any(a.get('enableBreakoutRooms') == 'Y' for a in request['inputs']['event']['activities']):
        profile = fact.get('advanced_meeting_profile') or {}
        if profile.get('code') != ADVANCED_PROFILE or profile.get('effective') != 'Y':
            raise ValueError('EVT-DELIVERY: current advanced meeting profile evidence required')
