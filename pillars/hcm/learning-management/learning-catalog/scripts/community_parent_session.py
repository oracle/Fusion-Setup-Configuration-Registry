"""Single parent creation with current-session, pre-create identity reconciliation.

Core owns capture, serialization and approval. This adapter owns the complete
candidate baseline and business readback. Reconciliation never asserts which
request created an item and never authorizes a subsequent membership load.
"""
from copy import deepcopy
from datetime import datetime, timezone

import community_parent_workflow as W
import community_parent_reconciliation as Q
import community_update_session as U
import community_membership_session_runner as H

require, fingerprint = Q.P.require, Q.P.fingerprint
SOURCE = 'community_parent_session_v1'


def now():
    return datetime.now(timezone.utc).isoformat()


def readback_row(row):
    # Business verification inputs only, never captured DAT/ZIP or approval.
    return deepcopy({k: row[k] for k in ('row_id', 'operation', 'status', 'binding',
                                        'intended_fields', 'creator_person_id')})


def qualify_registration(row, provider):
    schema, registration = provider.loader()
    require(W.R.loader_fingerprint(schema, registration) == row['metadata_fingerprint'],
            'Parent loader registration changed.', 'approval blocker')
    component = schema.components.get('learningCommunities', {})
    require(registration.get('BusObjTopDiscriminator') == 'learningCommunities'
            and component.get('BusObjFileDiscriminator') == 'learningCommunities',
            'Exact parent loader registration is required for continuation.', 'catalog mismatch')
    return {'BusObjTopDiscriminator': registration['BusObjTopDiscriminator'],
            'BusObjFileDiscriminator': component['BusObjFileDiscriminator'],
            'UIName': registration.get('UIName')}


