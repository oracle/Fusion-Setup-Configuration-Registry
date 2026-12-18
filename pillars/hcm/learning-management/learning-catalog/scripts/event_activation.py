"""Read-only Draft-to-Active evidence. Execution belongs to Core Data Loader."""
from copy import deepcopy
from catalog_access import validate_envelope
from community_create_resolver import VERSION, attributes, resource, resolve_lookup
from event_live_values import enabled_code
from event_owner_reads import ROOT, read_event, activity_link

SOURCE = 'event_activation.collect'


def saved_definition(parent, activities, *, provider_managed):
    """One canonical preserved graph for preparation and independent validation."""
    from event_activity_policies import FIELDS as policy_fields
    from event_provider_contract import FIELDS as provider_fields
    fields = ('learningItemNumber', 'learningItemTitle', 'learningItemType', 'learningItemStatus',
              'learningItemVisibility', 'learningItemCatalogProfileNumber', 'eventCapacityEnabled',
              'eventCapacityMinimum', 'eventCapacityMaximum', 'eventWaitlistEnabled', 'eventWaitlistMaximum',
              'eventWaitlistMaximumEnabled', 'eventClassroomNumber', 'eventTrainingSupplierNumber',
              'eventWaitlistRule', 'eventWaitlistCutoffDays', 'eventWaitlistSeatAcceptanceEnabled')
    child_fields = ('title', 'activityType', 'startDate', 'endDate', 'timezone', 'classrooms',
                    'instructors', 'onlineMeetingType', 'virtualClassroomURL') + tuple(sorted(policy_fields))
    if provider_managed:
        child_fields += tuple(sorted(provider_fields))
    definition = {k: str(parent[k]) for k in fields if parent.get(k) is not None}
    definition['activities'] = [{k: str(row[k]) for k in child_fields if row.get(k) is not None}
                                for row in activities]
    return definition


def prepare_request(context, reads, event_number):
    """Derive a status-only proposal; never amend a submitted creation request."""
    from event_runtime import require_timezones
    from event_readback import verify
    from event_provider_contract import applies as provider_applies
    from event_activity_contract import graph
    if context.get('task') != 'manage-events' or context.get('operation') not in ('create', 'activate'):
        raise ValueError('EVT-ACTIVATE: approved Event definition required')
    require_timezones(context)
    if any(context.get(k) != getattr(reads, k) for k in ('host', 'environment', 'runbook_ref')):
        raise ValueError('EVT-ACTIVATE: target or Run Book differs')
    if verify(reads, context, event_number, expected_status='ORA_DRAFT')['status'] != 'verified':
        raise ValueError('EVT-ACTIVATE: saved Draft must match the approved definition')
    parent, activities = read_event(reads, event_number)
    if parent.get('learningItemStatus') != 'ORA_DRAFT' or not parent.get('learningItemId'):
        raise ValueError('EVT-ACTIVATE: exact persisted Draft required')
    definition = saved_definition(parent, activities, provider_managed=provider_applies(context))
    result = deepcopy(context)
    result.update(operation='activate', object_key=event_number, object_id=str(parent['learningItemId']),
                  cap_number=parent['learningItemCatalogProfileNumber'], inputs={'event': definition},
                  scope={'new_children': False, 'other_references': False,
                         'unified_listing': context.get('scope', {}).get('unified_listing', False),
                         'private_audience': parent.get('learningItemVisibility') == 'PRIVATE'})
    if context['operation'] == 'create':
        result['row_id'] = context['row_id'] + '-activation'
    for key in ('cap_intent', 'cap_name', 'phase', 'artifact_sha256', 'preflight_envelope',
                'approval', 'execution_authorization', 'previewId'):
        result.pop(key, None)
    graph(result)  # Unsupported fields and schedule rules still apply.
    return result


