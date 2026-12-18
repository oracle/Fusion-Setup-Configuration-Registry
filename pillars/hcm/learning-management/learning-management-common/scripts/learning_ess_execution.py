"""Learning adapter to Core ESS primitives; no HTTP implementation or write retries."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from pathlib import Path
from types import SimpleNamespace
import importlib.util
import json
import sys
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[5]


def module(name, path):
    path = REPO/path
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


class CoreEss:
    def __init__(self, project, context, properties, *, principal_reader, token_cache='auto'):
        self.project, self.context = Path(project).resolve(strict=True), dict(context)
        self.properties, self.token_cache = Path(properties), token_cache
        self.principal_reader, self._verified_token = principal_reader, None
        self.core = module('learning_followup_core_ess',
                           'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')

    def session(self):
        self.project.relative_to(REPO/'project')
        control = json.loads((self.project/'state/project-state.json').read_text())['runbook_control']
        props = learning_security.checked_properties(self.core.read_properties(self.properties))
        if (self.project.name != self.context['project_id'] or control.get('status') != 'active'
                or control.get('active_runbook_ref') != self.context['runbook_ref']
                or control.get('server_url', '').rstrip('/') != self.context['host']
                or props.get('restBaseUrl', '').rstrip('/') != self.context['host']
                or props.get('environment') != self.context['environment']):
            raise ValueError('Learning ESS target or active Run Book changed')
        auth = sys.modules['fusion_auth']
        props = {**props, **auth.oauth_endpoints(props)}
        token = auth.load_file_cached_access_token(auth.token_cache_path(props, str(self.token_cache)), props)
        if not token:
            raise ValueError('Resume Core authentication before ESS; no automatic browser sign-in or write replay')
        if self._verified_token != token:
            if self.principal_reader() != self.context['principal']:
                raise ValueError('Learning ESS principal differs from approved operation')
            self._verified_token = token  # Memory only, never journalled.
        args = SimpleNamespace(access_token=token, redirect_url=None, auth_code=None,
            open_browser=False, callback_timeout=1, token_cache=self.token_cache, force_login=False)
        return props, self.core.get_token(props, args)

    def submit_once(self, envelope):
        import jsonschema
        jsonschema.validate(envelope, json.loads((REPO/'schemas/ess-delegation-contract.schema.json').read_text()))
        consent = module('learning_execution_consent',
            'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')
        payload = envelope['request_payload']
        if (envelope['stage'] != 'approved_submission'
                or envelope['audit_context']['context'] != self.context
                or envelope['fusion_environment_context'] != {'environment': self.context['environment'],
                                                             'restBaseUrl': self.context['host']}
                or envelope['approval']['approved_payload_sha256'] != consent.digest(payload)):
            raise ValueError('Learning ESS envelope differs from retained approval')
        props, token = self.session()
        self.core.validate_request_payload(payload)
        # Deliberately call the one-shot Core primitive, not its CLI retry loop.
        response = self.core.submit_job_request(props, token, payload)
        request_id = self.core.extract_request_id(response.body, response.headers)
        return {'execution_result': {'submitted': True, 'requestId': request_id},
                'audit_summary': {'environment': self.context['environment'],
                                  'rest_host': urlsplit(self.context['host']).netloc}}

    def read_once(self, request_id):
        if not str(request_id).isdecimal() or int(request_id) <= 0:
            raise ValueError('Retained positive ESS request ID required')
        props, token = self.session()
        status = self.core.get_job_request(props, token, request_id, timeout=25).body
        return self.core.build_result(props=props, request_id=int(request_id), submitted=False,
            submit_response=None, location=None, status=status, wait_seconds=0, poll_interval=30)

    def recent(self, job_definition):
        recent = module('learning_execution_recent',
            'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_recent.py')
        props, token = self.session()
        return recent.recent_requests(self.core, props, token, job_definition=job_definition,
            since_minutes=1440, timeout=25,
            fields='requestId,jobDefinitionId,state,cause,completedTime,requestParameters,submissionTime')

    def current_account(self):
        """Exact current-principal SCIM GET for documented-role assessment only."""
        rest = module('learning_execution_core_rest',
                      'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        props, token = self.session()
        url = rest.build_url(rest.request_context(props), '/hcmRestApi/scim/Users',
            {'filter': 'userName eq ' + json.dumps(self.context['principal']), 'count': '2'})
        body, _, status = rest.request_bytes(props, url, method='GET', access_token=token,
            headers={'Accept': 'application/json'}, json_body=None, timeout=25)
        if status != 200:
            raise ValueError('Current ESS account read unavailable')
        return json.loads(body)
