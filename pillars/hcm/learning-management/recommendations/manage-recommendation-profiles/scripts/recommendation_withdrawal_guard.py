"""Offline conditional-withdrawal design. No transport or execution entry point.

Inputs are supplied assertions, not authenticated evidence or approval. Returned
requests must never be submitted while the manual reason contract is unresolved.
Keep real snapshots and ETags in private memory, not persisted test artifacts.
"""
import copy
from datetime import datetime, timezone
import re
from urllib.parse import urlsplit

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_eligibility as E
import recommendation_withdrawal_fields as F

ALLOWED = E.ALLOWED
WITHDRAWN = E.WITHDRAWN
PREFIX = '/hcmRestApi/resources/11.13.18.05/wlfRecommendations/'


def design_fingerprint(design):
    return I.digest({k: v for k, v in design.items() if k != 'fingerprint'})


def etag_value(value):
    """Accept one strong tag and normalize JSON/header representations."""
    C.require(isinstance(value, str) and bool(re.fullmatch(r'(?:[A-Za-z0-9_-]+|"[A-Za-z0-9_-]+")', value)),
              'Require one nonempty strong ETag; wildcard, weak tags and header injection are forbidden')
    return value.strip('"')


def capture_snapshot(intent, response, *, observed_at, now, response_headers=None):
    """Normalize a supplied exact-item GET, projecting only fields used by guard.

    Core still owns the authenticated read. Never persist the raw response,
    context headers or ETag. A caller-supplied HTTP success is not identity proof.
    """
    C.require(isinstance(intent, dict) and isinstance(response, dict), 'Expected intent and exact item response')
    C.require(response_headers is None or isinstance(response_headers, dict), 'Malformed response headers')
    C.require('items' not in response, 'Collection responses cannot establish an exact item snapshot')
    identity = response.get('recommendationId')
    if type(identity) is int:
        identity = str(identity)
    C.identifier(identity, 'recommendation ID')
    context = response.get('@context', {})
    C.require(isinstance(context, dict), 'Malformed resource context')
    tags = []
    for headers in (response_headers or {}, context.get('headers', {})):
        C.require(isinstance(headers, dict), 'Malformed response headers')
        for key, value in headers.items():
            if isinstance(key, str) and key.lower() == 'etag':
                tags.append(etag_value(value))
    C.require(tags and len(set(tags)) == 1, 'Missing or conflicting item ETags')
    urls = []
    for links in (response.get('links', []), context.get('links', [])):
        C.require(isinstance(links, list) and all(isinstance(link, dict) for link in links), 'Malformed item links')
        urls += [link.get('href') for link in links if link.get('rel') in ('canonical', 'self')]
    C.require(urls and all(isinstance(url, str) for url in urls) and len(set(urls)) == 1,
              'Missing or conflicting exact item links')
    snapshot = {'environment': intent.get('environment'), 'id': identity,
                'number': response.get('recommendationNumber'), 'status': response.get('recommendationStatus'),
                'etag': tags[0], 'canonical': urls[0], 'observedAt': observed_at}
    # Capture ineligible states too, so a refresh can report a skipped target.
    # Only prepare() may build a conditional design, after its allowlist check.
    validate_snapshot(intent, snapshot, now=now)
    return snapshot


def timestamp(value):
    C.require(isinstance(value, str), 'Expected timestamp')
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        raise C.ContractError('Invalid timestamp')
    C.require(result.tzinfo is not None, 'Timestamp must include timezone')
    return result.astimezone(timezone.utc)


def origin(value):
    C.require(isinstance(value, str), 'Expected environment origin')
    u = urlsplit(value)
    C.require(u.scheme == 'https' and u.hostname and not u.username and not u.password
              and u.path in ('', '/') and not u.query and not u.fragment,
              'Expected HTTPS environment origin only')
    try:
        port = u.port or 443
    except ValueError:
        raise C.ContractError('Invalid environment port')
    return u.hostname.lower(), port


