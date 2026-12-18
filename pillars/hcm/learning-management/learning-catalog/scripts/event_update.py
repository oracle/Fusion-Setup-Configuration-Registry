"""Owner-read, omission-preserving Event updates through Core's live session.

Describe writability is necessary, not sufficient: fields without a business
validator/owner remain blocked. This module never performs a mutation.
"""
from copy import deepcopy
from datetime import datetime

from catalog_access import validate_envelope
from community_create_resolver import attributes, resource
from event_activation import ROOT, read_event, require_loader_controls
from event_update_fields import FIELDS as EXTRA_FIELDS

SOURCE = 'event_update.collect'
from event_update_contract import TEXT, FLAGS, NUMBERS, DATES, FIELDS, changes
from event_definition import DEFINITION, ACTIVITY, definition, require


def validate_values(parent, delta, metadata):
    proposed = {**parent, **delta}
    warnings = []
    for name, value in delta.items():
        field = metadata.get(name, {})
        require(field.get('updatable') is True and field.get('allowChanges') == 'always',
                'Field is not currently updateable: ' + name)
        if name in TEXT:
            # Describe serializes lengths as decimal strings on previously observed target. Do not
            # silently discard a present constraint, or mistake numeric precision
            # for a character limit when maxLength is supplied.
            limit = field.get('maxLength')
            if limit is None:
                limit = field.get('precision')
            if limit is not None:
                require(type(limit) is int or (isinstance(limit, str)
                        and limit.isascii() and limit.isdecimal()),
                        'Invalid target length metadata: ' + name)
                limit = int(limit)
                require(limit > 0, 'Invalid target length metadata: ' + name)
            # The verified Summary intake/UI limit also applies to updates when
            # REST Describe omits it; stricter target limits take precedence.
            if name == 'learningItemShortDescription':
                limit = min(limit, 255) if limit is not None else 255
            if limit is not None:
                require(len(value) <= limit, 'Field exceeds target length: ' + name)
    if proposed.get('eventCapacityEnabled') == 'Y':
        try:
            minimum, maximum = int(proposed.get('eventCapacityMinimum') or 0), int(proposed['eventCapacityMaximum'])
            require(0 <= minimum <= maximum and maximum > 0, 'Invalid capacity range')
        except (ValueError, TypeError, KeyError):
            raise ValueError('EVT-UPDATE: Enabled capacity requires a valid minimum and maximum')
    if proposed.get('eventWaitlistMaximumEnabled') == 'Y':
        require(proposed.get('eventWaitlistEnabled') == 'Y', 'A waitlist limit requires waitlisting')
        try:
            require(int(proposed['eventWaitlistMaximum']) >= 0, 'Invalid waitlist limit')
        except (ValueError, TypeError, KeyError):
            raise ValueError('EVT-UPDATE: Enabled waitlist limit needs a nonnegative maximum')
    if proposed.get('eventWaitlistMaximum') is not None:
        try:
            maximum = int(proposed['eventWaitlistMaximum'])
            require(maximum >= 0, 'Invalid waitlist maximum')
            require(maximum == 0 or (proposed.get('eventWaitlistEnabled') == 'Y'
                    and proposed.get('eventWaitlistMaximumEnabled') == 'Y'),
                    'Positive waitlist maximum requires waitlisting and its limit enabled')
        except (ValueError, TypeError):
            raise ValueError('EVT-UPDATE: Reconcile waitlist maximum and enabled switches')
    parsed = {}
    for field in DATES:
        if proposed.get(field) is not None:
            try:
                parsed[field] = datetime.fromisoformat(str(proposed[field]).replace('Z', '+00:00'))
                require(parsed[field].tzinfo is not None, 'Date requires an explicit offset: ' + field)
            except (ValueError, TypeError):
                raise ValueError('EVT-UPDATE: Invalid offset date: ' + field)
    for prefix in ('learningItemPublish', 'learningItemEnrollment', 'learningItemFeature'):
        start, end = prefix+'StartDate', prefix+'EndDate'
        require(start not in parsed or end not in parsed or parsed[start] <= parsed[end],
                'Date window ends before it starts: ' + prefix)
    enrollment = parsed.get('learningItemEnrollmentStartDate')
    visibility = parsed.get('learningItemPublishStartDate')
    if enrollment and visibility and enrollment < visibility:
        warnings.append('Enrollment begins before catalog visibility; the earlier interval requires a direct link.')
    enrollment = parsed.get('learningItemEnrollmentEndDate')
    visibility = parsed.get('learningItemPublishEndDate')
    if visibility and (enrollment is None or enrollment > visibility):
        warnings.append('Enrollment extends beyond catalog visibility; that interval requires a direct link.')
    return proposed, warnings


