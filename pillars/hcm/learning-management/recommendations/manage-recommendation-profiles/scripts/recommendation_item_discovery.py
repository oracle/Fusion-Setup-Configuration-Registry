"""Routed Catalog title federation; identity evidence never grants eligibility.

Reviews are detached, session-sealed snapshots, not durable authorizations. Owner
readers authenticate and enforce their own policy. All selected kinds must finish
before a result can establish scoped absence or uniqueness.
"""
import copy
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timedelta, timezone
import hmac
import math
from pathlib import Path
import secrets
import sys
import time

import recommendation_contract as C
import recommendation_intake as I

CATALOG = Path(__file__).resolve().parents[3] / 'learning-catalog/scripts'
if str(CATALOG) not in sys.path:
    sys.path.insert(0, str(CATALOG))
from learning_item_title_discovery import TitleProvider, PROVIDERS, child_request
from catalog_access import binding as owner_binding
from self_paced_search_qualification import QualificationError, diagnostic as owner_diagnostic


class _OwnerFailure:
    def __init__(self, error):
        self.error = error


# Stable declared scope; adding/removing an owner requires a contract change.
SUPPORTED_KINDS = ('Course', 'Event', 'Learning Path', 'Self-Paced')
MAX_CANDIDATES = 200
ITEM_SECONDS = 20
BATCH_SECONDS = 120
MAX_AGE_SECONDS = 300
PROFILE_RESOURCE_CONTRACT = 'catalog-owner-profile-resource-v1'
# Never persisted. A public digest alone would allow callers to edit/re-hash a
# review. This seal protects session integrity, not provider authenticity/access.
_REVIEW_KEY = secrets.token_bytes(32)


def _seal(body):
    return hmac.new(_REVIEW_KEY, I.digest(body).encode(), 'sha256').hexdigest()


def _policy():
    C.require(set(PROVIDERS) == set(SUPPORTED_KINDS), 'Declared provider scope changed; requalify discovery')
    return {kind: list(PROVIDERS[kind]) for kind in SUPPORTED_KINDS}


def _kinds(reference):
    C.require(isinstance(reference, dict) and set(reference) <= {'title', 'kind'} and 'title' in reference,
              'Title-only discovery never substitutes for an explicit identifier')
    C.text(reference['title'], 'Reference title')
    if 'kind' in reference:
        C.require(isinstance(reference['kind'], str) and reference['kind'] in SUPPORTED_KINDS, 'Unknown item kind')
        return (reference['kind'],)
    return SUPPORTED_KINDS


def _deadline(deadline, clock, seconds=ITEM_SECONDS):
    current = clock()
    C.require(type(current) in (int, float) and math.isfinite(current), 'Invalid discovery clock')
    if deadline is not None:
        C.require(type(deadline) in (int, float) and math.isfinite(deadline) and current < deadline,
                  'Discovery deadline exhausted or invalid')
    return min(deadline, current + seconds) if deadline is not None else current + seconds


def _now(value=None):
    actual = datetime.now(timezone.utc)
    # A supplied verification time may advance expiry checks, never rewind them.
    return max(actual, C.date(value, 'Verification time')) if value is not None else actual


def _fresh(value, now):
    age = (now - C.date(value, 'Owner observation time')).total_seconds()
    C.require(0 <= age <= MAX_AGE_SECONDS, 'Discovery review or owner evidence expired/future-dated')


