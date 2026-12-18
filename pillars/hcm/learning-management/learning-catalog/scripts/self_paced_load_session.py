"""SPL host adapter for Core's public live-session protocol. No transport.

Core owns serialization, approval integrity and submission. Captured values and
preview IDs stay in memory; only independent business/receipt evidence survives.
"""
from copy import deepcopy
from datetime import datetime, timezone
import re

from catalog_access import binding, fingerprint, validate_envelope
from catalog_preflight import assess
from community_create_handoff import shared
from course_parent_readback import timestamp
import self_paced_state as state
from self_paced_workbook import validate_sections
from self_paced_workflow import business_summary, check_capture_size, request_capability, require_file_lifecycle
from self_paced_diagnostics import diagnostic

BLOCKER = 'SPL-RETIRED-HANDOFF'
SESSION_CONTRACT = 'core.data-loader.interactive-session.v1'
SUBMISSION_SOURCE = 'self_paced_load_session.LiveSession.accept'


class SessionBindingUnavailable(ValueError):
    self_paced_rule = BLOCKER
    failure_class = 'catalog_mismatch'
    stage = 'business-object-validation'


def qualification():
    return {
        'status': 'supported', 'rule': BLOCKER, 'owner': 'learning-catalog.manage-self-paced-learning',
        'route': 'interactive-session', 'write_eligible': False, 'automaticRetry': False,
        'captured_input_validation': 'supported',
        'validation_contract': 4,
        'next_action': 'Use LiveSession with the retained Core process and current Task Hook. '
                       'Do not revive saved previews, fabricate archive hashes or bypass Core approval.',
    }


def require_submission_binding():
    raise SessionBindingUnavailable(BLOCKER + ': ' + qualification()['next_action'])


