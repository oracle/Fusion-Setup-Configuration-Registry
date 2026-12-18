"""Native list adapter for the existing Core session and ESS host."""
from copy import deepcopy
import uuid

import community_native_membership as N
import community_membership_session_runner as H

require, fingerprint = N.require, N.fingerprint
CONTRACT = 'community_native_membership_v1'


def stable(prepared):
    return {k: deepcopy(prepared[k]) for k in ('task', 'number', 'binding', 'environment',
            'intent', 'mapping', 'source', 'baseline', 'section', 'selection', 'status')}


def evaluate(event, *, project, task, number, intent, return_binding=False,
             prepare=N.prepare_membership):
    rules = H.relationships.S
    plan = rules.task_plan(event, task)
    _, prepared = prepare(project, task, number, intent)
    require(prepared['status'] == 'ready_for_session_validation',
            'No new native criterion is ready; reconcile the existing criterion or skip a no-op.')
    section = prepared['section']
    rules.compare(event, task, [(section['discriminator'],
                  [dict(zip(section['headers'], row)) for row in section['rows']])])
    result = rules.results(plan, {name: 'Exact native list, complete initial population, parent access, '
        'criterion mapping, evaluation settings and captured row checked.' for name in H.relationships.FILES},
        'One native list criterion. Verify the initial population after processing; future Continuous '
        'changes remain a separate acceptance test. Conditional Expansion can process eligible pending '
        'Learning assignments across the environment.')
    if return_binding:
        result['membership_binding'] = stable(prepared)
    return result


class NativeSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, number, intent, evaluator=evaluate):
        require(handle is not None and task in H.processing.TASKS, 'Use an active Community Core session.')
        normalized, _ = N.C.normalize(intent)
        self.handle, self.event, self.evaluator = handle, deepcopy(event), evaluator
        self.intent = dict(project=project, task=task, number=number, intent=normalized, operation='add_member')
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        require(self.binding['task'] == task and self.binding['number'] == number
                and self.binding['intent'] == normalized, 'Native membership target changed.')
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.case, self.load_row_count = deepcopy(self.binding), 1
        self.expected_roles = [{'community_number': number, 'person_id': pid,
            'role': N.C.G.ROLES[normalized['role']]} for pid in self.case['source']['population']['person_ids']]
        H.processing.role_outcome(self.expected_roles, [], complete=True)
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'], 'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-native-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member', self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval, self.validated_at = 'validated', None, None, H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'task', 'number', 'intent')}

    def preview(self, handle, event):
        result = super().preview(handle, event)
        count = len(N.voluntary_replacements(self.case))
        result['membership_effects'] = {
            'existing_voluntary_roles_to_replace': count,
            'summary': ('Fusion automatically withdraws an existing Voluntary membership when the '
                        'same selected person becomes Required. Preserve Managers and unrelated roles.')
                       if count else 'No existing Voluntary memberships are expected to be replaced.'}
        return result

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
                and command['command'] == 'approve' and command['user_authorized'] is True
                and command['ess_decision'] in ('approve', 'defer', 'load_only'),
                'Current load approval and conditional processing decision required.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding
                and H.capture_digest(self.event, self.binding) == self.source_sha256,
                'Native list population, criterion, mapping or target changed; prepare a fresh preview.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                         if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': CONTRACT,
                'expected_count': 1, 'role_count': len(self.expected_roles)}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=CONTRACT, load_row_count=1, native_case=deepcopy(self.case))
        return self.redacted('accepted')

    @classmethod
    def restore(cls, saved, *, task, number):
        require(saved.get('batch_contract') == CONTRACT and saved.get('load_row_count') == 1,
                'Wrong native membership recovery contract.')
        case = saved.get('native_case', {})
        require(case.get('task') == task and case.get('number') == number
                and fingerprint(case) == saved.get('binding_sha256'), 'Native recovery case changed.')
        expected = [{'community_number': number, 'person_id': pid, 'role': N.C.G.ROLES[case['intent']['role']]}
                    for pid in case['source']['population']['person_ids']]
        require(expected == saved.get('expected_roles'), 'Native recovery population changed.')
        value = super().restore(saved, task=task, number=number)
        value.case, value.load_row_count = deepcopy(case), 1
        return value

    def observe_roles(self, reads):
        require(reads.task == self.intent['task']
                and {'environment': reads.environment, 'origin': reads.host} == self.target
                and N.M.W.binding(reads.project, reads) == self.case['binding'], 'Native readback target changed.')
        parent = N.M.O.find(reads, {'number': self.intent['number']})
        roles, criteria = N.M.child_rows(reads, parent, 'userAccess'), N.M.child_rows(reads, parent, 'membershipCriteria')
        self.native_outcome = N.verify(self.case, parent, roles, criteria)
        require(self.native_outcome['preserved'] and self.native_outcome['status'] != 'criterion_missing',
                'Native criterion missing or prior records changed; reconcile before processing.')
        outcomes = self.native_outcome['participant_outcomes']
        pending = (self.native_outcome['criterion']['status'] == 'pending'
                   and any(r['status'] == 'missing_role' for r in outcomes)
                   and all(r['status'] in ('active', 'missing_role') for r in outcomes))
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': True,
                'roles': [{'community_number': self.intent['number'], **r} for r in roles],
                'pending_assignment_verified': pending, 'row_outcomes': outcomes}

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Native load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], 1)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.relationships.membership_post_load(saved, approval=self.approval, **kwargs)
        outcome = deepcopy(getattr(self, 'native_outcome', {}))
        if result['status'] == 'complete' and outcome.get('status') != 'verified':
            result = {**result, 'status': 'pending', 'stage': 'native_configuration_readback'}
        return {**result, 'load': load, 'native': outcome}
