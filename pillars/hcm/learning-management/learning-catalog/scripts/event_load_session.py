"""Event host state for one public Core session. No transport or payload files."""
from copy import deepcopy
from datetime import datetime, timezone
import re

from catalog_access import fingerprint
from catalog_preflight import assess
from community_create_handoff import shared, REPO
import event_capture as capture
from catalog_load_receipt import receipt
from catalog_access import binding

from event_task_contract import MESSAGES


def evaluate(request, evidence, event, now=None):
    report = assess(request, evidence, stage='final', now=now, event_event=event)
    if not report['execution_approval_ready']:
        raise ValueError('EVT-SESSION: unresolved checks: ' + ', '.join(r['requirement'] for r in report['blockers']))
    core = shared('course_session_rules', 'core/data-loader/task-validator/scripts/task_rule_execution.py')
    plan = event['taskValidation']
    current = core.resolve_task_rules(repository_root=REPO, skill_path=capture.SKILL,
                                     task_name='Manage Events', task_code=capture.TASK)
    if any(plan.get(k) != current.get(k) for k in ('taskCode', 'taskName', 'skillPath', 'ruleResources')):
        raise ValueError('EVT-SESSION: task rules changed; restart validation')
    results = []
    for resource in current['ruleResources']:
        name = resource['file']
        if name not in MESSAGES:
            raise ValueError('EVT-SESSION: new rule resource needs evaluator coverage')
        message = MESSAGES[name]
        if name == 'ora_dependency_readiness.md' and any(c.get('feature_deferred_by_user') for c in report['checks']):
            message = 'Required access, CAP and load dependencies passed. The disabled unified-catalog feature prerequisite is explicitly deferred; see limitations.'
        results.append({'source': name, 'status': 'passed', 'changes': [],
                        'issues': [{'severity': 'info', 'message': message}] +
                                  [{'severity': 'warning', 'message': w} for w in report['warnings']]})
    return {'ruleResults': results, 'report': report, 'write_eligible': False}


