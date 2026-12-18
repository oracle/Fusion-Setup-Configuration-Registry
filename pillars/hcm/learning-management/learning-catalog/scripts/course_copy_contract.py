"""Course Copy action contract. Pure checks; no transport or approval authority."""
from copy import deepcopy
import json
import re
from urllib.parse import urlsplit

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import resource
import course_child_eligibility as items

ROOT = 'learningCourses'
PATH = items.COURSES
ACTION = PATH + '/action/copy'
PROVIDER = 'learning-catalog.manage-courses'
SOURCE = 'course_copy_workflow.collect_observation'
CONTRACT = 'course-copy.v1'
PARAMETERS = ('learningItemNumber', 'learningItemTitle', 'learningItemCatalogProfileNumber')
MIME = 'application/vnd.oracle.adf.action+json'
# Reviewed persistent business attributes plus explicit create parameters. Exclude
# generated identity, audit fields, internal keys and regenerated binary URLs.
COPIED_FIELDS = (
    'learningItemType', 'learningItemFormat', 'learningItemVisibility',
    'learningItemShortDescription', 'learningItemLongDescription',
    'learningItemSupportedLanguages', 'learningItemMinimumEffortInSeconds',
    'learningItemMaximumEffortInSeconds', 'learningItemExpectedEffortInSeconds',
    'learningItemCurrency', 'learningItemMinimumPrice', 'learningItemMaximumPrice',
    'learningItemPublishStartDate', 'learningItemPublishEndDate',
    'learningItemLearningLevel', 'learningItemConversationOverride',
    'learningItemCommunityOverridesVisibility', 'learningItemLearningPathOverridesVisibility',
    'learningItemAuthorType', 'learningItemAuthorPersonNumber',
    'learningItemCoordPersonNumber', 'learningItemInstructorType',
    'learningItemInstructorPersonNumber', 'learningItemNotificationPattern',
    'learningItemBusinessDriver', 'learningItemCompletionCertificateEnabled',
    'learningItemCompletionCertificateFileName', 'learningItemObjective', 'learningItemIdealLearner',
    'courseDefaultCapacityEnabled', 'courseDefaultCapacityMaximum', 'courseDefaultCapacityMinimum',
    'courseDefaultWaitlistEnabled', 'courseDefaultWaitlistMaximum',
    'courseDefaultWaitlistMaximumEnabled', 'courseDefaultWaitlistRule', 'courseDefaultInstructors',
    'assignmentValidityPeriodBeginRule', 'assignmentValidityPeriodExpiryNumber',
    'assignmentValidityPeriodExpiryUOM', 'assignmentValidityPeriodExpiryFrom',
    'assignmentRenewalPeriod', 'assignmentRenewalOption', 'assignmentInitialStatus',
    'assignmentReassignNumber', 'assignmentReassignUOM', 'assignmentReassignOnDay',
    'assignmentReassignOnMonth', 'learningItemApprovalRuleESS',
    'learningItemEnrollmentVisibilityMSS', 'learningItemMarkCompleteMSS',
    'learningItemApprovalRuleMSS', 'learningItemSupportedEvents',
    'learningItemCompletionSignalCondition', 'learningItemBadgingPolicy',
)
METRICS = ('activeCountLearners', 'preactiveCountLearners', 'futureCountLearners',
           'currentCountLearners', 'inProgressCount', 'completedCount',
           'passCountLearners', 'failCountLearners', 'currentCountEnrollments',
           'futureCountEnrollments', 'passCountEnrollments', 'failCountEnrollments',
           'withdrawCountEnrollments', 'bookedSeatsCount', 'waitlistedLearners')
COLLECTIONS = ('activities', 'metrics', 'whereUsed', 'changeRequests',
               'courseDefaultInstructorDetails', 'assets', 'relatedMaterials', 'translations')


def require(ok, message):
    if not ok:
        raise ValueError('CRS-COPY: ' + message)


def applies(request):
    return request.get('task') == 'manage-courses' and request.get('operation') == 'copy'


