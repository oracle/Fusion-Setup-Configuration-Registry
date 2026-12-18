"""One captured load for Community content and access additions.

Shares the existing membership host's Core receipt, approval and ESS machinery.
Different membership groups contribute to one conditional Expansion decision.
"""
from copy import deepcopy
import uuid
import community_addition_batch as B
import community_membership_session_runner as H
import community_membership_readback as readback

require, fingerprint = H.require, H.fingerprint


class AdditionSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, prepared, batch_id, evaluator=B.evaluate):
        selected = B.select(prepared, batch_id, project)
        require(selected['task'] == task, 'Consolidated source belongs to another task.')
        self.handle, self.event = handle, deepcopy(event)
        self.intent = dict(project=project, task=task, prepared=prepared, batch_id=batch_id)
        self.evaluator = evaluator
        result = evaluator(event, **self.intent_without_task(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.load_row_count = len(selected['row_ids'])
        self.expected_roles, self.role_groups = [], []
        for group in self.binding['memberships']:
            roles = [{'community_number': group['number'], 'person_id': str(row['person_id']),
                'role': H.processing.ROLES['manager' if group['operation'] == 'add_manager' else row['member_type']]}
                for row in group['rows']]
            self.expected_roles.extend(roles)
            self.role_groups.append({'number': group['number'], 'operation': group['operation'],
                                     'roles': roles, 'row_ids': group['source_refs']})
        if self.expected_roles:
            H.processing.role_outcome(self.expected_roles, [], complete=True)
        bound = selected['binding']
        reads = B.S.W.provider(project, {'task': task, 'kind': 'association'})
        require(B.S.R.A.binding(project, reads) == bound, 'Current batch Run Book changed.')
        self.target = {'environment': reads.environment, 'origin': bound['serverUrl'].rstrip('/')}
        require(all(g['environment'] == self.target['environment'] for g in self.binding['memberships']),
                'Membership environment differs from the consolidated load.')
        self.runbook_ref = str(bound['workerJourneyId'])
        self.content_cases = B.content_cases(prepared, batch_id, project)
        self.project, self.runbook_binding = project, deepcopy(bound)
        self.operation_ref = 'community-additions-' + uuid.uuid4().hex
        # This value classifies the existing access follow-up only. The exact
        # per-group operation/role stays bound separately, including managers.
        operation = ('add_member' if any(g['operation'] == 'add_member' for g in self.role_groups)
                     else 'add_manager')
        self.intent['operation'] = operation
        self.plan = H.processing.preview(self.target, task, operation, self.operation_ref, self.source_sha256) if self.expected_roles else None
        self.stage, self.preview_id, self.approval = 'validated', None, None
        self.validated_at = H.now()

    def intent_without_task(self):
        return {k: self.intent[k] for k in ('project', 'prepared', 'batch_id')}

    def preview(self, handle, event):
        result = super().preview(handle, event)
        if not self.expected_roles:
            result.pop('conditional_processing'); result.pop('processing_summary')
        disclosure = B.manager_expansion_disclosure(self.intent['prepared'], self.intent['batch_id'], self.project)
        if disclosure:
            result['manager_group_expansion'] = disclosure
        return result

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
            and command['command'] == 'approve' and command['user_authorized'] is True
            and command['ess_decision'] in ('approve', 'defer', 'load_only'), 'Explicit current load decision required.')
        fresh = self.evaluator(self.event, **self.intent_without_task(), return_binding=True)
        require(fresh['membership_binding'] == self.binding, 'Addition state or mapping changed; prepare a new preview.')
        require(H.capture_digest(self.event, self.binding) == self.source_sha256, 'Captured content changed.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
            if self.plan and command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': 'community_additions_v1',
                'expected_count': self.load_row_count, 'role_count': len(self.expected_roles),
                'content_count': len(self.content_cases)}

    def accept(self, handle, event):
        if self.plan:
            super().accept(handle, event)
        else:
            self._require(handle, 'submission_uncertain')
            self.saved = {**self.redacted('accepted'), 'receipt': H.accepted_receipt(event),
                          'expected_roles': [], 'accepted_at': H.now()}
            self.stage, self.preview_id = 'accepted', None
        self.saved.update(batch_contract='community_additions_v1', load_row_count=self.load_row_count,
            role_groups=deepcopy(self.role_groups), content_cases=deepcopy(self.content_cases),
            runbook_binding=deepcopy(self.runbook_binding))
        return self.redacted('accepted')

    @classmethod
    def restore(cls, saved, *, task, project):
        require(saved.get('batch_contract') == 'community_additions_v1' and saved.get('task') == task
                and saved.get('source') == H.SOURCE, 'Wrong addition recovery record.')
        require(saved['load_row_count'] == len(saved['expected_roles']) + len(saved['content_cases'])
                and 1 <= saved['load_row_count'] <= B.S.batch.LIMIT, 'Invalid retained row counts.')
        require([r for g in saved['role_groups'] for r in g['roles']] == saved['expected_roles'],
                'Retained role groups changed.')
        value = cls.__new__(cls)
        value.handle, value.stage, value.approval = object(), 'accepted', None
        value.intent = {'task': task, 'operation': saved['operation']}
        value.project, value.saved = project, deepcopy(saved)
        for key in ('target', 'runbook_ref', 'operation_ref', 'source_sha256', 'binding_sha256',
                    'load_row_count', 'role_groups', 'content_cases', 'runbook_binding', 'expected_roles'):
            setattr(value, key, deepcopy(saved[key]))
        value.plan = H.processing.preview(value.target, task, saved['operation'], value.operation_ref,
                                         value.source_sha256) if value.expected_roles else None
        if value.plan:
            H.processing.role_outcome(value.expected_roles, [], complete=True)
            consent = saved.get('ess_authorization')
            if consent:
                require(consent.get('proposal_sha256') == value.plan['proposal_sha256']
                    and consent.get('receipt_sha256') == fingerprint(saved['receipt'])
                    and consent.get('binding_sha256') == value.binding_sha256
                    and consent.get('runbook_ref') == value.runbook_ref and consent.get('approved_at'),
                    'ESS authorization binding changed.')
                require(consent.get('decision') in ({'decision': 'decline'},
                    {'decision': 'approve', 'proposal_sha256': value.plan['proposal_sha256']}),
                    'Invalid retained ESS decision.')
                value.approval = deepcopy(consent['decision'])
        return value

    def observe_roles(self, reads):
        observations = [readback.observe(reads, task=self.intent['task'], number=g['number'],
            expected_roles=g['roles'], operation_ref=self.operation_ref, operation=g['operation'])
            for g in self.role_groups]
        require(all(r['target'] == self.target and r['operation_ref'] == self.operation_ref
                    and r['complete'] is True for r in observations), 'Incomplete role group readback.')
        # The same collection may be returned for both member and manager groups.
        # Keep only each group's exact requested roles to avoid duplicate evidence.
        roles, outcomes = [], []
        for group, observed in zip(self.role_groups, observations):
            keys = {(r['community_number'], r['person_id'], r['role']) for r in group['roles']}
            roles.extend(r for r in observed['roles'] if (r['community_number'],
                str(r.get('userAccessPersonId')), r.get('userAccessType')) in keys)
            require(len(observed['row_outcomes']) == len(group['row_ids']), 'Incomplete per-row role outcomes.')
            outcomes.extend({'row_id': ref, 'status': row['status']}
                            for ref, row in zip(group['row_ids'], observed['row_outcomes']))
        self.member_outcomes = deepcopy(outcomes)
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': True,
            'roles': roles, 'row_outcomes': outcomes,
            'pending_assignment_verified': any(r['status'] == 'pending_assignment' for r in outcomes)
                and all(r['status'] in ('active', 'pending_assignment') for r in outcomes),
            'diagnostics': [d for o in observations for d in o.get('diagnostics', [])]}

    def verify_content(self):
        return B.verify_content(self.content_cases, self.project, self.runbook_binding)

    def reconcile_failed_load(self, reads):
        result = {'content': self.verify_content(), 'automatic_retry': False, 'processing': 'not_run'}
        if self.expected_roles:
            observed = self.observe_roles(reads)
            result['roles'] = H.processing.role_outcome(self.expected_roles, observed['roles'], complete=observed['complete'])
            result['member_rows'] = observed['row_outcomes']
        return result

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], self.load_row_count)
        if load['status'] != 'succeeded':
            return {'status': 'load_'+load['status'], 'load': load}
        content = self.verify_content()
        if self.expected_roles:
            saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
            result = H.relationships.membership_post_load(saved, approval=self.approval, **kwargs)
        else:
            result = {'status': 'complete', 'processing_status': 'not_applicable'}
        if result['status'] == 'complete' and content['status'] != 'verified':
            result = {**result, 'status': 'pending', 'stage': 'content_verification'}
        return {**result, 'content': content, 'load': load,
                'member_rows': deepcopy(getattr(self, 'member_outcomes', []))}
