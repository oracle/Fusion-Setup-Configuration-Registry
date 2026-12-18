"""Task-bound mappings to the supported Core ESS Python service.

The Core owner supplies an approved envelope and its already selected properties
and opaque access token. This module does not acquire, cache, print or persist
credentials, implement HTTP/polling, or invoke the retrying Core CLI entrypoint.
"""
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

AREA = Path(__file__).resolve().parents[1]
REPOSITORY = Path(__file__).resolve().parents[5]
SERVICE_PATH = REPOSITORY/'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py'
if SERVICE_PATH.resolve() != SERVICE_PATH:
    raise ValueError('ESS_SERVICE_PATH_MUST_BE_TRUSTED')
_spec = importlib.util.spec_from_file_location('fscr_pjr_core_ess_service', SERVICE_PATH)
_core = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _core
_spec.loader.exec_module(_core)

TASKS = {
    'PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_ENTERPRISE_LABOR_RESOURCES':
        'submit-process-to-maintain-project-enterprise-labor-resources',
    'PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX':
        'submit-process-to-maintain-project-resource-search-index',
}


class SubmissionInputError(ValueError):
    failure_class = 'input_validation'


class SubmissionUncertain(RuntimeError):
    """A POST may have reached Fusion; no automatic second attempt is permitted."""
    def __init__(self, failure_class, status=None):
        super().__init__('ESS_SUBMISSION_RECONCILIATION_REQUIRED')
        self.failure_class = failure_class
        self.http_status = status
        self.submission_attempted = True
        self.retry_permitted = False


def _require(condition, code):
    if not condition:
        raise SubmissionInputError(code)


def approved_task_payload(envelope, core_properties):
    """Check task identity and exact approved bytes without transforming payloads."""
    _require(isinstance(envelope, dict), 'APPROVED_ENVELOPE_REQUIRED')
    _require(envelope.get('contract_version') == '1.0' and
             envelope.get('stage') == 'approved_submission', 'APPROVED_STAGE_REQUIRED')
    task = envelope.get('task')
    _require(isinstance(task, dict) and task.get('task_code') in TASKS,
             'SUPPORTED_PJR_ESS_TASK_REQUIRED')
    contract = json.loads((AREA/TASKS[task['task_code']]/'references/submission-contract.json').read_text())
    _require(task.get('task_name') == contract['task_name'], 'TASK_IDENTITY_MISMATCH')
    context = envelope.get('fusion_environment_context')
    _require(isinstance(context, dict) and isinstance(core_properties, dict) and
             bool(context.get('environment')) and
             context['environment'] == core_properties.get('environment'),
             'APPROVED_ENVIRONMENT_MISMATCH')
    for key in ['restBaseUrl', 'issuer', 'clientId', 'service', 'scope']:
        if key in context:
            _require(context[key] == core_properties.get(key), 'APPROVED_PROFILE_MISMATCH')
    approval = envelope.get('approval')
    _require(isinstance(approval, dict) and approval.get('explicit_submission_approval') is True,
             'EXPLICIT_SUBMISSION_APPROVAL_REQUIRED')
    payload = deepcopy(envelope.get('request_payload'))
    _require(isinstance(payload, dict), 'APPROVED_PAYLOAD_REQUIRED')
    try:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'),
                                          allow_nan=False).encode()).hexdigest()
    except (TypeError, ValueError):
        raise SubmissionInputError('APPROVED_PAYLOAD_NOT_JSON') from None
    _require(approval.get('approved_payload_sha256') == digest, 'APPROVED_PAYLOAD_HASH_MISMATCH')
    expected = {'jobDefinitionId':contract['job_definition_id'],
                'application':contract['application'], 'product':contract['product']}
    expected_keys = set(expected) | ({'requestParameters'} if contract['parameters'] else set())
    _require(set(payload) == expected_keys and
             all(payload.get(k) == value for k, value in expected.items()),
             'FIXED_JOB_IDENTITY_MISMATCH')
    job = envelope.get('job_contract')
    _require(isinstance(job, dict) and job.get('job_definition_id') == expected['jobDefinitionId']
             and job.get('application') == expected['application'], 'JOB_CONTRACT_MISMATCH')
    if contract['parameters']:
        values = payload['requestParameters']
        _require(isinstance(values, list) and len(values) == len(contract['parameters']),
                 'PARAMETER_POSITIONS_REQUIRED')
        for actual, parameter in zip(values, contract['parameters']):
            _require(isinstance(actual, dict) and set(actual) == {'name','paramType','value'}
                     and actual['name'] == parameter['name']
                     and actual['paramType'] == parameter['paramType']
                     and actual['value'] in parameter['values'], 'PARAMETER_CONTRACT_MISMATCH')
        _require(any(p['value'] == 'Y' for p in values), 'ALL_N_IS_NO_ACTION')
    options = envelope.get('execution_options')
    _require(isinstance(options, dict) and set(options) == {'wait_seconds','poll_interval_seconds'}
             and all(type(v) is int and v > 0 for v in options.values()), 'EXECUTION_OPTIONS_INVALID')
    return payload, digest, options


def submit_approved_once(envelope, *, core_properties, core_access_token):
    """Called by the Core owning workflow after its envelope/approval checks.

    Core's service explicitly supports direct Python calls (module lines 3-6).
    Calling its public submit function once avoids the CLI's retry handler while
    retaining Core transport, destination validation and credential handling.
    Persist the returned sanitized receipt through the project artifact owner
    before entering Core's existing-request-ID tracking workflow.
    """
    payload, digest, options = approved_task_payload(envelope, core_properties)
    try:
        response = _core.submit_job_request(core_properties, core_access_token, payload)
        for key in ('id','requestId'):
            if response.body.get(key) is not None:
                raw_id = response.body[key]
                if not (type(raw_id) is int or isinstance(raw_id,str) and raw_id.isascii() and raw_id.isdigit()):
                    raise ValueError('POSITIVE_ACCEPTED_ID_REQUIRED')
                break
        request_id = _core.extract_request_id(response.body, response.headers)
        if type(request_id) is not int or request_id <= 0:
            raise ValueError('POSITIVE_ACCEPTED_ID_REQUIRED')
    except _core.FusionHttpError as error:
        category = 'auth_authz' if error.status_code in {401,403} else 'fusion_api_error'
        raise SubmissionUncertain(category, error.status_code) from None
    except Exception:
        raise SubmissionUncertain('transport_or_environment') from None
    result = _core.build_result(props=core_properties, request_id=request_id, submitted=True,
        submit_response=None, location=None, status=None, wait_seconds=0,
        poll_interval=options['poll_interval_seconds'])
    result['audit_summary'].update(task_code=envelope['task']['task_code'],
                                   approved_payload_sha256=digest)
    result['diagnostics'].update(automatic_resubmission=False,
                                  receipt_required_before_tracking=True)
    return result
