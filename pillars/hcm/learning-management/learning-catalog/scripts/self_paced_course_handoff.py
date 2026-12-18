"""Receipt-bound handoff to the Course owner; no association execution.

Keep Draft intent. Course additions accept eligible Draft or Active activities. Course
membership, selector, impact, capture and exact approval remain Course-owned.
"""
from copy import deepcopy
from catalog_access import assess_access, binding, fingerprint
from course_child_eligibility import number, item_id, identity
import course_child_eligibility as children
import course_parent_create as parent
import self_paced_state as state
from community_create_resolver import resource, attributes

SOURCE = 'self_paced_course_handoff.prepare'


def title_key(value):
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 or ord(c) == 127 for c in value):
        return ''
    return ' '.join(value.split()).casefold()


def course_intent(request):
    intent = request.get('relationships', {}).get('course')
    if (not isinstance(intent, dict) or not intent or set(intent) - {'number', 'title'}
            or any(not isinstance(v, str) or not v.strip() for v in intent.values())):
        raise ValueError('SPL-COURSE: supply a Course number, exact title, or both')
    if 'number' in intent:
        number(intent['number'])
    if 'title' in intent and not title_key(intent['title']):
        raise ValueError('SPL-COURSE: nonblank Course title without control characters required')
    return intent


def resolve_course(reads, intent, *, selection=None):
    """Resolve business intent without changing the accepted SPL request."""
    course_intent({'relationships': {'course': intent}})
    if intent.get('number'):
        course = children.resolve(reads, children.COURSES, intent['number'])
        if intent.get('title') and title_key(course.get('learningItemTitle')) != title_key(intent['title']):
            raise ValueError('SPL-COURSE: supplied number and title identify different Courses')
        if selection is not None and selection != course['learningItemNumber']:
            raise ValueError('SPL-COURSE: selection conflicts with supplied Course number')
        return course, None
    title = intent['title']
    if not title_key(title):
        raise ValueError('SPL-COURSE: nonblank Course title without control characters required')
    describe = reads.get(children.COURSES + '/describe')
    node = resource(describe, 'learningCourses')
    if not any(a.get('method') == 'GET' and not a.get('header')
               for a in node.get('collection', {}).get('actions', [])):
        raise ValueError('SPL-COURSE: Course collection read is unavailable')
    # Use the existing qualified exact query where expressible. Literal scans
    # handle punctuation without inventing query-language escaping rules.
    query_safe = not any(c in "'\\" or ord(c) < 32 or ord(c) == 127 for c in title)
    if attributes(node).get('learningItemTitle', {}).get('queryable') is True and query_safe:
        rows = state.page_items(state.pages(reads, children.COURSES, parent.title_query(title)))
        # The service may compare titles without case sensitivity. Qualify its
        # returned rows with the same whole-title rule used for literal scans.
        if any(title_key(r.get('learningItemTitle')) != title_key(title)
               or r.get('learningItemType') != 'ORA_COURSE' for r in rows):
            raise ValueError('SPL-COURSE: title query returned an unrelated title or wrong type')
    else:
        rows = []
    if not rows:
        all_rows = state.page_items(state.pages(reads, children.COURSES))
        rows = [r for r in all_rows if isinstance(r.get('learningItemTitle'), str) and title_key(r['learningItemTitle']) == title_key(title)
                and r.get('learningItemType') == 'ORA_COURSE']
    ids, numbers = [item_id(r.get('learningItemId')) for r in rows], [number(r.get('learningItemNumber')) for r in rows]
    if len(set(ids)) != len(ids) or len(set(numbers)) != len(numbers):
        raise ValueError('SPL-COURSE: repeated Course identities require reconciliation')
    # Independently re-read every exact candidate before presenting its status.
    courses = [children.resolve(reads, children.COURSES, n) for n in numbers]
    for candidate, course in zip(rows, courses):
        if (item_id(course.get('learningItemId')) != item_id(candidate['learningItemId'])
                or course.get('learningItemTitle') != candidate['learningItemTitle'] or course.get('learningItemType') != 'ORA_COURSE'):
            raise ValueError('SPL-COURSE: Course identity changed after title search')
    choices = [{'value': c['learningItemNumber'], 'label': c['learningItemTitle'] + ' (' + c['learningItemNumber'] + ')',
                'status': {'ORA_DRAFT': 'Draft', 'ORA_ACTIVE': 'Active'}.get(c.get('learningItemStatus'), 'Unavailable')}
               for c in courses]
    if selection is not None:
        matches = [c for c in courses if c['learningItemNumber'] == number(selection)]
        if len(matches) != 1:
            raise ValueError('SPL-COURSE: selected Course no longer matches the exact title')
        return matches[0], None
    if len(courses) == 1:
        return courses[0], None
    return None, {'status': 'course_selection_required' if courses else 'course_not_found',
        'prompt': ('Which Course should contain this learning item?' if courses else
                   'No Course matches this exact title. Supply a corrected title or Course number.'),
        'choices': choices}


