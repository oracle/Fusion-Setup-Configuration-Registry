"""Compose qualified non-file criteria for one Community and one Core load.

Owners retain source resolution and business readback. This adapter never starts
child sessions, writes to Fusion, fabricates a dynamic roster or approves a load.
"""
from copy import deepcopy
import uuid

import community_addition_batch as A
import community_group_membership_session as G
import community_native_membership_session as N
import community_analysis_session as Q
import community_hierarchy_membership_session as O
import community_membership_session_runner as H
from community_membership_ess_lookup import diagnostic

require, fingerprint = H.require, H.fingerprint
CONTRACT = 'community_mixed_membership_v1'
OWNERS = {'User Group': G, 'Worker assignment filtered list': N,
          'Learning assignment filtered list': N, 'Analysis report': Q,
          'Directs': O, 'Hierarchy manager': O}


def normalize(entries):
    require(isinstance(entries, list) and 2 <= len(entries) <= len(OWNERS),
            'Select two to six non-CSV sources for one Community.')
    result, methods = [], set()
    for entry in entries:
        require(isinstance(entry, dict) and entry.get('method') in OWNERS,
                'Unsupported combined source. CSV uses the separate two-stage file route.')
        method = entry['method']
        require(method not in methods, 'Use each source method once in this combined request.')
        methods.add(method)
        intent = ({'method': method, **G.C.normalize({k: v for k, v in entry.items() if k != 'method'})}
                  if method == 'User Group' else N.N.C.normalize(entry)[0])
        result.append(intent)
    require(len({(e['role'], e['evaluation'], e['withdraw']) for e in result}) == 1,
            'Combined sources must use the same role, evaluation and withdrawal settings.')
    return result


def owner_intent(entry):
    return {k: deepcopy(v) for k, v in entry.items() if k != 'method' or entry['method'] != 'User Group'}


def prepare(project, task, number, entries, *, preparers=None):
    """Workflow-selected read-only preparation; keep the returned cases private."""
    normalized = normalize(entries)
    require(task in H.processing.TASKS and isinstance(number, str) and number,
            'Select an exact Community and its owning task.')
    cases = []
    for entry in normalized:
        method, owner = entry['method'], OWNERS[entry['method']]
        resolver = (preparers or {}).get(method) or (
            G.L.prepare_membership if owner is G else N.N.prepare_membership if owner is N
            else owner.Q.prepare_membership)
        _, case = resolver(project, task, number, owner_intent(entry))
        cases.append({'method': method, 'case': owner.stable(case)})
    binding = {'contract': CONTRACT, 'task': task, 'number': number,
               'environment': cases[0]['case']['environment'],
               'binding': deepcopy(cases[0]['case']['binding']), 'cases': cases}
    validate_binding(binding)
    return normalized, binding


def validate_binding(binding):
    require(binding.get('contract') == CONTRACT and binding.get('task') in H.processing.TASKS,
            'Invalid combined membership binding.')
    cases = binding['cases']
    entries = [{'method': item['method'], **item['case']['intent']} for item in cases]
    require(normalize(entries) == entries, 'Combined membership intent changed.')
    baselines, detailed = [], []
    for item, entry in zip(cases, entries):
        case = item['case']
        require(case['task'] == binding['task'] and case['number'] == binding['number']
                and case['binding'] == binding['binding'] and case['environment'] == binding['environment']
                and case['status'] == 'ready_for_session_validation'
                and case['intent'] == owner_intent(entry), 'Source target or readiness differs.')
        before = case['baseline']
        baselines.append({'parent': before['parent'],
                          'roles': sorted(before['roles'], key=lambda r: str(r['userAccessNumber']))})
        if 'settings' in before:
            detailed.append({k: before[k] for k in ('settings', 'criteria')})
        # Per-source preservation must not mistake another source's supersession
        # for damage. Keep that transition on the existing single-source route.
        require(entry['role'] != 'Required' or not any(
            r['userAccessType'] == H.processing.ROLES['voluntary']
            and r['userAccessStatus'] == G.R.ACTIVE for r in before['roles']),
            'Existing active Voluntary roles require separate supersession verification.')
        section = case['section']
        require(section['discriminator'] == 'membershipCriteria' and len(section['rows']) == 1,
                'Each combined source must produce exactly one native criterion.')
        row = dict(zip(section['headers'], section['rows'][0]))
        require(len(row) == len(section['headers']) == len(section['rows'][0])
                and row.get('RestAction') == 'POST' and row.get('learningItemNumber') == binding['number']
                and 'membershipCriteriaId' not in row, 'Only new criteria for the exact parent may be combined.')
    require(all(b == baselines[0] for b in baselines) and detailed
            and all(b == detailed[0] for b in detailed),
            'Community baseline changed between source preparations; prepare again.')


