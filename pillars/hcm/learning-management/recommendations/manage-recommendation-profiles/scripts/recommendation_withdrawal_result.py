#!/usr/bin/env python3
"""RW-AT-06 assessment of supplied evidence; no reads, writes or retry transport.

Core must capture independent, authorized observations. This offline assessor
checks their consistency, not authenticity, privileges, approval or live readiness.
Keep real input in memory; the result contains no record values, URLs or ETags.
"""
import argparse
import json

import recommendation_contract as C
import recommendation_withdrawal_guard as G

# Preserve persisted lifecycle/source settings as well as create inputs. Runtime
# process IDs, last-processed timestamps and counters are observed separately.
PROFILE_FIELDS = C.CREATE_FIELDS | {
    'recommendationProfileId', 'recommendationStatus', 'reasonCode',
    'statusChangeComments', 'sourceId', 'sourceType', 'additionalProcessingParams'}
SCOPE_FIELDS = {'environment', 'id', 'number', 'profileId', 'personId', 'learningItemId'}
ENROLLMENT_FIELDS = {'id', 'personId', 'learningItemId', 'status', 'completionStatus', 'completionDate'}
COMPLETION_FIELDS = {'id', 'personId', 'learningItemId', 'status', 'completionDate'}
OTHER_FIELDS = {'id', 'number', 'status', 'reasonCode', 'comments', 'profileId', 'personId', 'learningItemId'}


def observation(value, scope):
    C.require(isinstance(value, dict) and value.get('scope') == scope,
              'Observation scope differs from the exact target')
    C.require(value.get('sourceKind') == 'independent_read', 'Independent read required')
    C.text(value.get('sourceRef'), 'source reference')
    C.require(value.get('complete') is True and value.get('accessVerified') is True
              and value.get('errors') == [], 'Incomplete, denied or failed observation')
    return G.timestamp(value.get('observedAt'))


def recommendation(value, scope):
    observed = observation(value, scope)
    row = value.get('record')
    C.require(isinstance(row, dict) and set(row) == OTHER_FIELDS, 'Incomplete recommendation readback')
    C.require(all(row[k] == scope[k] for k in SCOPE_FIELDS - {'environment'}),
              'Readback identity or parent/learner/item linkage differs')
    C.text(row['status'], 'recommendation status')
    for field in ('reasonCode', 'comments'):
        C.require(row[field] is None or isinstance(row[field], str), 'Malformed recommendation detail')
    return observed, row


def rows(values, fields, scope, *, other=False):
    C.require(isinstance(values, list), 'Expected complete record collection')
    result = {}
    for row in values:
        C.require(isinstance(row, dict) and set(row) == fields, 'Incomplete protected record projection')
        key = C.identifier(row['id'], 'protected record ID')
        C.require(key not in result, 'Duplicate protected record')
        same_pair = row['personId'] == scope['personId'] and row['learningItemId'] == scope['learningItemId']
        C.require(same_pair or (other and row['profileId'] == scope['profileId']),
                  'Protected record is outside the parent-profile or learner/item scope')
        if other:
            C.require(key != scope['id'], 'Selected target included in unselected comparison')
            C.identifier(row['profileId'], 'protected profile ID')
            C.text(row['number'], 'protected recommendation number')
        C.text(row['status'], 'protected status')
        for field in ('completionStatus', 'completionDate', 'reasonCode', 'comments'):
            if field in row:
                C.require(row[field] is None or isinstance(row[field], str), 'Malformed protected value')
        result[key] = row
    return result


def protected_state(value, scope):
    observed = observation(value, scope)
    profile = value.get('profile')
    C.require(isinstance(profile, dict) and set(profile) == {'configuration', *C.CHILDREN},
              'Full profile configuration and children required')
    config = profile['configuration']
    C.require(isinstance(config, dict) and set(config) == PROFILE_FIELDS,
              'Incomplete profile configuration projection')
    C.require(config['recommendationProfileId'] == scope['profileId'], 'Wrong parent profile')
    for key in ('recommendationProfileNumber', 'recommendationProfileTitle',
                'recommendationProfileType', 'recommendationStatus'):
        C.text(config[key], key)
    C.require(all(v is None or isinstance(v, str) for v in config.values()), 'Malformed profile values')
    children = {}
    for key in C.CHILDREN:
        child = profile[key]
        C.require(isinstance(child, list) and all(isinstance(r, dict) and r for r in child),
                  'Incomplete profile children')
        # The capture contract supplies complete business fields, excluding links,
        # ETags, audit timestamps and operational statistics. Ignore response order.
        children[key] = sorted(json.dumps(r, sort_keys=True, allow_nan=False) for r in child)
    return observed, {
        'profileConfiguration': {'root': config, **children},
        'enrollments': rows(value.get('enrollments'), ENROLLMENT_FIELDS, scope),
        'completions': rows(value.get('completions'), COMPLETION_FIELDS, scope),
        'unselectedRecommendations': rows(value.get('unselectedRecommendations'), OTHER_FIELDS, scope, other=True),
    }