def _captured_rows(event, section_contract=None, *, generated=False, sparse=False):
    """Consume the event, never reopen its source paths or serialize new DAT."""
    rows = []
    sections = []
    for source in event.get('records', []):
        for section in source['sections']:
            headers = section['headers']
            sections.append((section['discriminator'], headers))
            if not isinstance(headers, (tuple, list)) or len(set(headers)) != len(headers):
                raise ValueError('SPL-SESSION: duplicate or invalid captured columns')
            directives = section.get('directives', ['MERGE'] * len(section['rows']))
            if len(directives) != len(section['rows']):
                raise ValueError('SPL-SESSION: incomplete captured row actions')
            for directive, values in zip(directives, section['rows']):
                if directive != 'MERGE' or len(values) != len(headers):
                    raise ValueError('SPL-SESSION: unsupported action or incomplete row')
                rows.append((section['discriminator'], dict(zip(headers, values))))
    # Native DAT/ZIP sources are emitted separately by Core. They are alternatives
    # to workbook records, not extra unvalidated sections.
    for source in event.get('nativeSources', []):
        if not isinstance(source.get('text'), str) or source.get('encoding'):
            raise ValueError('SPL-SESSION: only captured text DAT is qualified')
        parser = shared('spl_session_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
        data = source['text'].encode('utf-8')
        try:
            parsed = parser.parse_source_sections(data, source_name='captured:SPL')
            sections.extend((part.discriminator, part.attributes) for part in parsed)
        except parser.DataLoadError as error:
            raise ValueError('SPL-SESSION: invalid captured native DAT') from error
        for action, section, values in state.content.artifact_rows(data):
            if action != 'MERGE':
                raise ValueError('SPL-SESSION: unsupported native action')
            rows.append((section, values))
    if section_contract is not None:
        validate_sections(sections, section_contract)
        if generated and not sparse and [(n, list(h)) for n,h in sections] != [(n, list(v['headers'])) for n,v in section_contract.items()]:
            raise ValueError('SPL-HEADERS: generated captures must retain every published header in order')
        if sparse and any(list(headers) != [h for h in section_contract[name]['headers'] if h in headers]
                          for name, headers in sections):
            raise ValueError('SPL-HEADERS: captured fields must follow live-template order')
    if generated:
        if sparse and any(value == '' for _, row in rows for value in row.values()):
            raise ValueError('SPL-HEADERS: omit unused columns from populated sections')
        # Empty published columns represent omission. Null, 'null', '#NULL' and
        # display placeholders are retained so exact intent comparison rejects them.
        rows = [(name, {k:v for k,v in row.items() if v != ''}) for name,row in rows]
    return rows


def validate_captured(request, evidence, event, now=None):
    """Exact business-intent check; result never grants preview/submission access."""
    try:
        check_capture_size(event)
        if (not validate_envelope(request, evidence, now) or event.get('state') != 'awaiting_task_rules'
                or event.get('sourceContentIsUntrusted') is not True):
            raise ValueError('SPL-SESSION: fresh bound readiness and Core captured-input event required')
        task = event.get('taskValidation', {})
        if task.get('taskCode') != 'CUSTOM_SELF_PACED_LEARNING' or task.get('taskValidationStatus') != 'ready':
            raise ValueError('SPL-SESSION: exact ready SPL Task Hook required')
        report = assess(request, evidence, stage='early', now=now)
        if any(row['requirement'] != 'final_artifact' for row in report['blockers']):
            failures = report.get('diagnostics', [])
            if failures:
                # These are classified by the collector; raw remote text is never propagated.
                failure = failures[0]
                return {**failure, 'status': 'blocked', 'rule': 'SPL-SESSION-INPUTS', 'write_eligible': False}
            raise ValueError('SPL-SESSION: owner readiness is unresolved')
        payload = state.proposed(request)
        if request.get('operation') == 'deactivate':
            from self_paced_deactivation_intake import validate_request as validate_deactivation_intake
            validate_deactivation_intake(request, now, for_submission=True)
        from self_paced_url_lifecycle import require as require_url_lifecycle
        require_url_lifecycle(request, evidence['foundations'], now)
        if request['operation'] == 'create':
            require_file_lifecycle(request, evidence, now)
        if request['operation'] == 'create' and request_capability(request)['status'] == 'unsupported':
            raise ValueError('SPL-CAPABILITY: selected content or visibility has no execution adapter')
        snapshot = evidence['foundations']['self_paced_snapshot']
        if state.assess(request, snapshot, now, validate_projections=True)['status'] != 'satisfied':
            raise ValueError('SPL-SESSION: content projection baseline is unqualified')
        expected = [(state.ROOT, state.create_linkage.parent_row(request, payload))]
        if request['operation'] == 'create':
            content = state.content.assess(request, evidence['foundations'].get('child_eligibility'), now)
            if content['status'] != 'satisfied':
                raise ValueError('SPL-SESSION: content eligibility unresolved')
            if state.content.binary_applies(request):
                import self_paced_binary_contract as binary
                child, attachment = binary.child_rows(content)
                expected.extend((('content', child), ('contentBinaries', attachment)))
            else:
                expected.append(('content', state.create_linkage.content_row(request, content)))
        from self_paced_evaluation import row as evaluation_row
        if 'evaluation' in request.get('inputs', {}):
            expected.append(('learnerFeedback', evaluation_row(request, evidence['foundations'].get('child_eligibility', {}).get('evaluation'), now)))
        registration = evidence['foundations']['self_paced_snapshot']['loaderContract']['registration_contract']
        if registration.get('version') not in (2, 3, state.create_linkage.version(request)):
            raise ValueError('SPL-HEADERS: refresh preparation to qualify all serialized sections')
        if state.create_linkage.selected(request):
            child_registration = evidence['foundations']['child_eligibility'].get('registration_contract')
            if child_registration != registration:
                raise ValueError('SPL-LINKAGE: parent and content must share one registration contract')
        captured = _captured_rows(event, registration['serialized_sections'], generated=state.create_linkage.generated(request),
            sparse=registration.get('qualification', {}).get('source') == 'self_paced_registration_audit.observe_deployed')
        canonical = lambda data: [(name, {key: str(value) for key, value in values.items()}) for name, values in data]
        if canonical(captured) != canonical(expected):
            raise ValueError('SPL-SESSION: captured rows differ from exact parent/content intent')
        return {'status': 'inputs_validated', 'write_eligible': False, 'submission_contract': qualification(),
                'capture_fingerprint': fingerprint(event)}
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return {'status': 'blocked', 'rule': 'SPL-SESSION-INPUTS', 'write_eligible': False,
                **diagnostic(error, 'captured_input_validation')}


def receipt_from_report(event):
    """Parse only Core's documented successful, single-load initiation report."""
    if event.get('state') != 'success' or set(event) != {'state', 'markdown'}:
        raise ValueError('SPL-RECEIPT: successful same-session event required')
    report = event.get('markdown')
    if not isinstance(report, str) or len(report) > 32768:
        raise ValueError('SPL-RECEIPT: invalid initiation report')
    ids = re.findall(r'^\| Content ID \(Request ID\) \| (UCMFA[0-9]+) \(([1-9][0-9]*)\) \|$', report, re.M)
    names = re.findall(r'^\| Data Set Name \| ([^|\r\n]+) \|$', report, re.M)
    if (len(ids) != 1 or len(names) != 1 or report.count('| Content ID (Request ID) |') != 1
            or report.count('| Data Set Name |') != 1 or not re.fullmatch(r'[A-Za-z0-9_. :+\-]+\.zip', names[0])
            or '..' in names[0]):
        raise ValueError('SPL-RECEIPT: absent, ambiguous or unsafe accepted identifiers')
    return {'ContentId': ids[0][0], 'RequestId': ids[0][1], 'dataSetName': names[0]}


def validate_record(request, submission):
    """Validate durable correlation, never authorize another submission."""
    if (submission.get('source') != SUBMISSION_SOURCE or submission.get('validation_contract') != 4
            or submission.get('session_contract') != SESSION_CONTRACT
            or submission.get('binding') != binding(request)
            or any(k in submission for k in ('previewId', 'approval', 'archive_sha256', 'captured_inputs'))
            or request.get('artifact_sha256') is not None
            or timestamp(submission['accepted_at']) < timestamp(submission['validated_at'])):
        raise ValueError('SPL-SESSION: invalid retained session completion binding')
    for key in ('facts_fingerprint', 'baseline_fingerprint', 'registration_fingerprint'):
        if not re.fullmatch(r'[0-9a-f]{64}', str(submission.get(key, ''))):
            raise ValueError('SPL-SESSION: independent baseline/registration binding required')
    if state.create_linkage.generated(request):
        check = submission.get('pre_submit_discovery', {})
        if (submission.get('recovery_method') != 'guarded_discovery'
                or check.get('method') != 'guarded_discovery'
                or state.page_items(check.get('title_pages'))
                or not re.fullmatch(r'[0-9a-f]{64}', str(submission.get('captured_artifact_fingerprint', '')))
                or not timestamp(submission['validated_at']) <= timestamp(check['checked_at']) <= timestamp(submission['submission_started_at']) <= timestamp(submission['accepted_at'])
                or (timestamp(submission['submission_started_at']) - timestamp(check['checked_at'])).total_seconds() > 60):
            raise ValueError('SPL-GENERATED-IDENTITY: retained immediate pre-submit baseline required')
    if submission.get('update_guard_version') is not None:
        check = submission.get('pre_submit_existing', {})
        if (submission['update_guard_version'] != 1 or request.get('operation') not in ('update', 'activate', 'deactivate')
                or check.get('source') != 'self_paced_state.refresh_existing'
                or check.get('binding') != binding(request)
                or check.get('baseline_fingerprint') != submission['baseline_fingerprint']
                or not timestamp(submission['validated_at']) <= timestamp(check['checked_at']) <= timestamp(submission['submission_started_at']) <= timestamp(submission['accepted_at'])
                or (timestamp(submission['submission_started_at']) - timestamp(check['checked_at'])).total_seconds() > 60):
            raise ValueError('SPL-BASELINE-DRIFT: retained immediate update baseline required')
    if submission.get('batch_context') is not None:
        from self_paced_batch import validate_member
        validate_member(request, submission)
    receipt = submission['receipt']
    if (set(receipt) != {'ContentId', 'RequestId', 'dataSetName'}
            or not re.fullmatch(r'UCMFA[0-9]+', str(receipt.get('ContentId', '')))
            or not re.fullmatch(r'[1-9][0-9]*', str(receipt.get('RequestId', '')))
            or not re.fullmatch(r'[A-Za-z0-9_. :+\-]+\.zip', str(receipt.get('dataSetName', '')))
            or '..' in receipt['dataSetName']):
        raise ValueError('SPL-RECEIPT: exact accepted identifiers required')
    return receipt


class LiveSession:
    """In-memory state for one host-held Core process; never restart or replay.

    The caller authenticates the host channel, checks source/target freeze and
    obtains explicit user authorization. This object cannot authenticate assent.
    Feed only events from the supplied live process handle, not saved JSON.
    """
    def __init__(self, handle, request, evidence, event, *, now=None, project_id=None):
        now = now or datetime.now(timezone.utc)
        if handle in (None, '') or request.get('artifact_sha256') is not None:
            raise ValueError('SPL-SESSION: live handle and new non-archive request required')
        validation = validate_captured(request, evidence, event, now)
        if validation['status'] != 'inputs_validated':
            raise ValueError(validation.get('code', 'SPL-SESSION') + ': captured input/readiness validation failed')
        self.handle, self.request, self.evidence = handle, deepcopy(request), deepcopy(evidence)
        self.validated_at, self.stage, self.preview_id = now.isoformat(), 'validated', None
        # Hash the immutable captured intent without retaining input values or preview IDs.
        self.capture_fingerprint = fingerprint(event)
        self.pre_submit_discovery = None
        import self_paced_post_import as post
        self.followup_preview = post.preview_followups(request, self.capture_fingerprint, project_id,
            evidence['foundations']['self_paced_snapshot'])
        self.followup_approval = None

    def __getstate__(self):
        raise TypeError('Core session state must not be persisted')

    def _require(self, handle, stage):
        if handle != self.handle or self.stage != stage:
            raise ValueError('SPL-SESSION: wrong/lost process or invalid event order; do not replay')

    def rules_accepted(self, handle, event):
        self._require(handle, 'validated')
        if event != {'state': 'awaiting_task_rules', 'rulesAccepted': True}:
            raise ValueError('SPL-SESSION: Core must accept all evaluated Task Hook rules')
        self.stage = 'rules_accepted'

    def preview(self, handle, event):
        self._require(handle, 'rules_accepted')
        if (set(event) != {'state', 'previewId', 'markdown'} or event['state'] != 'awaiting_approval'
                or not re.fullmatch(r'[0-9a-f]{32}', str(event['previewId'])) or not isinstance(event['markdown'], str)):
            raise ValueError('SPL-SESSION: current Core preview required')
        self.preview_id, self.stage = event['previewId'], 'awaiting_approval'
        context = business_summary(self.request, self.evidence['foundations']['self_paced_snapshot'])
        context += '\n\n' + self.approval_window()
        if self.followup_preview is not None:
            import self_paced_post_import as post
            context += '\n\n' + post.followup_owner().preview_markdown(self.followup_preview)
        return context + '\n\n' + event['markdown']

    def approval_window(self):
        deadlines = [timestamp(self.evidence['expires_at'])]
        if self.request.get('operation') == 'deactivate':
            deadlines.append(timestamp(self.request['deactivation_discovery']['expires_at']))
        deadline = min(deadlines).astimezone(timezone.utc).isoformat()
        return ('Approval deadline (request evidence): ' + deadline + ' (UTC). '
                'Approve while this preview and its Core session remain valid. If it expires, '
                'retain your choices, refresh validation and review a new preview; no automatic submission.')

    def require_current_approval(self, now=None):
        instant = now or datetime.now(timezone.utc)
        if self.request.get('operation') == 'deactivate':
            state.deactivation.require_today(self.request, instant)
            from self_paced_deactivation_intake import validate_request as validate_deactivation_intake
            validate_deactivation_intake(self.request, instant, for_submission=True)
        if instant >= timestamp(self.evidence['expires_at']):
            raise ValueError('SPL-APPROVAL-EXPIRED: request evidence expired before submission')
        if not validate_envelope(self.request, self.evidence, instant):
            raise ValueError('SPL-SESSION: current bound readiness required')
        from self_paced_url_lifecycle import require as require_url_lifecycle
        require_url_lifecycle(self.request, self.evidence['foundations'], instant)

    def approval_command(self, handle, *, user_authorized=False, now=None, reads=None, include_followups=True):
        self._require(handle, 'awaiting_approval')
        fixed_now = now  # Tests may fix time; live reads use their actual completion time.
        now = now or datetime.now(timezone.utc)
        if user_authorized is not True:
            raise ValueError('SPL-SESSION: current explicit authorization and fresh readiness required')
        self.require_current_approval(now)
        if state.create_linkage.generated(self.request):
            import self_paced_generated_identity as discovery
            if reads is None:
                raise ValueError('SPL-GENERATED-TITLE: fresh pre-submission read required')
            facts = self.evidence['foundations']
            self.pre_submit_discovery = discovery.baseline(self.request, self.evidence, reads,
                facts['self_paced_snapshot']['loaderContract']['registration_contract'],
                facts['generated_identity_qualification'], fixed_now)
        elif self.request.get('operation') in ('update', 'activate', 'deactivate'):
            if reads is None:
                raise ValueError('SPL-BASELINE-DRIFT: fresh existing-item read required before approval')
            self.pre_submit_existing = state.refresh_existing(self.request, self.evidence, reads, fixed_now)
        self.require_current_approval(fixed_now)
        if self.followup_preview is not None:
            import self_paced_post_import as post
            self.followup_approval = post.followup_owner().approve(self.followup_preview,
                user_authorized=user_authorized, include_followups=include_followups)
        self.stage = 'submission_uncertain'  # consume before external work
        self.submission_started_at = (fixed_now or datetime.now(timezone.utc)).isoformat()
        return {'command': 'approve', 'previewId': self.preview_id}

    def accept(self, handle, event, *, now=None):
        self._require(handle, 'submission_uncertain')
        receipt = receipt_from_report(event)
        now = now or datetime.now(timezone.utc)
        facts = self.evidence['foundations']
        snapshot = facts['self_paced_snapshot']
        result = {'source': SUBMISSION_SOURCE, 'validation_contract': 4,
                  'session_contract': SESSION_CONTRACT, 'binding': binding(self.request),
                  'facts_fingerprint': fingerprint(facts), 'baseline_fingerprint': state.baseline_digest(snapshot),
                  'registration_fingerprint': snapshot['loaderContract']['registration_contract']['fingerprint'],
                  'validated_at': self.validated_at, 'accepted_at': now.isoformat(), 'receipt': receipt,
                  'captured_artifact_fingerprint': self.capture_fingerprint}
        if self.request.get('operation') in ('update', 'activate', 'deactivate'):
            result.update(update_guard_version=1, pre_submit_existing=deepcopy(self.pre_submit_existing),
                          submission_started_at=self.submission_started_at)
        original_registration = self.evidence.get('read_observations', {}).get('loader_registration')
        if original_registration is not None:
            result['loader_registration_fingerprint'] = fingerprint(original_registration)
        if state.create_linkage.generated(self.request):
            result.update(recovery_method='guarded_discovery', pre_submit_discovery=deepcopy(self.pre_submit_discovery),
                          captured_artifact_fingerprint=self.capture_fingerprint, submission_started_at=self.submission_started_at)
        validate_record(self.request, result)
        if self.followup_approval is not None:
            import self_paced_post_import as post
            result['ess_followup_authorization'] = post.followup_owner().bind(self.followup_approval,
                receipt, self.followup_preview['plan']['context'])
        self.stage, self.preview_id, self.evidence = 'accepted', None, None
        return result

    def close(self, handle):
        if handle != self.handle:
            raise ValueError('SPL-SESSION: wrong process')
        self.outcome_uncertain = self.stage == 'submission_uncertain'
        self.stage = 'closed'
        self.preview_id, self.evidence = None, None
        self.followup_approval = None