def section(binding):
    """One union header; absent source-specific fields stay blank, never guessed."""
    validate_binding(binding)
    rows = [dict(zip(c['case']['section']['headers'], c['case']['section']['rows'][0]))
            for c in binding['cases']]
    headers = sorted({key for row in rows for key in row})
    return {'discriminator': 'membershipCriteria', 'headers': headers,
            'rows': [[row.get(key, '') for key in headers] for row in rows]}


def dat(binding):
    """Render source for Core capture, never an approved or directly submitted payload."""
    return A.S.batch.dat(A.seal({'batches': [{'batch_id': 'mixed', 'section': section(binding)}]}), 'mixed')


def evaluate(event, *, project, task, number, entries, return_binding=False, preparers=None):
    _, binding = prepare(project, task, number, entries, preparers=preparers)
    combined = section(binding)
    H.relationships.S.compare(event, task, [('membershipCriteria',
        [dict(zip(combined['headers'], row)) for row in combined['rows']])])
    results = []
    # Projection is allowed only after every captured column and row matches.
    for item in binding['cases']:
        owner, case = OWNERS[item['method']], item['case']
        result = owner.evaluate(A.project_event(event, [case['section']]), project=project,
            task=task, number=number, intent=case['intent'], return_binding=True,
            prepare=lambda *a, _case=case, **kw: (None, deepcopy(_case)))
        require(result['membership_binding'] == case, 'Source evaluator binding changed.')
        results.append(result)
    result = A.S.batch.combine(results, [c['method'] for c in binding['cases']])
    if return_binding:
        result['membership_binding'] = binding
    return result


def expected_roles(binding):
    """Deduplicate known roles; dynamic audiences remain unknown until readback."""
    result = {}
    for item in binding['cases']:
        case = item['case']
        people = (case['group']['participant_ids'] if item['method'] == 'User Group'
                  else case['source'].get('population', {}).get('person_ids', []))
        for pid in people:
            key = (case['number'], str(pid), G.C.ROLES[case['intent']['role']])
            result[key] = dict(zip(('community_number', 'person_id', 'role'), key))
    return list(result.values())


def observe_case(reads, item, *, task, target, operation_ref):
    """Call the owning readback only; no child approval, load or ESS session."""
    owner, case = OWNERS[item['method']], item['case']
    if owner is G:
        return G.observe_case(reads, case, task=task, target=target, operation_ref=operation_ref)
    kind = 'native' if owner is N else 'analysis' if owner is Q else 'hierarchy'
    cls = N.NativeSession if owner is N else Q.AnalysisSession if owner is Q else O.HierarchySession
    reader = cls.__new__(cls)
    reader.case, reader.target, reader.operation_ref = deepcopy(case), deepcopy(target), operation_ref
    reader.intent = {'task': task, 'number': case['number']}
    observed = reader.observe_roles(reads)
    return getattr(reader, kind + '_outcome'), observed


class MixedSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, number, entries, evaluator=evaluate):
        require(handle is not None, 'Use an active Core session.')
        self.handle, self.event, self.evaluator = handle, deepcopy(event), evaluator
        self.intent = dict(project=project, task=task, number=number,
                           entries=normalize(entries), operation='add_member')
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        validate_binding(self.binding)
        require(self.binding['task'] == task and self.binding['number'] == number
                and [{'method': c['method'], **c['case']['intent']} for c in self.binding['cases']]
                    == self.intent['entries'], 'Combined intent differs from the validated sources.')
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.expected_roles = expected_roles(self.binding)
        self.load_row_count = len(self.binding['cases'])
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'], 'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-mixed-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member', self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval, self.validated_at = 'validated', None, None, H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'task', 'number', 'entries')}

    def preview(self, handle, event):
        result = super().preview(handle, event)
        result['membership_summary'] = {
            'source_count': self.load_row_count, 'known_unique_roles': len(self.expected_roles),
            'methods': [c['method'] for c in self.binding['cases']],
            'summary': 'Save these membership sources together. People selected by reports or reporting '
                       'relationships are confirmed after processing. Every source and its resulting '
                       'memberships must be checked before completion. CSV is handled separately.'}
        return result

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
                and command['command'] == 'approve' and command['user_authorized'] is True
                and command['ess_decision'] in ('approve', 'defer', 'load_only'), 'Current exact approval required.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding
                and H.capture_digest(self.event, self.binding) == self.source_sha256,
                'A source, baseline, mapping or target changed; prepare a fresh combined preview.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                         if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': CONTRACT,
                'expected_count': self.load_row_count, 'known_role_count': len(self.expected_roles)}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=CONTRACT, load_row_count=self.load_row_count,
                          mixed_binding=deepcopy(self.binding))
        return self.redacted('accepted')

    @classmethod
    def validate_recovery_roles(cls, saved):
        require(saved.get('batch_contract') == CONTRACT
                and saved['expected_roles'] == expected_roles(saved['mixed_binding']),
                'Retained known roles changed; do not fabricate a dynamic audience.')

    @classmethod
    def restore(cls, saved, *, task, number):
        binding = saved['mixed_binding']
        validate_binding(binding)
        require(binding['task'] == task and binding['number'] == number
                and fingerprint(binding) == saved['binding_sha256']
                and saved['load_row_count'] == len(binding['cases'])
                and saved['operation'] == 'add_member'
                and saved['target'] == {'environment': binding['environment'],
                    'origin': binding['binding']['serverUrl'].rstrip('/')}
                and saved['runbook_ref'] == str(binding['binding']['workerJourneyId']),
                'Retained combined target or source binding changed.')
        value = super().restore(saved, task=task, number=number)
        value.binding, value.load_row_count = deepcopy(binding), saved['load_row_count']
        return value

    def observe_roles(self, reads):
        outcomes, pending, waiting, errors = [], [], [], []
        for item in self.binding['cases']:
            try:
                outcome, observed = observe_case(reads, item, task=self.intent['task'],
                    target=self.target, operation_ref=self.operation_ref)
                require(observed.get('complete') is True and observed.get('target') == self.target
                        and observed.get('operation_ref') == self.operation_ref and outcome.get('preserved') is True,
                        'Incomplete or mismatched source readback.')
            except Exception as exc:
                # Retain independent successes without granting processing or
                # replay permission. Do not echo potentially sensitive API text.
                failure = {'method': item['method'], 'status': 'pending_verification',
                           'preserved': False, 'error_type': type(exc).__name__,
                           **diagnostic(exc, 'source_readback')}
                errors.append(failure)
                outcomes.append(failure)
                continue
            outcomes.append({'method': item['method'], **deepcopy(outcome)})
            if outcome['status'] != 'verified':
                pending.append(observed.get('pending_assignment_verified') is True
                               and not outcome.get('assignment_error_count', 0))
                waiting.append(observed.get('awaiting_profile') is True
                               and not outcome.get('assignment_error_count', 0))
        self.mixed_outcomes = outcomes
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': not errors,
                'row_outcomes': deepcopy(outcomes), 'diagnostics': deepcopy(errors),
                'awaiting_profile': not errors and any(waiting)
                    and all(p or w for p, w in zip(pending, waiting)),
                'pending_assignment_verified': not errors and bool(pending) and all(pending)}

    def reconcile_failed_load(self, reads):
        """Inspect partial saves; never submit ESS or create another load."""
        observed = self.observe_roles(reads)
        return {**observed, 'status': 'reconciliation_required', 'automatic_retry': False,
                'load_attribution_verified': False}

    def outcome(self, observed):
        outcomes = observed.get('row_outcomes')
        require(observed.get('complete') is True and outcomes == getattr(self, 'mixed_outcomes', None)
                and isinstance(outcomes, list) and len(outcomes) == self.load_row_count,
                'Use current readback for every combined source.')
        verified = sum(o['status'] == 'verified' and o['preserved'] is True
                       and not o.get('assignment_error_count', 0) for o in outcomes)
        # These counts are criteria, not people: overlapping populations must
        # not inflate a purported unique audience count.
        return {'status': 'verified' if verified == self.load_row_count else 'pending',
                'expected_count': self.load_row_count, 'active_count': verified,
                'verification_basis': 'Every criterion and its independently checked membership result'}

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Combined load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], self.load_row_count)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.processing.continue_processing(saved, approval=self.approval,
            outcome_evaluator=self.outcome, **kwargs)
        outcomes = deepcopy(getattr(self, 'mixed_outcomes', []))
        if any(o.get('assignment_error_count', 0) for o in outcomes):
            result = {**result, 'status': 'reconciliation_required', 'failure_class': 'process failed',
                      'reason': 'Assignment errors require reconciliation; never repeat the combined load.'}
        return {**result, 'load': load, 'criteria': outcomes}