def preservation(before, after, scope, start, finish, *, submission_ref=None, readback_at=None,
                 target_refs=()):
    if before is None or after is None:
        return {'status': 'unverified', 'unchanged': [], 'changed': [],
                'nextAction': 'Capture independent before/after profile, enrollment, completion and unselected-record evidence'}
    bt, b = protected_state(before, scope)
    at, a = protected_state(after, scope)
    C.require(bt <= start <= finish <= at and 0 <= (start - bt).total_seconds() <= 60,
              'Preservation observations do not bracket the attempt with a fresh baseline')
    C.require(before['sourceRef'] != after['sourceRef'], 'Reused preservation observation')
    C.require(submission_ref not in (before['sourceRef'], after['sourceRef']),
              'A mutation receipt is not an independent preservation observation')
    C.require(not set(target_refs).intersection((before['sourceRef'], after['sourceRef'])),
              'Target observations cannot substitute for independent preservation observations')
    C.require(readback_at is None or at >= readback_at,
              'Preservation follow-up predates recommendation readback')
    changed = [k for k in b if b[k] != a[k]]
    return {'status': 'changed' if changed else 'unchanged_in_supplied_evidence',
            'unchanged': [k for k in b if k not in changed], 'changed': changed,
            'nextAction': ('Investigate observed changes and concurrent activity; do not attribute cause or retry'
                           if changed else 'Retain the scoped independent observations; wider preservation is unverified')}


def assess(case):
    """Return one target outcome. A missing read is never treated as an empty set."""
    result = {'status': 'unverified', 'outcome': 'outcome_unknown',
              'evidenceStatus': 'supplied_not_live_verified', 'executionEnabled': False,
              'liveReady': False, 'automaticRetry': False, 'submissionConfirmed': False,
              'withdrawnObserved': False, 'requestedValuesObserved': False,
              'preservation': {'status': 'unverified', 'unchanged': [], 'changed': []},
              'acceptanceComplete': False,
              'nextAction': 'Reconcile the exact target through the declared reader before considering another action'}
    try:
        C.require(isinstance(case, dict) and set(case) <= {
            'scope', 'design', 'baseline', 'submission', 'readback', 'before', 'after'}, 'Malformed result case')
        scope = case['scope']
        C.require(isinstance(scope, dict) and set(scope) == SCOPE_FIELDS, 'Incomplete target scope')
        G.origin(scope['environment'])
        for key in ('id', 'profileId', 'personId', 'learningItemId'):
            C.identifier(scope[key], key)
        C.text(scope['number'], 'recommendation number')
        baseline_at, baseline = recommendation(case['baseline'], scope)
        submission = case['submission']
        C.require(isinstance(submission, dict) and set(submission) == {
            'kind', 'httpStatus', 'startedAt', 'finishedAt', 'sourceRef'}, 'Malformed submission observation')
        kind, http = submission['kind'], submission['httpStatus']
        C.require(kind in ('response', 'timeout', 'transport_error', 'not_attempted'), 'Unknown submission outcome')
        C.require((kind == 'response' and type(http) is int and 100 <= http <= 599)
                  or (kind != 'response' and http is None), 'Invalid HTTP outcome')
        C.text(submission['sourceRef'], 'submission source reference')
        C.require(case['baseline']['sourceRef'] != submission['sourceRef'],
                  'A mutation receipt is not an independent observation')
        start, finish = G.timestamp(submission['startedAt']), G.timestamp(submission['finishedAt'])
        C.require(baseline_at <= start <= finish and (start - baseline_at).total_seconds() <= 60,
                  'Missing fresh pre-attempt observation')
        already = baseline['status'] == G.WITHDRAWN
        if already:
            C.require(kind == 'not_attempted' and case.get('design') is None,
                      'Already-withdrawn target must not be resubmitted')
        else:
            C.require(baseline['status'] in G.ALLOWED, 'Original target was not New/Read')
            design = case['design']
            G.reconcile(design)  # Existing design-drift and offline-boundary checks.
            C.require(design['identity'] == {k: scope[k] for k in ('environment', 'id', 'number')},
                      'Design belongs to another target')
        readback = case.get('readback')
        rt = None
        if readback is not None:
            rt, record = recommendation(readback, scope)
            C.require(rt >= finish and readback['sourceRef'] not in
                      (case['baseline']['sourceRef'], submission['sourceRef']),
                      'Readback must be an independent observation after the attempt')
            result['withdrawnObserved'] = record['status'] == G.WITHDRAWN
            expected = (baseline if already else {
                'reasonCode': design['request']['body']['recommendationReasonCode'],
                'comments': design['request']['body'].get('statusChangeComments', baseline['comments'])})
            result['requestedValuesObserved'] = (result['withdrawnObserved']
                and all(record[k] == expected[k] for k in ('reasonCode', 'comments')))
        # A missing or invalid preservation observation cannot erase a separately
        # validated target readback. It still prevents a complete result.
        try:
            result['preservation'] = preservation(
                case.get('before'), case.get('after'), scope, start, finish,
                submission_ref=submission['sourceRef'], readback_at=rt,
                target_refs=[case['baseline']['sourceRef']] +
                            ([readback['sourceRef']] if readback is not None else []))
        except (C.ContractError, KeyError, TypeError, ValueError, AttributeError):
            result['preservation'] = {
                'status': 'unverified', 'unchanged': [], 'changed': [],
                'failureClass': 'input validation',
                'nextAction': 'Correct incomplete, mismatched, stale or non-independent preservation evidence; do not replay the write'}
        if already:
            result['outcome'] = 'already_withdrawn' if result['requestedValuesObserved'] else 'already_withdrawn_readback_unverified'
            result['nextAction'] = 'No withdrawal action is needed; retain independent readback and preservation evidence'
        elif http == 412:
            result['outcome'] = 'version_conflict'
            result['nextAction'] = 'Refresh the exact target and eligibility; any revised action needs a new approved preview'
        elif result['requestedValuesObserved']:
            result['submissionConfirmed'] = http in (200, 204)
            result['outcome'] = ('withdrawal_readback_matches' if result['submissionConfirmed'] else
                                 'withdrawn_observed_submission_unconfirmed')
            result['nextAction'] = ('Retain the independent readback and preservation evidence' if result['submissionConfirmed']
                                    else 'Requested state is observed; do not replay the write; retain submission uncertainty')
        elif kind == 'not_attempted':
            result['outcome'] = 'not_attempted'
            result['nextAction'] = 'Resolve the protected operation and reason contract before preparing execution approval'
        elif http is not None and 400 <= http < 500:
            result['outcome'] = 'request_failed'
            result['nextAction'] = 'Inspect the failure and independent readback; correct the cause before any new approved action'
        elif readback is not None:
            result['outcome'] = 'withdrawal_not_confirmed'
        preserved = result['preservation']['status'] == 'unchanged_in_supplied_evidence'
        matched = result['outcome'] in ('withdrawal_readback_matches', 'already_withdrawn')
        result['status'] = ('preservation_changed' if result['preservation']['changed'] else
                            'matched_supplied_evidence' if matched and preserved else 'partial')
        if result['preservation']['changed']:
            result['nextAction'] = result['preservation']['nextAction']
        elif matched and not preserved:
            result['nextAction'] = result['preservation']['nextAction']
    except (C.ContractError, KeyError, TypeError, ValueError, AttributeError):
        # Do not echo private input or exception contents into durable reports.
        result.update(status='unverified', outcome='invalid_evidence',
                      failureClass='input validation', withdrawnObserved=False,
                      requestedValuesObserved=False, submissionConfirmed=False,
                      nextAction='Correct incomplete, mismatched, stale or non-independent evidence; do not retry a write')
        result['preservation'] = {'status': 'unverified', 'unchanged': [], 'changed': []}
    return result