def _candidates(result, kind, request, now):
    C.require(isinstance(result, dict) and set(result) == {'status', 'kind', 'candidates', 'binding',
              'observedAt', 'metadataFingerprint', 'liveReady'} and result.get('status') == 'complete' and result.get('kind') == kind
              and result.get('binding') == owner_binding(request) and result.get('liveReady') is False,
              'Owner result is incomplete or bound to another request')
    _fresh(result.get('observedAt'), now)
    C.text(result.get('metadataFingerprint'), 'Owner metadata fingerprint')
    rows = result.get('candidates')
    C.require(isinstance(rows, list) and len(rows) <= MAX_CANDIDATES, 'Malformed owner candidates')
    ids, numbers = set(), set()
    for row in rows:
        C.require(isinstance(row, dict) and set(row) == {'id', 'number', 'name', 'status', 'kind'},
                  'Malformed owner candidate')
        C.identifier(row['id'], 'Candidate ID')
        C.text(row['number'], 'Candidate number'); C.text(row['status'], 'Candidate status')
        C.require(row['kind'] == kind and row['name'] == request['inputs']['title'], 'Non-exact or wrong-kind candidate')
        C.require(row['id'] not in ids and row['number'] not in numbers, 'Duplicate owner candidate')
        ids.add(row['id']); numbers.add(row['number'])
    return copy.deepcopy(rows)


def _owner_calls(kinds, operation, deadline, clock):
    """At most four independent owner calls, sharing the original deadline.

    Owner transports bound their subprocesses/HTTP reads to this same deadline.
    Late results are discarded; queued calls never start after expiry. No owner
    identity, authorization, mutable reader or cache is shared between calls.
    """
    if not kinds:
        return {}
    def run(kind):
        if clock() >= deadline:
            raise QualificationError('owner_timeout', 'Discovery deadline exhausted', 'process timeout')
        value = operation(kind)
        if clock() >= deadline:
            raise QualificationError('owner_timeout', 'Late owner response', 'process timeout')
        return value
    pool = ThreadPoolExecutor(max_workers=min(4, len(kinds)), thread_name_prefix='catalog-title')
    futures = {}
    try:
        for kind in kinds:
            if clock() >= deadline:
                break
            futures[kind] = pool.submit(run, kind)
        done, _ = wait(futures.values(), timeout=max(0, deadline - clock()))
        results = {}
        for kind, future in futures.items():
            if future not in done:
                future.cancel()
                results[kind] = _OwnerFailure(QualificationError('owner_timeout', 'Deadline exhausted', 'process timeout'))
                continue
            try:
                results[kind] = future.result()
            except (ValueError, OSError) as exc:
                results[kind] = _OwnerFailure(exc)
        return results
    finally:
        # Actual owner readers enforce the deadline even if their future cannot
        # be cancelled. Never wait past the caller budget for a late callback.
        pool.shutdown(wait=False, cancel_futures=True)


def routed_providers(project, scope, consumer, reference, access_by_kind, *, deadline, clock=time.monotonic):
    """Build independently authorized owners concurrently; no scope widening."""
    kinds = _kinds(reference); _policy(); deadline = _deadline(deadline, clock)
    C.require(isinstance(access_by_kind, dict), 'Expected owner access envelopes')
    requests = {kind: child_request(scope, consumer, kind, reference['title']) for kind in kinds}
    selected = [kind for kind in kinds if kind in access_by_kind]
    return _owner_calls(selected, lambda kind: TitleProvider.from_project(
        project, requests[kind], access_by_kind[kind], deadline=deadline, clock=clock), deadline, clock)


