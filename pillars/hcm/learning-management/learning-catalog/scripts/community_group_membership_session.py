"""Separate Core-session adapter for an existing User Group criterion.

One loader row represents the group. Participant identities stay in private
recovery state and are used only for independent business readback. The shared
membership host retains Core approval, receipt recovery and conditional ESS.
"""
from copy import deepcopy
from pathlib import Path
import uuid

import community_group_membership_contract as C
import community_group_membership_live as L
import community_group_membership_readback as R
import community_membership_session_runner as H

require, fingerprint = H.require, H.fingerprint
CONTRACT = 'community_group_membership_v1'


def stable(prepared):
    """Compare semantic preparation, excluding observation timestamps only."""
    return {k: deepcopy(prepared[k]) for k in (
        'task', 'number', 'binding', 'environment', 'intent', 'mapping',
        'selection', 'group', 'baseline', 'section', 'status')}


def evaluate(event, *, project, task, number, intent, qualify_once_default=False,
             return_binding=False, prepare=L.prepare_membership):
    rules = H.relationships.S
    plan = rules.task_plan(event, task)
    _, prepared = prepare(project, task, number, intent,
                          qualify_once_default=qualify_once_default)
    require(prepared['status'] == 'ready_for_session_validation',
            'No new group criterion is ready; reconcile pending configuration or skip a no-op.')
    require(prepared['group']['participant_ids'],
            'Qualify group expansion with a processed group containing active participants.')
    section = prepared['section']
    rules.compare(event, task, [(section['discriminator'],
        [dict(zip(section['headers'], row)) for row in section['rows']])])
    messages = {name: 'Existing User Group, complete participants, parent access, evaluation '
        'settings, criterion mapping and exact captured group row verified.'
        for name in H.relationships.FILES}
    result = rules.results(plan, messages,
        'One group criterion row is loaded. Verify its configuration and expanded roles separately; '
        'conditional Expansion may process eligible pending Learning assignments across the environment.')
    if return_binding:
        result['membership_binding'] = stable(prepared)
    return result


class GroupSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, number, intent,
                 qualify_once_default=False, evaluator=evaluate):
        self.handle, self.event = handle, deepcopy(event)
        self.intent = {'project': project, 'task': task, 'number': number,
            'intent': C.normalize(intent), 'qualify_once_default': qualify_once_default,
            'operation': 'add_member'}
        self.evaluator = evaluator
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        require(self.binding['task'] == task and self.binding['number'] == number
                and self.binding['intent'] == self.intent['intent'], 'Group validation target changed.')
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.group_case = deepcopy(self.binding)
        self.load_row_count = 1
        self.expected_roles = [{'community_number': number, 'person_id': person,
            'role': C.ROLES[self.binding['intent']['role']]}
            for person in self.binding['group']['participant_ids']]
        H.processing.role_outcome(self.expected_roles, [], complete=True)
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'],
                       'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-group-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member',
                                         self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval = 'validated', None, None
        self.validated_at = H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'task', 'number', 'intent', 'qualify_once_default')}

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
            and command['command'] == 'approve' and command['user_authorized'] is True
            and command['ess_decision'] in ('approve', 'defer', 'load_only'),
            'Explicit current load and conditional processing decisions required.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding,
                'User Group participants, criterion, access or mapping changed; prepare a new preview.')
        require(H.capture_digest(self.event, self.binding) == self.source_sha256, 'Captured group source changed.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                        if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': CONTRACT,
                'expected_count': 1, 'role_count': len(self.expected_roles)}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=CONTRACT, load_row_count=1,
                          group_case=deepcopy(self.group_case))
        return self.redacted('accepted')

    @classmethod
    def restore(cls, saved, *, task, number):
        require(saved.get('batch_contract') == CONTRACT and saved.get('load_row_count') == 1,
                'Wrong User Group recovery contract.')
        case = saved.get('group_case', {})
        require(case.get('task') == task and case.get('number') == number
                and fingerprint(case) == saved.get('binding_sha256'), 'Retained group case changed.')
        expected = [{'community_number': number, 'person_id': person,
                     'role': C.ROLES[C.normalize(case['intent'])['role']]}
                    for person in case['group']['participant_ids']]
        require(expected == saved.get('expected_roles'), 'Retained group participant roles changed.')
        value = super().restore(saved, task=task, number=number)
        value.group_case, value.load_row_count = deepcopy(case), 1
        return value

    def observe_roles(self, reads):
        self.group_outcome, observed = observe_case(reads, self.group_case,
            task=self.intent['task'], target=self.target, operation_ref=self.operation_ref)
        return observed

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Group load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], 1)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.relationships.membership_post_load(saved, approval=self.approval, **kwargs)
        group = deepcopy(getattr(self, 'group_outcome', {}))
        if result['status'] == 'complete' and group.get('status') != 'verified':
            result = {**result, 'status': 'pending', 'stage': 'group_configuration_readback'}
        return {**result, 'load': load, 'group': group}


def observe_case(reads, case, *, task, target, operation_ref):
    require(reads.task == task
            and {'environment': reads.environment, 'origin': reads.host} == target,
            'Group readback target changed.')
    # Use the same authorized read provider with the Audience root extension.
    group_reads = L.Reads(Path(reads.project), task=reads.task)
    require(L.M.W.binding(Path(reads.project), group_reads) == case['binding'],
            'Group readback Run Book changed.')
    source = L.snapshot(group_reads, case['intent']['group'])
    require(source == case['group'],
            'Source User Group changed after preparation; reconcile its membership snapshot.')
    parent = L.M.O.find(reads, {'number': case['number']})
    roles = L.M.child_rows(reads, parent, 'userAccess')
    criteria = L.M.child_rows(reads, parent, 'membershipCriteria')
    verified = R.verify(case['baseline'], parent, criteria, roles,
                        intent=case['intent'], group=source)
    require(verified['preserved'] and verified['status'] != 'criterion_missing',
            'Group criterion missing or unrelated roles changed; reconcile before processing.')
    normalized = [{'community_number': case['number'], **row} for row in roles]
    pending = (verified['criterion']['status'] == 'pending'
               and any(r['status'] == 'missing_role' for r in verified['participant_outcomes'])
               and all(r['status'] in ('active', 'missing_role') for r in verified['participant_outcomes']))
    # UserAccessGroupVOImpl.afterCommit uses LearnModelEssJob's Expansion
    # helper. Only an exact NEW criterion and missing eligible roles qualify.
    return verified, {'target': target, 'operation_ref': operation_ref, 'complete': True,
            'roles': normalized, 'pending_assignment_verified': pending,
            'row_outcomes': verified['participant_outcomes'], 'diagnostics': []}
