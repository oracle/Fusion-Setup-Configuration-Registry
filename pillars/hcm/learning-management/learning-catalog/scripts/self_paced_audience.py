"""Private audience resolution and standalone Core Data Loader preparation.

All audience writes use Core Data Loader. Direct REST entry points fail closed.
Learning Paths retain their own readiness policy while sharing exact reads.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import VERSION, resource, attributes
from self_paced_visibility import validate as validate_self_paced, SOURCE_TYPES
from self_paced_diagnostics import AudienceLookupError

from catalog_audience_reads import (ROOT, PATH, GROUPS, PEOPLE, FIELDS, AUDIENCE_FINDER, DIRECTORIES,
                                    server_defaulted, numeric_id, literal, require_audience_finder, validate_metadata)

SOURCE = 'self_paced_audience.collect'


def is_learning_path(request):
    return request.get('task') == 'manage-learning-paths'


def validate(request):
    if is_learning_path(request):
        from learning_path_audience import validate as validate_path
        return validate_path(request)
    if request.get('task') == 'manage-courses':
        from course_audience import validate as validate_course
        return validate_course(request)
    return validate_self_paced(request)


def source(request):
    if request.get('task') == 'manage-courses':
        return 'course_audience.collect'
    return 'learning_path_audience.collect' if is_learning_path(request) else SOURCE


def item_type(prepared):
    return 'ORA_SPECIALIZATION' if is_learning_path(prepared.get('binding', {})) else 'ORA_ELEARNING'


def current_parent(reads, prepared):
    if is_learning_path(prepared.get('binding', {})):
        from learning_path_audience import current_parent as read_path
        return read_path(reads, prepared)
    from self_paced_state import PATH as ITEMS, number
    key = number(prepared['parent_number'])
    rows = reads.pages(ITEMS, {'finder': 'findByLearningItemNumber;learningItemNumber=' + key})
    if len(rows) != 1 or rows[0].get('learningItemNumber') != key:
        raise ValueError('SPL-AUDIENCE: the exact created parent could not be read')
    return rows[0]


def metadata(reads):
    root = resource(reads.get(PATH + '/describe'), ROOT)
    return validate_metadata(root)


def validate_loader_schema(schema):
    from catalog_audience_loader import validate_schema
    return validate_schema(schema)


def read_loader_schema(reads):
    """Adapt Core metadata to SPL's standalone schema without changing other tasks.

    The shared reader can return a schema or the Events (schema, registration)
    pair. A pair must identify that same standalone REST business object; it is
    never itself a schema or a substitute for the existing template checks.
    """
    observed = reads.audience_loader()
    if isinstance(observed, tuple):
        if len(observed) != 2 or not isinstance(observed[1], dict):
            raise ValueError('SPL-AUDIENCE-REGISTRATION: invalid metadata reader result')
        schema, registration = observed
        validate_loader_schema(schema)
        if (str(registration.get('BusinessObjectId')) != str(schema.business_object_id)
                or registration.get('BusObjTopDiscriminator') != ROOT
                or registration.get('BusObjFileDiscriminator') != ROOT
                or registration.get('ObjectType') != 'ADF_REST'):
            raise ValueError('SPL-AUDIENCE-REGISTRATION: registration differs from the standalone audience schema')
    else:
        schema = observed
        validate_loader_schema(schema)
    return schema


def access_assessment(request, envelope, now=None):
    """Scoped Fusion enforcement; never interpret readable metadata as a grant."""
    from catalog_preflight import audit_check
    checked = audit_check(request, envelope, 'audience_access', ROOT, 'create', now)
    if request.get('task') == 'manage-courses':
        from course_audience import access_assessment as course_access
        return course_access(request, envelope, now)
    if is_learning_path(request):
        from learning_path_audience_access import assess as assess_path_access
        return assess_path_access(request, envelope, now)
    if (request.get('task') != 'manage-self-paced-learning' or request.get('operation') != 'create'
            or request.get('execution_route', 'data_loader') != 'data_loader'
            or not validate_envelope(request, envelope, now)
            or envelope.get('identity') != {'userName': request['principal'], 'source': 'verified_oauth_subject'}
            or envelope.get('knownDenial') is True or envelope.get('read_failures') or envelope.get('identity_failure')):
        raise ValueError('SPL-AUDIENCE-ACCESS: current identity and successful scoped reads without a denial required')
    if 'access_audit' in envelope:
        audit = envelope['access_audit']
        if (not isinstance(audit, dict) or audit.get('owner') != 'hcm-security'
                or not audit.get('report_reference') or not isinstance(audit.get('rows'), list)
                or any(not isinstance(r, dict) or r.get('userName') != request['principal']
                       or not r.get('resource') or not r.get('operation')
                       or r.get('decision') not in ('allow', 'deny') for r in audit['rows'])):
            raise ValueError('SPL-AUDIENCE-ACCESS: supplied audit is invalid; refresh it rather than bypass it')
        if any(r['decision'] == 'deny' and r['resource'] in
               (ROOT, 'core.data-loader', 'publicWorkers', 'workers', 'learningOrganizations', 'person_data_scope')
               for r in audit['rows']):
            raise ValueError('SPL-AUDIENCE-ACCESS: resolve the explicit audience, directory or loader denial')
    scope = envelope.get('foundations', {}).get('person_data_scope', {})
    if (audience_only_people(request) and validate_envelope(request, scope, now)
            and scope.get('provider') == 'hcm.hcm-security.hcm-data-role'
            and any(c.get('name') == 'exact_person_scope' and c.get('result') == 'fail'
                    for c in scope.get('checks', []) if isinstance(c, dict))):
        raise ValueError('SPL-AUDIENCE-ACCESS: resolve the explicit selected-person scope denial')
    if checked['status'] == 'satisfied':
        return {**checked, 'grantsVerified': True}
    return {'status': 'assessed', 'source': 'self_paced_audience.scoped_loader_assessment',
            'grantsVerified': False, 'knownDenial': False, 'enforcement': 'core.data-loader',
            'assessment_policy': 'self_paced_audience',
            'next_action': 'Audience write privileges remain unverified. Complete Core validation and exact-load approval; Fusion enforces the approved operation. Stop on denial.'}


def audience_only_people(request):
    return (request.get('task') == 'manage-self-paced-learning' and request.get('operation') == 'create'
            and any(r.get('type') == 'Person' for r in request.get('audience_intent', []) or [])
            and not request.get('person_intents')
            and not any(k.endswith('PersonNumber') for k in request.get('inputs', {})))


def retained_resolution(request, previous, now):
    """Historical evidence permits a contradiction check, never current access."""
    if previous is None:
        return None
    try:
        checked = datetime.fromisoformat(previous['checked_at'].replace('Z', '+00:00'))
        if (is_learning_path(request) or checked > now
                or assess(request, previous, checked)['status'] not in ('satisfied', 'assessed')):
            raise ValueError()
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ValueError('SPL-AUDIENCE: valid original request-bound audience evidence required for revalidation') from None
    return previous


def collect(request, envelope, reads, now=None, *, previous=None):
    return _collect(request, envelope, reads, now, previous=previous)


def _collect(request, envelope, reads, now=None, *, previous=None, requalify_loader=False):
    from self_paced_state import require_reads
    fixed_now = now
    now = now or datetime.now(timezone.utc)
    selected = validate(request)
    require_reads(request, envelope, reads, now)
    if not selected:
        raise ValueError('SPL-AUDIENCE: no selected audience')
    access = access_assessment(request, envelope, now)
    loader = None if is_learning_path(request) else validate_loader_schema(read_loader_schema(reads))
    contract = metadata(reads)
    previous = retained_resolution(request, previous, now)
    if previous is not None and (previous['metadata_fingerprint'] != contract
            or previous['loader'] != loader and not requalify_loader):
        raise ValueError('SPL-AUDIENCE-REGISTRATION: retained audience metadata or loader registration changed')
    rows, seen, warnings, lookups = [], set(), [], []
    for index, choice in enumerate(selected):
        path, name, key, filters = DIRECTORIES[choice['type']]
        ref = choice['reference']; field = filters[ref['kind']]
        attrs = attributes(resource(reads.get(path + '/describe'), name))
        if attrs.get(field, {}).get('queryable') is not True:
            raise ValueError('SPL-AUDIENCE: selected reference cannot be filtered exactly')
        query = {'q': field + '=' + literal(ref['value'])}
        candidates = reads.pages(path, query)
        counts = [len(candidates)]
        if not candidates and previous is not None:
            # One identical, bounded GET revalidates a contradiction with the
            # original resolution. No transport/denial retry or endpoint fallback.
            checked = fixed_now or datetime.now(timezone.utc)
            require_reads(request, envelope, reads, checked)
            access_assessment(request, envelope, checked)
            current_attrs = attributes(resource(reads.get(path + '/describe'), name))
            if (current_attrs.get(field, {}).get('queryable') is not True
                    or metadata(reads) != contract):
                raise ValueError('SPL-AUDIENCE-REGISTRATION: current audience query contract changed')
            candidates = reads.pages(path, query)
            counts.append(len(candidates))
        detail = {'selection_index': index, 'audience_type': choice['type'],
                  'reference_kind': ref['kind'], 'returned_counts': counts,
                  'checked_at': (fixed_now or datetime.now(timezone.utc)).isoformat(),
                  'previously_resolved': previous is not None}
        if not candidates:
            raise AudienceLookupError('SPL-AUDIENCE-LOOKUP-EMPTY', **detail)
        if len(candidates) != 1:
            raise AudienceLookupError('SPL-AUDIENCE-LOOKUP-AMBIGUOUS', **detail)
        if candidates[0].get(field) != ref['value']:
            raise AudienceLookupError('SPL-AUDIENCE-LOOKUP-MISMATCH', **detail)
        if choice['type'] == 'User Group':
            allowed = {'ORA_PROCESSING_SUCCEEDED'}
            if not is_learning_path(request):
                allowed.add('ORA_NEEDS_PROCESSING')
            if candidates[0].get('status') != 'ORA_ACTIVE' or candidates[0].get('processingStatus') not in allowed:
                raise ValueError('SPL-AUDIENCE: select an active User Group with a supported processing state')
            if candidates[0].get('processingStatus') == 'ORA_NEEDS_PROCESSING':
                warnings.append('An active selected User Group needs processing. The audience association can be loaded; membership readiness and learner visibility are not verified.')
        source_id = numeric_id(candidates[0].get(key))
        identity = (SOURCE_TYPES[choice['type']], source_id)
        if previous is not None:
            original = previous['rows'][index]
            if identity != (original['sourceType'], numeric_id(original['sourceTypeId'])):
                raise AudienceLookupError('SPL-AUDIENCE-IDENTITY-CHANGED', **detail)
        if len(counts) == 2:
            warnings.append('A previously resolved audience returned no matches on the first read. One identical read recovered the original identity; the earlier empty result remains unexplained.')
        lookups.append({**detail, 'revalidation_attempted': len(counts) == 2})
        if identity in seen:
            raise ValueError('SPL-AUDIENCE: different references resolve to the same audience')
        seen.add(identity)
        rows.append({'selection': deepcopy(choice), 'sourceType': identity[0], 'sourceTypeId': source_id})
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': source(request), 'provider': 'learning-catalog.' + request['task'],
            'metadata_fingerprint': contract, 'rows': rows, 'access_reference': access['source'],
            'access_assessment': access, 'warnings': warnings, 'lookup_diagnostics': lookups,
            **({'loader': loader} if loader is not None else {})}
    fact['fingerprint'] = fingerprint(fact)
    return fact


def assess(request, fact, now=None):
    try:
        selected = validate(request)
        if (not selected or not validate_envelope(request, fact, now) or fact.get('source') != source(request)
                or fact.get('fingerprint') != fingerprint({k: v for k, v in fact.items() if k != 'fingerprint'})
                or not fact.get('metadata_fingerprint') or not fact.get('access_reference')
                or [r['selection'] for r in fact['rows']] != selected):
            raise ValueError('SPL-AUDIENCE: refresh request-bound audience identity, metadata and privilege evidence')
        identities = [(r['sourceType'], numeric_id(r['sourceTypeId'])) for r in fact['rows']]
        if len(set(identities)) != len(selected) or any(r['sourceType'] != SOURCE_TYPES[c['type']]
                                                       for r, c in zip(fact['rows'], selected)):
            raise ValueError('SPL-AUDIENCE: resolved audience identity changed')
        if not is_learning_path(request):
            if (fact.get('loader', {}).get('business_object') != ROOT
                    or not fact['loader'].get('schema_fingerprint')):
                raise ValueError('SPL-AUDIENCE-REGISTRATION: current standalone registration required')
            access = fact.get('access_assessment', {})
            if access.get('status') not in ('satisfied', 'assessed'):
                raise ValueError('SPL-AUDIENCE-ACCESS: current access assessment required')
            return {**access, 'reason': 'Exact audience references and loader registration verified. ' + access['next_action'],
                    'warnings': fact.get('warnings', [])}
        access = fact.get('access_assessment', {})
        if access.get('status') != 'satisfied':
            raise ValueError('LPT-AUDIENCE-ACCESS: fresh audience-create assessment required')
        return {'status': 'satisfied', 'reason': 'Exact audience references and separate audience-create assessment established; association follows parent verification',
                'warnings': access.get('warnings', []), 'grantsVerified': access.get('grantsVerified', False),
                'access_basis': access.get('basis')}
    except (ValueError, KeyError, TypeError) as error:
        return {'status': 'unverified', 'reason': str(error)}


def readback(request, fact, reads, parent):
    """Complete exact-item association read; does not inspect group membership."""
    validate(request)
    if fact.get('source') != source(request) or [r['selection'] for r in fact.get('rows', [])] != request['audience_intent']:
        raise ValueError('SPL-AUDIENCE: retain original audience resolution with the accepted load')
    if parent.get('learningItemVisibility') != 'PRIVATE':
        raise ValueError('SPL-AUDIENCE: parent visibility differs from Private')
    numeric_id(parent.get('learningItemId'))
    require_audience_finder(resource(reads.get(PATH + '/describe'), ROOT))
    rows = reads.pages(PATH, {'finder': AUDIENCE_FINDER + ';learningItemId=' + str(parent['learningItemId'])})
    expected = {(r['sourceType'], numeric_id(r['sourceTypeId'])) for r in fact['rows']}
    actual = set()
    for row in rows:
        if numeric_id(row.get('learningItemId')) != numeric_id(parent['learningItemId']):
            raise ValueError('SPL-AUDIENCE: association read returned another item')
        identity = (row.get('sourceType'), numeric_id(row.get('sourceTypeId')))
        if identity in actual:
            raise ValueError('SPL-AUDIENCE: duplicate association requires reconciliation')
        actual.add(identity)
    # SPL creation verifies an exact new audience set. Path additions preserve
    # unrelated existing associations; all selected groups must still be present.
    if is_learning_path(request):
        status = 'verified' if expected <= actual else 'pending'
    else:
        status = 'verified' if actual == expected else 'pending' if actual < expected else 'mismatch'
    return {'status': status,
            'expected': [list(v) for v in sorted(expected)],
            'actual': [list(v) for v in sorted(actual)],
            'learningItemId': numeric_id(parent['learningItemId']), 'complete': True,
            'binding': binding(request), 'source': PATH}


def plan(request, facts, submission, load, observed, envelope, reads, now=None, *, schema):
    """Prepare exact follow-up payloads only after receipt-bound parent verification."""
    if is_learning_path(request):
        raise ValueError('LPT-AUDIENCE: Data Loader required; direct REST planning is disabled')
    import self_paced_readback as parent_readback
    now = now or datetime.now(timezone.utc)
    validate_loader_schema(schema)
    result = parent_readback.assess(request, facts, submission, load, observed, now=now)
    if any(result.get(k) != 'verified' for k in ('identity', 'lifecycle', 'content', 'changed_fields', 'preserved_fields')):
        raise ValueError('SPL-AUDIENCE: verify the exact created parent and content before audience preparation')
    original = facts['learner_audience']
    # This is preparation of a NEW dependent load after verified parent creation,
    # not renewal of an accepted audience load. Qualify the current registration
    # under current access and unchanged audience REST metadata. Original facts
    # stay immutable; changed loader metadata must be disclosed in the new preview.
    fresh = _collect(request, envelope, reads, now, previous=original, requalify_loader=True)
    if fresh['loader'] != validate_loader_schema(schema):
        raise ValueError('SPL-AUDIENCE-REGISTRATION: registration changed during audience preparation')
    if fresh['rows'] != original['rows'] or fresh['metadata_fingerprint'] != original['metadata_fingerprint']:
        raise ValueError('SPL-AUDIENCE: audience identity or contract changed after parent approval; reconcile without replaying creation')
    parent = current_parent(reads, {'parent_number': observed['parent']['learningItemNumber']})
    if numeric_id(parent['learningItemId']) != numeric_id(observed['parent']['learningItemId']):
        raise ValueError('SPL-AUDIENCE: created parent identity changed')
    current = readback(request, original, reads, parent)
    if current['status'] == 'mismatch':
        raise ValueError('SPL-AUDIENCE: unexpected existing audiences require reconciliation')
    existing = {tuple(v) for v in current['actual']}
    rows = [{'RestAction': 'POST', 'learningItemId': str(numeric_id(parent['learningItemId'])),
             'learningItemType': 'ORA_ELEARNING', 'sourceType': row['sourceType'],
             'sourceTypeId': str(row['sourceTypeId'])}
            for row in original['rows'] if (row['sourceType'], row['sourceTypeId']) not in existing]
    result = {'environment': request['environment'], 'host': request['host'], 'binding': binding(request),
              'parent_receipt_fingerprint': fingerprint(submission['receipt']),
              'parent_number': parent['learningItemNumber'], 'business_object': ROOT,
              'route': 'core.data-loader', 'rows': rows, 'schema_fingerprint': fresh['loader']['schema_fingerprint'],
              'metadata_fingerprint': fresh['metadata_fingerprint'], 'references_fingerprint': fingerprint(fresh['rows']),
              'checked_at': fresh['checked_at'], 'expires_at': fresh['expires_at'],
              'warnings': fresh['warnings'], 'access_assessment': fresh['access_assessment'],
              'registration_requalification': None,
              'approval': 'Core Data Loader captured-artifact approval required',
              'execution_enabled': False, 'automatic_retry': False}
    if original.get('loader') != fresh['loader']:
        result['registration_requalification'] = {
            'original_loader': deepcopy(original['loader']), 'current_loader': deepcopy(fresh['loader']),
            'basis': 'verified_parent_current_registration_unchanged_rest_metadata_exact_original_identities',
            'requires_new_core_preview': True}
        result['warnings'].append('The audience loader registration differs from the parent preparation. '
            'The current registration, unchanged REST metadata and exact original audience identities were requalified. '
            'Review and approve the new audience-only Core preview; the original parent receipt is retained.')
    result['fingerprint'] = fingerprint(result)
    return result


def reserve_operation(plan, index, project, *, approved_fingerprint, now=None):
    """Retired REST reservations cannot authorize an audience write."""
    raise ValueError('SPL-AUDIENCE: Data Loader required; direct REST reservation is disabled')


def execute(request, prepared, envelope, reads, project, *, approved_fingerprint, run=None, now=None):
    """Reject old and new direct REST plans before any read, file or write."""
    raise ValueError('SPL-AUDIENCE: Data Loader required; direct REST execution is disabled')