def discover(reference, scope, consumer, providers, *, clock=time.monotonic, deadline=None):
    kinds = _kinds(reference); policy = _policy()
    C.require(isinstance(providers, dict), 'Expected owner provider map')
    deadline = _deadline(deadline, clock)
    requests = {kind: child_request(scope, consumer, kind, reference['title']) for kind in kinds}
    # Validate every request before starting any external read. Each owner has
    # its own reader; aggregation remains in declared order, not arrival order.
    for kind, request in requests.items():
        if kind in providers and not isinstance(providers[kind], _OwnerFailure):
            C.require(providers[kind].request == request, 'Provider binding differs from original reference')
    def read(kind):
        provider = providers[kind]
        if isinstance(provider, _OwnerFailure):
            raise provider.error
        result = provider.discover(deadline=deadline, clock=clock)
        C.require(provider.request == requests[kind], 'Changed provider binding')
        _candidates(result, kind, requests[kind], _now())
        return copy.deepcopy(result)
    results = _owner_calls([kind for kind in kinds if kind in providers], read, deadline, clock)
    coverage, choices = {}, []
    for kind, request in requests.items():
        if kind not in providers:
            coverage[kind] = {'status': 'unsupported', 'message': 'Owner read scope/provider unavailable'}
            continue
        try:
            C.require(kind in results, 'Owner discovery incomplete or late')
            result = results[kind]
            if isinstance(result, _OwnerFailure):
                raise result.error
            C.require(providers[kind].request == request, 'Changed provider binding')
            rows = _candidates(result, kind, request, _now())
            C.require(len(choices) + len(rows) <= MAX_CANDIDATES, 'Aggregate candidate limit exceeded')
            coverage[kind] = result
            choices.extend(rows)
        except (ValueError, OSError) as exc:
            coverage[kind] = {'status': 'incomplete', **owner_diagnostic(exc, 'discovery')}
    complete = all(coverage[k]['status'] == 'complete' for k in kinds)
    body = {'reference': copy.deepcopy(reference), 'scope': copy.deepcopy(scope),
            'consumer': copy.deepcopy(consumer), 'providerPolicy': policy,
            'coverage': coverage, 'choices': choices,
            'observedAt': datetime.now(timezone.utc).isoformat(),
            'status': ('unique_exact' if len(choices) == 1 else 'choose' if choices else 'not_found') if complete else 'unresolved',
            'liveReady': False}
    return {**body, 'fingerprint': _seal(body)}


def _validate_review(review, providers, now):
    C.require(isinstance(review, dict) and set(review) == {
        'reference', 'scope', 'consumer', 'providerPolicy', 'coverage', 'choices', 'observedAt',
        'status', 'liveReady', 'fingerprint'}, 'Malformed discovery review')
    C.require(isinstance(review['fingerprint'], str) and len(review['fingerprint']) == 64
              and all(c in '0123456789abcdef' for c in review['fingerprint'])
              and hmac.compare_digest(review['fingerprint'],
              _seal({k: v for k, v in review.items() if k != 'fingerprint'})),
              'Discovery review changed or belongs to another session; discover again')
    C.require(review['providerPolicy'] == _policy() and review['liveReady'] is False, 'Provider policy changed')
    _fresh(review['observedAt'], now)
    kinds = _kinds(review['reference'])
    C.require(isinstance(providers, dict) and set(review['coverage']) == set(kinds), 'Complete provider coverage required')
    rows = []
    for kind in kinds:
        request = child_request(review['scope'], review['consumer'], kind, review['reference']['title'])
        C.require(kind in providers and providers[kind].request == request, 'Current provider/target/consumer changed')
        rows.extend(_candidates(review['coverage'][kind], kind, request, now))
    C.require(rows == review['choices'] and len(rows) <= MAX_CANDIDATES, 'Coverage and choices differ')
    status = 'unique_exact' if len(rows) == 1 else 'choose' if rows else 'not_found'
    C.require(review['status'] == status and status in ('unique_exact', 'choose'), 'Complete nonempty provider coverage required')


