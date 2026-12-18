"""Course host state for one public Core session. No transport or payload files."""
from copy import deepcopy
from datetime import datetime, timezone
import re

from catalog_access import fingerprint
from catalog_preflight import assess
from community_create_handoff import shared, REPO
import course_capture as capture
import course_submission as submission
import course_field_update as fields
import course_post_import as post

MESSAGES = {
    'ora_input_validation.md': 'Course definition, captured rows, actions, descriptions and dates validated.',
    'ora_dependency_readiness.md': 'Applicable access, CAP, registration and business dependencies passed.',
    'ora_reference_lookups.md': 'Applicable identities, references and child eligibility resolved.',
    'ora_defaulting_rules.md': 'Explicit proposed values match captured input; no silent defaults applied.',
    'ora_design_enforcement.md': 'Applicable Course design, impact, lifecycle and exact input checks passed.',
    'ora_error_handling.md': 'One live approval and no-replay recovery contract selected.',
}


def evaluate(request, evidence, event, now=None):
    report = assess(request, evidence, stage='final', now=now, course_event=event)
    if not report['execution_approval_ready']:
        raise ValueError('CRS-SESSION: unresolved checks: ' + ', '.join(r['requirement'] for r in report['blockers']))
    core = shared('course_session_rules', 'core/data-loader/task-validator/scripts/task_rule_execution.py')
    plan = event['taskValidation']
    current = core.resolve_task_rules(repository_root=REPO, skill_path=capture.SKILL,
                                     task_name='Manage Courses', task_code=capture.TASK)
    if any(plan.get(k) != current.get(k) for k in ('taskCode', 'taskName', 'skillPath', 'ruleResources')):
        raise ValueError('CRS-SESSION: task rules changed; restart validation')
    results = []
    for resource in current['ruleResources']:
        name = resource['file']
        if name not in MESSAGES:
            raise ValueError('CRS-SESSION: new rule resource needs evaluator coverage')
        results.append({'source': name, 'status': 'passed', 'changes': [],
                        'issues': [{'severity': 'info', 'message': MESSAGES[name]}] +
                                  [{'severity': 'warning', 'message': w} for w in report['warnings']]})
    return {'ruleResults': results, 'report': report, 'write_eligible': False}


class LiveSession:
    """Feed only events from the same host-held connection; never saved JSON."""
    def __init__(self, handle, request, evidence, event, *, now=None, project_id=None):
        if handle in (None, ''):
            raise ValueError('CRS-SESSION: retained process required')
        now = now or datetime.now(timezone.utc)
        self.evaluation = evaluate(request, evidence, event, now)
        self.handle, self.request, self.evidence = handle, deepcopy(request), deepcopy(evidence)
        self.event = deepcopy(event)
        self.validated_at = now.isoformat()
        self.stage, self.preview_id = 'captured', None
        self._business = fingerprint((self.request, self.evidence, self.event))
        self.capture_fingerprint = fingerprint(event)
        self.followup_preview = post.prepare([request], self.capture_fingerprint, project_id) if project_id else None
        self.followup_approval = None
        self.followups_displayed = False

    def __getstate__(self):
        raise TypeError('Live Course session state cannot be persisted')

    def require(self, handle, stage):
        if handle != self.handle or self.stage != stage:
            raise ValueError('CRS-SESSION: wrong process or event order; never replay')
        if self._business != fingerprint((self.request, self.evidence, self.event)):
            raise ValueError('CRS-SESSION: business evidence changed; cancel and validate again')

    def rules_command(self, handle):
        self.require(handle, 'captured')
        return {'command': 'rules', 'ruleResults': deepcopy(self.evaluation['ruleResults'])}

    def rules_accepted(self, handle, event):
        self.require(handle, 'captured')
        if event != {'state': 'awaiting_task_rules', 'rulesAccepted': True}:
            raise ValueError('CRS-SESSION: Core did not accept evaluated rules')
        self.stage = 'rules_evaluated'

    def preview(self, handle, event, *, now=None):
        self.require(handle, 'rules_evaluated')
        # Business evidence must still be fresh when the approval preview is made.
        now = now or datetime.now(timezone.utc)
        self.evaluation = evaluate(self.request, self.evidence, self.event, now)
        if (set(event) != {'state', 'previewId', 'markdown'} or event['state'] != 'awaiting_approval'
                or not re.fullmatch(r'[0-9a-f]{32}', str(event['previewId'])) or not isinstance(event['markdown'], str)):
            raise ValueError('CRS-SESSION: current Core preview required')
        self.preview_id, self.stage, self.validated_at = event['previewId'], 'previewed', now.isoformat()
        return event['markdown']

    def business_summary(self, handle, *, now=None):
        self.require(handle, 'previewed')
        if capture.write.activation.applies(self.request):
            facts = self.evidence['foundations']
            return capture.write.activation.assess(self.request, facts['activation_snapshot'], facts.get('content_readiness'), now=now)
        if fields.applies(self.request):
            snapshot = self.evidence['foundations']['field_update_snapshot']
            payload = fields.proposed(self.request, snapshot['course'])
            return {'state': 'course_update_summary',
                    **({'capChange': fields.cap_change.summary(self.request, snapshot, now)}
                       if fields.cap_change.applies(self.request) else {}),
                    **({'audiencePreservation': deepcopy(snapshot['private_cap_qualification'])}
                       if fields.private_cap.private(snapshot.get('course')) else {}),
                    'accessEffects': fields.private_cap.effects(self.request, snapshot['course']),
                    'fieldChanges': [{'field': k, 'before': snapshot['course'][k], 'after': v}
                                     for k, v in payload.items() if k in fields.FIELDS]}
        return None

    def followup_markdown(self, handle):
        self.require(handle, 'previewed')
        if self.followup_preview is None:
            return None
        self.followups_displayed = True
        return post.owner().preview_markdown(self.followup_preview)

    def approval_command(self, handle, *, user_authorized=False, now=None, include_followups=True):
        self.require(handle, 'previewed')
        if user_authorized is not True:
            raise ValueError('CRS-SESSION: explicit current user approval required')
        # Check expiry without refreshing source, metadata or owner observations.
        evaluate(self.request, self.evidence, self.event, now or datetime.now(timezone.utc))
        if self.followup_preview is not None:
            if not self.followups_displayed:
                raise ValueError('CRS-ESS: display conditional follow-ups before load approval')
            self.followup_approval = post.owner().approve(self.followup_preview,
                user_authorized=user_authorized, include_followups=include_followups)
        self.stage = 'submission_attempted'
        return {'command': 'approve', 'previewId': self.preview_id}

    def accept(self, handle, event, *, now=None):
        self.require(handle, 'submission_attempted')
        record = submission.create(self.request, self.evidence['foundations'], event, self.validated_at,
                                   (now or datetime.now(timezone.utc)).isoformat())
        if self.followup_approval is not None:
            record['captured_artifact_fingerprint'] = self.capture_fingerprint
            record['ess_followup_authorization'] = post.owner().bind(self.followup_approval,
                record['receipt'], self.followup_preview['plan']['context'])
            submission.validate(self.request, record)
        self.stage, self.preview_id = 'accepted', None
        return record

    def close(self, handle):
        if handle != self.handle:
            raise ValueError('CRS-SESSION: wrong process')
        self.outcome_uncertain = self.stage == 'submission_attempted'
        self.stage, self.preview_id = 'closed', None
        self.request = self.evidence = self.event = self.evaluation = None
        self._business = None
        self.followup_approval = self.followup_preview = None
