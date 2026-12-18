"""Native analysis adapter; Core owns load approval and ESS transport."""
from copy import deepcopy
import uuid

import community_analysis_membership as Q
import community_membership_session_runner as H

require, fingerprint = Q.require, Q.fingerprint
CONTRACT = 'community_analysis_membership_v1'


def stable(prepared):
    return {k: deepcopy(prepared[k]) for k in ('task', 'number', 'binding', 'environment',
            'intent', 'mapping', 'source', 'baseline', 'section', 'selection', 'status', 'readback_route', 'baseline_report_names')}


def evaluate(event, *, project, task, number, intent, return_binding=False,
             prepare=Q.prepare_membership):
    rules = H.relationships.S
    plan = rules.task_plan(event, task)
    _, prepared = prepare(project, task, number, intent)
    require(prepared['status'] == 'ready_for_session_validation',
            'A matching analysis criterion exists; reconcile it without another create.')
    section = prepared['section']
    rules.compare(event, task, [(section['discriminator'],
                  [dict(zip(section['headers'], row)) for row in section['rows']])])
    result = rules.results(plan, {name: 'Exact Analysis report, parent access, native criterion '
        'mapping, defaults, profile result route and captured row checked. Audience determined by Fusion.'
        for name in H.relationships.FILES}, 'One native analysis criterion; complete result and role '
        'readback follows processing. Advance workforce population is unverified. The audience is not known before processing.')
    if return_binding:
        result['membership_binding'] = stable(prepared)
    return result


class AnalysisSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, number, intent, evaluator=evaluate):
        require(handle is not None and task in H.processing.TASKS, 'Use an active Community Core session.')
        normalized, _ = Q.C.normalize(intent)
        require(normalized['method'] in (Q.METHOD,), 'Select a native analysis method.')
        self.handle, self.event, self.evaluator = handle, deepcopy(event), evaluator
        self.intent = dict(project=project, task=task, number=number, intent=normalized, operation='add_member')
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        require(self.binding['task'] == task and self.binding['number'] == number
                and self.binding['intent'] == normalized, 'Analysis target changed.')
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.case, self.load_row_count = deepcopy(self.binding), 1
        self.expected_roles = []  # No fabricated or pre-captured analysis roster.
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'], 'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-analysis-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member', self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval, self.validated_at = 'validated', None, None, H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'task', 'number', 'intent')}

    def preview(self, handle, event):
        result = super().preview(handle, event)
        result['audience_summary'] = ('Fusion executes the selected Analysis report during processing. '
            'The audience and report validity are not verified before creation. The report must return '
            'Person IDs and supported prompts. This grants the selected member role, not Manager access. '
            'A new Required role can supersede that person’s Voluntary role.')
        return result

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
                and command['command'] == 'approve' and command['user_authorized'] is True
                and command['ess_decision'] in ('approve', 'defer', 'load_only'), 'Current exact approval required.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding
                and H.capture_digest(self.event, self.binding) == self.source_sha256,
                'Analysis report, mapping, baseline or target changed; prepare a fresh preview.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                         if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': CONTRACT,
                'expected_count': 1, 'advance_population_verified': False}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=CONTRACT, load_row_count=1, analysis_case=deepcopy(self.case))
        return self.redacted('accepted')

    @classmethod
    def validate_recovery_roles(cls, saved):
        require(saved.get('batch_contract') == CONTRACT and saved.get('expected_roles') == [],
                'Analysis recovery cannot contain a fabricated captured roster.')

    @classmethod
    def restore(cls, saved, *, task, number):
        case = saved.get('analysis_case', {})
        require(saved.get('batch_contract') == CONTRACT and saved.get('load_row_count') == 1
                and case.get('task') == task and case.get('number') == number
                and fingerprint(case) == saved.get('binding_sha256'), 'Analysis recovery case changed.')
        value = super().restore(saved, task=task, number=number)
        value.case, value.load_row_count = deepcopy(case), 1
        return value

    def observe_roles(self, reads):
        require(reads.task == self.intent['task']
                and {'environment': reads.environment, 'origin': reads.host} == self.target
                and Q.M.W.binding(reads.project, reads) == self.case['binding'], 'Analysis readback target changed.')
        current = Q.Reads(reads.project, task=reads.task)
        parent = Q.M.O.find(current, {'number': self.intent['number']})
        roles, criteria = Q.M.child_rows(current, parent, 'userAccess'), Q.M.child_rows(current, parent, 'membershipCriteria')
        selected = Q.select(criteria, self.case['source']['selection']['selection_id'], self.case['intent'])
        require(selected['status'] != 'candidate', 'Loaded analysis criterion is missing; do not submit processing.')
        criterion = next(c for c in criteria if str(c['membershipCriteriaId']) == selected['criterion_id'])
        result = Q.Q.audience(current, parent, criterion, self.case['intent'], shared_report_count=True,
            allow_pending_profile=self.case['readback_route'].get('pending_profile_policy') == 'receipt_bound_poll')
        self.analysis_outcome = Q.verify(self.case, parent, roles, criteria, result)
        require(self.analysis_outcome['preserved'], 'Analysis readback found changed protected records.')
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': True,
                'analysis': deepcopy(self.analysis_outcome),
                'awaiting_profile': result.get('awaiting_profile', False),
                'pending_assignment_verified': selected['status'] == 'pending' and result['error_count'] == 0
                    and not result.get('awaiting_profile', False)}

    def outcome(self, observed):
        value = observed.get('analysis')
        require(observed.get('complete') is True and isinstance(value, dict)
                and value == getattr(self, 'analysis_outcome', None) and value.get('preserved') is True,
                'Use the current exact analysis result readback.')
        # Known assignment errors cannot authorize another ESS submission. Keep
        # the result pending so an already accepted job can still be tracked and
        # its shared receipt reconciled; post_load reports the concrete error.
        active = sum(x['status'] == 'active' for x in value['participant_outcomes'])
        return {'status': 'verified' if value['status'] == 'verified' else 'pending',
                'expected_count': max(value['server_audience_count'], value['observed_records']),
                'active_count': active, 'verification_basis': value['verification_basis']}

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Analysis load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], 1)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.processing.continue_processing(saved, approval=self.approval,
            outcome_evaluator=self.outcome, **kwargs)
        observed = deepcopy(getattr(self, 'analysis_outcome', {}))
        if observed.get('assignment_error_count'):
            result = {**result, 'status': 'reconciliation_required', 'failure_class': 'process failed',
                      'reason': 'Analysis assignment records contain errors; no repeat load or new ESS submission.'}
        return {**result, 'load': load, 'analysis': observed}