def collect(request, envelope, reads, schema, describe):
    if request.get('phase')=='activities':
        from event_activity_update import collect as collect_activities
        return collect_activities(request,envelope,reads,schema,describe)
    require(request.get('operation') == 'update' and request.get('object_key') and request.get('object_id'),
            'Exact existing Event number and ID required')
    delta = changes(request)
    parent, children = read_event(reads, request['object_key'])
    require(str(parent.get('learningItemId')) == str(request['object_id']), 'Event identity changed')
    require(parent.get('learningItemStatus') == 'ORA_DRAFT',
            'Active/lifecycle updates require independent enrollment and notification impact evidence')
    require(parent.get('learningItemVisibility') == 'PUBLIC' and parent.get('learningItemType') == 'ORA_IN_PERSON',
            'Private or other delivery modes require their independent owners')
    require(parent.get('learningItemCatalogProfileNumber') == request.get('cap_number'), 'CAP must be preserved')
    headers = list(schema.sections_by_discriminator['learningEvents'].attribute_names)
    require_loader_controls(headers)
    require(set(delta) | {'learningItemNumber', 'RestAction', 'effectiveOf'} <= set(headers),
            'Update fields or controls are not registered')
    component = schema.components.get('learningEvents', {})
    require(component.get('SupportedActionsCode') in ('MERGE', 'MERGE_DELETE'),
            'Current registration must permit MERGE updates')
    keys = [a for a in schema.attributes.get('learningEvents', []) if a.get('AttributeName') == 'learningItemNumber']
    require(len(keys) == 1 and keys[0].get('AttributeType') == 'ORA_SURROGATE_KEY'
            and keys[0].get('AttributeMapKeyReferenceType') == 'LOCAL', 'Verified existing parent key required')
    desc = resource(describe, 'learningEvents')
    require(any(a.get('method') == 'PATCH' for a in desc.get('item', {}).get('actions', [])),
            'Current parent PATCH contract required')
    proposed, warnings = validate_values(parent, delta, attributes(desc))
    from event_update_fields import collect as qualify_extra
    extra_contract = qualify_extra(delta, desc, headers, reads)
    import event_dates
    date_contract = event_dates.collect(parent, delta, attributes(desc), headers, reads) if event_dates.applies(delta) else None
    from event_capacity_waitlist import validate as validate_policies
    # Persisted nullable defaults are not explicit user values or clear commands.
    # Keep the complete before/after snapshot; validate only configured values.
    validate_policies({key:(str(value) if key in NUMBERS and type(value) is int else value)
                       for key,value in proposed.items() if value is not None}, reads)
    require(request['inputs'].get('event') == definition(parent, children, delta),
            'Proposed graph differs from fresh persisted state plus explicit changes')
    from event_update_plan import build
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'parent': deepcopy(parent), 'activities': deepcopy(children),
            'changes': delta, 'proposed_parent': proposed, 'warnings': warnings, 'date_contract': date_contract,
            'writable': sorted(delta), 'definition': definition(parent, children, delta),
            'extra_contract': extra_contract, 'update_plan': build(parent, children, delta)}


def assess(request, snapshot, now=None):
    if request.get('phase')=='activities':
        from event_activity_update import assess as assess_activities
        return assess_activities(request,snapshot,now)
    try:
        require(validate_envelope(request, snapshot, now) and snapshot.get('source') == SOURCE,
                'Fresh owner update observation required')
        require(request.get('operation') == 'update' and snapshot['changes'] == changes(request)
                and snapshot['definition'] == request['inputs']['event'], 'Update intent changed')
        require(snapshot['parent'].get('learningItemNumber') == request['object_key']
                and str(snapshot['parent'].get('learningItemId')) == str(request['object_id']), 'Wrong update identity')
        require(snapshot['parent'].get('learningItemStatus') == 'ORA_DRAFT'
                and snapshot['parent'].get('learningItemVisibility') == 'PUBLIC'
                and snapshot['parent'].get('learningItemCatalogProfileNumber') == request['cap_number'],
                'Update baseline eligibility changed')
        import event_dates
        require(event_dates.consistent(snapshot['parent'], snapshot['changes'], snapshot.get('date_contract')),
                'Qualified enrollment mode and date precision evidence required')
        require(snapshot['proposed_parent'] == {**snapshot['parent'], **snapshot['changes']}
                and snapshot['definition'] == definition(snapshot['parent'], snapshot['activities'], snapshot['changes'])
                and snapshot['writable'] == sorted(snapshot['changes']), 'Inconsistent update observation')
        require(snapshot.get('extra_contract', {}).get('values', {}) ==
                {k:v for k,v in snapshot['changes'].items() if k in EXTRA_FIELDS},
                'Additional field owner evidence differs from update intent')
        from event_update_plan import build
        require(snapshot.get('update_plan') == build(snapshot['parent'], snapshot['activities'], snapshot['changes']),
                'Update plan baseline or expected result changed')
        return {'status': 'satisfied', 'warnings': snapshot['warnings']}
    except (ValueError, KeyError, TypeError):
        return {'status': 'unverified', 'warnings': []}


