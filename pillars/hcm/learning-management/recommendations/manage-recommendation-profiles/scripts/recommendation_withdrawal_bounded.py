"""Offline comparison of explicitly agreed named controls, never full preservation.

No reader, execution, approval or retry is provided. Supplied successful reads
must come from the authorized capture owner; schema checks cannot authenticate
evidence. The existing exhaustive RW06 assessment remains independent.
"""
import json

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_guard as G
import recommendation_withdrawal_result as R
import recommendation_withdrawal_targets as T

MODE = 'named_controls_v1'
EXCLUDED = {'exhaustiveRecommendationInventory', 'enrollments', 'completions',
            'additionalLearnerUI', 'unprojectedFieldsAndFutureEffects'}
MIN_FIELDS = set(T.FIELDS) | {'recommendationReasonCode', 'statusChangeComments'}
MUTABLE = {'recommendationStatus', 'recommendationReasonCode', 'statusChangeComments',
           'recommendationtStatusMeaning', 'withdrawnDate'}


def identity(value):
    C.require(isinstance(value, dict) and set(value) == {'id', 'number'}, 'Exact identity required')
    C.identifier(value['id'], 'ID'); C.text(value['number'], 'number')
    return value


def validate_contract(contract):
    C.require(isinstance(contract, dict) and set(contract) == {
        'mode', 'environment', 'principal', 'agreementRef', 'target', 'controls',
        'profile', 'recordFields', 'childFields', 'excludedCoverage'}, 'Malformed bounded contract')
    C.require(contract['mode'] == MODE, 'Explicit named-control mode required')
    G.origin(contract['environment']); C.text(contract['principal'], 'principal')
    C.text(contract['agreementRef'], 'agreement reference')
    identity(contract['target']); identity(contract['profile'])
    C.require(isinstance(contract['controls'], list) and contract['controls'], 'Named controls required')
    ids, numbers = set(), set()
    for control in contract['controls']:
        identity(control)
        C.require(control['id'] != contract['target']['id'] and control['number'] != contract['target']['number'],
                  'Selected target cannot be its own control')
        C.require(control['id'] not in ids and control['number'] not in numbers, 'Duplicate control')
        ids.add(control['id']); numbers.add(control['number'])
    fields = contract['recordFields']
    C.require(isinstance(fields, list) and len(fields) == len(set(fields)) and MIN_FIELDS <= set(fields),
              'Incomplete or duplicate recommendation projection')
    C.require(set(contract['childFields']) == set(C.CHILDREN), 'All named profile children required')
    for fields in contract['childFields'].values():
        C.require(isinstance(fields, list) and fields and len(fields) == len(set(fields)), 'Incomplete child projection')
    C.require(isinstance(contract['excludedCoverage'], list)
              and set(contract['excludedCoverage']) == EXCLUDED, 'Wider unverified coverage must remain explicit')
    return I.digest(contract)


def envelope(value, contract):
    C.require(isinstance(value, dict) and value.get('contractFingerprint') == I.digest(contract), 'Observation contract mismatch')
    C.require(value.get('sourceKind') == 'independent_read' and value.get('readSucceeded') is True
              and value.get('errors') == [], 'Independent successful read required')
    C.text(value.get('sourceRef'), 'source reference')
    return G.timestamp(value.get('observedAt'))


def record(value, expected, contract):
    observed = envelope(value, contract)
    row = value.get('record')
    C.require(isinstance(row, dict) and set(row) == set(contract['recordFields']), 'Missing or extra projected field')
    C.require(row['recommendationId'] == expected['id'] and row['recommendationNumber'] == expected['number'],
              'Wrong named recommendation')
    C.identifier(row['recommendedToId'], 'recipient'); C.text(row['recommendationStatus'], 'status')
    for field in ('recommendationReasonCode', 'statusChangeComments'):
        C.require(row[field] is None or isinstance(row[field], str), 'Malformed reason/comments')
    return observed, row


