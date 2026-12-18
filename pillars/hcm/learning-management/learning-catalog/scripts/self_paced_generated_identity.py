"""Target-qualified title discovery for numberless SPL creates; no transport/writes.

This is guarded discovery, not an identity returned by the loader. Identical
concurrent external creates remain a disclosed risk. Never authorize replay.
"""
from copy import deepcopy
from datetime import datetime, timezone
import uuid

from catalog_access import fingerprint, validate_envelope
import self_paced_create_linkage as linkage

FIELD = 'learningItemTitleFromDB'
SOURCE = 'self_paced_generated_identity.qualify'
PROVIDER = 'learning-catalog.manage-self-paced-learning'


def query(title):
    # Use ADF quoted literals; reject characters without a qualified escaping
    # contract rather than rewriting a user title or interpolating an expression.
    if (not isinstance(title, str) or not title.strip()
            or any(c in "'\\" or ord(c) < 32 for c in title)):
        raise ValueError('SPL-GENERATED-TITLE: exact query-safe title required')
    return {'q': FIELD + "='" + title + "'"}


def search(reads, title):
    import self_paced_state as state
    pages = state.pages(reads, state.PATH, query(title))
    seen = set()
    for row in state.page_items(pages):
        identity = (state.item_id(row.get('learningItemId')), state.number(row.get('learningItemNumber')))
        if row.get('learningItemTitle') != title or any(a == identity[0] or b == identity[1] for a, b in seen):
            raise ValueError('SPL-GENERATED-TITLE: non-exact or duplicate identity')
        seen.add(identity)
    return pages


def route(request):
    import self_paced_content_contract as content
    if content.binary_applies(request):
        return 'uploaded_file'
    if content.intent(request)['meaning'] == 'Assessment':
        return 'assessment'
    if content.intent(request)['meaning'] == 'Observation Checklist':
        return 'observation_checklist'
    return 'aicc_url' if content.intent(request)['meaning'] == 'AICC URL' else 'web_url'


