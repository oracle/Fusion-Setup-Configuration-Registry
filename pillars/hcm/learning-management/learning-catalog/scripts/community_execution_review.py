"""Receipt-bound reporting of execution review, separate from business consent.

Only the trusted chat host observes Codex tool-review decisions. These records
report that observation; they do not configure permissions or grant an override.
"""
from copy import deepcopy

from community_parent_proposal import fingerprint, require

REASONS = {
    'environment_wide_scope': 'The reviewer rejected the environment-wide processing scope.',
    'execution_policy': 'The execution reviewer rejected this processing action.',
}
SOURCE = 'supported_execution_control'


def guidance():
    return {
        'message': 'Your business approval and permission to execute are separate. '
                   'The saved upload can be checked without submitting another job.',
        'steps': [
            'In the affected Codex chat, open the permissions control below the message box. '
            'If Ask for approval is available, use it to request human review of the exact job action.',
            'If that control is locked or unavailable, ask the Codex workspace owner or administrator '
            'to inspect the applicable policy in Admin Console > Agent security. '
            'No named administrator or per-job unlock screen has been identified by this workflow.',
            'Changing a permission mode is not approval of the job. Continue only after the supported '
            'execution control permits the exact action, and resume the accepted checkpoint without re-uploading.',
        ],
        'automatic_retry': False,
        'permission_changes_by_workflow': False,
        'documentation': [
            'https://learn.chatgpt.com/docs/permission-modes',
            'https://learn.chatgpt.com/docs/enterprise/managed-configuration',
        ],
    }


def binding(saved, plan):
    return {'proposal_sha256': plan['proposal_sha256'],
            'receipt_sha256': fingerprint(saved['receipt']),
            'binding_sha256': saved['binding_sha256'], 'runbook_ref': saved['runbook_ref']}


def validate(saved, plan):
    review = saved.get('execution_review')
    if review is None:
        return None
    require(isinstance(review, dict) and review.get('status') in ('denied', 'approved')
            and review.get('source') == SOURCE and isinstance(review.get('recorded_at'), str)
            and bool(review['recorded_at'])
            and all(review.get(k) == v for k, v in binding(saved, plan).items()),
            'Execution-review record differs from the accepted load or processing proposal.')
    require(review.get('reason_code') in REASONS if review['status'] == 'denied'
            else review.get('reason_code') is None, 'Unknown execution-review outcome.')
    return review


def blocked(saved, plan, approval):
    review = validate(saved, plan)
    require(review and review['status'] == 'denied', 'A recorded execution denial is required.')
    approved = approval == {'decision': 'approve', 'proposal_sha256': plan['proposal_sha256']}
    return {'status': 'execution_review_blocked', 'processing_status': 'not_run',
            'stage': 'processing_execution_review', 'failure_class': 'approval blocker',
            'business_consent': 'approved' if approved else 'not_approved',
            'execution_review': deepcopy(review), 'target': deepcopy(plan['proposal']['target']),
            'job_definition_id': plan['proposal']['request_payload']['jobDefinitionId'],
            'scope': plan['proposal']['scope'], 'reason': REASONS[review['reason_code']],
            'recovery': guidance()}


def permitted_resolution(decision, plan):
    """Host attestation only; the surrounding runtime must actually allow the call."""
    require(decision.get('execution_review') == {
        'source': SOURCE, 'decision': 'approved', 'proposal_sha256': plan['proposal_sha256']},
        'Business consent alone cannot clear an execution denial. '
        'The trusted host must report a permitted exact action from the supported execution control.')