def resolve_selected(review, providers, *, selected=None, reviewed_fingerprint=None,
                     clock=time.monotonic, now=None, deadline=None):
    """Validate all retained coverage, then independently recheck one identity.

    Call with the retained same-session review and provider map. No implicit
    refresh or rebuilt review can stand in for the choices the user saw.
    """
    _validate_review(review, providers, _now(now))
    if selected is None:
        C.require(review['status'] == 'unique_exact', 'Choose from the displayed kind/number identities')
        candidate = copy.deepcopy(review['choices'][0])
    else:
        C.require(reviewed_fingerprint == review['fingerprint'], 'Choice must bind the displayed review')
        C.require(isinstance(selected, (tuple, list)) and len(selected) == 2
                  and all(isinstance(v, str) for v in selected), 'Expected selected kind and ID')
        matches = [r for r in review['choices'] if (r['kind'], r['id']) == tuple(selected)]
        C.require(len(matches) == 1, 'Choice is not in this review'); candidate = copy.deepcopy(matches[0])
    deadline = _deadline(deadline, clock)
    provider = providers[candidate['kind']]
    expected = child_request(review['scope'], review['consumer'], candidate['kind'], review['reference']['title'])
    exact = provider.recheck(copy.deepcopy(candidate), deadline=deadline, clock=clock)
    C.require(clock() < deadline, 'Late exact recheck; discovery deadline exhausted')
    # A callback may take time or mutate inputs; check every binding and seal again.
    _validate_review(review, providers, _now(now))
    C.require(isinstance(exact, dict) and exact.get('identity') == candidate
              and exact.get('binding') == owner_binding(expected) and exact.get('liveReady') is False,
              'Exact owner read does not match selected identity/binding')
    _fresh(exact.get('observedAt'), _now(now))
    body = {'id': candidate['id'], 'identity': candidate,
            'reviewFingerprint': review['fingerprint'], 'scope': copy.deepcopy(review['scope']),
            'consumer': copy.deepcopy(review['consumer']), 'observedAt': exact['observedAt'],
            'sourceReference': 'learning-catalog.learning_item_title_discovery',
            'eligibilityStatus': 'unverified', 'liveReady': False,
            'profileResourceContract': PROFILE_RESOURCE_CONTRACT,
            'expiresAt': (min(C.date(value, 'Observation time') for value in
                [review['observedAt'], exact['observedAt']] +
                [v['observedAt'] for v in review['coverage'].values()]) +
                timedelta(seconds=MAX_AGE_SECONDS)).isoformat(),
            'providerPolicy': _policy()}
    return {**body, 'fingerprint': _seal(body)}


def qualify_resource(selection, proof, scope, input_fingerprint, resource_index, *, now=None):
    """Bind an owner identity to profile preparation, not processing eligibility.

    The four declared owner resources exclude CLASS offerings. Their source-backed
    profile-save contract has no generic Active/publication-date gate. Security is
    the owner's scoped read contract, not a claim of Grow selector parity. Core
    still qualifies the target write and preview. See resource-selection.md.
    """
    C.require(isinstance(selection, dict) and set(selection) == {'kind', 'resourceType', 'reference'}
              and selection['kind'] == 'Specific resource' and selection['resourceType'] == 'Learning Items',
              'Exact original learning-item selection required')
    C.require(isinstance(proof, dict) and set(proof) == {
        'id', 'identity', 'reviewFingerprint', 'scope', 'consumer', 'observedAt', 'sourceReference',
        'eligibilityStatus', 'liveReady', 'profileResourceContract', 'expiresAt', 'providerPolicy', 'fingerprint'},
        'Sealed owner identity required; rediscover this resource')
    C.require(isinstance(proof['fingerprint'], str) and hmac.compare_digest(proof['fingerprint'],
              _seal({k: v for k, v in proof.items() if k != 'fingerprint'})),
              'Owner identity changed or belongs to another session; rediscover')
    identity = proof['identity']
    C.require(isinstance(identity, dict) and set(identity) == {'id', 'number', 'name', 'status', 'kind'}
              and identity['kind'] in SUPPORTED_KINDS and identity['id'] == proof['id']
              and identity['name'] == selection['reference'], 'Selected identity differs from original input')
    consumer = {'task': 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'operation': 'create',
                'inputFingerprint': input_fingerprint, 'resourceIndex': resource_index}
    child_request(scope, consumer, identity['kind'], selection['reference'])
    C.require(proof['scope'] == scope and proof['consumer'] == consumer,
              'Resource target, principal, Run Book or profile input changed')
    C.require(proof['profileResourceContract'] == PROFILE_RESOURCE_CONTRACT
              and proof['providerPolicy'] == _policy() and proof['liveReady'] is False
              and proof['eligibilityStatus'] == 'unverified', 'Resource contract changed')
    instant = _now(now)
    _fresh(proof['observedAt'], instant)
    C.require(instant <= C.date(proof['expiresAt'], 'Resource expiry'),
              'Owner coverage expired; rediscover the resource')
    return {'objectCategory': 'LEARNING_ITEMS', 'objectId': C.identifier(proof['id'], 'Resource ID')}


