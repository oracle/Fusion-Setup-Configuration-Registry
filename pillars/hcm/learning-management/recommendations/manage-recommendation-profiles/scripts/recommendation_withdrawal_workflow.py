#!/usr/bin/env python3
"""Local integrated withdrawal preparation and recovery qualification.

No live adapter is registered. CLI is dry-run only. Supplied evidence and local
simulation decisions never authorize Fusion calls. Raw proposals stay in memory.
Core and Learning Records services are not modified or invoked by this module.
"""
import argparse
from copy import deepcopy
import json
import secrets

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_guard as G
import recommendation_withdrawal_reasons as Reasons
import recommendation_withdrawal_result as Results

VERSION = 'withdrawal-workflow-v1'
BLOCKERS = (
    'Live withdrawal is unsupported; a separately qualified Data Loader route is required',
    'Authoritative recommendation profile linkage and bounded membership reader',
    'Qualified scoped enrollment/completion preservation capture',
)


def capabilities():
    return {'contractVersion': VERSION, 'executionEnabled': False, 'liveReady': False,
            'externalCalls': 0, 'blockers': list(BLOCKERS),
            'available': ['local_exact_target_preview', 'duplicate_review',
                          'synthetic_protected_dispatch', 'durable_simulation_recovery']}


def fingerprint(value):
    return I.digest({k: v for k, v in value.items() if k != 'fingerprint'})


def checked(review):
    C.require(isinstance(review, dict) and review.get('contractVersion') == VERSION
              and review.get('fingerprint') == fingerprint(review)
              and review.get('executionEnabled') is False, 'Review changed or is not a local proposal')


def prepare(data, *, now):
    """Prepare exact supplied identities, catalog choices and explicit omissions.

    No reference lookup, evidence authenticity or approval is inferred. Conflicts
    block every alias; identical duplicates retain a single selectable row.
    """
    C.require(isinstance(data, dict) and set(data) == {
        'environment', 'requests', 'reasonCatalog', 'effectiveOn', 'fieldConstraints',
        'protectedNumbers', 'noRepeatNumbers', 'policy'}, 'Malformed workflow input')
    G.origin(data['environment']); G.timestamp(now)
    C.require(data['policy'] in ('same_targets_new_read', 'unchanged_snapshot'), 'Explicit refresh policy required')
    for field in ('protectedNumbers', 'noRepeatNumbers'):
        C.require(isinstance(data[field], list) and all(isinstance(v, str) and v.strip() for v in data[field]),
                  'Explicit exclusion lists required')
    C.require(isinstance(data['requests'], list) and data['requests'], 'Explicit requests required')
    reasons = Reasons.intake(data['reasonCatalog'], environment=data['environment'], effective_on=data['effectiveOn'])
    rows, keys, groups, number_ids, path_ids = [], set(), {}, {}, {}
    for source in data['requests']:
        C.require(isinstance(source, dict) and set(source) == {'requestKey', 'intent', 'snapshot', 'context', 'commentsChoice'},
                  'Malformed source row')
        key = C.text(source['requestKey'], 'request key')
        C.require(key not in keys, 'Duplicate source request key'); keys.add(key)
        row = {'requestKey': key, 'status': 'blocked', 'message': None}
        rows.append(row)
        try:
            intent, snapshot = source['intent'], source['snapshot']
            C.require(isinstance(intent, dict) and intent.get('environment') == data['environment'], 'Environment mismatch')
            ident = C.identifier(intent.get('id'), 'target ID'); number = C.text(intent.get('number'), 'number')
            row.update(id=ident, number=number)
            groups.setdefault(ident, []).append(row)
            number_ids.setdefault(number, set()).add(ident)
            path = G.validate_snapshot(intent, snapshot, now=now)
            path_ids.setdefault(path, set()).add(ident)
            if number in data['protectedNumbers'] or number in data['noRepeatNumbers']:
                row.update(status='excluded', message='Explicit protected or no-repeat target'); continue
            eligibility = G.E.assess(snapshot['status'])
            row['eligibility'] = eligibility
            if not eligibility['eligible']:
                row.update(status=eligibility['status'], message=eligibility['message']); continue
            context = source['context']
            C.require(isinstance(context, dict) and set(context) == {'profileNumber', 'personReference', 'resourceReference'},
                      'Exact preview context required; do not infer missing linkage')
            for name, value in context.items(): C.text(value, name)
            Reasons.intake(data['reasonCatalog'], environment=data['environment'], effective_on=data['effectiveOn'],
                           selection=intent['reasonCode'], reviewed_fingerprint=reasons['catalogFingerprint'])
            C.require(source['commentsChoice'] == ('provide' if 'comments' in intent else 'leave_blank'),
                      'Capture supplied comments or explicit omission')
            C.require(data['fieldConstraints'] is not None, 'Supplied comments policy required for integrated review')
            design = G.prepare(intent, snapshot, now=now, field_constraints=data['fieldConstraints'])
            row.update(status='candidate', intent=deepcopy(intent), snapshot=deepcopy(snapshot),
                       context=deepcopy(context), design=design, sourceRequests=[key])
        except (C.ContractError, KeyError, TypeError, ValueError):
            row.update(status='blocked', message='Correct missing, conflicting or unqualified supplied target/field evidence')
    conflicting_ids = set().union(*(v for v in [*number_ids.values(), *path_ids.values()] if len(v) > 1), set())
    for ident, aliases in groups.items():
        if ident in conflicting_ids or (len(aliases) > 1 and not (
                all(r['status'] == 'candidate' for r in aliases)
                and len({I.digest({k: r[k] for k in ('intent', 'snapshot', 'context')}) for r in aliases}) == 1)):
            for row in aliases:
                row.update(status='blocked', message='Conflicting or unresolved duplicate identity')
                row.pop('design', None)
        elif len(aliases) > 1:
            aliases[0]['sourceRequests'] = [r['requestKey'] for r in aliases]
            for row in aliases[1:]:
                row.update(status='duplicate_collapsed', duplicateOf=aliases[0]['requestKey'])
                row.pop('design', None)
    review = {'contractVersion': VERSION, 'environment': data['environment'], 'reviewedAt': now,
              'policy': data['policy'], 'rows': rows, 'fieldConstraints': deepcopy(data['fieldConstraints']),
              'catalogFingerprint': reasons['catalogFingerprint'], 'inputFingerprint': I.digest(data),
              'protectedNumbers': list(data['protectedNumbers']), 'noRepeatNumbers': list(data['noRepeatNumbers']),
              'executionEnabled': False, 'liveReady': False, 'approvalVerified': False,
              'evidenceStatus': 'supplied_not_live_verified', 'blockers': list(BLOCKERS)}
    review['fingerprint'] = fingerprint(review)
    return review


