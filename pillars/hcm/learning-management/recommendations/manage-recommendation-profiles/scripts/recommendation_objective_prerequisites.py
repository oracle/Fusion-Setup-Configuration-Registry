"""Qualify objective summary-run evidence through Core ESS, never submit jobs.

The routed host owns project/task/privilege checks. Supplied evidence is not
authenticated by the pure assessor; the live reader binds Core's target and
principal. Positive witnesses establish history, not recipient coverage.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

import argparse
import contextlib
from datetime import datetime, timedelta, timezone
import importlib.util
import io
import json
import re
from pathlib import Path
import sys
import time
from urllib.parse import urlparse

import recommendation_contract as C
import recommendation_discovery as D

JOB = 'JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/GenAISummaryGeneratorJob'
EXECUTION = 'GENERATE_SUMMARY_AND_PUBLISH_FOR_OBJECT_TYPE'
OBJECTS = {'jobs': 'ORA_GEN_AI_OBJ_TYPE_JOB', 'persons': 'ORA_GEN_AI_OBJ_TYPE_PERSON',
           'talent_profiles': 'ORA_PERSON_TALENT_PROFILE', 'skills': 'ORA_GEN_AI_OBJ_TYPE_SKILL'}
SUMMARY_REQUIREMENTS = {
    'Career role recommendations': [('jobs',), ('talent_profiles', 'persons')],
    'Skills based on nonskill attributes on talent profile': [('skills',)],
    'Skills similar to skills on talent profile': [('skills',)],
    'Skills popular with manager and peers': [],
    'Skills popular in careers of interest': [],
    'Skills based on current role gaps': [],
}


def requirements(choices):
    C.require(isinstance(choices, list) and bool(choices) and
              all(isinstance(x, str) and x in SUMMARY_REQUIREMENTS for x in choices),
              'Only the six declared ordinary objective flows use this qualifier')
    return {choice: SUMMARY_REQUIREMENTS[choice] for choice in choices}


def scope_check(scope):
    C.require(isinstance(scope, dict), 'Current workflow scope required')
    for key in ('environment', 'host', 'principal', 'runbook', 'task', 'inputFingerprint'):
        C.text(scope.get(key), key)
    C.require(scope['task'] == 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES' and
              urlparse(scope['host']).scheme == 'https' and bool(urlparse(scope['host']).netloc),
              'Wrong task or target')


def timestamp(value):
    # Python 3.9 accepts only three/six fractional digits; ESS also emits one/two.
    C.require(isinstance(value, str), 'Timestamp required')
    value = re.sub(r'\.(\d{1,6})(?=Z$|[+-]\d{2}:\d{2}$)',
                   lambda match: '.' + match[1].ljust(6, '0'), value)
    return D.stamp(value)


def validate_request_ids(request_ids):
    C.require(isinstance(request_ids, list) and len(request_ids) <= 100 and
              all(type(x) is int and x > 0 for x in request_ids), 'Invalid summary request IDs')


def witness(envelope, scope, now):
    C.require(envelope.get('scope') == scope, 'Summary evidence target, principal or input differs')
    observed = timestamp(envelope.get('observedAt', ''))
    C.require(0 <= (now - observed).total_seconds() <= 900, 'Summary observation is stale or future-dated')
    result = envelope['result']; audit = result['audit_summary']; execution = result['execution_result']
    C.require(audit.get('environment') == scope['environment'] and
              audit.get('rest_host') == urlparse(scope['host']).netloc and
              audit.get('submitted') is False and execution.get('submitted') is False,
              'Core summary read target or operation mismatch')
    payload = execution.get('status_payload'); summary = execution.get('status')
    C.require(isinstance(payload, dict) and isinstance(summary, dict), 'Full Core status required')
    ident = execution.get('requestId')
    C.require(type(ident) is int and ident > 0 and
              all(x.get('requestId') == ident for x in (audit, payload, summary)),
              'Summary request identity mismatch')
    C.require(payload.get('jobDefinitionId') == JOB and summary.get('jobDefinitionId') == JOB,
              'Not the exact summary generator job')
    C.require(execution.get('terminal') is True and execution.get('success') is True and
              summary.get('terminal') is True and summary.get('success') is True and
              payload.get('state') in ('SUCCEEDED', 'COMPLETED', 'FINISHED') and
              payload.get('state') == summary.get('state') and
              payload.get('cause') == summary.get('cause') == 'PROCESS_SUCCESS' and
              payload.get('processPhase') == 'Complete' and
              not any(x.get(k) for x in (payload, summary) for k in
                      ('errorType', 'errorWarningMessage', 'errorWarningDetail')) and
              not result.get('diagnostics', {}).get('timed_out_waiting'),
              'Summary job is not confirmed successful without warnings')
    completed = timestamp(payload.get('completedTime', ''))
    C.require(completed <= observed, 'Summary completion follows its observation')
    parameters = payload.get('requestParameters')
    C.require(isinstance(parameters, list) and parameters, 'Summary parameters unavailable')
    values = {}
    for row in parameters:
        C.require(isinstance(row, dict) and isinstance(row.get('name'), str) and
                  row['name'] not in values, 'Malformed or duplicate summary parameter')
        values[row['name']] = row.get('value')
    C.require(values.get('submit.argument3') == EXECUTION, 'Wrong summary execution phase')
    kinds = [kind for kind, code in OBJECTS.items() if values.get('submit.argument1') == code]
    C.require(len(kinds) == 1, 'Summary object type unavailable or unsupported; All is not a witness')
    return {'objectType': kinds[0], 'requestId': ident, 'completedTime': payload['completedTime'],
            'observedAt': envelope['observedAt']}


def assess(choices, envelopes, scope, *, now=None):
    scope_check(scope); needed = requirements(choices)
    now = now or datetime.now(timezone.utc)
    C.require(isinstance(envelopes, list) and len(envelopes) <= 100, 'At most 100 summary observations allowed')
    witnesses, rejected = {}, []
    for envelope in envelopes:
        try:
            item = witness(envelope, scope, now)
            witnesses.setdefault(item['objectType'], item)
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            rejected.append({'requestId': envelope.get('result', {}).get('execution_result', {}).get('requestId')
                             if isinstance(envelope, dict) else None, 'reason': str(exc)})
    missing = {choice: [list(alternatives) for alternatives in groups
                        if not any(kind in witnesses for kind in alternatives)]
               for choice, groups in needed.items()}
    missing = {k: v for k, v in missing.items() if v}
    return {'status': 'blocked' if missing else 'passed', 'scope': scope,
            'summaryHistoryVerified': not missing, 'missing': missing,
            'witnesses': list(witnesses.values()), 'rejectedObservations': rejected,
            'completeHistorySearched': False, 'recipientCoverageVerified': False,
            'matchingServiceHealthVerified': False, 'executionEnabled': False,
            'nextAction': 'Provide exact qualifying summary request IDs or resolve the prerequisite; do not submit jobs implicitly.' if missing else
                          'Continue current configuration, reference and Core immutable-preview checks.'}


class CoreSummaryReads:
    def __init__(self, scope):
        scope_check(scope)
        self.identity = D.CoreReads(scope['host'])
        C.require(self.identity.principal == scope['principal'], 'Authenticated principal differs')
        self.scope = scope

    def core_context(self):
        path = self.identity.repo / 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py'
        spec = importlib.util.spec_from_file_location('objective_core_ess', path)
        core = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = core
        spec.loader.exec_module(core)
        props = learning_security.checked_properties(core.read_properties(self.identity.properties))
        C.require(props.get('environment') == self.scope['environment'] and
                  props.get('restBaseUrl', '').rstrip('/') == self.scope['host'], 'Configured target changed')
        with contextlib.redirect_stdout(io.StringIO()):
            token = core.get_access_token(props, token_cache='auto', open_browser=False, callback_timeout=30)
        return core, props, token

    def status(self, ident):
        """Use Core's supported API with an explicit parameter projection."""
        core, props, token = self.core_context()
        payload = core.get_job_request(props, token, ident, timeout=30,
            fields=list(core.DEFAULT_STATUS_FIELDS) + ['requestParameters', 'errorWarningDetail']).body
        return core.build_result(props=props, request_id=ident, submitted=False,
                                 submit_response=None, location=None, status=payload,
                                 wait_seconds=0, poll_interval=10)

    def discover(self, choices):
        """Bounded parameter-aware history search through Core's ESS transport.

        The recent-job CLI returns only the first 200 requests. The documented
        application query supports pages; inspect candidates in memory, and
        independently reread only a qualifying witness of each needed type.
        """
        core, props, token = self.core_context()
        since = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
        query = {'q': f'jobDefinitionId eq "{JOB}" and submissionTime ge "{since}"',
                 'orderBy': 'submissionTime:asc',
                 'fields': ','.join(list(core.DEFAULT_STATUS_FIELDS) + ['requestParameters', 'errorWarningDetail'])}
        envelopes, seen, failures = [], set(), []
        started = time.monotonic()
        for index in range(1, 21):
            if time.monotonic() - started >= 180:
                break
            body = core.request_json(props, core.build_url(props,
                '/ess/rest/scheduler/v1/query/EarHcmEss/requests', {**query, 'pageIndex': str(index)}),
                method='GET', access_token=token, timeout=30).body
            C.require(body.get('pageIndex') == index and isinstance(body.get('items'), list) and
                      body.get('count') == len(body['items']), 'Malformed or nonadvancing summary-history page')
            if not body['items']:
                break
            needed = {kind for groups in requirements(choices).values() for group in groups for kind in group}
            for row in body['items']:
                ident = row.get('requestId')
                C.require(type(ident) is int and ident > 0 and ident not in seen and row.get('jobDefinitionId') == JOB,
                          'Duplicate, wrong-job or invalid history candidate')
                seen.add(ident)
                result = core.build_result(props=props, request_id=ident, submitted=False,
                    submit_response=None, location=None, status=row, wait_seconds=0, poll_interval=10)
                envelope = {'scope': self.scope, 'observedAt': datetime.now(timezone.utc).isoformat(), 'result': result}
                if result['execution_result']['terminal'] and (
                    result['execution_result']['success'] is not True or row.get('errorWarningMessage')):
                    failures.append({'requestId': ident, 'state': row.get('state')})
                try:
                    candidate = witness(envelope, self.scope, datetime.now(timezone.utc))
                except (ValueError, TypeError, KeyError, AttributeError):
                    continue
                present = {w['objectType'] for w in assess(choices, envelopes, self.scope)['witnesses']}
                if candidate['objectType'] not in needed - present:
                    continue
                fresh = self.status(ident)
                envelopes.append({'scope': self.scope, 'observedAt': datetime.now(timezone.utc).isoformat(), 'result': fresh})
                qualified = assess(choices, envelopes, self.scope)
                if qualified['status'] == 'passed':
                    return {**qualified, 'historyPagesRead': index, 'observedFailedRequests': failures}
        return {**assess(choices, envelopes, self.scope), 'historyPagesRead': index,
                'observedFailedRequests': failures, 'lookupBudgetExceeded': time.monotonic() - started >= 180}

    def qualify(self, choices, request_ids=None):
        if not any(requirements(choices).values()):
            return assess(choices, [], self.scope)
        if request_ids is None:
            return self.discover(choices)
        validate_request_ids(request_ids)
        envelopes = []; started = time.monotonic()
        for ident in dict.fromkeys(request_ids):
            if time.monotonic() - started >= 180:
                result = assess(choices, envelopes, self.scope)
                result['lookupBudgetExceeded'] = True
                return result
            result = self.status(ident)
            envelopes.append({'scope': self.scope, 'observedAt': datetime.now(timezone.utc).isoformat(), 'result': result})
            qualified = assess(choices, envelopes, self.scope)
            if qualified['status'] == 'passed':
                return qualified
        return assess(choices, envelopes, self.scope)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private choices/scope and optional exact requestIds')
    parser.add_argument('--dry-run', action='store_true', help='Validate local shape only; no auth or reads')
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text())
        scope_check(data['scope']); requirements(data['choices'])
        if 'requestIds' in data:
            validate_request_ids(data['requestIds'])
        if args.dry_run:
            result = {'status': 'local_ready', 'liveReady': False, 'externalCalls': 0,
                      'requirements': requirements(data['choices'])}
        else:
            result = CoreSummaryReads(data['scope']).qualify(data['choices'], data.get('requestIds'))
        print(json.dumps(result, indent=2))
        return 1 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, AttributeError, OSError, RuntimeError):
        print(json.dumps({'status': 'blocked', 'executionEnabled': False,
                          'message': 'Objective prerequisite check failed; validate scope and Core read access.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
