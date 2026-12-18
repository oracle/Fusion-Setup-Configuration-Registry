"""Events-owned AI route; existing Core helpers own OAuth and HTTP transport."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

AGENT = 'ORA_HCM_LEARNING_DEFINITION_DESCRIPTORS_GENERATOR'


def core():
    from community_create_handoff import shared
    return shared('event_generation_core_rest', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')


class FusionAIClient:
    service = 'fusion-ai'

    def __init__(self, properties, *, fusion_ai_scope=None, token_cache='auto', open_browser=True, timeout=60):
        self.core = core()
        props = learning_security.checked_properties(self.core.read_properties(Path(properties)))
        if fusion_ai_scope is not None:
            props = {**props, 'fusion_ai_scope': fusion_ai_scope}
        self.props = self.core.service_auth_properties({**props, '_rest_service': self.service},
            base_url_property='restBaseUrl', scope_property='fusion_ai_scope')
        if not re.fullmatch(r'urn:opc:resource:fusion:[A-Za-z0-9_.-]+:fusion-ai/', self.props['scope']):
            raise ValueError('fusion_ai_scope must include the configured Fusion AI resource scope')
        base = urlsplit(self.props['restBaseUrl'])
        self.host = base.scheme + '://' + base.netloc
        self.environment = self.props['environment']
        self.token_cache, self.open_browser, self.timeout = token_cache, open_browser, timeout
        self._token = None

    def authenticate(self, *, force_login=False):
        """Explicit Core login/renewal for this selected scope; never return tokens."""
        self._token = self.core.get_access_token(self.props, token_cache=self.token_cache,
            open_browser=self.open_browser, force_login=force_login)

    def _request(self, job_id=None, parameters=None):
        path = '/api/fusion-ai/orchestrator/agent/v1/' + AGENT
        if job_id is not None:
            if not isinstance(job_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,200}', job_id):
                raise ValueError('EVT-GENERATE: invalid Fusion AI job identifier')
            path += '/status/' + job_id
        else:
            if not isinstance(parameters, dict):
                raise ValueError('EVT-GENERATE: generation parameters must be an object')
            path += '/invokeAsync'
        url = self.core.rest_url(self.core.request_context(self.props), path)
        if self._token is None:
            self.authenticate()
        body = None if job_id is not None else {
            'conversational': 'false', 'message': '', 'parameters': parameters}
        content, _, status = self.core.request_bytes(self.props, url,
            method='GET' if job_id is not None else 'POST', access_token=self._token,
            headers={'REST-Framework-Version': '9'}, json_body=body, timeout=self.timeout)
        # No automatic replay, including authentication failures on POST.
        if not 200 <= status < 300:
            raise ValueError('EVT-GENERATE: unsuccessful HTTP status')
        result = json.loads(content)
        if not isinstance(result, dict):
            raise ValueError('EVT-GENERATE: response must be an object')
        return result

    def invoke(self, agent, parameters):
        if agent != AGENT:
            raise ValueError('EVT-GENERATE: only the Event descriptors generator is supported')
        return self._request(parameters=parameters)

    def status(self, agent, job_id):
        if agent != AGENT:
            raise ValueError('EVT-GENERATE: only the Event descriptors generator is supported')
        return self._request(job_id=job_id)
