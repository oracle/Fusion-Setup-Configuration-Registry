"""Receipt-bound Learning completion; never creates or replays a loader request.

The task owner supplies independent reads and dispatches exact approved ESS
envelopes through Core. Indexing and specialist search are separate stages.
"""
from copy import deepcopy
from datetime import datetime, timezone, timedelta

from catalog_access import binding, fingerprint
from course_parent_readback import timestamp
import self_paced_batch as batch
import self_paced_content_contract as content
import self_paced_processing as processing
import self_paced_readback as readback
import self_paced_state as state
import self_paced_post_import as post


class CompletionBlocked(ValueError):
    pass


def summary(result):
    """Keep CLI output compact; full independent evidence stays in the workspace."""
    if result.get('status') == 'planned':
        return result
    public = {k: result[k] for k in ('status', 'receipt', 'automaticRetry') if k in result}
    public['jobs'] = {k: {'request_id': v.get('request_id'), 'state': v.get('last_status', {}).get('state')}
                      for k, v in result.get('jobs', {}).items()}
    public['rows'] = {k: {'outcome': v.get('outcome'),
                          'search': result.get('search', {}).get(k, {}).get('status', 'not_checked')}
                      for k, v in result.get('rows', {}).items()}
    if result.get('audience_load'):
        public['audience_load'] = deepcopy(result['audience_load'])
    if result.get('next_action'):
        public['next_action'] = result['next_action']
    if result.get('items'):
        public['items'] = deepcopy(result['items'])
    if result.get('errors'):
        public['errors'] = deepcopy(result['errors'])
    if result.get('customer_report'):
        public['customer_report'] = result['customer_report']
    if result.get('course_handoffs'):
        public['course_associations'] = {k: {'course': v.get('intent'), **{name: v[name] for name in
            ('status', 'resolved_course', 'prompt', 'choices', 'diagnostic') if name in v}}
            for k, v in result['course_handoffs'].items()}
    if result.get('status') == 'blocked' and result.get('diagnostic'):
        public['diagnostic'] = result['diagnostic']
    return public


def job_outcome(status):
    """Sparse scheduler states are interpreted locally; explicit errors win."""
    current = str(status.get('state') or '').upper()
    cause = str(status.get('cause') or '').upper()
    if (any(status.get(k) for k in ('errorType', 'errorWarningMessage', 'errorWarningDetail'))
            or any(x in current + ' ' + cause for x in ('ERROR', 'FAIL', 'CANCEL', 'EXPIRED'))):
        return 'failed'
    if current in ('SUCCEEDED', 'SUCCESS') or cause in ('PROCESS_SUCCESS', 'PROCESS_COMPLETED', 'SUCCESS'):
        return 'succeeded'
    return 'pending'


def approved_plan(members, accepted, project_id):
    """Recover the original consent, without regenerating its immutable hash."""
    record = accepted.get('ess_followup_authorization')
    if record is None:
        return None
    owner = post.followup_owner()
    plan = owner.validate(record['preview'])
    ctx = plan['context']; request = members[0]['request']
    if (record.get('setup_receipt') != accepted['receipt']
            or record.get('setup_receipt_sha256') != owner.digest(accepted['receipt'])
            or ctx.get('project_id') != project_id
            or any(ctx.get(k) != request[k] for k in ('environment', 'host', 'principal', 'runbook_ref'))
            or ctx.get('setup_fingerprint') != accepted['submissions'][0]['captured_artifact_fingerprint']
            or ctx.get('task_code') != 'CUSTOM_SELF_PACED_LEARNING'
            or ctx.get('task_name') != 'Manage Self-Paced Learning'):
        raise CompletionBlocked('SPL-COMPLETION-BINDING: original consent differs from accepted receipt')
    allowed = [post.ingest_payload(), post.process_payload('ORA_OTH_CONT_TYPE'),
               post.process_payload('ORA_VIDEO_CONTENT_TYPE')]
    for job in plan['jobs']:
        if job['payload'] not in allowed:
            raise CompletionBlocked('SPL-COMPLETION-BINDING: unsupported approved payload')
    return plan if record.get('decision') == 'approve' else None


