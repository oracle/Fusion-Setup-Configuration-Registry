"""One Core approval and conditional ESS decision for compatible group criteria."""
from copy import deepcopy
import uuid

import community_group_membership_batch as B
import community_group_membership_session as G
import community_membership_session_runner as H

require, fingerprint = H.require, H.fingerprint


class GroupBatchSession(H.MembershipSession):
    def __init__(self, handle, event, *, project, task, prepared, batch_id, evaluator=B.evaluate):
        selected = B.select(prepared, batch_id, project)
        require(selected['task'] == task, 'Group batch belongs to another task.')
        self.handle, self.event = handle, deepcopy(event)
        self.intent = dict(project=project, task=task, prepared=prepared,
                           batch_id=batch_id, operation='add_member')
        self.evaluator = evaluator
        result = evaluator(event, **self.evaluation_intent(), return_binding=True)
        self.binding = deepcopy(result['membership_binding'])
        self.binding_sha256 = fingerprint(self.binding)
        self.rule_results = deepcopy(result['ruleResults'])
        self.source_sha256 = H.capture_digest(event, self.binding)
        self.expected_roles = B.expected_roles(self.binding['cases'])
        H.processing.role_outcome(self.expected_roles, [], complete=True)
        self.load_row_count = len(self.binding['cases'])
        bound = self.binding['binding']
        self.target = dict(environment=self.binding['environment'], origin=bound['serverUrl'].rstrip('/'))
        self.runbook_ref = str(bound['workerJourneyId'])
        self.operation_ref = 'community-groups-' + uuid.uuid4().hex
        self.plan = H.processing.preview(self.target, task, 'add_member', self.operation_ref, self.source_sha256)
        self.stage, self.preview_id, self.approval = 'validated', None, None
        self.validated_at = H.now()

    def evaluation_intent(self):
        return {k: self.intent[k] for k in ('project', 'prepared', 'batch_id')}

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(set(command) == {'command', 'user_authorized', 'ess_decision'}
            and command['command'] == 'approve' and command['user_authorized'] is True
            and command['ess_decision'] in ('approve', 'defer', 'load_only'),
            'Explicit current load and conditional processing decisions required.')
        fresh = self.evaluator(self.event, **self.evaluation_intent(), return_binding=True)
        require(fresh['membership_binding'] == self.binding,
                'Group batch state or mapping changed; prepare a new preview.')
        require(H.capture_digest(self.event, self.binding) == self.source_sha256, 'Captured group batch changed.')
        self.approval = ({'decision': 'approve', 'proposal_sha256': self.plan['proposal_sha256']}
            if command['ess_decision'] == 'approve' else {'decision': 'decline'})
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def redacted(self, status):
        return {**super().redacted(status), 'batch_contract': B.CONTRACT,
                'expected_count': self.load_row_count, 'role_count': len(self.expected_roles)}

    def accept(self, handle, event):
        super().accept(handle, event)
        self.saved.update(batch_contract=B.CONTRACT, load_row_count=self.load_row_count,
                          group_binding=deepcopy(self.binding))
        return self.redacted('accepted')

    @classmethod
    def restore(cls, saved, *, task):
        require(saved.get('source') == H.SOURCE and saved.get('batch_contract') == B.CONTRACT
                and saved.get('task') == task and saved.get('operation') == 'add_member',
                'Wrong group batch recovery record.')
        binding = saved['group_binding']
        require(fingerprint(binding) == saved['binding_sha256'] and binding['task'] == task
                and binding['contract'] == B.CONTRACT
                and saved['load_row_count'] == len(binding['cases'])
                and 1 <= saved['load_row_count'] <= B.S.batch.LIMIT
                and saved['expected_roles'] == B.expected_roles(binding['cases']),
                'Retained group batch or participant roles changed.')
        require(saved['target'] == {'environment': binding['environment'],
                    'origin': binding['binding']['serverUrl'].rstrip('/')}
                and saved['runbook_ref'] == str(binding['binding']['workerJourneyId']),
                'Retained group target changed.')
        value = cls.__new__(cls)
        value.handle, value.stage, value.approval = object(), 'accepted', None
        value.intent = {'task': task, 'operation': 'add_member'}
        value.saved, value.binding = deepcopy(saved), deepcopy(binding)
        for key in ('target', 'runbook_ref', 'operation_ref', 'source_sha256',
                    'binding_sha256', 'expected_roles', 'load_row_count'):
            setattr(value, key, deepcopy(saved[key]))
        H.processing.role_outcome(value.expected_roles, [], complete=True)
        value.plan = H.processing.preview(value.target, task, 'add_member',
                                         value.operation_ref, value.source_sha256)
        consent = saved.get('ess_authorization')
        if consent is not None:
            require(consent.get('proposal_sha256') == value.plan['proposal_sha256']
                    and consent.get('receipt_sha256') == fingerprint(saved['receipt'])
                    and consent.get('binding_sha256') == value.binding_sha256
                    and consent.get('runbook_ref') == value.runbook_ref and consent.get('approved_at'),
                    'Retained conditional ESS authorization changed.')
            require(consent['decision'] in ({'decision': 'decline'},
                {'decision': 'approve', 'proposal_sha256': value.plan['proposal_sha256']}),
                'Invalid retained ESS decision.')
            value.approval = deepcopy(consent['decision'])
        return value

    def observe_roles(self, reads):
        outcomes, observations, roles = [], [], {}
        for ref, case in zip(self.binding['row_ids'], self.binding['cases']):
            outcome, observed = G.observe_case(reads, case, task=self.intent['task'],
                target=self.target, operation_ref=self.operation_ref)
            outcomes.append({'row_id': ref, **outcome})
            observations.append(observed)
            for row in observed['roles']:
                key = (row['community_number'], row['userAccessNumber'])
                require(key not in roles or roles[key] == row, 'Inconsistent overlapping group readback.')
                roles[key] = row
        self.group_outcomes = outcomes
        missing = [o for o in observations if any(r['status'] != 'active' for r in o['row_outcomes'])]
        return {'target': self.target, 'operation_ref': self.operation_ref, 'complete': True,
            'roles': list(roles.values()), 'row_outcomes': outcomes, 'diagnostics': [],
            'pending_assignment_verified': bool(missing)
                and all(o['pending_assignment_verified'] for o in missing)}

    def post_load(self, raw, *, reader_target, **kwargs):
        self._require(self.handle, 'accepted')
        require(reader_target == {**self.target, 'runbook_ref': self.runbook_ref}, 'Group batch load target changed.')
        load = H.load_observation(raw, self.saved['receipt'], self.load_row_count)
        if load['status'] != 'succeeded':
            return {'status': 'load_' + load['status'], 'load': load}
        saved = {**deepcopy(self.saved), 'load_status': 'succeeded', 'failed_rows': 0, 'load_evidence': load}
        result = H.relationships.membership_post_load(saved, approval=self.approval, **kwargs)
        groups = deepcopy(getattr(self, 'group_outcomes', []))
        if result['status'] == 'complete' and (len(groups) != self.load_row_count
                or any(g['status'] != 'verified' for g in groups)):
            result = {**result, 'status': 'pending', 'stage': 'group_configuration_readback'}
        return {**result, 'load': load, 'groups': groups}