def payload(request):
    require(applies(request), 'select Manage Courses / copy')
    inputs = request.get('inputs')
    require(isinstance(inputs, dict) and set(inputs) == set(PARAMETERS),
            'supply only source number, new title and destination CAP number')
    items.number(inputs['learningItemNumber'])
    items.number(inputs['learningItemCatalogProfileNumber'])
    title = inputs['learningItemTitle']
    require(isinstance(title, str) and bool(title.strip()) and not any(ord(c) < 32 for c in title),
            'supply a nonblank new title without control characters')
    require(request.get('object_key') == inputs['learningItemNumber']
            and request.get('cap_number') == inputs['learningItemCatalogProfileNumber'],
            'source and destination selectors disagree')
    require(request.get('execution_route') == 'direct_rest', 'select the declared Copy exception explicitly')
    require(not any(request.get(k) for k in ('children', 'activities', 'dff_values', 'audience_intent',
        'offering_and_relationship_plan', 'effective_date', 'effective_date_intent', 'cap_name', 'cap_intent'))
        and not any(request.get('scope', {}).values()),
        'copy is one server-defined action; additional edits, dates and relationships need separate requests')
    return {'method': 'POST', 'path': ACTION,
            'headers': {'Content-Type': MIME, 'Accept': 'application/json', 'REST-Framework-Version': '9'},
            'body': {k: inputs[k] for k in PARAMETERS}}


def encoded(request):
    return json.dumps(payload(request), sort_keys=True, separators=(',', ':')).encode()


def normalize(request):
    result = deepcopy(request)
    result.setdefault('task', 'manage-courses')
    result.setdefault('operation', 'copy')
    result.setdefault('execution_route', 'direct_rest')
    result.setdefault('scope', {})
    fields = result.get('inputs', {})
    result.setdefault('object_key', fields.get('learningItemNumber'))
    result.setdefault('cap_number', fields.get('learningItemCatalogProfileNumber'))
    result['artifact_sha256'] = fingerprint(payload(result))
    return result


def metadata(describe, schema, registration, host):
    root = resource(describe, ROOT)
    actions = [a for a in root.get('collection', {}).get('actions', []) if a.get('name') == 'copy']
    require(len(actions) == 1, 'current Describe must expose exactly one Copy action')
    action = actions[0]
    require(action.get('method') == 'POST' and action.get('resultType') == 'string'
            and action.get('batchEnabled') is False and MIME in action.get('requestType', []),
            'Copy method, response or media type changed')
    params = action.get('parameters', [])
    require(len(params) == 3 and {p.get('name') for p in params} == set(PARAMETERS)
            and all(p.get('type') == 'string' for p in params), 'Copy parameter contract changed')
    links = [a for a in root.get('collection', {}).get('links', [])
             if a.get('rel') == 'action' and a.get('name') == 'copy']
    require(len(links) == 1, 'one current Copy action link is required')
    link, origin = urlsplit(links[0].get('href', '')), urlsplit(host)
    require(link.scheme == origin.scheme == 'https' and link.hostname == origin.hostname
            and (link.port or 443) == (origin.port or 443) and not link.username and not link.password
            and link.path == ACTION and not link.query and not link.fragment,
            'Copy action leaves the selected target or exact resource')
    require(schema.discriminator == ROOT and str(schema.business_object_id) == str(registration.get('BusinessObjectId'))
            and registration.get('BusObjTopDiscriminator') == ROOT and registration.get('RestTopResource') == ROOT,
            'exact current Course Data Loader registration required')
    # A missing operation flag is not proof of absence. The reviewed registration
    # explicitly lists MERGE_DELETE on its root component, not Copy.
    component = schema.components.get(ROOT, {})
    require(component.get('SupportedActionsCode') == 'MERGE_DELETE'
            and registration.get('SupportedActionsCode') in (None, 'MERGE_DELETE'),
            'loader operation changed or is unknown; requalify the route')
    require(not any('copy' in str(v).casefold() for c in schema.components.values()
                    for k, v in c.items() if 'action' in k.casefold()),
            'loader exposes a Copy operation; do not use the REST exception')
    return {'action_fingerprint': fingerprint(action), 'link_path': ACTION,
            'registration_fingerprint': fingerprint({'registration': registration, 'components': schema.components}),
            'describe_fingerprint': fingerprint(describe)}


