#!/usr/bin/env python3
"""Assess supplied processing and outcome evidence offline; never execute or retry.

Core owns transport and provenance capture. This module checks consistency of
that evidence, not its authenticity, and never confers execution or release authority.
"""
import argparse
import json
from urllib.parse import urlsplit

import recommendation_contract as C
import recommendation_outcome as O

FAILURES = {'ERROR', 'FAILED', 'CANCEL', 'CANCELED', 'CANCELLED', 'EXPIRED'}
PENDING = {'WAIT', 'WAITING', 'READY', 'RUNNING', 'PAUSED', 'BLOCKED', 'HOLD',
           'SCHEDULED', 'PENDING', 'QUEUED', 'RETRYING'}
TIMEOUTS = {'TIMEOUT', 'TIMED_OUT'}
SUCCESS = {'SUCCEEDED', 'SUCCESS', 'COMPLETE', 'COMPLETED', 'FINISHED'}
REASONS = {'ORA_AUTO_WITHD_NO_ACCESS', 'ORA_AUTO_WITHD_ENGMT_EXISTS'}


def identity(value):
    C.require(type(value) in (str, int), 'Invalid request identity')
    return C.identifier(str(value), 'request identity')


def processing(request):
    """Inspect exactly the declared jobs, without asserting a complete ESS tree."""
    expected = request['expected']
    host = C.text(expected['environmentHost'], 'environmentHost')
    C.require(urlsplit('https://' + host).hostname == host and '/' not in host,
              'Expected an environment hostname')
    C.identifier(expected['profileId'], 'profileId')
    root = identity(expected['rootRequestId'])
    required = [identity(v) for v in expected['requestIds']]
    C.require(root in required and len(set(required)) == len(required), 'Invalid job scope')
    jobs, seen = [], set()
    for observation in request['jobs']:
        C.date(observation['observedAt'], 'observedAt')
        result = observation['result']
        run, audit = result['execution_result'], result['audit_summary']
        status = run['status']
        key = identity(run['requestId'])
        C.require(key in required and key not in seen, 'Unexpected or duplicate job')
        C.require(identity(status['requestId']) == key == identity(audit['requestId'])
                  and audit['rest_host'] == host, 'Job identity or environment mismatch')
        seen.add(key)
        raw = run.get('status_payload')
        C.require(isinstance(raw, dict) and bool(raw), 'Missing raw Core job status')
        C.require(identity(raw['requestId']) == key
                  and all(raw.get(k) == status.get(k) for k in ('state', 'cause')),
                  'Raw and normalized job status differ')
        state = str(status.get('state') or '').strip().upper()
        cause = str(status.get('cause') or '').strip().upper()
        error_present = any(source.get(field) for source in (raw, status) for field in
                            ('errorType', 'errorWarningMessage', 'errorWarningDetail'))
        timed_out = result.get('diagnostics', {}).get('timed_out_waiting') is True
        if state in TIMEOUTS or cause in ('PROCESS_TIMEOUT', 'PROCESS_TIMED_OUT'):
            outcome, failure = 'timed_out', 'process timeout'
        elif state in FAILURES or (cause not in ('', 'NON_TERMINAL', 'PROCESS_SUCCESS')
                                  and not cause.endswith('_WARNING')):
            outcome, failure = 'failed', 'process failed'
        elif timed_out and state in PENDING:
            outcome, failure = 'timed_out', 'process timeout'
        elif state == 'WARNING' or cause.endswith('_WARNING') or error_present:
            outcome, failure = 'warning', 'process failed'
        elif (state in SUCCESS and cause in ('', 'NON_TERMINAL', 'PROCESS_SUCCESS')
              and run.get('terminal') is True
              and (state in ('SUCCEEDED', 'SUCCESS') or status.get('completedTime'))):
            if status.get('completedTime'):
                C.date(status['completedTime'], 'completedTime')
            outcome, failure = 'succeeded', None
        elif state in PENDING and cause in ('', 'NON_TERMINAL'):
            outcome, failure = 'pending', None
        else:
            outcome, failure = 'unknown', 'input validation'
        summary_conflict = outcome == 'succeeded' and run.get('success') is not True
        # Reconcile only the documented compact-response false failure. Keep
        # Core's flags and the disagreement visible; never alter its envelope,
        # invent completion fields or turn other conflicts into success.
        compact_success_reconciled = (
            summary_conflict and state == 'SUCCEEDED' and cause == ''
            and run.get('success') is False and status.get('success') is False
            and status.get('terminal') is True
            and not any(source.get(field) for source in (raw, status)
                        for field in ('completedTime', 'processPhase'))
            and result.get('diagnostics', {}).get('timed_out_waiting') is False
        )
        jobs.append({'requestId': key, 'state': state, 'cause': cause,
                     'status': outcome, 'failureClass': failure,
                     'summaryDisagreement': summary_conflict,
                     'summaryDisagreementReconciled': compact_success_reconciled,
                     'coreReportedSuccess': run.get('success'),
                     'diagnosticPresent': error_present,
                     'observedAt': observation['observedAt']})
    missing = sorted(set(required) - seen)
    kinds = {j['status'] for j in jobs}
    if 'failed' in kinds:
        status = 'failed'
    elif 'timed_out' in kinds:
        status = 'timed_out'
    elif missing or 'unknown' in kinds or any(j['summaryDisagreement'] and not
                                            j['summaryDisagreementReconciled'] for j in jobs):
        status = 'blocked'
    elif 'warning' in kinds:
        status = 'warning'
    elif 'pending' in kinds:
        status = 'pending'
    else:
        status = 'succeeded'
    return {'status': status, 'jobs': jobs, 'missingRequestIds': missing,
            'scopedJobsSucceeded': status == 'succeeded', 'completeJobTreeVerified': False,
            'generationVerified': False, 'automaticRetry': False,
            'nextAction': ('Inspect generation evidence' if status == 'succeeded' else
                           'Inspect the existing request and its logs; reconcile before any new action'),
            'exitCode': 0 if status == 'succeeded' else 1}


