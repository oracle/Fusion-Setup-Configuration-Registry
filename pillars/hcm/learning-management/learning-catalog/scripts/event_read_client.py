"""Events-only guarded GET adapter using unchanged Core OAuth/HTTP helpers.

The other Catalog tasks keep SharedReads' subprocess transport. No writes,
arbitrary origins, token persistence or approval handling live in this adapter.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import json
from copy import deepcopy
from urllib.parse import urlsplit, parse_qsl

from community_create_resolver import module, ROOT, VERSION, ResolutionError


class EventReadClient:
    def __init__(self, reader):
        self.reader = reader
        self.core = module('event_read_core', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        self.props = learning_security.checked_properties(self.core.read_properties(reader.properties))
        if self.props.get('environment') != reader.environment or self.props.get('restBaseUrl', '').rstrip('/') != reader.host.rstrip('/'):
            raise ResolutionError('Events configured target changed; restart validation.', 'auth/authz')
        self.token = None

    def _authenticate(self, force=False):
        r = self.reader
        try:
            token = self.core.get_access_token(self.props, token_cache=r.token_cache,
                open_browser=False, callback_timeout=25, force_login=force)
        except Exception:
            raise ResolutionError('Shared OAuth session requires completed sign-in; resume through Core authentication.', 'auth/authz') from None
        changed = self.token is not None and token != self.token
        if force or changed:
            r.invalidate_event_cache()
            phase = getattr(r, '_event_phase', None)
            if phase:
                phase.record(auth_refreshes=1)
            prior = getattr(r, '_event_identity', None)
            if not prior:
                raise ResolutionError('Events OAuth session changed; collect fresh identity before resuming.', 'auth/authz')
            from catalog_identity import collect
            request, evidence = prior
            try:
                _, current = collect(request, properties=r.properties, token_cache=r.token_cache)
            except Exception:
                raise ResolutionError('Events renewed identity could not be verified; restart validation.', 'auth/authz') from None
            if (current.get('identity') != evidence.get('identity') or current.get('scim') != evidence.get('scim')
                    or current.get('identity_failure') or current.get('read_failures')):
                raise ResolutionError('Events identity/access changed; restart validation.', 'auth/authz')
        self.token = token

    def get(self, path, query=None, binary=False):
        r = self.reader
        if r.session_failure:
            raise r.session_failure
        if (r.environment != self.props.get('environment')
                or r.host.rstrip('/') != self.props.get('restBaseUrl', '').rstrip('/')):
            raise ResolutionError('Events configured target changed; restart validation.', 'auth/authz')
        parsed = urlsplit(path)
        host = urlsplit(r.host)
        if (parsed.fragment or '..' in parsed.path or '\\' in path
                or parsed.username or parsed.password
                or ((parsed.scheme or parsed.netloc) and
                    (parsed.scheme != 'https' or parsed.hostname != host.hostname
                     or (parsed.port if parsed.port is not None else 443) != (host.port or 443)))):
            raise ResolutionError('Read target must use the configured Fusion HTTPS origin.')
        allowed = (ROOT, f'/fscmRestApi/resources/{VERSION}/commonLookupsLOV',
                   f'/fscmRestApi/resources/{VERSION}/commonLookups',
                   f'/hcmRestApi/resources/{VERSION}/commonLookupsLOV',
                   '/hcmRestApi/resources/latest/dataLoaderBusinessObjects',
                   f'/fscmRestApi/resources/{VERSION}/profileValues',
                   f'/fscmRestApi/resources/{VERSION}/profileOptions/', '/documents/files/') + r.read_roots
        if not any(parsed.path == p or parsed.path.startswith(p if p.endswith('/') else p + '/') for p in allowed):
            raise ResolutionError('Read path is outside the Events validation route.')
        r.count += 1
        if r.count > 100:
            raise ResolutionError('Read budget exhausted; result remains incomplete.')
        params = dict(parse_qsl(parsed.query))
        params.update(query or {})
        # Core retains its enrolled-origin, TLS, redirect and proxy enforcement.
        props = {**self.props, 'restBaseUrl': r.host}
        url = self.core.build_url(props, parsed.path, params)
        headers = {'REST-Framework-Version': '9', 'Accept': '*/*' if binary else 'application/json'}
        if parsed.path in ('/fscmRestApi/applcoreApi/v1/attachDocTracker/describe',
                           '/fscmRestApi/applcoreApi/v1/attachUpload/describe'):
            headers['Accept'] = 'application/vnd.oracle.openapi3+json'
        timeout = 60 if parsed.path == ROOT + '/describe' else 25

        def send():
            phase = getattr(r, '_event_phase', None)
            if phase:
                phase.record(network_reads=1)
            return self.core.request_bytes(props, url, method='GET', access_token=self.token,
                headers=headers, json_body=None, timeout=timeout)

        try:
            self._authenticate()
            try:
                content, _, status = send()
            except self.core.FusionHttpError as error:
                if error.status_code not in (401, 403):
                    raise
                self._authenticate(force=True)
                content, _, status = send()  # Exactly one GET recovery, never a mutation.
            if not 200 <= status < 300:
                raise ResolutionError('Shared GET returned HTTP ' + str(status), 'Fusion API')
            return content if binary else json.loads(content)
        except self.core.FusionHttpError as error:
            failure = ResolutionError('Shared GET returned HTTP ' + str(error.status_code)
                + '; resolve through the owning shared workflow.',
                'auth/authz' if error.status_code in (401, 403) else 'Fusion API')
            if error.status_code in (401, 403):
                r.session_failure = failure
            raise failure from None
        except ResolutionError as error:
            if error.failure_class == 'auth/authz':
                r.session_failure = error
            raise
        except (UnicodeError, json.JSONDecodeError):
            raise ResolutionError('Shared read returned invalid content.', 'transport/environment') from None
        except Exception:
            r.session_failure = ResolutionError('Shared GET failed; verify Core authentication and target diagnostics.', 'transport/environment')
            raise r.session_failure from None


class EventReadMixin:
    """Events-only read behavior; other Catalog tasks delegate unchanged."""
    def begin_event_phase(self, name, principal, *, request=None, evidence=None):
        if self.business_object == 'learningEvents':
            from event_runtime import Phase
            if not principal:
                raise ValueError('EVT-READ: verified principal required for a phase')
            previous = getattr(self, '_event_phase', None)
            if previous:
                previous.invalidate(retire=True)
            self._event_principal = principal
            self._event_phase = Phase(name, (self.environment, self.host, principal))
            self._event_identity = (deepcopy(request), deepcopy(evidence)) if request is not None and evidence is not None else None

    def invalidate_event_cache(self):
        phase = getattr(self, '_event_phase', None)
        if phase:
            phase.invalidate()

    def event_cached(self, key, collect):
        phase = getattr(self, '_event_phase', None)
        if self.business_object != 'learningEvents' or phase is None:
            return collect()
        if phase.context != (self.environment, self.host, self._event_principal):
            phase.invalidate()
            raise ValueError('EVT-READ: phase target/principal changed; restart validation')
        return phase.cached(key, collect)

    def event_diagnostic(self):
        phase = getattr(self, '_event_phase', None)
        return phase.diagnostic() if phase else None

    def save_event_diagnostic(self):
        if self.business_object != 'learningEvents' or not self.event_diagnostic():
            return
        from event_runtime import save_diagnostic
        save_diagnostic(self.project, self.event_diagnostic())

    def _get(self, path, query=None, binary=False):
        if self.business_object != 'learningEvents':
            return super()._get(path, query, binary)
        # Only a single HTTP operation owns this lock. Schema collectors may
        # dispatch worker GETs and must never retain it while joining workers.
        with self.read_lock:
            if not hasattr(self, '_event_client'):
                self._event_client = EventReadClient(self)
            return self._event_client.get(path, query, binary)

    def get(self, path, query=None, binary=False):
        """Reuse Events metadata within one reader; business-state reads stay live."""
        if self.business_object == 'learningEvents' and getattr(self, 'session_failure', None):
            raise self.session_failure
        route = urlsplit(path).path
        metadata = (route.endswith('/describe')
                    or route.startswith('/hcmRestApi/resources/latest/dataLoaderBusinessObjects')
                    or route.startswith(f'/fscmRestApi/resources/{VERSION}/commonLookups')
                    or route.startswith(f'/fscmRestApi/resources/{VERSION}/standardLookups'))
        if self.business_object != 'learningEvents' or not metadata:
            return super().get(path, query, binary)
        key = ('get', path, json.dumps(query, sort_keys=True), binary)
        return self.event_cached(key, lambda: super(EventReadMixin, self).get(path, query, binary))

    def loader(self):
        if self.business_object != 'learningEvents':
            return super().loader()
        return self.event_cached(('schema', self.business_object), lambda: super(EventReadMixin, self).loader())

    def audience_loader(self):
        if self.business_object != 'learningEvents':
            return self._audience_loader()
        return self.event_cached(('schema', 'learningItemAudiences'), self._audience_loader)