def effects(course):
    require(course.get('learningItemVisibility') in ('PUBLIC', 'PRIVATE'), 'source visibility is unknown')
    return {
        'definition': 'New generated number and ID; approved title; Draft. Eligible persistent fields, descriptions, languages, effort and certificate settings copied.',
        'defaults': 'Capacity, waitlist, instructors, access-permission and assignment-rule settings copied into newly initialized records; system keys and audit dates regenerated.',
        'access': ('Private visibility and ORA_WLF_ACCESS audience configuration copied; destination CAP selected independently.'
                   if course['learningItemVisibility'] == 'PRIVATE' else
                   'Open visibility retained; no source learner-audience copy branch; destination CAP selected independently.'),
        'relationships': 'Related materials, assets/artwork, translated descriptions and talent-profile items copied; translated names are not copied. Course activities, source Event/SPL links, where-used memberships, learner assignments and completion history are not copied.',
        'partial_commit': 'Course commits before talent-profile copy. An error or timeout can leave a new Course; never retry automatically.',
        'verification_limits': 'Course fields, visible child metadata, audience configuration, empty activities and explicit zero learner metrics checked independently. Binary bytes, hidden talent-profile data and materialized audience membership are not certified by these reads.',
    }


def assess(request, fact, now=None):
    try:
        payload(request)
        require(validate_envelope(request, fact, now) and fact.get('provider') == PROVIDER
                and fact.get('source') == SOURCE and fact.get('contract') == CONTRACT
                and fact.get('complete') is True, 'fresh complete copy observation required')
        course = fact['course']
        require(course['learningItemNumber'] == request['object_key']
                and (request.get('object_id') is None or course['learningItemId'] == str(request['object_id']))
                and course['learningItemTitle'].strip().casefold() != request['inputs']['learningItemTitle'].strip().casefold(),
                'source identity changed or the new title matches the source')
        require(fact['copy_effects'] == effects(course) and fact['no_assignments_contract'] == CONTRACT,
                'copy effects differ from the reviewed source contract')
        require(fact['duplicate_title_matches'] == [] and fact.get('cap_usable') is True
                and fact.get('destination_scope') == 'satisfied' and fact.get('source_scope') == 'satisfied',
                'resolve title conflict, source scope or destination CAP eligibility')
        require(fact['payload'] == payload(request) and fact['metadata']['link_path'] == ACTION,
                'exact payload or target metadata changed')
        require(set(fact['collections']) == set(COLLECTIONS), 'complete source collections required')
        return {'status': 'satisfied', 'reason': 'Source, exact title, CAP, copy effects and conditional REST route verified'}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {'status': 'unverified', 'reason': 'CRS-COPY: complete fresh source, copy contract, target metadata, scope and title evidence required'}


def validate_payload(request, fact, artifact_bytes, now=None):
    return (assess(request, fact, now)['status'] == 'satisfied'
            and artifact_bytes == encoded(request)
            and request.get('artifact_sha256') == fingerprint(payload(request)))


def returned_number(status, body):
    require(status == 200 and isinstance(body, dict) and isinstance(body.get('result'), str),
            'action result is uncertain; reconcile without replay')
    found = re.fullmatch(r'learningItemNumber\s*:\s*([^\s:]+)\s*', body['result'])
    require(found is not None, 'unexpected Copy result; reconcile by exact new title without replay')
    return items.number(found[1])


def metric_values(rows, course_id):
    require(isinstance(rows, list) and len(rows) == 1
            and str(rows[0].get('learningItemId')) == str(course_id), 'one exact learner-metric row required')
    out = {}
    for key in METRICS:
        val = rows[0].get(key)
        require(not isinstance(val, bool) and isinstance(val, (int, str)) and re.fullmatch(r'\d+', str(val)),
                'missing learner metric is not zero: ' + key)
        out[key] = int(val)
    return out