def finding(request, facts, submission, load, observed, *, current_registration, media=None, now=None, qualified_effects=None):
    """Evaluate the bounded create contract, rather than accept caller pass flags.

    URL proof requires exact independent parent/content reads, current metadata,
    zero usage and no where-used dependencies for create/metadata maintenance.
    Deactivation permits usage/dependencies with correlated server processing.
    Both require no unresolved changes or messages. File proof also
    requires matching bytes and an attributable approved media receipt.
    """
    now = now or datetime.now(timezone.utc)
    initial = readback.assess(request, facts, submission, load, observed, now=now, qualified_effects=qualified_effects)
    if load.get('data_set_evidence', {}).get('server_failures'):
        raise CompletionBlocked('SPL-LOAD-SERVER-ERROR: Core diagnostics report HTTP 5xx; reconcile the same receipt')
    if initial['outcome'] == 'AWAITING_PUBLICATION':
        raise CompletionBlocked('SPL-PUBLICATION-PENDING: parent remains Pending Processing with unpublished flags')
    keys = ('identity', 'lifecycle', 'content', 'changed_fields', 'preserved_fields')
    if not all(initial[k] == 'verified' for k in keys):
        raise CompletionBlocked('SPL-COMPLETION-STATE: independent item/content verification failed')
    if current_registration != submission['registration_fingerprint']:
        raise CompletionBlocked('SPL-REGISTRATION-DRIFT: current deployed contract differs')
    signal = processing.signals(observed, request, submission)
    if (not signal['complete'] or signal['processing_failure_observed']
            or signal['content'] != 'active_observed' or signal['messages'] != 'none_observed'
            or signal['catalog_changes'] not in ('none_observed', 'terminal_deactivation_observed')):
        raise CompletionBlocked('SPL-COMPLETION-PENDING: content, messages or changes require reconciliation')
    activation = request.get('operation') == 'activate' and request.get('url_activation_origin') is not None
    if activation:
        from self_paced_url_lifecycle import require_activation
        require_activation(request, facts, timestamp(submission['validated_at']))
    deactivation = request.get('operation') == 'deactivate'
    update = request.get('operation') == 'update' or activation or deactivation
    visibility = (facts['self_paced_snapshot'].get('parent') or {}).get('learningItemVisibility') if update else request['inputs'].get('learningItemVisibility')
    if (request.get('operation') not in ('create', 'update', 'deactivate') and not activation) or visibility not in ('PUBLIC', 'PRIVATE'):
        raise CompletionBlocked('SPL-COMPLETION-SCOPE: automatic completion covers supported creates and Open/Private sparse metadata updates')
    scope = processing.operation_scope(request, facts['self_paced_snapshot'], observed)
    if deactivation:
        if not state.deactivation.processing_ready(request, facts['self_paced_snapshot'], observed, submission):
            raise CompletionBlocked('SPL-COMPLETION-PENDING: used-item deactivation requires a receipt-correlated successful change request')
    elif any(float(v) != 0 for v in scope['usage'].values()) or state.page_items(observed['collections']['whereUsed']):
        raise CompletionBlocked('SPL-COMPLETION-SCOPE: changed learner impact requires its owning workflow')
    ref = 'self_paced_completion.finding:' + fingerprint(observed)
    extra = {}
    refs = {k: ref for k in ('terminal_success', 'content_usable', 'no_pending_changes')}
    if update:
        from self_paced_existing_content import ready
        ready(observed)
        extra = {'completion_basis': 'qualified_item_state', 'operation_scope': scope,
                 'completion_contract': 'spl.public-metadata-update.v1'}
        refs.update(source_contract='references/existing-item-updates.md',
                    deployment_contract='registration:' + current_registration,
                    target_configuration=ref + ':preserved-content-zero-use-empty-changes-messages',
                    operation_completion_contract='references/existing-item-updates.md#completion')
        if activation:
            extra['completion_contract'] = 'spl.staged-url-activation.v1'
            refs.update(source_contract='references/url-publication-lifecycle.md',
                        operation_completion_contract='references/url-publication-lifecycle.md#activation-and-recovery')
        if deactivation:
            extra['completion_contract'] = 'spl.immediate-deactivation.v2'
            extra['deactivation_impact'] = {'before': state.deactivation.impact_summary(facts['self_paced_snapshot']),
                                            'after': state.deactivation.impact_summary(observed)}
            refs['target_configuration'] = ref + ':preserved-content-receipt-bound-deactivation'
            refs.update(source_contract='references/deactivation.md',
                        operation_completion_contract='references/deactivation.md#completion')
    elif content.binary_applies(request):
        from self_paced_binary_contract import FORMATS
        payload = post.process_payload(FORMATS[request['inputs']['content_format_intent']][4])
        media = media or {}; envelope = media.get('envelope', {})
        if (envelope.get('request_payload') != payload
                or envelope.get('audit_context', {}).get('setup_receipt') != submission['receipt']
                or envelope.get('fusion_environment_context') != {'environment': request['environment'], 'restBaseUrl': request['host']}
                or not media.get('request_id') or not media.get('evidence_ref')
                or job_outcome(media.get('last_status', {})) != 'succeeded'
                or timestamp(observed['checked_at']) < timestamp(media['terminal_observed_at'])):
            raise CompletionBlocked('SPL-COMPLETION-MEDIA: attributable successful approved media receipt required')
        refs['terminal_success'] = media['evidence_ref']
    else:
        if content.intent(request)['meaning'] not in ('Web URL', 'AICC URL', 'Assessment', 'Observation Checklist'):
            raise CompletionBlocked('SPL-COMPLETION-SCOPE: unsupported synchronous content')
        extra = {'completion_basis': 'qualified_item_state', 'operation_scope': scope,
                 'completion_contract': 'spl.public-create.v1'}
        # Current target behavior and metadata are checked above and by readback;
        # the versioned task contract owns the synchronous URL create semantics.
        refs.update(source_contract='references/web-url-create-contract.md',
                    deployment_contract='registration:' + current_registration,
                    target_configuration=ref + ':zero-use-empty-changes-messages',
                    operation_completion_contract='references/durable-completion.md#public-create-contract')
    from self_paced_assessment import applies as assessment_applies
    if request['operation'] == 'create' and assessment_applies(request):
        observation = content.intent(request)['meaning'] == 'Observation Checklist'
        reference = 'references/observation-checklist-questionnaires.md' if observation else 'references/assessment-questionnaires.md'
        extra['completion_contract'] = 'spl.observation-checklist-create.v1' if observation else 'spl.assessment-create.v1'
        refs.update(source_contract=reference,
                    operation_completion_contract=reference + '#completion')
    if request['operation'] == 'create' and 'evaluation' in request.get('inputs', {}):
        reference = 'references/evaluation-questionnaires.md'
        extra['completion_contract'] = 'spl.evaluation-create.v1'
        refs.update(source_contract=reference,
                    operation_completion_contract=reference + '#approval-and-completion')
    return {'binding': binding(request), 'checked_at': now.isoformat(),
            'expires_at': min(now + timedelta(minutes=15), timestamp(observed['checked_at']) + timedelta(minutes=15)).isoformat(),
            'provider': state.PROVIDER, 'source': 'reviewed_owner_evaluation',
            'report_reference': ref, 'baseline_fingerprint': state.baseline_digest(observed),
            'processing_kind': 'catalog_changes', 'applicability': 'required', **extra,
            'fields': {'learningItemId': {'value': str(observed['parent']['learningItemId']),
                'result': 'pass', 'evidence_ref': ref,
                'checks': {k: {'result': 'pass', 'evidence_ref': v} for k, v in refs.items()}}}}


