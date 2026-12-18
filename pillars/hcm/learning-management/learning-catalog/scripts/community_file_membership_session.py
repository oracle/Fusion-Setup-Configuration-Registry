"""Native CSV adapter for the existing Community Core session and ESS host."""
from copy import deepcopy
import uuid

import community_file_membership as F
import community_membership_session_runner as H

require, fingerprint = F.require, F.fingerprint
CONTRACT = 'community_file_membership_v2'


def evaluate(event, *, project, task, number, intent, file_path, person_kind,
             criterion_checkpoint=None, existing_file_checkpoints=None,
             return_binding=False, prepare=F.prepare_membership):
    rules = H.relationships.S
    plan = rules.task_plan(event, task)
    _, prepared = prepare(project, task, number, intent, file_path, person_kind,
                          criterion_checkpoint=criterion_checkpoint,
                          existing_file_checkpoints=existing_file_checkpoints)
    rules.compare(event, task, [(s['discriminator'], [dict(zip(s['headers'], row)) for row in s['rows']])
                               for s in prepared['sections']])
    result = rules.results(plan, {name: 'Exact CSV entries, resolved people, criterion/file linkage, '
        'current metadata, parent access and captured input checked.' for name in H.relationships.FILES},
        'Native CSV stage: ' + prepared['file_stage'] + '. Create the criterion before attaching its file. '
        'Expansion is eligible only after the attachment load and saved-byte verification.')
    if return_binding:
        result['membership_binding'] = deepcopy(prepared)
    return result


class FileSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, number, intent, file_path, person_kind,
                 criterion_checkpoint=None, existing_file_checkpoints=None, evaluator=evaluate):
        require(handle is not None and task in H.processing.TASKS, 'Use an active exact Community Core session.')
        self.handle, self.event, self.evaluator = handle, deepcopy(event), evaluator
        normalized, _ = F.C.normalize(intent)
        self.intent = dict(project=project, task=task, number=number, intent=normalized,
                           file_path=file_path, person_kind=person_kind, operation='add_member',
                           criterion_checkpoint=criterion_checkpoint,
                           existing_file_checkpoints=existing_file_checkpoints)
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        require(self.binding['task'] == task and self.binding['number'] == number
                and self.binding['intent'] == normalized, 'CSV validation target changed.')
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.case, self.load_row_count = deepcopy(self.binding), self.binding['load_row_count']
        self.expected_roles = [{'community_number': number, 'person_id': pid,
            'role': F.C.G.ROLES[normalized['role']]} for pid in self.case['person_ids']]
        H.processing.role_outcome(self.expected_roles, [], complete=True)
        bound = self.binding['binding']
        self.target = {'environment': self.binding['environment'], 'origin': bound['serverUrl'].rstrip('/')}
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-file-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member', self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval, self.validated_at = 'validated', None, None, H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'task', 'number', 'intent', 'file_path',
                                           'person_kind', 'criterion_checkpoint', 'existing_file_checkpoints')}

    def preview(self, handle, event):
        result = super().preview(handle, event)
        if self.case['file_stage'] == 'criterion':
            result.pop('conditional_processing')
            result['processing_summary'] = ('Create the file criterion only. Verify the generated identity, '
                'then prepare a separate attachment preview. No ESS is submitted during this stage.')
        return {**result, 'file_stage': self.case['file_stage']}

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
                and command['command'] == 'approve' and command['user_authorized'] is True
                and command['ess_decision'] in ('approve', 'defer', 'load_only'),
                'Current load approval and conditional processing decision required.')
        require(self.case['file_stage'] != 'criterion' or command['ess_decision'] in ('defer', 'load_only'),
                'Criterion creation cannot authorize processing before the file is attached.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding
                and H.capture_digest(self.event, self.binding) == self.source_sha256,
                'CSV, people, mapping or Community state changed; prepare a fresh preview.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
                         if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': CONTRACT,
                'file_stage': self.case['file_stage'], 'expected_count': self.load_row_count,
                'role_count': len(self.expected_roles)}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=CONTRACT, load_row_count=self.load_row_count, file_case=deepcopy(self.case))
        return self.redacted('accepted')

    @classmethod
    def restore(cls, saved, *, task, number):
        require(saved.get('batch_contract') == CONTRACT and saved.get('load_row_count') in (1, 2),
                'Wrong native CSV recovery contract.')
        case = saved.get('file_case', {})
        require(case.get('task') == task and case.get('number') == number
                and fingerprint(case) == saved.get('binding_sha256')
                and (case.get('file_stage'), saved['load_row_count']) in (('criterion', 1), ('attachment', 2)),
                'CSV recovery case changed.')
        expected = [{'community_number': number, 'person_id': pid,
                     'role': F.C.G.ROLES[case['intent']['role']]} for pid in case['person_ids']]
        require(expected == saved.get('expected_roles'), 'CSV recovery population changed.')
        value = super().restore(saved, task=task, number=number)
        value.case, value.load_row_count = deepcopy(case), saved['load_row_count']
        return value

    def observe_roles(self, reads):
        require(reads.task == self.intent['task']
                and {'environment': reads.environment, 'origin': reads.host} == self.target
                and F.M.W.binding(reads.project, reads) == self.case['binding'], 'CSV readback target changed.')
        parent = F.M.O.find(reads, {'number': self.intent['number']})
        roles = F.M.child_rows(reads, parent, 'userAccess')
        criteria = F.M.child_rows(reads, parent, 'membershipCriteria')
        F.verify_prior_files(reads, parent, roles, criteria, self.case.get('prior_files', []))
        if self.case['file_stage'] == 'criterion':
            row = F.selected_criterion(self.case, parent, roles, criteria)
            require(not F.attachment_rows(reads, parent, row)[1],
                    'Unexpected attachment on the new criterion; reconcile before continuing.')
            return {'status': 'criterion_created', 'criterion_id': str(row['membershipCriteriaId']),
                    'destination_id': str(row['membershipCriteriaTypeId']), 'settings_verified': True,
                    'preserved': True, 'file_attached': False, 'memberships_verified': False}
        added = [r for r in criteria if str(r['membershipCriteriaId']) not in self.case['prior_criterion_ids']
                 and r.get('membershipCriteriaType') == F.TYPE
                 and r.get('membershipType') == F.C.G.CRITERIA_TYPES[self.case['intent']['role']]]
        require(len(added) == 1, 'Reconcile the missing or ambiguous new CSV criterion before processing.')
        attachment = F.attachment_identity(reads, parent, added[0], self.case['file'])
        self.file_outcome = F.verify(self.case, parent, roles, criteria, attachment)
        require(self.file_outcome['preserved'], 'Unrelated Community roles changed.')
        pending = (self.file_outcome['criterion_status'] == 'ORA_ASSIGN_NEW'
                   and any(r['status'] == 'missing_role' for r in self.file_outcome['participant_outcomes'])
                   and all(r['status'] in ('active', 'missing_role') for r in self.file_outcome['participant_outcomes']))
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': True,
                'roles': [{'community_number': self.intent['number'], **r} for r in roles],
                'pending_assignment_verified': pending,
                'row_outcomes': self.file_outcome['participant_outcomes']}

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'CSV load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], self.load_row_count)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        if self.case['file_stage'] == 'criterion':
            outcome = kwargs['readback']()
            require(outcome.get('status') == 'criterion_created', 'Generated criterion readback required.')
            return {'status': 'complete', 'completed_scope': 'criterion_creation_only', 'load': load,
                    'file': outcome, 'next_action': 'Prepare the separate file attachment preview.',
                    'ess_submitted': False}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.relationships.membership_post_load(saved, approval=self.approval, **kwargs)
        outcome = deepcopy(getattr(self, 'file_outcome', {}))
        if result['status'] == 'complete' and outcome.get('status') != 'verified':
            result = {**result, 'status': 'pending', 'stage': 'native_file_readback'}
        return {**result, 'load': load, 'file': outcome}