class ParentSession:
    def __init__(self, handle, event, *, proposal, row_id, provider, runbook_binding):
        self.handle, self.event = handle, deepcopy(event)
        self.provider = provider
        self.proposal, self.row_id = deepcopy(proposal), row_id
        self.runbook_binding = deepcopy(runbook_binding)
        self.rules = U.evaluate(self.event, proposal=self.proposal, row_id=row_id,
                                provider=provider, runbook_binding=runbook_binding)
        row = W.selected(self.proposal, row_id, provider.task)
        require(row['operation'] == 'create', 'Use this continuation host only for one parent create.')
        registration = qualify_registration(row, provider)
        self.context = {'source': SOURCE, 'task': provider.task,
                        'binding': Q.binding(provider), 'row': readback_row(row),
                        'baseline': Q.capture_baseline(row, W.parent_scope(provider)),
                        'registration': deepcopy(registration), 'captured_at': now()}
        self.context_sha = fingerprint(self.context)
        self.capture_sha = H.capture_digest(self.event, self.context)
        self.stage, self.preview_id, self.saved = 'validated', None, None

    def _require(self, handle, stage):
        require(handle is self.handle and self.stage == stage,
                'Use the original live parent session at the expected stage.', 'approval blocker')

    def rules_command(self):
        self._require(self.handle, 'validated')
        return {'command': 'rules', 'ruleResults': deepcopy(self.rules['ruleResults'])}

    def rules_accepted(self, handle, event):
        self._require(handle, 'validated')
        require(event == {'state': 'awaiting_task_rules', 'rulesAccepted': True}, 'Core did not accept parent rules.')
        self.stage = 'rules_accepted'

    def preview(self, handle, event):
        self._require(handle, 'rules_accepted')
        require(event.get('state') == 'awaiting_approval' and isinstance(event.get('previewId'), str)
                and event['previewId'] and isinstance(event.get('markdown'), str), 'Expected the current Core preview.')
        self.preview_id, self.stage = event['previewId'], 'awaiting_approval'
        return {**event, 'existing_title_match_count': len(self.context['baseline']),
                'continuation': 'After load success, verify one new matching Community against '
                'the pre-create baseline and requested settings. This does not prove creation attribution. '
                'Memberships require their own preview and approval.'}

    def approval_command(self, handle, command):
        self._require(handle, 'awaiting_approval')
        require(command == {'command': 'approve', 'user_authorized': True},
                'Explicit approval of this current parent preview is required.', 'approval blocker')
        U.evaluate(self.event, proposal=self.proposal, row_id=self.row_id,
                   provider=W.parent_scope(self.provider), runbook_binding=self.runbook_binding)
        require(fingerprint(self.context) == self.context_sha
                and H.capture_digest(self.event, self.context) == self.capture_sha,
                'Parent context or captured input changed.', 'approval blocker')
        require(Q.capture_baseline(self.context['row'], W.parent_scope(self.provider)) == self.context['baseline'],
                'Candidate baseline changed before approval; cancel and reconcile.', 'approval blocker')
        self.stage = 'submission_uncertain'
        return {'command': 'approve', 'previewId': self.preview_id}

    def accept(self, handle, event):
        self._require(handle, 'submission_uncertain')
        receipt = H.accepted_receipt(event)
        self.saved = {'source': SOURCE, 'context': deepcopy(self.context),
                      'context_sha256': self.context_sha, 'receipt': receipt, 'accepted_at': now()}
        self.preview_id, self.stage = None, 'accepted'
        return self.redacted('accepted')

    def redacted(self, status):
        value = {'source': SOURCE, 'status': status, 'task': self.context['task'],
                 'binding': deepcopy(self.context['binding']), 'write_eligible': False}
        if self.saved:
            value.update(receipt=deepcopy(self.saved['receipt']), accepted_at=self.saved['accepted_at'])
        return value

    @classmethod
    def restore(cls, saved, *, provider):
        require(isinstance(saved, dict) and saved.get('source') == SOURCE
                and set(saved) == {'source', 'context', 'context_sha256', 'receipt', 'accepted_at'},
                'Missing accepted parent checkpoint; never reconstruct a pre-create baseline.')
        receipt = saved['receipt']
        require(isinstance(receipt, dict) and set(receipt) == {'RequestId', 'ContentId', 'dataSetName'}
                and isinstance(receipt['RequestId'], str) and Q.positive(receipt['RequestId'])
                and all(isinstance(receipt[k], str) and receipt[k].strip() for k in ('ContentId', 'dataSetName'))
                and isinstance(saved['accepted_at'], str) and saved['accepted_at'],
                'No accepted parent receipt; reconcile the uncertain submission without replay.')
        context = saved['context']
        require(context.get('source') == SOURCE and context.get('task') == provider.task
                and context.get('binding') == Q.binding(provider)
                and fingerprint(context) == saved['context_sha256'],
                'Parent checkpoint target or context changed.', 'approval blocker')
        baseline = context.get('baseline')
        require(isinstance(baseline, list) and all(isinstance(r, dict) and set(r) == {'id', 'number'}
                and all(isinstance(v, str) and v.strip() for v in r.values()) for r in baseline)
                and len({r['id'] for r in baseline}) == len(baseline)
                and len({r['number'] for r in baseline}) == len(baseline),
                'Complete pre-create candidate identities are required.', 'catalog mismatch')
        require(context['row']['binding'] == Q.binding(provider)
                and context['row']['operation'] == 'create', 'Invalid retained parent intent.')
        value = cls.__new__(cls)
        value.handle, value.stage, value.preview_id = object(), 'accepted', None
        value.provider, value.context, value.saved = provider, deepcopy(context), deepcopy(saved)
        value.context_sha = saved['context_sha256']
        return value

    def observe(self, raw, *, result_factory=Q.executor_result_provider):
        self._require(self.handle, 'accepted')
        require(fingerprint(self.context) == self.context_sha
                and self.context['binding'] == Q.binding(self.provider), 'Readback context changed.')
        load = H.load_observation(raw, self.saved['receipt'], 1)
        if load['status'] != 'succeeded':
            return {**self.redacted('load_' + load['status']), 'load': load}
        # Complete Core diagnostics above plus exact dataset/Run Book/logical row.
        outcome = Q.successful_parent_row(self.saved['receipt'], self.provider,
                                           self.context['registration'], result_factory)
        require(outcome['data_set_id'] == load['data_set_id'], 'Load observations name different data sets.')
        row = self.context['row']
        Q.authorize_read(row, self.provider)
        parent, resolution = Q.discovery.reconcile(
            {'parent': row, 'readback_baseline': self.context['baseline']}, self.provider)
        if parent is None and resolution.get('candidate_count') == 0:
            return {**self.redacted('pending_parent_readback'), 'load_outcome': outcome,
                    'load_correlation': 'unverified', 'automatic_retry': False}
        require(parent is not None, 'Multiple new parent candidates; reconcile without replaying create.', 'catalog mismatch')
        identity = {'id': str(parent['learningItemId']), 'number': str(parent['learningItemNumber'])}
        require(identity['number'] not in {r['number'] for r in self.context['baseline']},
                'Candidate reused a pre-existing business number.', 'catalog mismatch')
        checked = Q.completion.assess_parent(row, identity, parent, self.provider)
        require(checked['status'] == 'business_state_verified',
                'Candidate fields or creator-manager differ from the approved intent.', 'catalog mismatch')
        return {**self.redacted('current_state_verified_for_continuation'), 'identity': identity,
                'identity_source': resolution['identity_source'], 'load_correlation': 'unverified',
                'load_outcome': outcome, 'verification': checked, 'automatic_retry': False,
                'next_step': 'Prepare the selected next operation for this exact identity; obtain its own approval.'}