def trace(request, value):
    """Require an exact scoped, complete log extract with retained provenance."""
    expected = request['expected']
    C.require(value['environmentHost'] == expected['environmentHost']
              and value['profileId'] == expected['profileId']
              and identity(value['rootRequestId']) == identity(expected['rootRequestId']),
              'Trace belongs to another environment, profile or root job')
    ids = [identity(v) for v in value['requestIds']]
    C.require(ids and len(set(ids)) == len(ids)
              and set(ids) <= {identity(v) for v in expected['requestIds']},
              'Uninspected or duplicate trace jobs')
    C.require(value.get('complete') is True and value.get('errors') == [],
              'Incomplete or failed processing trace')
    C.require(value.get('sourceKind') == 'ess-process-log', 'Unsupported trace source')
    C.text(value['sourceRef'], 'sourceRef')
    digest = value['sha256']
    C.require(isinstance(digest, str) and len(digest) == 64
              and all(c in '0123456789abcdef' for c in digest), 'Invalid source digest')
    C.date(value['observedAt'], 'observedAt')


def event_window(value, outcome):
    C.require(C.date(outcome['windowStart'], 'windowStart') <=
              C.date(value['eventAt'], 'eventAt') <=
              C.date(outcome['windowEnd'], 'windowEnd'), 'Trace event outside observation window')


def creation_time_basis(outcome, row, lineage):
    """Keep raw dates intact; use exact traced creation time only with date evidence."""
    recommended = C.date(row['recommendedDate'], 'recommendedDate')
    start, end = (C.date(outcome[k], k) for k in ('windowStart', 'windowEnd'))
    if start <= recommended <= end:
        return 'recommendedDate'
    precision = outcome.get('recommendedDateEvidence', {})
    C.require(isinstance(precision, dict), 'Invalid date precision evidence')
    C.require(precision.get('precision') == 'date'
              and precision.get('field') == 'recommendedDate',
              'Outcome timestamp outside window')
    C.text(precision.get('sourceRef'), 'date precision sourceRef')
    C.text(precision.get('basis'), 'date precision basis')
    digest = precision.get('sha256')
    C.require(isinstance(digest, str) and len(digest) == 64
              and all(c in '0123456789abcdef' for c in digest),
              'Invalid date precision source digest')
    C.date(precision.get('observedAt'), 'date precision observedAt')
    C.require((recommended.hour, recommended.minute, recommended.second,
               recommended.microsecond) == (0, 0, 0, 0),
              'Date precision conflicts with non-midnight outcome')
    event = C.date(lineage['eventAt'], 'eventAt')
    C.require(event.astimezone(recommended.tzinfo).date() == recommended.date(),
              'Creation event conflicts with outcome calendar date')
    # The caller has already verified exact lineage, a new active identity and
    # the trace event against the original observation window. Never rewrite
    # the response date or broaden that window to make O.verify return true.
    return 'creationTrace'