def validate_capture(contract, capture):
    """Return normalized named controls and their times; no readiness assertion."""
    validate_contract(contract)
    C.require(isinstance(capture, dict) and set(capture) == {'profile', 'recommendations'}, 'Named capture required')
    p = capture['profile']; pt = envelope(p, contract)
    config = p.get('configuration')
    C.require(isinstance(config, dict) and set(config) == R.PROFILE_FIELDS, 'Incomplete profile configuration')
    C.require(config['recommendationProfileId'] == contract['profile']['id'] and
              config['recommendationProfileNumber'] == contract['profile']['number'], 'Wrong named profile')
    C.require(set(p.get('children', {})) == set(C.CHILDREN), 'Missing profile children')
    children = {}
    for key, fields in contract['childFields'].items():
        page = p['children'][key]
        C.require(isinstance(page, dict) and page.get('hasMore') is False and page.get('offset') == 0
                  and isinstance(page.get('items'), list) and type(page.get('count')) is int
                  and page['count'] == len(page['items']), 'Incomplete named profile children')
        C.require(all(isinstance(row, dict) and set(row) == set(fields) for row in page['items']), 'Incomplete child values')
        encoded = [json.dumps(row, sort_keys=True, allow_nan=False) for row in page['items']]
        C.require(len(encoded) == len(set(encoded)), 'Duplicate profile child')
        children[key] = sorted(encoded)
    observations = capture['recommendations']
    C.require(isinstance(observations, list) and len(observations) == len(contract['controls']), 'Missing/extra named controls')
    expected = {x['id']: x for x in contract['controls']}
    rows, times, refs = {}, [pt], [p['sourceRef']]
    for obs in observations:
        key = obs.get('record', {}).get('recommendationId')
        C.require(key in expected and key not in rows, 'Unexpected or duplicate control')
        at, row = record(obs, expected[key], contract)
        rows[key] = row; times.append(at); refs.append(obs['sourceRef'])
    C.require(len(refs) == len(set(refs)), 'Reused component source')
    return {'profileConfiguration': {'root': config, **children}, 'namedRecommendations': rows}, times, refs


def assess(case):
    """Assess one operation without inventing target profile/item identities."""
    out = {'status': 'unverified', 'targetOutcome': 'unverified', 'namedControlsStatus': 'unverified',
           'changed': [], 'mode': MODE, 'evidenceStatus': 'supplied_not_live_verified',
           'fullPreservationVerified': False, 'acceptanceComplete': False,
           'executionEnabled': False, 'liveReady': False, 'automaticRetry': False,
           'excludedCoverage': sorted(EXCLUDED), 'submissionConfirmed': False}
    try:
        c = case['contract']; validate_contract(c)
        baseline_at, baseline = record(case['baseline'], c['target'], c)
        design = case['design']; G.reconcile(design)
        C.require(design['identity'] == dict(environment=c['environment'], **c['target']), 'Wrong design target')
        C.require(baseline['recommendationStatus'] in G.ALLOWED, 'Target is not exactly New/Read')
        s = case['submission']; start = G.timestamp(s['startedAt']); finish = G.timestamp(s['finishedAt'])
        C.require(s['kind'] in ('response', 'timeout', 'transport_error'), 'Unrecognized submission')
        C.require((s['kind'] == 'response' and type(s['httpStatus']) is int and 100 <= s['httpStatus'] <= 599)
                  or (s['kind'] != 'response' and s['httpStatus'] is None), 'Malformed response status')
        C.text(s['sourceRef'], 'submission source')
        C.require(baseline_at <= start <= finish and (start-baseline_at).total_seconds() <= 60, 'Stale target baseline')
        read_at, row = record(case['readback'], c['target'], c)
        refs = [case['baseline']['sourceRef'], case['readback']['sourceRef'], s['sourceRef']]
        C.require(read_at >= finish and len(set(refs)) == 3, 'Readback must independently follow operation')
        body = design['request']['body']
        expected_comments = body.get('statusChangeComments', baseline['statusChangeComments'])
        matches = (row['recommendationStatus'] == G.WITHDRAWN and
                   row['recommendationReasonCode'] == body['recommendationReasonCode'] and
                   row['statusChangeComments'] == expected_comments and
                   all(row[k] == baseline[k] for k in set(c['recordFields']) - MUTABLE))
        out['targetOutcome'] = ('version_conflict' if s['httpStatus'] == 412 else
                                'withdrawal_readback_matches' if matches and s['httpStatus'] in (200, 204) else
                                'withdrawn_observed_submission_unconfirmed' if matches else 'readback_mismatch')
        out['submissionConfirmed'] = out['targetOutcome'] == 'withdrawal_readback_matches'
        out['status'] = 'partial'
        b, bt, br = validate_capture(c, case['before']); a, at, ar = validate_capture(c, case['after'])
        C.require(max(bt) <= start and (start-min(bt)).total_seconds() <= 60 and min(at) >= read_at,
                  'Named control observations must bracket operation and readback freshly')
        C.require(len(set(refs+br+ar)) == len(refs+br+ar), 'Reused receipt or observation')
        out['changed'] = [k for k in b if b[k] != a[k]]
        out['namedControlsStatus'] = 'changed' if out['changed'] else 'unchanged_in_supplied_evidence'
        out['status'] = ('named_control_changed' if out['changed'] else
                         'matched_bounded_supplied_evidence' if out['submissionConfirmed'] else 'partial')
    except (C.ContractError, KeyError, TypeError, ValueError, AttributeError):
        out['failureClass'] = 'input validation'
    out['nextAction'] = ('Retain independent observations; wider coverage remains deferred and unverified'
                         if out['status'] == 'matched_bounded_supplied_evidence' else
                         'Stop and independently reconcile missing, conflicting or changed evidence; do not replay')
    return out
