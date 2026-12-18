"""Events-owned OSCS follow-up. Core owns ESS transport; host owns verification."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
import json
from pathlib import Path
from catalog_access import binding, fingerprint, validate_envelope
from community_create_handoff import shared, REPO, inside

JOB = 'JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob'
INDEX = 'fa-hcm-learningitem'


def owner():
    return shared('events_learning_ess_followup',
        'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')


def payload():
    return {'jobDefinitionId': JOB, 'application': 'FscmEss', 'requestParameters': [
        {'name': 'submit.argument1', 'paramType': 'STRING', 'value': INDEX}]}


def prepare(request, capture_fingerprint, project_id):
    if request.get('task') != 'manage-events' or request.get('operation') not in ('create','update','activate'):
        return None
    context = {'skill_id': 'hcm.learning-management.learning-catalog.manage-events',
        'task_name': 'Manage Events', 'task_code': 'CUSTOM_EVENTS', 'project_id': project_id,
        'operation_ref': request['row_id'], 'setup_fingerprint': capture_fingerprint,
        **{k: request[k] for k in ('principal','runbook_ref','environment','host')}}
    return owner().prepare(context, [{'id':'oscs', 'purpose':'Refresh Learning item search index',
        'scope':'Global fa-hcm-learningitem index, not only this event',
        'trigger':'Successful terminal load and exact Event/activity readback, with no conflicting ingest; never on initiation alone',
        'after': [], 'payload':payload()}])


def handoff(request, submission, project_id, verification, *, now=None, stopped=False,
            existing_request_id=None, submission_state=None):
    """Host supplies fresh independent load/readback/duplicate evidence, not assent."""
    if (submission.get('source') != 'event_load_session.LiveSession.accept'
            or submission.get('binding') != binding(request)
            or submission.get('row_id') != request['row_id']
            or submission.get('operation') != request['operation'] or not submission.get('receipt')):
        raise ValueError('EVT-ESS: accepted receipt must match exact Event request')
    plan = prepare(request, submission.get('captured_artifact_fingerprint'), project_id)
    if plan is None:
        return {'status':'not_applicable'}
    consent = submission.get('ess_followup_authorization')
    if consent is None:
        return {'status':'approval_required', 'preview':plan}
    if stopped or consent.get('decision') == 'defer':
        return {'status':'deferred'}
    # Resume an already-bound request without re-submitting. The common owner
    # still verifies target, payload, receipt and approval before returning it.
    if existing_request_id is not None:
        if submission_state not in ('submitted', 'completed'):
            raise ValueError('EVT-ESS: resume requires the retained journal request ID')
    elif (not validate_envelope(request, verification, now)
            or verification.get('setup_receipt') != submission['receipt']
            or verification.get('load_outcome') != 'terminal_success'
            or verification.get('readback_status') != 'verified'
            or not verification.get('event_number') or not verification.get('evidence_ref')
            or verification.get('duplicate_check') != 'clear'
            or verification.get('job_ready') is not True):
        return {'status':'blocked', 'reason':'EVT-ESS: verify terminal load, exact readback, ESS readiness and duplicates'}
    prereqs = {'setup_outcome':'verified', 'job_ready':True, 'duplicate_check':'clear',
               'evidence_ref':verification.get('evidence_ref')}
    return owner().handoff(consent, plan['plan']['context'], submission['receipt'],
        plan['plan']['jobs'], 'oscs', prereqs, stopped=stopped,
        existing_request_id=existing_request_id, submission_state=submission_state)


def final_preview(request, submission, project_id, verification, *, now=None):
    """Offer once after all requested actions; never from a Draft intermediate."""
    if (not validate_envelope(request,verification,now)
            or verification.get('workflow_complete') is not True
            or verification.get('load_outcome')!='terminal_success'
            or verification.get('readback_status')!='verified'
            or verification.get('setup_receipt')!=submission.get('receipt')
            or submission.get('binding')!=binding(request)
            or not verification.get('event_number') or not verification.get('evidence_ref')):
        raise ValueError('EVT-ESS: completed requested workflow and current receipt-bound readback required')
    plan=prepare(request,submission.get('captured_artifact_fingerprint'),project_id)
    if plan is None: raise ValueError('EVT-ESS: unsupported final operation')
    return {'question':'Do you want this item to be visible in the Learning Catalog UI?',
            'markdown':'All requested loads and readback are complete. Run one global '
                       '`fa-hcm-learningitem` index job for UI visibility? This processes the '
                       'entire Learning item index. No UI verification will be performed.\n\n'
                       '```json\n'+json.dumps(payload(),sort_keys=True)+'\n```',
            'plan':plan,'workflow_fingerprint':fingerprint(verification),
            'ui_verification':'not_requested','index_scope':INDEX,
            'submission_fingerprint':fingerprint(submission)}


def final_choice(preview, submission, *, wants_ui, user_authorized=False):
    """Trusted host supplies the explicit response to the exact final ESS preview."""
    if type(wants_ui) is not bool or user_authorized is not True:
        raise ValueError('EVT-ESS: explicit final UI/index choice required')
    if (preview.get('ui_verification')!='not_requested' or not preview.get('workflow_fingerprint')
            or preview.get('submission_fingerprint')!=fingerprint(submission)):
        raise ValueError('EVT-ESS: current final workflow preview required')
    selected=deepcopy(submission)
    approved=owner().approve(preview['plan'],user_authorized=True,include_followups=wants_ui)
    selected['ess_followup_authorization']=owner().bind(approved,submission['receipt'],preview['plan']['plan']['context'])
    return selected


def dispatch(ready, project, journal_directory, submit_core):
    """Reserve before one Core submit-only call. A failure leaves the reservation.

    submit_core is the routed Core ESS adapter returning its structured result.
    The trusted host must first obtain handoff from current independent evidence.
    """
    if ready.get('status') != 'ready_for_core_submission':
        raise ValueError('EVT-ESS: only an approved verified handoff can submit')
    envelope = ready['ess_delegation_contract']
    import jsonschema
    jsonschema.validate(envelope, json.loads((REPO/'schemas/ess-delegation-contract.schema.json').read_text()))
    project = Path(project).resolve(strict=True)
    directory = Path(journal_directory).resolve(strict=True)
    if (not inside(project, REPO/'project') or not inside(directory, project)
            or directory != (project/'state/manage-events/ess-followups').resolve()
            or envelope['audit_context']['context']['project_id'] != project.name
            or envelope['request_payload'] != payload()):
        raise ValueError('EVT-ESS: exact project directory and approved index payload required')
    journal = owner().reserve(directory, envelope)
    result = submit_core(deepcopy(envelope))
    execution = result.get('execution_result', {})
    request_id = str(execution.get('requestId', ''))
    if execution.get('submitted') is not True or not request_id.isdecimal() or int(request_id) <= 0:
        raise ValueError('EVT-ESS: submission uncertain; reconcile reserved journal without replay')
    record = json.loads(journal.read_text(encoding='utf-8'))
    record.update(status='submitted', request_id=request_id)
    temporary = journal.with_suffix('.pending')
    with temporary.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2)
        stream.flush()
        import os
        os.fsync(stream.fileno())
    temporary.replace(journal)
    return {'status':'submitted', 'request_id':request_id, 'journal':str(journal),
            'poll_interval_seconds':30, 'wait_seconds':1800, 'ui_visibility':'not_verified'}


def submit_core_once(envelope, properties, *, token_cache='auto'):
    """Core primitive once, without the CLI's automatic authentication write retry."""
    from types import SimpleNamespace
    core = shared('event_followup_core_ess', 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')
    props = learning_security.checked_properties(core.read_properties(Path(properties)))
    target = envelope['fusion_environment_context']
    context = envelope['audit_context']['context']
    project = (REPO/'project'/context['project_id']).resolve(strict=True)
    if not inside(project, REPO/'project'):
        raise ValueError('EVT-ESS: project is outside the repository workspace')
    control = json.loads((project/'state/project-state.json').read_text())['runbook_control']
    if (props.get('environment') != target['environment']
            or props.get('restBaseUrl', '').rstrip('/') != target['restBaseUrl']
            or control.get('status') != 'active'
            or control.get('active_runbook_ref') != context['runbook_ref']
            or control.get('server_url', '').rstrip('/') != target['restBaseUrl']
            or envelope['request_payload'] != payload()):
        raise ValueError('EVT-ESS: environment, active Run Book or payload changed')
    args = SimpleNamespace(access_token=None, redirect_url=None, auth_code=None,
        open_browser=False, callback_timeout=1, token_cache=token_cache, force_login=False)
    try:
        token = core.get_token(props, args)
        core.validate_request_payload(envelope['request_payload'])
        response = core.submit_job_request(props, token, envelope['request_payload'])
        request_id = core.extract_request_id(response.body, response.headers)
        return {'execution_result':{'submitted':True, 'requestId':request_id}}
    except Exception:
        raise ValueError('EVT-ESS: Core submission did not return a confirmed receipt; reconcile without replay') from None