def exclusion(request, case):
    trace(request, case['trace'])
    outcome, decision = case['outcome'], case['trace']['decision']
    event_window(case['trace'], outcome)
    expected = outcome['expected']
    for key in ('personId', 'learningItemId', 'learningItemNumber'):
        C.require(decision[key] == expected[key], 'Exclusion is for another learner/item')
    C.require(decision['action'] == 'skipped' and decision['reason'] in REASONS,
              'Missing supported explicit skip decision')
    C.require(case.get('resourceEligible') is True, 'Resource eligibility is unverified')
    if decision['reason'] == 'ORA_AUTO_WITHD_NO_ACCESS':
        access = case['accessCheck']
        trace(request, access)
        event_window(access, outcome)
        C.require(set(map(identity, access['requestIds'])) &
                  set(map(identity, case['trace']['requestIds'])),
                  'Access check is not correlated to the decision worker')
        C.require(all(access[k] == expected[k] for k in
                      ('personId', 'learningItemId', 'learningItemNumber')),
                  'Access check is for another learner/item')
        C.require(access.get('status') == 'completed' and access.get('allowed') is False,
                  'No completed negative effective-access check')
    else:
        C.require(case.get('qualifyingEngagementVerified') is True,
                  'Qualifying engagement is unverified')
    # Validate the window as well as every page, and retain changes to old rows.
    O.verify(outcome)
    before, after = O.rows(outcome['beforePages'], expected), O.rows(outcome['afterPages'], expected)
    unchanged = before == after
    existing_active = any(r['withdrawnDate'] is None and r['recommendationStatus'] in
                          ('ORA_WLF_RECOM_STATUS_NEW', 'ORA_WLF_RECOM_STATUS_READ')
                          for r in before.values())
    observed = unchanged and not existing_active
    return {'status': ('exclusion_observed' if observed else
                       'existing_active_baseline' if unchanged else 'outcome_changed'),
            'reason': decision['reason'], 'baselineUnchanged': unchanged,
            'exclusionObserved': observed, 'automaticDeliveryObserved': False}


