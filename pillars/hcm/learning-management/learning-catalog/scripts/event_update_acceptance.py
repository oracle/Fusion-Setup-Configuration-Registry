"""Concrete synthetic acceptance proposals. No event creation or mutation here."""
from copy import deepcopy
from datetime import datetime, timedelta
from uuid import uuid4
import re

from catalog_access import fingerprint
from community_create_resolver import resource
from event_detail_references import BINDINGS, qualify
from event_update_fields import LOOKUPS, lookup_choices, collect as qualify_values
from event_definition import require


def discover(root, registered, reads):
    references = qualify(registered, root, reads)
    available = {field: deepcopy(references.get(label, {}).get('choices', [])) for label, field in BINDINGS.items()}
    for field in sorted(LOOKUPS):
        available[field] = lookup_choices(root, reads, field)['choices']
    available['learningItemExpectedEffortInSeconds'] = [{'code': '1800', 'name': '30 minutes'}]
    return available


def prepare(context, reads, schema, describe, *, start, timezone='Asia/Kolkata', available=None,
            run_id=None, classroom_number=None):
    require(context.get('task') == 'manage-events' and context.get('environment') == reads.environment
            and context.get('host', '').rstrip('/') == reads.host.rstrip('/')
            and context.get('runbook_ref') == reads.runbook_ref, 'Acceptance target/Run Book changed')
    instant = datetime.fromisoformat(start)
    require(instant.tzinfo is not None and instant.second == 0, 'Explicit minute-aligned fixture schedule required')
    run_id = run_id or uuid4().hex[:12]
    require(run_id.isascii() and run_id.isalnum() and 1 <= len(run_id) <= 32, 'Safe unique fixture run ID required')
    root = resource(describe, 'learningEvents')
    headers = schema.sections_by_discriminator['learningEvents'].attribute_names
    available = discover(root, headers, reads) if available is None else deepcopy(available)
    preferences = {'learningItemPublisher': 'ORA_PROVIDER', 'learningItemSupportedLanguages': 'en'}
    values, missing = {}, []
    for field in sorted(set(BINDINGS.values()) | LOOKUPS | {'learningItemExpectedEffortInSeconds'}):
        choices = available.get(field, [])
        require(isinstance(choices, list) and all(isinstance(c, dict) and isinstance(c.get('code'), str)
                and c['code'].strip() for c in choices), 'Malformed fixture choices: ' + field)
        require(len({c['code'] for c in choices}) == len(choices), 'Duplicate fixture choices: ' + field)
        if not choices:
            missing.append(field)
            continue
        preferred = [c for c in choices if c['code'] == preferences.get(field)]
        values[field] = (preferred or sorted(choices, key=lambda c: c['code']))[0]['code']
    # Even injected choice lists are re-qualified through current owner reads.
    if not missing:
        qualify_values(values, root, headers, reads)
    event = {'learningItemTitle': 'FSCR Events Update QA ' + run_id,
             'learningItemType': 'ORA_IN_PERSON', 'learningItemStatus': 'ORA_DRAFT',
             'learningItemVisibility': 'PUBLIC', 'learningItemCatalogProfileNumber': context['cap_number'],
             'activities': [{'title': 'QA Act ' + str(i + 1), 'activityType': 'ORA_ILT_ACTIVITY',
                 'startDate': (instant + timedelta(hours=i)).isoformat(timespec='seconds'),
                 'endDate': (instant + timedelta(hours=i, minutes=30)).isoformat(timespec='seconds'),
                 'timezone': timezone, 'completionType': 'ORA_REQUIRED'} for i in range(2)]}
    if classroom_number is not None:
        require(isinstance(classroom_number, str) and re.fullmatch('[A-Za-z0-9]+', classroom_number),
                'Exact classroom number required for fixture delivery')
        for activity in event['activities']:
            activity['classrooms'] = classroom_number
        from event_delivery import plan
        plan(event)  # A resource-free in-person graph is not acceptance-ready.
    request = {k: deepcopy(context[k]) for k in ('environment', 'host', 'principal', 'task', 'runbook_ref', 'cap_number')}
    if 'cap_intent' in context:
        # Preserve the caller's explicit selection; a profile number alone does
        # not establish default intent or custom-profile usability.
        request['cap_intent'] = deepcopy(context['cap_intent'])
    request.update(operation='create', row_id='event-update-qa-' + run_id,
        scope={'new_children': True, 'other_references': False, 'private_audience': False, 'unified_listing': False},
        inputs={'event': event, 'loader_keys': {'EventImportKey': 'EVTQA' + run_id,
                'EventActivityImportKeys': ['ACTQA' + str(i + 1) + run_id for i in range(2)]}})
    from event_activity_contract import graph
    graph(request)
    result = {'contract': 'event-update-acceptance-manifest-v1', 'run_id': run_id,
        'binding': {k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref')},
        'protected_event_numbers': ['OLC579085'], 'creation_request': request,
        'creation_status': ('needs validation and exact Core approval' if classroom_number else
                            'blocked: in-person activities need a classroom before preflight'),
        'delivery_ready': classroom_number is not None,
        'field_patch': {'values': values, 'missing_choices': missing,
                        'status': 'needs fixture identity and fresh validation' if not missing else 'missing owner choices'},
        'cases': [{'id': field, 'operation': 'parent_patch', 'set_value': values.get(field),
                   'status': 'needs generated fixture identity and changed baseline' if field in values else 'needs current owner choices',
                   'acceptance': 'Require a changed baseline value and exact readback; same-value Set is not mutation acceptance'}
                  for field in sorted(set(BINDINGS.values()) | LOOKUPS | {'learningItemExpectedEffortInSeconds'})],
        'later_cases': ['activity edit/add/remove', 'combined parent/activity', 'field-specific Clear',
                        'Private/Active scope', 'audience/media/material maintenance', 'DFF/translation/feedback',
                        'lifecycle/duplicate/concurrency'],
        'vilt': {'order': 'Supplied meeting URL before provider-managed', 'meeting_url': None,
                 'status': 'requires a supplied URL and qualified transport',
                 'provider_managed': 'Controlled account and disclosed meetings/invitations require separate exact approval'},
        'effects': 'Create one Public in-person Draft with two synthetic activities only after Core approval. '
                   + ('Both activities reference classroom ' + classroom_number +
                      '; Fusion may reserve its scheduled windows. Recheck availability before submission. '
                      if classroom_number else 'No classroom selected; creation is blocked. ') +
                   'No instructors, audience grants, enrollment, activation or provider meeting requested.',
        'write_authorized': False}
    result['manifest_sha256'] = fingerprint(result)
    return result