def refresh_source_review(request, envelope, reads, schema, registration, describe,
                          retained, deployment=None, now=None):
    """Reuse accepted capability after substantive current checks, not a time reset.

    The owning workflow supplies retained original evidence and current complete
    metadata. The legacy deployment argument is accepted but not evaluated.
    A new request still needs fresh access, query controls, baseline,
    business validation, captured-input checks and its own load approval.
    """
    import self_paced_state as state
    import self_paced_registration as registered
    import self_paced_registration_audit as audit
    state.require_reads(request, envelope, reads, now)
    if not linkage.generated(request) or not isinstance(retained, dict):
        raise ValueError('SPL-CAPABILITY: initialized generated request and retained acceptance required')
    original = retained.get('request', {})
    review = retained.get('source_review', {})
    acceptance = retained.get('route_acceptance', {})
    if (not linkage.generated(original) or route(original) != route(request)
            or any(original.get(k) != request.get(k) for k in ('environment', 'host', 'principal'))):
        raise ValueError('SPL-CAPABILITY: retained target, principal or content route differs')
    try:
        reviewed_at = datetime.fromisoformat(review['checked_at'].replace('Z', '+00:00'))
        accepted_at = datetime.fromisoformat(acceptance['checked_at'].replace('Z', '+00:00'))
        current_time = now or datetime.now(timezone.utc)
        if not (reviewed_at.tzinfo and accepted_at.tzinfo and reviewed_at <= accepted_at <= current_time):
            raise ValueError('Invalid historical evidence chronology')
    except (KeyError, TypeError, ValueError):
        raise ValueError('SPL-CAPABILITY: original source review and acceptance chronology required') from None
    current_audit = audit.inventory(schema, registration, describe)
    # Validate original attribution/binding and every source finding at its real
    # review time against the freshly read COMPLETE registration/Describe.
    audit.qualify(original, current_audit, review, reviewed_at)
    old_contract = registered.contract(schema, registration, content=True,
        binaries=route(request) == 'uploaded_file', all_sections=True, describe=describe,
        request=original, qualification=review, now=reviewed_at)
    ordinary = deepcopy(request)
    ordinary.pop('numbering_rollout', None)
    require_route(ordinary, {'route_acceptance': acceptance}, old_contract)
    refreshed = deepcopy(review)
    refreshed.update({k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')})
    refreshed['reuse'] = {'source': 'self_paced_generated_identity.refresh_source_review',
        'original_review_fingerprint': fingerprint(review), 'original_checked_at': review['checked_at'],
        'acceptance_fingerprint': fingerprint(acceptance),
        'current_semantic_fingerprint': current_audit['fingerprint']}
    audit.qualify(request, current_audit, refreshed, now)
    current_contract = registered.contract(schema, registration, content=True,
        binaries=route(request) == 'uploaded_file', all_sections=True, describe=describe,
        request=request, qualification=refreshed, now=now)
    require_route(ordinary, {'route_acceptance': acceptance}, current_contract)
    return refreshed


def discover_controls(request, envelope, reads, describe, now=None):
    """Read at most 200 minimal SPL identities; never infer title absence here."""
    import self_paced_state as state
    from community_create_resolver import resource, attributes
    state.require_reads(request, envelope, reads, now)
    root = resource(describe, state.ROOT)
    fields = ('learningItemNumber', 'learningItemId', 'learningItemTitle')
    if (not any(a.get('name') == 'get' and a.get('method') == 'GET'
                for a in root.get('collection', {}).get('actions', []))
            or not set(fields) <= attributes(root).keys()):
        raise ValueError('SPL-GENERATED-QUALIFICATION: collection GET and identity fields required for control discovery')
    selected, seen_ids, seen_numbers, offset = [], set(), set(), 0
    for _ in range(2):
        page = reads.get(state.PATH, {'fields': ','.join(fields), 'onlyData': 'true',
                                     'limit': '100', 'offset': str(offset)})
        rows = page.get('items')
        if (not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
                or type(page.get('count')) is not int or page['count'] != len(rows)
                or not 0 <= len(rows) <= 100 or type(page.get('offset')) is not int or page['offset'] != offset
                or type(page.get('limit')) is not int or page['limit'] != 100
                or type(page.get('hasMore')) is not bool or page['hasMore'] and not rows):
            raise ValueError('SPL-GENERATED-QUALIFICATION: incomplete control-discovery page')
        for row in rows:
            number = state.number(row.get('learningItemNumber'))
            item_id = state.item_id(row.get('learningItemId'))
            if number in seen_numbers or item_id in seen_ids:
                raise ValueError('SPL-GENERATED-QUALIFICATION: repeated control identity')
            seen_numbers.add(number); seen_ids.add(item_id)
            try:
                query(row.get('learningItemTitle'))
            except ValueError:
                continue
            if row['learningItemTitle'] == request.get('inputs', {}).get('learningItemTitle'):
                continue
            selected.append(number)
            if len(selected) == 2:
                return selected
        if not page['hasMore']:
            break
        offset += len(rows)
    raise ValueError('SPL-NUMBERING-CHOICE: two eligible existing SPL controls not found within 200 records')


def qualify(request, envelope, reads, registration, source_review, controls, now=None, *, acceptance=None, describe=None):
    """Collect actual positive/negative reads; no caller-supplied pass flag."""
    import self_paced_state as state
    state.require_reads(request, envelope, reads, now)
    if (not linkage.generated(request) or not linkage.generated_contract(registration)
            or not source_review or not isinstance(source_review, dict)
            or not validate_envelope(request, source_review, now)
            or source_review.get('version') != linkage.qualification_version(request) or source_review.get('source') not in ('reviewed_owner_evaluation', 'self_paced_registration_audit.observe_deployed')
            or fingerprint(source_review) != registration.get('qualification', {}).get('qualification_fingerprint')
            or not source_review.get('report_reference')
            or source_review.get('semantic_fingerprint') != registration.get('qualification', {}).get('fingerprint')):
        raise ValueError('SPL-GENERATED-QUALIFICATION: current generated registration, attributed source review and two controls required')
    if controls is None:
        controls = discover_controls(request, envelope, reads, describe, now)
    if not isinstance(controls, list) or len(controls) < 2 or len(set(controls)) != len(controls):
        raise ValueError('SPL-GENERATED-QUALIFICATION: two distinct existing SPL controls required')
    observed = []
    for number in controls:
        item = state.resolve(reads, number_value=number)
        independent = state.resolve(reads, id_value=item['learningItemId'])
        found = search(reads, item['learningItemTitle'])
        if (independent['learningItemNumber'] != number or independent['learningItemTitle'] != item['learningItemTitle'] or not any(
                str(row['learningItemId']) == str(item['learningItemId']) and row['learningItemNumber'] == number
                for row in state.page_items(found))):
            raise ValueError('SPL-GENERATED-QUALIFICATION: positive title control failed')
        observed.append({'number': number, 'id': str(item['learningItemId']),
                         'title': item['learningItemTitle'], 'pages': found})
    negative = 'FSCR negative control ' + uuid.uuid4().hex
    negative_pages = search(reads, negative)
    if state.page_items(negative_pages):
        raise ValueError('SPL-GENERATED-QUALIFICATION: negative control failed')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'version': 1, 'provider': PROVIDER, 'source': SOURCE, 'field': FIELD,
            'registration_fingerprint': registration['fingerprint'], 'route': route(request),
            'source_review_fingerprint': fingerprint(source_review),
            'report_reference': source_review['report_reference'],
            'positive_controls': observed, 'negative_title': negative, 'negative_pages': negative_pages,
            'route_acceptance': deepcopy(acceptance),
            'metadata_visibility': 'not_advertised', 'recovery_method': 'guarded_discovery'}


def validate(request, qualification, registration, now=None):
    import self_paced_state as state
    q = qualification or {}
    if (not validate_envelope(request, q, now) or q.get('source') != SOURCE or q.get('provider') != PROVIDER
            or q.get('version') != 1 or q.get('field') != FIELD or q.get('route') != route(request)
            or not linkage.generated(request) or not linkage.generated_contract(registration)
            or q.get('registration_fingerprint') != registration.get('fingerprint')
            or not q.get('report_reference')
            or q.get('source_review_fingerprint') != registration.get('qualification', {}).get('qualification_fingerprint')
            or q.get('report_reference') != registration.get('qualification', {}).get('report_reference')
            or q.get('recovery_method') != 'guarded_discovery'):
        raise ValueError('SPL-GENERATED-QUALIFICATION: fresh target/row/route/registration-bound controls required')
    controls = q.get('positive_controls', [])
    if len(controls) < 2 or len({c['number'] for c in controls}) != len(controls):
        raise ValueError('SPL-GENERATED-QUALIFICATION: two independent controls required')
    for c in controls:
        query(c['title'])
        rows = state.page_items(c['pages'])
        if (any(r.get('learningItemTitle') != c['title'] for r in rows)
                or len({str(r.get('learningItemId')) for r in rows}) != len(rows)
                or len({r.get('learningItemNumber') for r in rows}) != len(rows)
                or not any(str(r.get('learningItemId')) == c['id'] and r.get('learningItemNumber') == c['number']
                   and r.get('learningItemTitle') == c['title'] for r in rows)):
            raise ValueError('SPL-GENERATED-QUALIFICATION: incomplete positive control')
    query(q.get('negative_title'))
    if state.page_items(q['negative_pages']):
        raise ValueError('SPL-GENERATED-QUALIFICATION: negative control returned items')
    return q


def prior_acceptance_required(request):
    """File uploads use current qualification; a previous successful upload is optional."""
    return route(request) != 'uploaded_file'


def require_route(request, qualification, registration):
    """Validate supplied acceptance; do not require a historical file-upload success."""
    if request.get('numbering_rollout') == 'controlled_acceptance':
        return
    proof = qualification.get('route_acceptance') or {}
    if (not proof and registration.get('qualification', {}).get('source')
            == 'self_paced_registration_audit.observe_deployed'):
        return
    if not proof and not prior_acceptance_required(request):
        return
    scope = {k: request[k] for k in ('host', 'environment', 'principal')}
    if (proof.get('source') != 'self_paced_generated_identity.accept_route'
            or proof.get('scope') != scope or proof.get('route') != route(request)
            or proof.get('registration_fingerprint') != registration['fingerprint']
            or proof.get('outcome') != 'VERIFIED' or not proof.get('receipt')
            or not proof.get('verification_fingerprint') or not proof.get('identity')):
        raise ValueError('SPL-GENERATED-ROUTE: separate approved live acceptance required for ' + route(request))


def accept_route(request, facts, submission, load, observed, processing, now=None):
    import self_paced_readback as readback
    result = readback.assess(request, facts, submission, load, observed, processing, now)
    if (not linkage.generated(request) or request.get('numbering_rollout') != 'controlled_acceptance'
            or result.get('outcome') != 'VERIFIED'):
        raise ValueError('SPL-GENERATED-ROUTE: complete independent acceptance verification required')
    return {'source': 'self_paced_generated_identity.accept_route',
        'scope': {k: request[k] for k in ('host', 'environment', 'principal')},
        'route': route(request), 'registration_fingerprint': submission['registration_fingerprint'],
        'receipt': deepcopy(submission['receipt']), 'verification_fingerprint': fingerprint(result),
        'identity': {k: observed['parent'][k] for k in ('learningItemNumber', 'learningItemId')},
        'outcome': 'VERIFIED', 'checked_at': observed['checked_at']}


def baseline(request, envelope, reads, registration, qualification, now=None):
    import self_paced_state as state
    state.require_reads(request, envelope, reads, now)
    validate(request, qualification, registration, now)
    require_route(request, qualification, registration)
    found = search(reads, request['inputs']['learningItemTitle'])
    if state.page_items(found):
        raise ValueError('SPL-GENERATED-TITLE-COLLISION: choose another title or explicitly supply a number')
    return {'method': 'guarded_discovery', 'title_pages': found, 'qualification': deepcopy(qualification),
            'checked_at': (now or datetime.now(timezone.utc)).isoformat()}


def recover(request, snapshot, evidence, reads, now=None):
    """Called only after receipt/load validation by the readback owner."""
    import self_paced_state as state
    original_registration = snapshot['loaderContract']['registration_contract']
    registration = evidence.get('foundations', {}).get('generated_identity_registration', original_registration)
    if registration.get('fingerprint') != original_registration.get('fingerprint'):
        raise ValueError('SPL-GENERATED-IDENTITY: registration changed since submission; reconcile retained receipt')
    q = evidence.get('foundations', {}).get('generated_identity_qualification')
    validate(request, q, registration, now)
    if state.page_items(snapshot['generated_identity']['title_pages']):
        raise ValueError('SPL-GENERATED-IDENTITY: original title baseline was not empty')
    found = search(reads, request['inputs']['learningItemTitle'])
    rows = state.page_items(found)
    if len(rows) != 1:
        raise ValueError('SPL-GENERATED-IDENTITY: missing or ambiguous candidate; retain receipt, never replay')
    candidate = rows[0]
    number, ident = candidate['learningItemNumber'], candidate['learningItemId']
    item = state.resolve(reads, number_value=number, id_value=ident)
    by_id = state.resolve(reads, id_value=ident)
    if (item['learningItemTitle'] != request['inputs']['learningItemTitle']
            or by_id['learningItemNumber'] != number or by_id['learningItemTitle'] != item['learningItemTitle']):
        raise ValueError('SPL-GENERATED-IDENTITY: independent finder mismatch')
    observation = state.snapshot(reads, number, ident)
    observation['generated_identity'] = {'method': 'guarded_discovery', 'title_pages': found,
        'qualification': deepcopy(q), 'registration': deepcopy(registration),
        'baseline_fingerprint': fingerprint(snapshot['generated_identity']),
        'number': number, 'id': str(ident), 'loader_returned_identity': False,
        'external_concurrent_creation_risk': True}
    return observation


def verify_recovery(request, snapshot, observed, now=None):
    import self_paced_state as state
    proof = observed.get('generated_identity', {})
    registration = proof.get('registration', {})
    if registration.get('fingerprint') != snapshot['loaderContract']['registration_contract']['fingerprint']:
        raise ValueError('SPL-GENERATED-IDENTITY: recovery registration changed')
    validate(request, proof.get('qualification'), registration, now)
    rows = state.page_items(proof.get('title_pages'))
    parent = observed['parent']
    if (proof.get('method') != 'guarded_discovery' or len(rows) != 1
            or proof.get('baseline_fingerprint') != fingerprint(snapshot['generated_identity'])
            or state.page_items(snapshot['generated_identity']['title_pages'])
            or proof.get('number') != parent.get('learningItemNumber')
            or proof.get('id') != str(parent.get('learningItemId'))
            or rows[0].get('learningItemNumber') != proof['number']
            or str(rows[0].get('learningItemId')) != proof['id']
            or rows[0].get('learningItemTitle') != request['inputs']['learningItemTitle']):
        raise ValueError('SPL-GENERATED-IDENTITY: discovery evidence differs from recovered item')
    return deepcopy(proof)