class LiveSession:
    """Feed only events from the same host-held connection; never saved JSON."""
    evaluate = staticmethod(evaluate)

    def __init__(self, handle, request, evidence, event, *, now=None, project_id=None):
        if handle in (None, ''):
            raise ValueError('EVT-SESSION: retained process required')
        now = now or datetime.now(timezone.utc)
        self.evaluation = self.evaluate(request, evidence, event, now)
        self.handle, self.request, self.evidence = handle, deepcopy(request), deepcopy(evidence)
        self.event = deepcopy(event)
        self.validated_at = now.isoformat()
        self.stage, self.preview_id = 'captured', None
        self._business = fingerprint((self.request, self.evidence, self.event))
        self.capture_fingerprint = fingerprint(event)
        import event_post_import as post
        # Indexing is offered only after the complete requested workflow has
        # finished, via event_post_import.final_preview and separate consent.
        self.followup_preview = None
        self.followup_approval = None
        self.followup_shown = False
        self._followup_fingerprint = fingerprint(self.followup_preview)

    def __getstate__(self):
        raise TypeError('Live Event session state cannot be persisted')

    def require(self, handle, stage):
        if handle != self.handle or self.stage != stage:
            raise ValueError('EVT-SESSION: wrong process or event order; never replay')
        if self._business != fingerprint((self.request, self.evidence, self.event)):
            raise ValueError('EVT-SESSION: business evidence changed; cancel and validate again')
        if self._followup_fingerprint != fingerprint(self.followup_preview):
            raise ValueError('EVT-SESSION: ESS plan changed; cancel and validate again')

    def rules_command(self, handle):
        self.require(handle, 'captured')
        return {'command': 'rules', 'ruleResults': deepcopy(self.evaluation['ruleResults'])}

    def rules_accepted(self, handle, event):
        self.require(handle, 'captured')
        if event != {'state': 'awaiting_task_rules', 'rulesAccepted': True}:
            raise ValueError('EVT-SESSION: Core did not accept evaluated rules')
        self.stage = 'rules_evaluated'

    def preview(self, handle, event, *, now=None):
        self.require(handle, 'rules_evaluated')
        # Business evidence must still be fresh when the approval preview is made.
        now = now or datetime.now(timezone.utc)
        self.evaluation = self.evaluate(self.request, self.evidence, self.event, now)
        if (set(event) != {'state', 'previewId', 'markdown'} or event['state'] != 'awaiting_approval'
                or not re.fullmatch(r'[0-9a-f]{32}', str(event['previewId'])) or not isinstance(event['markdown'], str)):
            raise ValueError('EVT-SESSION: current Core preview required')
        self.preview_id, self.stage, self.validated_at = event['previewId'], 'previewed', now.isoformat()
        return event['markdown']

    def business_summary(self, handle, *, now=None):
        self.require(handle, 'previewed')
        definition=deepcopy(self.request['inputs']['event'])
        from event_provider_contract import applies as provider_applies, EFFECTS
        provider_impact = {'provider_processing': EFFECTS,
                           'provider_accounts': deepcopy(self.evidence['foundations'].get('event_provider', {}).get('accounts', []))} if provider_applies(self.request) else {}
        from event_delivery import applies as delivery_applies
        if delivery_applies(self.request):
            provider_impact['delivery'] = deepcopy(self.evidence['foundations'].get('event_delivery', {}).get('plan', []))
            provider_impact['meeting_source'] = 'Supplied URLs are preserved. Provider-managed URLs and invitations depend on Fusion provider processing; missing results require reconciliation, never replay.'
        deferred = [c for c in self.evaluation['report']['checks'] if c.get('feature_deferred_by_user')]
        if self.request['operation']=='create':
            summary={'operation':'create','environment':self.request['environment'],
                     **provider_impact,
                     'event':definition,'numbering':'Fusion generated unless explicit event/activity numbers are shown',
                     'impact':'Create Draft and all listed activities together. No activation, enrollment or indexing.'}
            if self.request.get('audience_intent'):
                summary['audiences_pending_separate_approval']=deepcopy(self.request['audience_intent'])
            if deferred:
                summary.update(catalog_profile_decision=deepcopy(self.request['catalog_profile_decision']),
                               deferred_features=deepcopy(deferred))
            return summary
        if self.request['operation']=='activate':
            return {'operation':'activate','environment':self.request['environment'],
                    **provider_impact,
                    'event_number':self.request['object_key'],'before_status':'ORA_DRAFT',
                    'after_status':'ORA_ACTIVE','preserved_definition':definition,
                    'impact':'Status update only. No enrollment, audience mutation or indexing.'}
        if self.request['operation'] == 'update':
            snapshot = self.evidence['foundations']['event_update_snapshot']
            if self.request.get('phase')=='activities':
                from event_approval_context import activity_changes
                return {'operation':'update_activities','event_number':self.request['object_key'],
                        'changes':activity_changes(snapshot['before_after']),
                        'preserved_event':{k:v for k,v in snapshot['parent'].items() if k in
                            ('learningItemTitle','learningItemStatus','learningItemVisibility','learningItemCatalogProfileNumber',
                             'eventCapacityEnabled','eventCapacityMinimum','eventCapacityMaximum')},
                        'derived_boundaries':deepcopy(snapshot['boundary_delta']),'impact':snapshot['impact']}
            summary = {'operation': 'update', 'event_number': self.request['object_key'],
                    'event_id': self.request['object_id'], 'state': snapshot['parent']['learningItemStatus'],
                    'changes': {field: {'before': snapshot['parent'].get(field), 'after': value}
                                for field, value in snapshot['changes'].items()},
                    'preserved_activity_numbers': [row['activityNumber'] for row in snapshot['activities']],
                    'warnings': deepcopy(snapshot.get('warnings', [])),
                    'impact': 'Draft parent fields only; no enrollment, activation or activity mutation requested.'}
            dates = snapshot.get('date_contract')
            if dates:
                settings = {}
                if dates.get('mode'):
                    selected = [row for row in dates['choices'] if row['LookupCode'] == dates['mode']]
                    if len(selected) != 1:
                        raise ValueError('EVT-DATES: Exact configured enrollment selection required for preview')
                    settings['enrollment_mode'] = {'code': dates['mode'], 'meaning': selected[0]['Meaning']}
                from event_dates import FEATURE
                if set(FEATURE) & snapshot['changes'].keys():
                    settings['featured_dates'] = 'Calendar dates without time of day, represented at UTC midnight'
                summary['date_settings'] = settings
            return summary
        return None

    def followup_markdown(self, handle):
        self.require(handle, 'previewed')
        if self.followup_preview is None:
            return None
        import event_post_import as post
        markdown = post.owner().preview_markdown(self.followup_preview)
        self.followup_shown = True
        return markdown

    def approval_command(self, handle, *, user_authorized=False, now=None, include_followups=True):
        self.require(handle, 'previewed')
        if user_authorized is not True:
            raise ValueError('EVT-SESSION: explicit current user approval required')
        # Check expiry without refreshing source, metadata or owner observations.
        self.evaluate(self.request, self.evidence, self.event, now or datetime.now(timezone.utc))
        if self.followup_preview is not None:
            if not self.followup_shown:
                raise ValueError('EVT-SESSION: display exact ESS context before combined approval')
            import event_post_import as post
            self.followup_approval = post.owner().approve(self.followup_preview,
                user_authorized=user_authorized, include_followups=include_followups)
        self.stage = 'submission_attempted'
        return {'command': 'approve', 'previewId': self.preview_id}

    def accept(self, handle, event, *, now=None):
        self.require(handle, 'submission_attempted')
        record = {'source': 'event_load_session.LiveSession.accept',
                  'binding': binding(self.request), 'row_id': self.request['row_id'],
                  'operation': self.request['operation'], 'receipt': receipt(event),
                  'accepted_at': (now or datetime.now(timezone.utc)).isoformat(),
                  'automaticRetry': False}
        record['captured_artifact_fingerprint'] = self.capture_fingerprint
        if self.followup_approval is not None:
            import event_post_import as post
            record['ess_followup_authorization'] = post.owner().bind(self.followup_approval,
                record['receipt'], self.followup_preview['plan']['context'])
        self.stage, self.preview_id = 'accepted', None
        return record

    def close(self, handle):
        if handle != self.handle:
            raise ValueError('EVT-SESSION: wrong process')
        self.outcome_uncertain = self.stage == 'submission_attempted'
        self.stage, self.preview_id = 'closed', None
        self.request = self.evidence = self.event = self.evaluation = None
        self._business = None
        self.followup_approval = self.followup_preview = None