def validate_snapshot(intent, snapshot, *, now):
    """Validate identity/version/freshness independently of withdrawal eligibility."""
    C.require(isinstance(intent, dict) and set(intent) <= {
        'environment', 'id', 'number', 'reasonCode', 'comments'} and
        {'environment', 'id', 'number', 'reasonCode'} <= set(intent), 'Malformed intent')
    C.require(isinstance(snapshot, dict) and set(snapshot) == {
        'environment', 'id', 'number', 'status', 'etag', 'canonical', 'observedAt'}, 'Malformed snapshot')
    C.identifier(intent['id'], 'recommendation ID')
    for key in ('number', 'reasonCode'):
        C.text(intent[key], key)
    C.require(origin(intent['environment']) == origin(snapshot['environment']), 'Environment mismatch')
    C.require(all(intent[k] == snapshot[k] for k in ('id', 'number')), 'Target mismatch')
    age = (timestamp(now) - timestamp(snapshot['observedAt'])).total_seconds()
    C.require(0 <= age <= 60, 'Snapshot must be no more than 60 seconds old and not future dated')
    C.text(snapshot['status'], 'status code')
    etag_value(snapshot['etag'])
    C.require(isinstance(snapshot['canonical'], str), 'Expected canonical item URL')
    u = urlsplit(snapshot['canonical'])
    C.require(not u.query and not u.fragment and not u.username and not u.password,
              'Unsafe canonical URL')
    C.require(origin(f'{u.scheme}://{u.netloc}') == origin(intent['environment']), 'Cross-origin item URL')
    C.require(u.path.startswith(PREFIX) and bool(re.fullmatch(r'[A-Za-z0-9_-]+', u.path[len(PREFIX):])),
              'Expected exact recommendation item path')
    F.check(intent['reasonCode'], comments=intent.get('comments', F.ABSENT), environment=intent['environment'])
    return u.path


def prepare(intent, snapshot, *, now, field_constraints=None):
    """Build a non-executable design from an exact fresh supplied snapshot."""
    path = validate_snapshot(intent, snapshot, now=now)
    fields = F.check(intent['reasonCode'], comments=intent.get('comments', F.ABSENT),
                     constraints=field_constraints, environment=intent['environment'])
    C.require(E.assess(snapshot['status'])['eligible'], 'Only exact New/Read codes are eligible')
    body = {'recommendationStatus': WITHDRAWN, 'recommendationReasonCode': intent['reasonCode']}
    if 'comments' in intent:
        body['statusChangeComments'] = intent['comments']
    result = {'liveReady': False, 'executionEnabled': False, 'status': 'offline_design_only',
            'reasonContractVerified': False, 'approvalVerified': False,
            'fieldValidation': fields,
            'identity': {k: intent[k] for k in ('environment', 'id', 'number')},
            'request': {'method': 'PATCH', 'path': path,
                        'headers': {'If-Match': '"' + etag_value(snapshot['etag']) + '"',
                                    'REST-Framework-Version': '9'}, 'body': body},
            'requiredGates': ['Confirmed manual reason contract and live valid reason',
                              'Qualified current tenant comment requirements and field limits',
                              'Authenticated fresh target and ETag', 'Exact route approval'],
            'automaticRetry': False}
    result['fingerprint'] = design_fingerprint(result)
    return result