def assess_batch(cases):
    C.require(isinstance(cases, list) and bool(cases), 'Expected explicit per-target cases')
    identities = {}
    results = [{'position': i, **assess(case)} for i, case in enumerate(cases, 1)]
    for index, case in enumerate(cases):
        scope = case.get('scope', {}) if isinstance(case, dict) else {}
        try:
            identity = (G.origin(scope.get('environment')), C.identifier(scope.get('id'), 'target ID'))
            identities.setdefault(identity, []).append(index)
        except (C.ContractError, TypeError, ValueError, AttributeError):
            continue  # The invalid case already has its own diagnostic.
    for positions in identities.values():
        if len(positions) > 1:
            for index in positions:
                results[index].update(status='unverified', outcome='duplicate_target_evidence',
                                      submissionConfirmed=False, withdrawnObserved=False,
                                      requestedValuesObserved=False,
                                      preservation={'status': 'unverified', 'unchanged': [], 'changed': []},
                                      nextAction='Resolve duplicate or conflicting evidence for this target once; do not replay a write')
    return {'status': 'supplied_evidence_assessed', 'results': results,
            'matchedCount': sum(r['status'] == 'matched_supplied_evidence' for r in results),
            'unresolvedCount': sum(r['status'] != 'matched_supplied_evidence' for r in results),
            'liveReady': False, 'executionEnabled': False, 'automaticRetry': False,
            'acceptanceComplete': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private supplied evidence JSON; no credentials')
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            result = assess_batch(json.load(stream))
        print(json.dumps(result, indent=2))
        return 0 if result['unresolvedCount'] == 0 else 1
    except (C.ContractError, ValueError, TypeError, OSError):
        print(json.dumps({'status': 'unverified', 'failureClass': 'input validation',
                          'message': 'Invalid supplied withdrawal evidence', 'executionEnabled': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