def mapping_resources(selections, identities, scope, input_fingerprint, *, now=None):
    """Release one complete ordered handoff; no partial resource list or load."""
    C.require(isinstance(selections, list) and 0 < len(selections) <= MAX_CANDIDATES
              and isinstance(identities, list) and len(identities) == len(selections),
              'Every resource needs a current exact identity')
    by_index = {}
    for row in identities:
        C.require(isinstance(row, dict) and set(row) == {'index', 'input', 'identity'}
                  and type(row['index']) is int and 0 <= row['index'] < len(selections)
                  and row['index'] not in by_index and row['input'] == selections[row['index']],
                  'Resource identity index/input differs or is duplicated')
        by_index[row['index']] = row
    resources, seen = [], set()
    for index, selection in enumerate(selections):
        proof = by_index[index]['identity']
        criterion = qualify_resource(selection, proof, scope, input_fingerprint, index, now=now)
        C.require(criterion['objectId'] not in seen, 'Distinct references resolve to duplicate target records')
        seen.add(criterion['objectId'])
        resources.append({'input': copy.deepcopy(selection), 'discovery': copy.deepcopy(proof)})
    return resources


def check_proposal(origin, scope, target, input_fingerprint, *, now=None):
    C.require(isinstance(origin, dict) and set(origin) == {'input', 'discovery', 'criterion', 'index', 'position'},
              'Resource provenance is missing or changed')
    C.require(isinstance(scope, dict) and isinstance(target, dict) and scope.get('environment') == target.get('environment')
              and scope.get('host') == target.get('origin') and scope.get('principal') == target.get('principal'),
              'Resource target or executing principal changed')
    criterion = qualify_resource(origin['input'], origin['discovery'], scope, input_fingerprint,
                                 origin['index'], now=now)
    C.require(criterion == origin['criterion'], 'Mapped resource differs from selected identity')
    return criterion