def course_request(request, verified_parent, course):
    intent = course_intent(request)
    number(course.get('learningItemNumber'))
    if (intent.get('number') and course.get('learningItemNumber') != intent['number']
            or course.get('learningItemType') != 'ORA_COURSE'
            or intent.get('title') and title_key(course.get('learningItemTitle')) != title_key(intent['title'])
            or course.get('learningItemStatus') not in ('ORA_DRAFT', 'ORA_ACTIVE')):
        raise ValueError('SPL-COURSE: Course identity, title or state differs from the requested target')
    spl = identity(verified_parent)
    return {**{k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref')},
        'task': 'manage-courses', 'operation': 'update', 'execution_route': 'data_loader',
        'row_id': 'spl-course-' + fingerprint({'spl': spl, 'course': intent if intent.get('number') else
            {**intent, 'number': course['learningItemNumber']}})[:24],
        'object_key': course['learningItemNumber'], 'object_id': item_id(course.get('learningItemId')),
        'cap_number': number(course.get('learningItemCatalogProfileNumber')),
        'inputs': {'learningItemNumber': course['learningItemNumber'],
            'activities': [{'kind': 'self_paced', 'intent': 'add', 'activityNumber': spl['learningItemNumber']}]},
        'scope': {'new_children': True, 'cap_reference': True}}


def prepare(member, submission, load, observed, processing, project, *, now=None,
            reader_factory=None, identity_reader=None, collector=None, selection=None, qualified_effects=None):
    from catalog_foundations import FoundationReads, collect
    from catalog_identity import collect as collect_identity
    from catalog_preflight import assess
    import course_child_eligibility as children
    import course_field_update as course_fields
    import self_paced_readback as readback
    request = member['request']
    report = readback.assess(request, member['evidence']['foundations'], submission, load, observed, processing, now, qualified_effects=qualified_effects)
    if report['outcome'] != 'VERIFIED':
        raise ValueError('SPL-COURSE: independently verify the accepted SPL receipt before association')
    intent = course_intent(request)
    reader_factory, identity_reader, collector = reader_factory or FoundationReads, identity_reader or collect_identity, collector or collect
    selected = {**{k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref')},
                'task': 'manage-courses', 'operation': 'read', 'inputs': {}}
    selected, auth = identity_reader(selected)
    if assess_access(selected, auth, now)['status'] != 'satisfied':
        raise ValueError('SPL-COURSE: Course-owner read access required')
    reads = reader_factory(project, 'manage-courses')
    if any(str(getattr(reads,k)) != request[k] for k in ('environment','host','runbook_ref')):
        raise ValueError('SPL-COURSE: Course owner selected a different environment')
    course, unresolved = resolve_course(reads, intent, selection=selection)
    result = {'source': SOURCE, 'source_binding': binding(request),
        'spl_receipt_fingerprint': fingerprint(submission['receipt']), 'spl_verification_fingerprint': fingerprint(report),
        'intent': deepcopy(intent), 'execution_permission': 'none; exact Course owner preview required'}
    if unresolved:
        return {**result, **unresolved}
    result['resolved_course'] = {k: deepcopy(course.get(k)) for k in
        ('learningItemNumber', 'learningItemId', 'learningItemTitle', 'learningItemStatus')}
    owner_request = course_request(request, observed['parent'], course)
    activities = course_fields.page_items(course_fields.pages(reads, course_fields.child_href(course, 'activities')))
    matches = [r for r in activities if r.get('activityNumber') == observed['parent']['learningItemNumber']]
    if len(matches) > 1:
        raise ValueError('SPL-COURSE: duplicate associations require reconciliation')
    result['course_request'] = owner_request
    if matches:
        children.validate_session_membership_identity(matches[0], observed['parent'], 'self_paced')
        return {**result, 'status': 'completed', 'existing_association': deepcopy(matches[0])}
    resolved, evidence = collector(owner_request, project)
    return {**result, 'course_request': resolved, 'course_evidence': evidence,
        'preflight': assess(resolved, evidence, stage='early', now=now), 'status': 'course_workflow_required',
        'next_action': 'Continue manage-courses with its task context, association mapping, exact child capture and approval; retain this SPL receipt.'}