def collect(request, envelope, reads, *, now=None):
    if request.get('operation') != 'activate' or not request.get('object_key'):
        raise ValueError('EVT-ACTIVATE: exact existing Event number required')
    parent, activities = read_event(reads, request['object_key'])
    from event_extra_settings import notification_intent
    notification_intent(request.get('notifications_intent'))
    if request.get('materials_intent'):
        from event_related_materials import require_verified as require_materials
        require_materials(reads, request, request['object_key'], request['materials_intent'], request.get('material_receipts', []))
    if request.get('media_intent'):
        from event_media import require_verified
        require_verified(reads, request, request['object_key'], request['media_intent'], request.get('media_receipts', []))
    if (str(parent.get('learningItemId')) != str(request.get('object_id'))
            or parent.get('learningItemType') not in ('ORA_IN_PERSON', 'ORA_WEBINAR')
            or parent.get('learningItemStatus') != 'ORA_DRAFT'
            or parent.get('learningItemVisibility') not in ('PUBLIC','PRIVATE')
            or not activities):
        raise ValueError('EVT-ACTIVATE: In-person or Webinar Draft with persisted activities required')
    private_fact=None
    if parent.get('learningItemVisibility')=='PRIVATE':
        import event_audience
        private_fact=event_audience.collect(request,envelope,reads,now)
        if event_audience.assess(request,private_fact,now)['status']!='satisfied':
            raise ValueError('EVT-ACTIVATE: exact complete current Private audience required')
    desc = resource(reads.get(ROOT + '/describe'), 'learningEvents')
    from event_provider_contract import applies as provider_applies, collect as collect_provider, FIELDS as provider_fields
    provider_fact = None
    if provider_applies(request):
        schema, _ = reads.loader()
        provider_fact = collect_provider(request, envelope, reads, schema, {'Resources': {'learningEvents': desc}})
    status = attributes(desc).get('learningItemStatus', {})
    if status.get('updatable') is not True or status.get('allowChanges') != 'always':
        raise ValueError('EVT-ACTIVATE: current status-update contract unavailable')
    active = enabled_code(reads, 'ORA_WLF_ELEARNING_STATUS', 'ORA_ACTIVE')
    # Validate the exact persisted graph; resources are evaluated separately by their owner.
    from event_activity_contract import graph
    definition = saved_definition(parent, activities, provider_managed=bool(provider_fact))
    graph({**request, 'inputs': {'event': definition}})
    expected = request.get('inputs', {}).get('event')
    if expected != definition:
        raise ValueError('EVT-ACTIVATE: retained definition must match the current persisted graph')
    if parent.get('learningItemCatalogProfileNumber') != request.get('cap_number'):
        raise ValueError('EVT-ACTIVATE: preserve the current CAP')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': 'learning-catalog.manage-events', 'source': SOURCE,
            'parent': deepcopy(parent), 'activities': deepcopy(activities), 'definition': definition,
            'active_code': active, 'status_writable': deepcopy(status), 'private_audience':private_fact,
            'event_provider': provider_fact}


def assess(request, snapshot, now=None):
    if (request.get('operation') != 'activate' or not validate_envelope(request, snapshot, now)
            or snapshot.get('source') != SOURCE
            or snapshot.get('provider') != 'learning-catalog.manage-events'):
        return {'status': 'unverified', 'reason': 'Collect current Event activation evidence'}
    parent = snapshot.get('parent', {})
    from event_provider_contract import require_execution
    try:
        require_execution(request, {'event_provider': snapshot.get('event_provider')}, now)
    except ValueError as exc:
        return {'status': 'unverified', 'reason': str(exc)}
    if (parent.get('learningItemNumber') != request.get('object_key')
            or str(parent.get('learningItemId')) != str(request.get('object_id'))
            or parent.get('learningItemStatus') != 'ORA_DRAFT'
            or parent.get('learningItemType') not in ('ORA_IN_PERSON', 'ORA_WEBINAR')
            or parent.get('learningItemVisibility') not in ('PUBLIC','PRIVATE')
            or parent.get('learningItemCatalogProfileNumber') != request.get('cap_number')
            or not snapshot.get('activities') or snapshot.get('active_code') != 'ORA_ACTIVE'
            or snapshot.get('status_writable', {}).get('updatable') is not True
            or snapshot.get('status_writable', {}).get('allowChanges') != 'always'
            or snapshot.get('definition') != request.get('inputs', {}).get('event')):
        return {'status': 'unverified', 'reason': 'Activation target, values or persisted graph differ'}
    if parent.get('learningItemVisibility')=='PRIVATE':
        import event_audience
        private=snapshot.get('private_audience',{})
        if (event_audience.assess(request,private,now)['status']!='satisfied'
                or private.get('audience_readback',{}).get('status')!='verified'):
            return {'status':'unverified','reason':'Current exact Private audience evidence required'}
    return {'status': 'satisfied', 'reason': 'Current Draft, applicable audience and supported status update verified; resources remain separate'}


def require_loader_controls(headers):
    """Date-effective PATCH must use Core's registered transport header."""
    if list(headers).count('effectiveOf') != 1:
        raise ValueError('EVT-DATE-MAPPING: activation requires one registered effectiveOf header; correct and publish the learningEvents date-effective loader mapping before another load')


def payload(request, snapshot):
    return {'learningItemNumber': request['object_key'], 'learningItemStatus': snapshot['active_code'],
            'RestAction': 'PATCH', 'effectiveOf': 'RangeMode=UPDATE'}


def revalidate(reads, request, evidence, snapshot, *, now=None):
    """Refuse changed Draft identity, visibility, activities, CAP or private audience."""
    if assess(request,snapshot,now)['status']!='satisfied':
        raise ValueError('EVT-ACTIVATE: current activation observation required')
    current=collect(request,evidence,reads,now=now)
    clean=lambda row:{k:v for k,v in row.items() if k not in ('links','@context')}
    canonical=lambda rows:sorted((clean(row) for row in rows),key=lambda row:str(row.get('activityNumber')))
    private_current=current.get('private_audience') or {}
    private_before=snapshot.get('private_audience') or {}
    if (clean(current['parent'])!=clean(snapshot['parent'])
            or canonical(current['activities'])!=canonical(snapshot['activities'])
            or current['active_code']!=snapshot['active_code']
            or current['status_writable']!=snapshot['status_writable']
            or any(private_current.get(key)!=private_before.get(key) for key in ('rows','metadata'))):
        raise ValueError('EVT-ACTIVATE: parent, activities, audience or activation contract changed; refresh approval')
    return current