def capture_resources(project, scope, input_fingerprint, selections, access_by_index,
                      *, item_kinds=None, clock=time.monotonic):
    """REC-LOOKUPS: identities, consolidated answerable questions, and blockers.

    Returns mapper evidence only for a complete verified batch, never a load. Explicit
    Course and technical identifier paths are selected by the caller separately.
    """
    C.require(isinstance(selections, list) and 0 < len(selections) <= MAX_CANDIDATES, 'Supply one to 200 title selections')
    C.require(isinstance(access_by_index, dict) and (item_kinds is None or isinstance(item_kinds, dict)),
              'Expected owner evidence and explicit kind maps')
    C.text(input_fingerprint, 'Input fingerprint'); _policy()
    for mapping in (access_by_index, item_kinds or {}):
        C.require(all(type(k) is int and 0 <= k < len(selections) for k in mapping), 'Invalid resource index')
    prepared = []
    for index, selection in enumerate(selections):
        C.require(isinstance(selection, dict) and set(selection) == {'kind', 'resourceType', 'reference'}
                  and selection['kind'] == 'Specific resource' and selection['resourceType'] == 'Learning Items',
                  'Expected original specific learning-item title selection')
        C.require(isinstance(access_by_index.get(index, {}), dict), 'Expected owner access envelopes')
        consumer = {'task': 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'operation': 'create',
                    'inputFingerprint': input_fingerprint, 'resourceIndex': index}
        # Validate common scope before any owner factory; literal failures below
        # affect only their title and are not an excuse to bypass owner policy.
        child_request(scope, consumer, 'Course', 'Scope validation')
        reference = {'title': selection['reference']}
        if index in (item_kinds or {}): reference['kind'] = item_kinds[index]
        kinds = _kinds(reference)
        C.require(reference.get('kind') != 'Course', 'Explicit Course titles retain the existing Course owner route')
        literal_supported = True
        try:
            for kind in kinds: child_request(scope, consumer, kind, reference['title'])
        except ValueError:
            literal_supported = False
        prepared.append((copy.deepcopy(selection), reference, consumer, literal_supported))
    deadline = _deadline(None, clock, BATCH_SECONDS)
    resolved, questions, reviews, blockers = [], [], [], []
    for index, (selection, reference, consumer, literal_supported) in enumerate(prepared):
        context = {'index': index, 'title': reference['title']}
        if not literal_supported:
            questions.append({**context, 'status': 'provide_exact_reference',
                              'message': 'This title literal is unsupported by the selected owner scope; supply its exact number/ID'})
            blockers.append({**context, 'status': 'unsupported_title_literal', 'failure_class': 'catalog mismatch'})
            continue
        try:
            item_deadline = _deadline(deadline, clock)
            providers = routed_providers(project, scope, consumer, reference, access_by_index.get(index, {}),
                                         deadline=item_deadline, clock=clock)
            review = discover(reference, scope, consumer, providers, clock=clock, deadline=item_deadline)
        except (ValueError, OSError) as exc:
            blockers.append({**context, 'status': 'provider_incomplete', **owner_diagnostic(exc, 'discovery')})
            continue
        reviews.append(review)
        if review['status'] == 'unique_exact':
            try:
                # Recheck is a separate bounded phase; discovery cannot consume its
                # entire budget. Both phases remain within the original batch cap.
                proof = resolve_selected(review, providers, clock=clock,
                                         deadline=_deadline(deadline, clock))
                resolved.append({'index': index, 'input': selection, 'identity': proof})
            except (ValueError, OSError) as exc:
                blockers.append({**context, 'status': 'identity_recheck_failed', **owner_diagnostic(exc, 'identity_recheck')})
        elif review['status'] in ('choose', 'not_found'):
            questions.append({**context, 'status': review['status'], 'choices': copy.deepcopy(review['choices']),
                              'reviewed_fingerprint': review['fingerprint'],
                              'message': 'Choose the intended kind/number' if review['status'] == 'choose'
                              else 'No exact match in the complete checked scope; supply a corrected title, kind or exact reference'})
        else:
            failures = [v for v in review['coverage'].values() if v['status'] == 'incomplete']
            failure_class = failures[0].get('failure_class', 'catalog mismatch') if failures else 'catalog mismatch'
            blockers.append({**context, 'status': 'provider_incomplete', 'failure_class': failure_class,
                             'coverage': copy.deepcopy(review['coverage']),
                             'message': 'Incomplete owner coverage cannot establish absence or uniqueness'})
    resources = None
    if len(resolved) == len(selections) and not (questions or blockers):
        try:
            resources = mapping_resources(selections, resolved, scope, input_fingerprint)
        except ValueError:
            blockers.append({'status': 'resource_handoff_failed', 'failure_class': 'catalog mismatch',
                             'message': 'Resource identities expired, conflict or changed; resolve again'})
    status = ('needs_user_input_and_blocked' if questions and blockers else 'needs_user_input' if questions
              else 'blocked' if blockers else 'resolved_locally')
    result = {'status': status, 'identities': resolved, 'reviews': reviews, 'questions': questions,
            'blockers': blockers, 'identityResolutionComplete': len(resolved) == len(selections), 'liveReady': False}
    if resources is not None:
        result.update(resources=resources, resourceScope=copy.deepcopy(scope))
    return result