def review_targets(intents, snapshots, *, policy, now, field_constraints=None):
    """Freeze an offline review of exact targets and an explicit refresh policy.

    This is NOT an approval envelope. It must not be persisted with real target
    data or converted into execution consent. A released route must obtain its
    own approval, and bind that approval to these semantics, before any action.
    """
    C.require(policy in ('same_targets_new_read', 'unchanged_snapshot'),
              'Select an explicit status-refresh policy')
    C.require(isinstance(intents, list) and isinstance(snapshots, list)
              and len(intents) > 0 and len(intents) == len(snapshots),
              'Expected nonempty paired targets and snapshots')
    targets, ids, numbers, paths = [], set(), set(), set()
    environment = None
    for intent, snapshot in zip(intents, snapshots):
        design = prepare(intent, snapshot, now=now, field_constraints=field_constraints)
        current_origin = origin(intent['environment'])
        C.require(environment is None or environment == current_origin,
                  'Review cannot span environments')
        environment = current_origin
        path = design['request']['path']
        C.require(intent['id'] not in ids and intent['number'] not in numbers and path not in paths,
                  'Duplicate or conflicting reviewed identity')
        ids.add(intent['id']); numbers.add(intent['number']); paths.add(path)
        targets.append({'intent': copy.deepcopy(intent), 'snapshot': copy.deepcopy(snapshot)})
    result = {'status': 'offline_target_review', 'policy': policy, 'reviewedAt': now,
              'targets': targets, 'liveReady': False, 'executionEnabled': False,
              'approvalVerified': False, 'automaticRetry': False}
    if field_constraints is not None:
        result['fieldConstraints'] = copy.deepcopy(field_constraints)
    result['fingerprint'] = design_fingerprint(result)
    return result


def recheck_targets(review, snapshots, *, conditional_update_supported, now):
    """Assess supplied refreshed snapshots against an unchanged offline review.

    conditional_update_supported is only a supplied contract assertion. Even True
    cannot establish server verification, consent, or a live execution route.
    A 412/uncertain submission must end execution; this helper is pre-submit only,
    never a conflict retry or a way to renew consent after an attempted mutation.
    """
    C.require(isinstance(review, dict) and review.get('status') == 'offline_target_review'
              and review.get('executionEnabled') is False and review.get('approvalVerified') is False
              and review.get('fingerprint') == design_fingerprint(review),
              'Target review changed; review it again')
    C.require(timestamp(now) >= timestamp(review['reviewedAt']), 'Refresh predates review')
    C.require(isinstance(snapshots, list), 'Expected refreshed target snapshots')
    C.require(conditional_update_supported is None or type(conditional_update_supported) is bool,
              'Protection assertion must be true, false or unknown')
    # Revalidate the frozen structure at its original observation time. A digest
    # detects accidental drift; neither it nor this validation authenticates data.
    original = review_targets([t['intent'] for t in review['targets']],
                              [t['snapshot'] for t in review['targets']],
                              policy=review['policy'], now=review['reviewedAt'],
                              field_constraints=review.get('fieldConstraints'))
    C.require(original == review, 'Malformed target review')
    current, numbers = {}, set()
    for snapshot in snapshots:
        C.require(isinstance(snapshot, dict), 'Malformed current target')
        ident = C.identifier(snapshot.get('id'), 'recommendation ID')
        number = C.text(snapshot.get('number'), 'recommendation number')
        C.require(ident not in current and number not in numbers, 'Duplicate or conflicting refreshed identity')
        current[ident] = snapshot
        numbers.add(number)
    reviewed_ids = {t['intent']['id'] for t in review['targets']}
    target_set_changed = bool(set(current) - reviewed_ids)
    for target in review['targets']:
        refreshed = current.get(target['intent']['id'])
        if refreshed is not None and any(refreshed.get(field) != target['snapshot'][field]
                                         for field in ('number', 'canonical', 'environment')):
            target_set_changed = True
    rows = []
    for target in review['targets']:
        intent, before = target['intent'], target['snapshot']
        row = {'id': intent['id'], 'number': intent['number'], 'status': 'blocked', 'design': None}
        rows.append(row)
        after = current.pop(intent['id'], None)
        if after is None:
            row.update(status='skipped_missing', message='Exact reviewed target was not returned; do not retarget')
            continue
        try:
            validate_snapshot(intent, after, now=now)
            C.require(timestamp(after['observedAt']) >= timestamp(before['observedAt']),
                      'Refresh is older than the reviewed snapshot')
            C.require(urlsplit(after['canonical']).path == urlsplit(before['canonical']).path,
                      'Canonical target changed; review it again')
            eligibility = E.assess(after['status'])
            row.update(previousStatus=before['status'], currentStatus=after['status'])
            if not eligibility['eligible']:
                row.update(status='skipped_ineligible', message=eligibility['message'])
                continue
            version_changed = after['etag'].strip('"') != before['etag'].strip('"')
            status_changed = after['status'] != before['status']
            C.require(not status_changed or version_changed,
                      'Status changed without a changed version; protection is unqualified')
            if review['policy'] == 'unchanged_snapshot' and (version_changed or status_changed):
                row.update(status='revised_review_required', message='Reviewed policy does not permit version/status drift')
                continue
            if conditional_update_supported is not True:
                row.update(message='Atomic conditional update is unavailable or unqualified')
                continue
            row.update(status='offline_candidate', design=prepare(intent, after, now=now,
                       field_constraints=review.get('fieldConstraints')),
                       message='Same reviewed target and intent; conditional design uses the refreshed version')
        except C.ContractError as exc:
            row.update(message=str(exc))
    # New targets are never assigned the reviewed reason, comments or an action.
    for snapshot in current.values():
        rows.append({'id': snapshot['id'], 'number': snapshot['number'],
                     'status': 'revised_review_required', 'design': None,
                     'message': 'New identity is outside reviewed scope; revised review and route approval required'})
    # An expanded/substituted scope invalidates the reviewed set, including its
    # otherwise eligible members. Keep skip/error diagnostics, but expose no
    # candidate design from the stale batch review. A missing target alone can
    # still be reported as skipped without substituting another identity.
    if target_set_changed:
        for row in rows:
            if row['status'] == 'offline_candidate':
                row.update(status='revised_review_required', design=None,
                           message='Target set changed; review the exact set again before any action')
    result = {'status': 'offline_recheck', 'liveReady': False, 'executionEnabled': False,
              'approvalVerified': False, 'conditionalUpdateLiveVerified': False,
              'reviewFingerprint': review['fingerprint'], 'policy': review['policy'],
              'targetSetChanged': target_set_changed,
              'automaticRetry': False, 'results': rows,
              'candidateCount': sum(r['status'] == 'offline_candidate' for r in rows),
              'skippedCount': sum(r['status'].startswith('skipped_') for r in rows),
              'revisedReviewCount': sum(r['status'] == 'revised_review_required' for r in rows),
              'blockedCount': sum(r['status'] == 'blocked' for r in rows)}
    return result