def payload(request, snapshot):
    return {'learningItemNumber': request['object_key'], **snapshot['changes'],
            'RestAction': 'PATCH', 'effectiveOf': 'RangeMode=UPDATE'}


def revalidate(reads, request, snapshot, now=None):
    """Refresh the exact baseline immediately before submission; never rewrite it."""
    require(assess(request, snapshot, now)['status']=='satisfied', 'Fresh parent update observation required')
    parent, children = read_event(reads, request['object_key'])
    clean=lambda row:{k:v for k,v in row.items() if k not in ('links','@context')}
    canonical=lambda rows:sorted((clean(row) for row in rows),key=lambda row:str(row.get('activityNumber')))
    require(clean(parent)==clean(snapshot['parent']) and canonical(children)==canonical(snapshot['activities']),
            'Parent or activity changed after preview; refresh validation and approval')
    import event_dates
    if event_dates.applies(snapshot['changes']):
        event_dates.revalidate(reads, parent, snapshot['changes'], snapshot.get('date_contract'))
    if EXTRA_FIELDS & snapshot['changes'].keys():
        from event_update_fields import collect as qualify_extra
        schema, registration = reads.loader()
        describe = reads.get(ROOT + '/describe')
        desc = resource(describe, 'learningEvents')
        qualify_extra(snapshot['changes'], desc,
                      schema.sections_by_discriminator['learningEvents'].attribute_names, reads)
        # New fields are validators/intake support until captured-file and live
        # acceptance owners qualify this exact scope. JSON flags/old approvals
        # cannot opt into their execution. Existing PATCH fields are unaffected.
        from event_operation_qualification import target, require_execution
        from catalog_access import fingerprint
        context = target(request, schema, describe, registration=registration,
            scope={'changes': snapshot['changes'], 'baseline': fingerprint({
                'parent': clean(parent), 'activities': canonical(children)})})
        collector = getattr(reads, 'event_update_qualification', None)
        require(callable(collector),
                'Additional update fields require current captured-file and live acceptance qualification')
        observations = collector(deepcopy(context))
        require_execution('parent_patch', context, observations,
                          mode=request.get('update_execution_mode', 'normal'), now=now)


def derived_description_matches(reads, request, actual):
    """Qualify the owner-described plain-text projection; never ignore arbitrary drift."""
    from html.parser import HTMLParser
    delta = request.get('inputs', {}).get('changes', {})
    if ('learningItemLongDescription' not in delta
            or 'learningItemDescription' in delta or not isinstance(actual, str)):
        return False
    field = attributes(resource(reads.get(ROOT + '/describe'), 'learningEvents')).get(
        'learningItemDescription', {})
    if (field.get('updatable') is not False or field.get('allowChanges') != 'never'
            or field.get('annotations', {}).get('description') !=
            'Plain text version of the long description of the learning item.'):
        return False
    class Text(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.parts = []
        def handle_data(self, value):
            self.parts.append(value)
        def handle_starttag(self, tag, attrs):
            if tag in ('p', 'div', 'br', 'li'):
                self.parts.append(' ')
        def handle_endtag(self, tag):
            if tag in ('p', 'div', 'li'):
                self.parts.append(' ')
    parser = Text()
    parser.feed(delta['learningItemLongDescription'])
    parser.close()
    expected = ' '.join(''.join(parser.parts).split())
    return bool(expected) and ' '.join(actual.split()) == expected


def verify(reads, request, snapshot):
    """Compare every stable persisted scalar and every activity against baseline."""
    if request.get('phase')=='activities':
        from event_activity_update import verify as verify_activities
        return verify_activities(reads,request,snapshot)
    parent, children = read_event(reads, request['object_key'])
    problems = []
    volatile = {'learningItemLastModifiedDate', 'learningItemLastModifiedByDisplayName',
                'learningItemRatingAverage', 'learningItemRatingCount'}
    for field, value in snapshot['proposed_parent'].items():
        if field in volatile or isinstance(value, (dict, list)):
            continue
        actual = parent.get(field)
        equal = actual == value or actual is not None and value is not None and str(actual) == str(value)
        if field in DATES and actual and value:
            equal = datetime.fromisoformat(str(actual).replace('Z', '+00:00')) == datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        if not equal and field == 'learningItemDescription':
            equal = derived_description_matches(reads, request, actual)
        if not equal:
            problems.append(field + ' changed unexpectedly or did not persist')
    clean = lambda rows: sorted([{k: v for k, v in row.items() if k not in ('links', '@context')}
                                 for row in rows], key=lambda row: str(row.get('activityId')))
    if clean(children) != clean(snapshot['activities']):
        problems.append('Activity identifiers or details changed')
    return {'status': 'mismatched' if problems else 'verified', 'event_number': request['object_key'],
            'activity_count': len(children), 'problems': problems, 'automaticRetry': False}