def prepare_and_capture_resources(project, scope, input_fingerprint, selections, access_by_index=None,
                                  *, item_kinds=None, clock=time.monotonic):
    """REC-LOOKUPS production entry: collect prerequisites, then existing sealed handoff.

    Scope comes from the active project workflow. Exact IDs and explicit Courses
    keep their separately routed owners. Fixture controls are optional diagnostics;
    ordinary discovery collects only required current owner access evidence.
    """
    from catalog_access import validate_envelope
    from catalog_identity import collect_bounded
    from catalog_foundations import FoundationReads
    import self_paced_search_qualification as qualification
    C.require(isinstance(selections, list) and 0 < len(selections) <= MAX_CANDIDATES,
              'Supply one to 200 title selections')
    C.text(input_fingerprint, 'Input fingerprint')
    C.require(item_kinds is None or isinstance(item_kinds, dict), 'Expected explicit kind map')
    C.require(access_by_index is None or isinstance(access_by_index, dict), 'Expected owner evidence map')
    for mapping in (item_kinds or {}, access_by_index or {}):
        C.require(all(type(k) is int and 0 <= k < len(selections) for k in mapping), 'Invalid resource index')
    requests, invalid_literals = [], []
    # Validate the whole input before identity collection.
    for index, selection in enumerate(selections):
        C.require(isinstance(selection, dict) and set(selection) == {'kind', 'resourceType', 'reference'}
                  and selection['kind'] == 'Specific resource' and selection['resourceType'] == 'Learning Items',
                  'Expected original specific learning-item title selection')
        ref = {'title': selection['reference']}
        if index in (item_kinds or {}): ref['kind'] = item_kinds[index]
        C.require(ref.get('kind') != 'Course', 'Explicit Course titles retain the existing Course owner route')
        consumer = {'task': 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'operation': 'create',
                    'inputFingerprint': input_fingerprint, 'resourceIndex': index}
        kinds = _kinds(ref)
        child_request(scope, consumer, 'Course', 'Scope validation')
        try:
            requests.extend((index, kind, child_request(scope, consumer, kind, ref['title'])) for kind in kinds)
        except ValueError:
            invalid_literals.append({'index': index, 'title': ref['title'], 'status': 'provide_exact_reference',
                                     'message': 'Unsupported title literal; use its existing exact-reference route'})
    if invalid_literals:
        return {'status': 'needs_user_input_and_blocked', 'identities': [], 'reviews': [],
                'questions': invalid_literals, 'blockers': [{'status': 'unsupported_title_literal',
                    'failure_class': 'catalog mismatch', 'index': row['index']} for row in invalid_literals],
                'identityResolutionComplete': False, 'liveReady': False}
    access = copy.deepcopy(access_by_index or {})
    started = clock()
    deadline = _deadline(None, clock, qualification.PREPARATION_SECONDS)
    try:
        for index, kind, request in requests:
            access.setdefault(index, {})
            C.require(isinstance(access[index], dict), 'Expected owner access envelopes')
            if not validate_envelope(request, access[index].get(kind)):
                reads = FoundationReads(project, request['task'])
                current_request, evidence = collect_bounded(request, properties=reads.properties,
                    token_cache=reads.token_cache, deadline=deadline, clock=clock)
                C.require(current_request == request, 'Current authenticated principal differs')
                access[index][kind] = evidence
        C.require(clock() < deadline, 'Catalog access preparation deadline exhausted')
    except (ValueError, OSError) as exc:
        detail = owner_diagnostic(exc)
        try:
            detail['evidence_ref'] = qualification.persist_failure(project, detail)
        except QualificationError as persistence:
            detail = {**owner_diagnostic(persistence), 'original_reason_code': detail['reason_code']}
        return {'status': 'blocked', 'identities': [], 'reviews': [], 'questions': [],
                'blockers': [detail], 'identityResolutionComplete': False, 'liveReady': False}
    preparation_elapsed = clock() - started
    result = capture_resources(project, scope, input_fingerprint, selections, access,
                               item_kinds=item_kinds, clock=clock)
    result['preparationElapsedSeconds'] = preparation_elapsed
    result['totalElapsedSeconds'] = clock() - started
    return result