def automatic(request, case):
    trace(request, case['trace'])
    counts = case['trace']['counts']
    C.require(set(counts) <= {'recipients', 'categories', 'aggregates',
                              'aggregationInputs', 'generatedResults'}, 'Unknown automatic count')
    for name in ('recipients', 'categories', 'aggregates'):
        C.require(type(counts[name]) is int and counts[name] >= 0, 'Invalid automatic counts')
    for name in ('aggregationInputs', 'generatedResults'):
        if name in counts:
            C.require(type(counts[name]) is int and counts[name] >= 0, 'Invalid stage count')
    inputs, generated = counts.get('aggregationInputs'), counts.get('generatedResults')
    C.require(inputs != 0 or counts['aggregates'] == 0, 'Aggregates without aggregation inputs')
    C.require(not (counts['categories'] == 0 and counts['aggregates'] > 0),
              'Aggregates without categories')
    C.require(not generated or all(counts[k] > 0 for k in ('recipients', 'categories', 'aggregates')),
              'Generated results contradict an empty upstream stage')
    if counts['recipients'] == 0:
        C.require(counts['categories'] == counts['aggregates'] == 0, 'Results without recipients')
        stage = 'zero_recipients'
    elif counts['categories'] == 0:
        stage = 'zero_categories'
    elif inputs == 0:
        stage = 'zero_aggregation_inputs'
    elif counts['aggregates'] == 0:
        stage = 'zero_aggregates'
    elif generated == 0:
        stage = 'zero_generated_results'
    else:
        stage = 'outcomes_required'
    generation_stage = stage
    observations = case.get('outcomes', [])
    seen, deliveries, traced_dates = set(), 0, 0
    for outcome in observations:
        e = outcome['expected']
        pair = (e['personId'], e['learningItemId'])
        C.require(pair not in seen, 'Duplicate automatic outcome pair')
        seen.add(pair)
        result = O.verify(outcome)
        before, after = O.rows(outcome['beforePages'], e), O.rows(outcome['afterPages'], e)
        lineage = outcome.get('creationTrace')
        if lineage is not None:
            trace(request, lineage)
            event_window(lineage, outcome)
            C.require(all(lineage[k] == e[k] for k in ('personId', 'learningItemId', 'learningItemNumber'))
                      and lineage['action'] == 'created', 'Wrong creation lineage')
            key = C.identifier(lineage['recommendationId'], 'recommendationId')
            C.require(key in after and key not in before, 'Creation lineage has no new outcome')
            row = after[key]
            C.require(row['recommendationStatus'] == 'ORA_WLF_RECOM_STATUS_NEW'
                      and row['withdrawnDate'] is None, 'Created outcome is not active')
            C.require(result['newlyAccessibleActiveCount'] == 1,
                      'Creation lineage has an ambiguous active outcome delta')
            basis = creation_time_basis(outcome, row, lineage)
            C.require(stage == 'outcomes_required', 'Creation contradicts zero-stage evidence')
            deliveries += 1
            traced_dates += basis == 'creationTrace'
        elif result['newlyAccessibleActiveCount']:
            stage = 'unattributed_outcome'
    C.require(generated is None or deliveries <= generated,
              'Attributed deliveries exceed the generated-result count')
    C.require(len({person for person, item in seen}) <= counts['recipients'],
              'Observed recipients exceed the processing count')
    return {'status': 'delivery_observed' if deliveries == len(observations) and deliveries else stage,
            'counts': counts, 'generationStage': generation_stage,
            'aggregationInputCountKnown': inputs is not None,
            'generatedResultCountKnown': generated is not None,
            'observedPairCount': len(observations),
            'attributedDeliveryCount': deliveries,
            'dateOnlyTraceDeliveryCount': traced_dates,
            'automaticDeliveryObserved': bool(deliveries) and deliveries == len(observations),
            'zeroResultCauseVerified': False,
            'scope': 'Observed pairs only; zero-stage counts locate where generation stopped, not its cause'}


def assess(request):
    process = processing(request)
    cases = []
    for case in request.get('cases', []):
        C.require(case['kind'] in ('exclusion', 'automatic'), 'Unknown processing check')
        if not process['scopedJobsSucceeded']:
            cases.append({'status': 'processing_unresolved', 'kind': case['kind']})
            continue
        try:
            result = (exclusion if case['kind'] == 'exclusion' else automatic)(request, case)
        except (C.ContractError, KeyError, TypeError, ValueError):
            result = {'status': 'blocked', 'failureClass': 'input validation',
                      'message': 'Incomplete, contradictory or mismatched case evidence'}
        cases.append({**result, 'kind': case['kind']})
    passed = bool(cases) and all(c['status'] in ('exclusion_observed', 'delivery_observed') for c in cases)
    errors = [{'requestId': j['requestId'], 'failureClass': j['failureClass'], 'status': j['status']}
              for j in process['jobs'] if j['failureClass']]
    errors.extend({'caseIndex': i, 'failureClass': c['failureClass'], 'status': c['status']}
                  for i, c in enumerate(cases) if c.get('failureClass'))
    return {'status': 'observed' if passed else 'incomplete', 'processing': process, 'cases': cases,
            'learnerUIVerified': False, 'endToEndVerified': False, 'executionEnabled': False,
            'automaticRetry': False, 'errors': errors, 'exitCode': 0 if passed else 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private captured evidence JSON')
    parser.add_argument('--dry-run', action='store_true', help='Offline assessment; all runs are read-only')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            result = assess(json.load(stream))
    except (C.ContractError, KeyError, TypeError, ValueError, OSError):
        result = {'status': 'blocked', 'failureClass': 'input validation',
                  'message': 'Incomplete, mismatched or unsupported processing evidence',
                  'automaticRetry': False, 'executionEnabled': False, 'exitCode': 1}
    print(json.dumps(result))
    return result['exitCode']


if __name__ == '__main__':
    raise SystemExit(main())