def select(review, keys):
    checked(review)
    C.require(isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys)
              and len(keys) == len(set(keys)), 'Explicit unique subset required')
    by_key = {r['requestKey']: r for r in review['rows']}
    C.require(all(k in by_key and by_key[k]['status'] == 'candidate' for k in keys), 'Subset contains a noncandidate')
    result = deepcopy(review)
    result['selectedKeys'] = list(keys)
    result['fingerprint'] = fingerprint(result)
    return result


class SimulationDecisions:
    """Non-persisted, single-use decisions for tests; never human approval."""
    def __init__(self): self._decisions = {}

    def choose(self, review, *, actor, now):
        checked(review); C.text(actor, 'simulation actor'); G.timestamp(now)
        C.require(review.get('selectedKeys'), 'Review exact subset first')
        C.require(G.timestamp(now) >= G.timestamp(review['reviewedAt']), 'Decision predates review')
        token = secrets.token_urlsafe(32)
        self._decisions[token] = (review['fingerprint'], now)
        return token

    def consume(self, review, token, *, now):
        checked(review)
        stored = self._decisions.pop(token, None)
        C.require(stored is not None and stored[0] == review['fingerprint'], 'Missing, consumed or stale simulation decision')
        C.require(0 <= (G.timestamp(now) - G.timestamp(stored[1])).total_seconds() <= 300,
                  'Simulation decision expired')


