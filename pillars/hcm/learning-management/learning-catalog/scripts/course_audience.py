"""Additive Private Course audiences; Core Data Loader owns every write.

Reuse the exact Person/User Group directory and metadata readers. Course parent
identity, existing membership and approval freshness remain Course-owned.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import assess_access, binding, fingerprint, validate_envelope
from community_create_resolver import VERSION
from self_paced_visibility import audience
import self_paced_audience as shared
from catalog_audience_loader import validate_schema

SOURCE = 'course_audience.collect'
PATH = f'/hcmRestApi/resources/{VERSION}/learningCourses'


def parent_fingerprint(item):
    return fingerprint({k: v for k, v in item.items()
                        if k not in ('links', 'LastUpdateDate', 'LastUpdatedBy', 'ObjectVersionNumber',
                                     'learningItemLastModifiedDate', 'learningItemLastModifiedBy')})


def diagnostic(error, stage, request=None, *, submission_possible=False):
    """Classify failures without copying remote text or audience identities."""
    from self_paced_diagnostics import AudienceLookupError
    from urllib.error import HTTPError, URLError
    raw = str(error)
    declared = getattr(error, 'failure_class', '')
    failure = 'input_validation'
    if type(error).__name__ == 'IdentityError':
        failure = 'auth_expired_or_invalid'
    elif isinstance(error, HTTPError):
        failure = 'authorization_or_privilege' if error.code == 403 else 'auth_expired_or_invalid' if error.code == 401 else 'fusion_api_error'
    elif isinstance(error, (URLError, TimeoutError, ConnectionError)):
        failure = 'transport_or_environment'
    elif isinstance(error, OSError):
        failure = 'artifact_persistence'
    elif raw.startswith(('CRS-AUDIENCE-ACCESS:', 'SPL-AUDIENCE-ACCESS:', 'SPL-READ:')):
        failure = 'authorization_or_privilege'
    elif isinstance(error, AudienceLookupError) or raw.startswith(('SPL-AUDIENCE-REGISTRATION:', 'CRS-AUDIENCE:')):
        failure = 'catalog_or_metadata_mismatch'
    elif submission_possible:
        failure = 'approval_blocker'
    if declared in ('auth/authz', 'auth_authz'):
        failure = 'authorization_or_privilege'
    elif declared in ('transport/environment', 'transport_environment'):
        failure = 'transport_or_environment'
    message = {
        'input_validation': 'Course audience inputs or retained session commands are invalid.',
        'auth_expired_or_invalid': 'The selected signed-in identity could not be verified.',
        'authorization_or_privilege': 'Course audience access evidence is missing or denied.',
        'transport_or_environment': 'The declared Course audience read or connection could not complete.',
        'artifact_persistence': 'Course audience artifacts could not be read or persisted safely.',
        'catalog_or_metadata_mismatch': 'Course audience identity, membership or registration checks did not pass.',
        'fusion_api_error': 'Fusion rejected the Course audience operation.',
        'approval_blocker': 'The possible audience submission requires receipt reconciliation.'
    }[failure]
    result = {'status': 'blocked', 'stage': stage, 'failure_class': failure, 'message': message,
              'recommended_action': ('Resume the saved receipt; never replay an uncertain audience load.'
                                     if submission_possible else 'Resolve the named check and prepare a fresh audience preview.'),
              'submission_possible': submission_possible, 'automatic_retry': False,
              'skill_id': 'hcm.learning-management.learning-catalog.manage-courses',
              'operation': 'add_course_audiences', 'environment': (request or {}).get('environment'),
              'artifact_refs': []}
    if isinstance(error, AudienceLookupError):
        result['audience_lookup'] = dict(error.detail)
    if isinstance(error, HTTPError):
        result['http_status'] = error.code
    return result


def access_assessment(request, envelope, now=None):
    """Keep audited denials authoritative; assess unaudited Core writes explicitly."""
    from catalog_preflight import audit_check
    if (not validate_envelope(request, envelope, now)
            or envelope.get('identity') != {'userName': request['principal'], 'source': 'verified_oauth_subject'}
            or envelope.get('knownDenial') or envelope.get('identity_failure') or envelope.get('read_failures')
            or request.get('execution_route', 'data_loader') != 'data_loader'):
        raise ValueError('CRS-AUDIENCE-ACCESS: fresh identity and successful scoped reads required')
    validate(request)
    audit = envelope.get('access_audit')
    if 'access_audit' in envelope and (not isinstance(audit, dict) or audit.get('owner') != 'hcm-security'
            or not audit.get('report_reference') or not isinstance(audit.get('rows'), list)):
        raise ValueError('CRS-AUDIENCE-ACCESS: invalid access audit; refresh it rather than bypass it')
    resources = {shared.ROOT, 'core.data-loader', 'publicWorkers', 'workers',
                 'learningOrganizations', 'learningCourses', 'person_data_scope'}
    for row in (audit or {}).get('rows', []):
        if (not isinstance(row, dict) or row.get('userName') != request['principal']
                or not row.get('resource') or not row.get('operation')
                or row.get('decision') not in ('allow', 'deny')):
            raise ValueError('CRS-AUDIENCE-ACCESS: invalid access audit')
        if row['resource'] in resources and row['decision'] == 'deny':
            raise ValueError('CRS-AUDIENCE-ACCESS: resolve the explicit scoped denial')
    scope = envelope.get('foundations', {}).get('person_data_scope', {})
    if (validate_envelope(request, scope, now)
            and scope.get('provider') == 'hcm.hcm-security.hcm-data-role'
            and any(c.get('name') == 'exact_person_scope' and c.get('result') == 'fail'
                    for c in scope.get('checks', []) if isinstance(c, dict))):
        raise ValueError('CRS-AUDIENCE-ACCESS: resolve the explicit selected-person scope denial')
    checked = audit_check(request, envelope, 'audience_access', shared.ROOT, 'create', now)
    if checked['status'] == 'satisfied':
        return {**checked, 'grantsVerified': True}
    scim = envelope.get('scim', {})
    # Exact audience resource grant, not inference from the parent resource.
    # See private-audiences.md: hcmLearn JAZN /265, lines 2351,19185,23001.
    if (scim.get('resource') == '/hcmRestApi/scim/Users'
            and scim.get('userName') == request['principal'] and scim.get('active') is True
            and scim.get('complete') is True and isinstance(scim.get('roles'), list)
            and 'ORA_WLF_LEARNING_SPECIALIST_JOB' in scim['roles']):
        return {'status': 'satisfied', 'source': 'manage-courses/references/private-audiences.md#source-backed-access',
                'basis': 'delivered_role', 'role': 'ORA_WLF_LEARNING_SPECIALIST_JOB',
                'privilege': 'WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV', 'grantsVerified': True,
                'next_action': 'Source-backed role mapping; target policy correspondence remains unverified. Fusion enforces the approved audience load.'}
    return {'status': 'assessed', 'source': 'course_audience.scoped_loader_assessment',
            'grantsVerified': False, 'knownDenial': False, 'enforcement': 'core.data-loader',
            'assessment_policy': 'course_audience',
            'next_action': 'Audience write privileges remain unverified. Complete Core validation and exact-load approval; Fusion enforces the approved operation. Stop on denial.'}


def edit_access(request, envelope, item, reads, now=None):
    """Course functional update permission AND the current server CAN_EDIT hint."""
    from course_child_eligibility import link
    from urllib.parse import urlsplit
    if assess_access(request, envelope, now)['status'] != 'satisfied':
        raise ValueError('CRS-AUDIENCE-ACCESS: current Course edit permission required')
    href = link(item, 'child', PATH, 'userActionHints')
    if urlsplit(href).path != urlsplit(link(item, 'self', PATH)).path + '/child/userActionHints':
        raise ValueError('CRS-AUDIENCE-ACCESS: Course edit hints must belong to the exact parent')
    hints = reads.pages(href)
    if (len(hints) != 1 or not isinstance(hints[0].get('canManageLearningItem'), str)
            or 'CAN_EDIT' not in {v.strip() for v in hints[0]['canManageLearningItem'].split(',')}):
        raise ValueError('CRS-AUDIENCE-ACCESS: current Course CAN_EDIT hint required')


def validate(request):
    if request.get('task') != 'manage-courses' or request.get('operation') != 'update':
        raise ValueError('CRS-AUDIENCE: bind a verified existing Course for an audience-only update')
    if not request.get('object_key'):
        raise ValueError('CRS-AUDIENCE: exact Course number required')
    if request.get('inputs', {}).get('learningItemVisibility') != 'PRIVATE':
        raise ValueError('CRS-AUDIENCE: only Private Courses accept audience additions')
    if set(request.get('inputs', {})) != {'learningItemVisibility'}:
        raise ValueError('CRS-AUDIENCE: keep parent field changes in a separate operation')
    return audience(request.get('audience_intent'))


def normalize(request, selections):
    result = deepcopy(request)
    result['audience_intent'] = audience(selections)
    validate(result)
    return result


def collect(request, envelope, reads, now=None):
    return shared.collect(request, envelope, reads, now)


def assess(request, fact, now=None):
    return shared.assess(request, fact, now)


def parent(request, reads):
    from community_create_resolver import resource
    from course_child_eligibility import resolve
    from self_paced_state import number
    key = number(request['object_key'])
    root = resource(reads.get(PATH + '/describe'), 'learningCourses')
    finders = [f for f in root.get('collection', {}).get('finders', [])
               if f.get('name') == 'findByLearningItemNumber']
    if len(finders) != 1 or not any(a.get('name') == 'learningItemNumber' for a in finders[0].get('attributes', [])):
        raise ValueError('CRS-AUDIENCE: current exact Course finder is unavailable')
    item = resolve(reads, PATH, key)
    if (item.get('learningItemNumber') != key
            or item.get('learningItemType') != 'ORA_COURSE'
            or item.get('learningItemVisibility') != 'PRIVATE'
            or item.get('learningItemStatus') not in ('ORA_DRAFT', 'ORA_ACTIVE')):
        raise ValueError('CRS-AUDIENCE: resolve one Draft/Active Private Course')
    shared.numeric_id(item.get('learningItemId'))
    if request.get('object_id') is not None and shared.numeric_id(request['object_id']) != shared.numeric_id(item['learningItemId']):
        raise ValueError('CRS-AUDIENCE: Course identity changed')
    return item


def associations(reads, item):
    """Use the learner finder, which excludes CAP administration relations."""
    from community_create_resolver import resource
    shared.require_audience_finder(resource(reads.get(shared.PATH + '/describe'), shared.ROOT))
    rows = reads.pages(shared.PATH, {'finder': shared.AUDIENCE_FINDER + ';learningItemId=' + str(item['learningItemId'])})
    found = set()
    for row in rows:
        if shared.numeric_id(row.get('learningItemId')) != shared.numeric_id(item['learningItemId']):
            raise ValueError('CRS-AUDIENCE: wrong-parent audience result')
        if row.get('sourceType') not in shared.SOURCE_TYPES.values():
            raise ValueError('CRS-AUDIENCE: unexpected learner audience type')
        key = (row['sourceType'], shared.numeric_id(row.get('sourceTypeId')))
        if key in found:
            raise ValueError('CRS-AUDIENCE: duplicate existing association needs reconciliation')
        found.add(key)
    return sorted(found)


def prepare(request, envelope, reads, *, now=None):
    now = now or datetime.now(timezone.utc)
    validate(request)
    fact = collect(request, envelope, reads, now)
    assessment = assess(request, fact, now)
    permitted = (assessment['status'] == 'satisfied' or assessment['status'] == 'assessed'
                 and assessment.get('assessment_policy') == 'course_audience'
                 and assessment.get('grantsVerified') is False and assessment.get('knownDenial') is False
                 and assessment.get('enforcement') == 'core.data-loader')
    if not permitted:
        raise ValueError('CRS-AUDIENCE: current exact audience access required')
    schema = shared.read_loader_schema(reads)
    registration = validate_schema(schema)
    if registration != fact['loader']:
        raise ValueError('CRS-AUDIENCE: loader registration changed during preparation')
    item = parent(request, reads)
    edit_access(request, envelope, item, reads, now)
    warnings = list(fact['warnings'])
    if fact['access_assessment'].get('basis') == 'delivered_role' or assessment['status'] == 'assessed':
        warnings.append(assessment['next_action'])
    existing = associations(reads, item)
    selected = sorted((r['sourceType'], shared.numeric_id(r['sourceTypeId'])) for r in fact['rows'])
    rows = [{'RestAction': 'POST', 'learningItemId': str(item['learningItemId']),
             'learningItemType': 'ORA_COURSE', 'sourceType': kind, 'sourceTypeId': str(key)}
            for kind, key in selected if (kind, key) not in existing]
    plan = {'binding': binding(request), 'parent_number': item['learningItemNumber'],
            'parent_receipt_fingerprint': None,
            'parent_identity_fingerprint': parent_fingerprint(item),
            'rows': rows, 'existing': [list(x) for x in existing],
            'expected': [list(x) for x in sorted(set(existing) | set(selected))],
            'schema_fingerprint': registration['schema_fingerprint'],
            'metadata_fingerprint': fact['metadata_fingerprint'],
            'references_fingerprint': fingerprint(fact['rows']),
            'access_assessment': fact['access_assessment'],
            'warnings': warnings, 'registration_requalification': None}
    return {'task': 'manage-courses', 'plans': [plan], 'rows': rows, 'schema': schema,
            'warnings': warnings, 'expires_at': fact['expires_at']}


def verify(request, prepared, envelope, reads, *, now=None):
    """Require selected additions AND preservation of all preapproval members."""
    from self_paced_state import require_reads
    require_reads(request, envelope, reads, now)
    plan = prepared['plans'][0]
    if plan['binding'] != binding(request):
        raise ValueError('CRS-AUDIENCE: verification request differs')
    item = parent(request, reads)
    if parent_fingerprint(item) != plan['parent_identity_fingerprint']:
        raise ValueError('CRS-AUDIENCE: Course fields changed; reconcile independently')
    return [list(x) for x in associations(reads, item)] == plan['expected']