def reconcile(design, *, http_status=None, readback=None):
    """Classify supplied results; never authorize retry or assert scope preservation."""
    C.require(isinstance(design, dict) and design.get('status') == 'offline_design_only'
              and design.get('executionEnabled') is False, 'Expected offline design')
    C.require(design.get('fingerprint') == design_fingerprint(design), 'Withdrawal design changed; prepare it again')
    result = {'liveReady': False, 'automaticRetry': False, 'status': 'outcome_unknown',
              'withdrawnObserved': False, 'profileAndEnrollmentPreservationVerified': False}
    if http_status == 412:
        result['status'] = 'version_conflict'
        return result
    if readback is None:
        if isinstance(http_status, int) and 400 <= http_status < 500:
            result['status'] = 'request_failed'
        return result
    C.require(isinstance(readback, dict), 'Expected readback object')
    ident = design['identity']
    try:
        same_origin = origin(readback.get('environment')) == origin(ident['environment'])
    except (C.ContractError, ValueError):
        same_origin = False
    if (not same_origin or any(readback.get(k) != ident[k] for k in ('id', 'number'))):
        result['status'] = 'readback_mismatch'
        return result
    result['withdrawnObserved'] = readback.get('status') == WITHDRAWN
    body = design['request']['body']
    matches = result['withdrawnObserved'] and readback.get('reasonCode') == body['recommendationReasonCode']
    if 'statusChangeComments' in body:
        matches = matches and readback.get('comments') == body['statusChangeComments']
    if matches:
        result['status'] = 'withdrawal_readback_matches' if http_status in (200, 204) else 'withdrawn_observed_submission_unconfirmed'
    else:
        result['status'] = 'readback_mismatch'
    return result