def run(members, accepted, owner, save, *, prior=None, project_id, dry_run=False):
    """One continuation for single and batch receipts; owner owns real effects."""
    if accepted.get('batch_context') is not None and accepted['batch_context'] != batch.context(members, verify_content=False):
        raise CompletionBlocked('SPL-COMPLETION-BINDING: original batch membership differs')
    if len({s.get('captured_artifact_fingerprint') for s in accepted['submissions']}) != 1:
        raise CompletionBlocked('SPL-COMPLETION-BINDING: member captures differ')
    for member, sub in zip(members, accepted['submissions']):
        if readback.validate_submission(member['request'], member['evidence']['foundations'], sub) != accepted['receipt']:
            raise CompletionBlocked('SPL-COMPLETION-BINDING: member receipt differs')
    if len(members) != len(accepted['submissions']) or not members:
        raise CompletionBlocked('SPL-COMPLETION-BINDING: complete membership required')
    plan = approved_plan(members, accepted, project_id)
    result = deepcopy(prior or {})
    digest = fingerprint({'receipt': accepted['receipt'], 'members': [fingerprint(m['request']) for m in members]})
    if result and result.get('binding') != digest:
        raise CompletionBlocked('SPL-COMPLETION-BINDING: completion belongs to another request')
    result.update(binding=digest, receipt=accepted['receipt'], automaticRetry=False)
    if dry_run:
        return {'binding': digest, 'receipt': accepted['receipt'], 'automaticRetry': False,
                'status': 'planned', 'networkCalls': 0, 'submissions': 0,
                'jobs': [j['id'] for j in plan['jobs']] if plan else [], 'itemCount': len(members)}
    if result.get('diagnostic') or result.get('next_action') or result.get('errors'):
        previous = {'status': result.get('status')}
        for key in ('diagnostic', 'next_action', 'errors'):
            if key in result:
                previous[key] = result.pop(key)
        result.setdefault('previous_outcomes', []).append(previous)
    result.pop('search', None)
    result.pop('customer_report', None)
    # These are observations of this run; the audience owner's separate journal
    # retains any actual association receipt and prevents a duplicate load.
    for key in ('audience_handoffs', 'audience_load', 'course_handoffs', 'activation_handoffs'):
        result.pop(key, None)
    from self_paced_customer_results import item_result
    result.update(status='running', jobs=result.get('jobs', {}), rows={},
                  items={m['request']['row_id']: item_result(m) for m in members})
    save(result)
    try:
        loads = owner.loads(members, accepted)
        uploads = {}
        course_pending = []
        audience_pending = []
        for member, sub, load in zip(members, accepted['submissions'], loads):
            if content.binary_applies(member['request']):
                row = member['request']['row_id']
                uploaded = owner.observe(member, sub, load, upload_only=True)
                uploads[row] = {'load': load, 'observed': uploaded}
                result['items'][row] = item_result(member, uploaded)
        if plan is None and uploads:
            result['status'] = ('processing_deferred' if accepted.get('ess_followup_authorization')
                                else 'index_approval_required')
            save(result)
            return result
        if plan:
            for job in plan['jobs']:
                if job['payload'] == post.ingest_payload():
                    continue
                result['jobs'][job['id']] = owner.job(job, members, accepted, plan, uploads=uploads, verifications={}, completed=result['jobs'])
                save(result)
        # Loads/readbacks collected after media must be newly receipt-bound.
        loads = owner.loads(members, accepted)
        for member, sub, load in zip(members, accepted['submissions'], loads):
            request = member['request']; row = request['row_id']
            observed = None
            proof = None
            options = {}
            try:
                observed = owner.observe(member, sub, load, upload_only=False)
                result['items'][row] = item_result(member, observed)
                from self_paced_derived import language_finding
                effects = language_finding(request, member['evidence']['foundations']['self_paced_snapshot'],
                                           observed=observed, submission=sub)
                options = {'qualified_effects': effects} if effects is not None else {}
                proof = owner.processing(member, sub, load, observed, result, **options)
                report = readback.assess(request, member['evidence']['foundations'], sub, load, observed, proof, **options)
                result['items'][row] = item_result(member, observed, report)
                result['rows'][row] = report; save(result)
                if report['outcome'] == 'AWAITING_ACTIVATION':
                    from self_paced_url_lifecycle import activation_request
                    handoff = activation_request({'request': request,
                        'facts': member['evidence']['foundations'], 'submission': sub,
                        'load': load, 'observed': observed, 'processing': proof})
                    result.setdefault('activation_handoffs', {})[row] = handoff
                    owner.settle(member, sub, load, observed, proof, **options)
                    raise CompletionBlocked('SPL-URL-ACTIVATION: verified Draft awaits exact activation preview')
                if report['outcome'] == 'AWAITING_AUDIENCE_CONFIGURATION':
                    handoff = owner.audience_handoff(member, sub, load, observed)
                    result.setdefault('audience_handoffs', {})[row] = handoff
                    if handoff['status'] != 'verified':
                        audience_pending.append(row)
                        continue
                    # Associations appeared between the first read and preparation.
                    observed = owner.observe(member, sub, load, upload_only=False)
                    proof = None
                    effects = language_finding(request, member['evidence']['foundations']['self_paced_snapshot'],
                                               observed=observed, submission=sub)
                    options = {'qualified_effects': effects} if effects is not None else {}
                    proof = owner.processing(member, sub, load, observed, result, **options)
                    report = readback.assess(request, member['evidence']['foundations'], sub, load, observed, proof, **options)
                    result['rows'][row] = report
                    result['items'][row] = item_result(member, observed, report)
                    if report['outcome'] != 'VERIFIED':
                        raise CompletionBlocked('SPL-COMPLETION-STATE: audience no-op requires independent readback')
                if report['outcome'] != 'VERIFIED':
                    raise CompletionBlocked('SPL-COMPLETION-STATE: row remains unverified')
                owner.settle(member, sub, load, observed, proof, **options)
                if request.get('relationships', {}).get('course'):
                    course_pending.append((member, sub, load, observed, proof, options))
            except (ValueError, KeyError, TypeError, OSError) as exc:
                from self_paced_diagnostics import diagnostic
                detail = diagnostic(exc, 'item_completion', submission_possible=True)
                # A processing failure must not hide the independently read
                # lifecycle/content differences for this item.
                if observed is not None:
                    report = readback.assess(request, member['evidence']['foundations'], sub,
                                             load, observed, proof, **options)
                    result['rows'][row] = report
                    result['items'][row] = item_result(member, observed, report)
                else:
                    result['rows'][row] = {'outcome': 'READBACK_BLOCKED'}
                    result['items'][row]['outcome'] = 'READBACK_BLOCKED'
                result.setdefault('errors', []).append({'row_id': row, 'diagnostic': detail})
                # Authentication/binding failures affect the remaining reads.
                # Preserve the row diagnostic, then stop at the shared boundary.
                if detail['failure_class'] == 'auth_authz' or detail['code'] == 'SPL-COMPLETION-BINDING':
                    raise
            save(result)
        if result.get('errors'):
            result.update(status='blocked', next_action=(
                'Review each item diagnostic and resume completion for the original receipt after resolving '
                'its dependency. Verified rows are retained; indexing and the aggregate audience load remain deferred.'))
            save(result)
            return result
        if audience_pending:
            result['audience_load'] = owner.audience_batch_handoff()
            result.update(status='audience_approval_required',
                next_action='Continue the audience-only Core Data Loader session, review its captured-input preview and approve that load, then resume this original receipt. The parent items already exist.')
            save(result)
            return result
        if plan:
            for job in plan['jobs']:
                if job['payload'] != post.ingest_payload():
                    continue
                result['jobs'][job['id']] = owner.job(job, members, accepted, plan, uploads=uploads,
                    verifications=result['rows'], completed=result['jobs'])
                save(result)
        indexing_needed = any(post.index_eligible(m['request'], m['evidence']['foundations']['self_paced_snapshot']) for m in members)
        if not indexing_needed and not uploads:
            result['status'] = 'completed'
        elif plan is None or not any(j['payload'] == post.ingest_payload() for j in plan['jobs']):
            result['status'] = 'processing_deferred' if accepted.get('ess_followup_authorization') else 'index_approval_required'
        else:
            result['search'] = {m['request']['row_id']: owner.search(m) for m in members}
            result['status'] = ('completed' if all(v.get('status') == 'visible' for v in result['search'].values())
                                else 'search_verification_pending')
        # A newly created SPL must be indexed before the Course selector can
        # establish its eligibility. The handoff follows item verification and
        # any approved indexing; it never starts an association mutation.
        for member, sub, load, observed, proof, options in course_pending:
            row = member['request']['row_id']
            intent = deepcopy(member['request']['relationships']['course'])
            try:
                handoff = (owner.course_handoff(member, sub, load, observed, proof, **options) if result['status'] == 'completed'
                           else {'status': 'awaiting_spl_completion', 'intent': intent})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                from self_paced_diagnostics import diagnostic
                handoff = {'status': 'course_resolution_blocked', 'intent': intent,
                           'diagnostic': diagnostic(exc, 'course_handoff', submission_possible=False)}
            result.setdefault('course_handoffs', {})[row] = handoff
            save(result)
        if result['status'] == 'completed' and any(v.get('status') != 'completed' for v in result.get('course_handoffs', {}).values()):
            result['status'] = 'course_association_pending'
    except KeyboardInterrupt:
        result['status'] = 'interrupted'; result['next_action'] = 'Resume completion for this receipt; jobs are retained'
    except (ValueError, KeyError, TypeError, OSError) as exc:
        from self_paced_diagnostics import diagnostic
        result.update(status='blocked', diagnostic=diagnostic(exc, 'completion', submission_possible=True))
    save(result)
    return result