def simulate(review, fixtures, *, decisions, decision, journal, now):
    """Exercise sequencing with supplied observations only. Never calls transport.

    The synthetic dispatch count measures state-machine progress, not HTTP I/O.
    A stopped batch retains remaining approved targets as held, never omitted.
    """
    checked(review); decisions.consume(review, decision, now=now)
    selected = [next(r for r in review['rows'] if r['requestKey'] == k) for k in review['selectedKeys']]
    C.require(isinstance(fixtures, dict) and set(fixtures) == {r['id'] for r in selected}, 'Exact fixture set required')
    rows, stopped, dispatched = [], False, 0
    last_observation = G.timestamp(now)
    for row in selected:
        result = {'requestKey': row['requestKey'], 'status': 'held', 'automaticRetry': False}
        rows.append(result)
        if stopped: continue
        try:
            C.require(journal.get(review['environment'], row['id']) is None, 'Prior attempt requires reconciliation')
            fixture = fixtures[row['id']]
            attempt_time = fixture['case']['submission']['startedAt']
            C.require(G.timestamp(attempt_time) >= last_observation, 'Attempts must follow prior readback and preservation')
            C.require((G.timestamp(attempt_time) - G.timestamp(now)).total_seconds() <= 300,
                      'Synthetic batch window expired; review remaining targets')
            frozen = G.review_targets([row['intent']], [row['snapshot']], policy=review['policy'],
                                      now=review['reviewedAt'], field_constraints=review['fieldConstraints'])
            recheck = G.recheck_targets(frozen, [fixture['snapshot']], conditional_update_supported=True, now=attempt_time)
            current = recheck['results'][0]
            if current['status'] != 'offline_candidate':
                result.update(status=current['status']); continue
            case = deepcopy(fixture['case'])
            C.require(case['design'] == current['design'], 'Fixture design differs from refreshed intent')
            C.require(case['baseline']['record']['status'] == fixture['snapshot']['status'], 'Baseline status differs')
            C.require(case['baseline']['observedAt'] == fixture['snapshot']['observedAt'], 'Baseline time differs')
            C.require(case['submission']['kind'] != 'not_attempted', 'Fixture must describe an attempt')
            # Require structurally valid fresh baseline before reserving dispatch.
            scope = case['scope']
            C.require(all(scope[k] == row['intent'][k] for k in ('environment', 'id', 'number')), 'Fixture target mismatch')
            Results.recommendation(case['baseline'], scope)
            bt, _ = Results.protected_state(case['before'], scope)
            C.require(bt >= last_observation or dispatched == 0, 'Each subsequent target needs a new preservation baseline')
            C.require(0 <= (G.timestamp(attempt_time) - bt).total_seconds() <= 60, 'Stale preservation baseline')
            C.require(case['before']['sourceRef'] not in (case['baseline']['sourceRef'], case['submission']['sourceRef']),
                      'Independent preservation baseline required')
            C.require(G.timestamp(case['submission']['finishedAt']) >= G.timestamp(attempt_time), 'Invalid attempt interval')
            journal.reserve(review['environment'], row['id'], review['fingerprint'], now=attempt_time,
                            dispatch_fingerprint=I.digest(case['design']))
            dispatched += 1
            outcome = Results.assess(case)
            state = ('verified' if outcome['status'] == 'matched_supplied_evidence' else
                     'preservation_unverified' if outcome['submissionConfirmed'] else 'reconciliation_required')
            journal.record(review['environment'], row['id'], review['fingerprint'], state=state,
                           now=case['submission']['finishedAt'], outcome=outcome['outcome'])
            result.update(status=state, assessment=outcome)
            stopped = state != 'verified'
            if not stopped:
                last_observation = max(G.timestamp(case[k]['observedAt']) for k in ('readback', 'after'))
        except (C.ContractError, KeyError, TypeError, ValueError):
            result.update(status='blocked', message='Reconcile invalid, changed or previously attempted evidence')
            stopped = True
    return {'status': 'simulation_complete', 'results': rows, 'syntheticDispatchCount': dispatched,
            'externalCalls': 0, 'executionEnabled': False, 'liveReady': False, 'approvalVerified': False,
            'automaticRetry': False, 'evidenceStatus': 'supplied_not_live_verified'}


def reconcile(review, case, *, journal, now):
    """Assess fresh supplied recovery evidence without dispatch or renewed consent."""
    checked(review); scope = case['scope']
    C.require(scope['environment'] == review['environment'], 'Recovery environment differs')
    candidates = [r for r in review['rows'] if r.get('id') == scope['id']
                  and r['requestKey'] in review.get('selectedKeys', [])]
    C.require(len(candidates) == 1, 'Recovery target outside reviewed subset')
    original = journal.get(scope['environment'], scope['id'])
    C.require(original is not None and original['proposal'] == review['fingerprint'], 'Original attempt required')
    C.require(I.digest(case.get('design')) == original['dispatchFingerprint']
              and case['submission']['startedAt'] == original['startedAt'], 'Recovery differs from recorded attempt')
    C.require(case.get('design') is not None and case['design']['identity'] == candidates[0]['design']['identity']
              and case['design']['request']['body'] == candidates[0]['design']['request']['body'], 'Recovery intent changed')
    result = Results.assess(case)
    state = 'verified' if result['status'] == 'matched_supplied_evidence' else 'reconciliation_required'
    journal.record(scope['environment'], scope['id'], review['fingerprint'], state=state,
                   now=now, outcome=result['outcome'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--now', required=True)
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream: review = prepare(json.load(stream), now=args.now)
        # Never print private snapshots, ETags, comments, raw intent or decisions.
        print(json.dumps({**capabilities(), 'status': 'local_review_prepared',
                          'fingerprint': review['fingerprint'],
                          'rows': [{'requestKey': r['requestKey'], 'status': r['status']} for r in review['rows']]}, indent=2))
        return 1 if any(r['status'] == 'blocked' for r in review['rows']) else 0
    except (C.ContractError, KeyError, TypeError, ValueError, OSError):
        print(json.dumps({'status': 'blocked', 'failureClass': 'input_validation', 'executionEnabled': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
