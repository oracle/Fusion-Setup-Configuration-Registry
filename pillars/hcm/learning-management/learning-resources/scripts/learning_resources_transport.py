"""Learning-only routing gaps around unchanged Core services.

Core owns OAuth enrollment, login, private caches and service-bound tokens. This
adapter supplies direct routing through Core's supported handler hook. The Core
metadata client has no opener callback, so keep only that request shim here;
reuse its framework constants and public session upload function. Core sessions
retain source validation, payload generation, approval and execution state.
"""
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
for directory in ('core/auth/fusion-oauth-authentication/scripts',
                  'core/fusion-api/rest-api-client/scripts', 'core/data-loader/scripts'):
    sys.path.insert(0, str(ROOT / directory))
import fusion_auth as core_auth
import data_loader_metadata as metadata
import trusted_http
sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_security


def __getattr__(name):
    return getattr(core_auth, name)


def load_routing_policy():
    """Load an operator-reviewed local policy; default to normal proxy routing."""
    configured = os.environ.get('FSCR_LEARNING_ROUTING_POLICY')
    path = (Path(configured).expanduser() if configured else
            Path(__file__).resolve().parents[1] / 'references/internal-domain-policy.json')
    if not path.is_absolute():
        raise ValueError('Learning routing policy path must be absolute')
    try:
        policy = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError('Cannot load Learning routing policy') from exc
    suffixes = policy.get('directHttpsSuffixes') if isinstance(policy, dict) else None
    if (not isinstance(policy, dict) or policy.get('version') != 1
            or not isinstance(suffixes, list)
            or any(not isinstance(s, str) or not s or s != s.lower()
                   or len(s) > 253 or '.' not in s
                   or any(not label or len(label) > 63
                          or label.startswith('-') or label.endswith('-')
                          or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in label)
                          for label in s.split('.')) for s in suffixes)):
        raise ValueError('Invalid Learning internal-domain policy')
    return policy


def metadata_read_once(url):
    """The FSCR regeneration finder must never be replayed as an ordinary GET."""
    parsed = urllib.parse.urlsplit(url)
    finders = urllib.parse.parse_qs(parsed.query).get('finder', ())
    return (parsed.path == metadata.FSCR_BUSINESS_OBJECTS_PATH
            and any(value.split(';', 1)[0] == metadata.FSCR_FINDER for value in finders))


def routing_decision(url):
    """Classify an already authorized destination; this grants no access."""
    trusted_http.https_origin(url)
    parsed = urllib.parse.urlsplit(url)
    suffixes = load_routing_policy()['directHttpsSuffixes']
    host = parsed.hostname.lower()
    direct = any(host == suffix or host.endswith('.' + suffix) for suffix in suffixes)
    return {'route': 'direct' if direct else 'normal',
            'reason': 'approved_internal_domain' if direct else 'outside_internal_domain_policy'}


def build_service_opener(url, *handlers, internal_environment_url=None):
    # Only callers that already verified a selected profile supply this hint.
    # It selects a connection route; it never authorizes a destination.
    if internal_environment_url:
        trusted_http.validate_destination(url, internal_environment_url)
        if routing_decision(url)['route'] == 'direct':
            handlers = (urllib.request.ProxyHandler({}), *handlers)
    return urllib.request.build_opener(*handlers)


def require_authorized_identity_url(props, url):
    parsed = urllib.parse.urlsplit(url)
    if (parsed.query or parsed.fragment or '%' in parsed.path
            or any(p in {'.', '..'} for p in parsed.path.split('/'))
            or trusted_http.https_origin(url) != core_auth.authorized_token_authority(props)):
        raise core_auth.UnauthorizedTokenEndpointError('Identity metadata must remain on the enrolled identity origin')


def authorized_urlopen(props, request, *, timeout, access_token=None):
    core_auth.require_authorized_rest_url(props, request.full_url)
    direct = ((urllib.request.ProxyHandler({}),)
              if routing_decision(request.full_url)['route'] == 'direct' else ())
    return core_auth.authorized_urlopen(props, request, timeout=timeout,
                                       access_token=access_token, handlers=direct)


def open_authenticated(request, *, approved_origin, timeout=120):
    trusted_http.validate_destination(request.full_url, approved_origin)
    return build_service_opener(request.full_url,
        trusted_http.SameOriginRedirectHandler(approved_origin), internal_environment_url=approved_origin).open(request, timeout=timeout)


def request_bytes(url, auth, *, stage, accept='application/json', method='GET', data=None,
                  content_type=None, timeout=120, refresh_http_statuses=frozenset({401, 403}),
                  framework_version=None):
    core_auth.require_authorized_rest_url(auth.context, url)
    if framework_version is not None:
        # Only the supplier describe projection needs v4 to expose its declared
        # root LOV. Never downgrade business reads, writes or loader traffic.
        parsed = urllib.parse.urlsplit(url)
        if (framework_version != 4 or type(framework_version) is not int or method != 'GET'
                or data is not None or parsed.query or parsed.fragment
                or parsed.path != '/hcmRestApi/resources/11.13.18.05/learningTrainingSuppliers/describe'):
            raise ValueError('Framework projection override is restricted to supplier describe GET')
    # Writes are never replayed automatically, regardless of a caller's defaults.
    attempts = 2 if method == 'GET' and not metadata_read_once(url) else 1
    for attempt in range(attempts):
        try:
            token = auth.token(refresh=attempt == 1)
        except Exception as exc:
            raise metadata.DataLoadError('authentication', 'Learning Resources OAuth login is required') from exc
        headers = {'Authorization': 'Bearer ' + token, 'Accept': accept,
                   metadata.REST_FRAMEWORK_VERSION_HEADER: str(framework_version) if framework_version is not None else metadata.REST_FRAMEWORK_VERSION}
        if content_type:
            headers['Content-Type'] = content_type
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with authorized_urlopen(auth.context, request, timeout=timeout, access_token=token) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if attempt == 0 and attempts == 2 and exc.code in refresh_http_statuses:
                exc.close()
                continue
            # Do not include arbitrary response bodies or upload bytes in errors.
            raise metadata.DataLoadError(stage, 'Learning Resources HTTP request failed',
                                         http_status=exc.code) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise metadata.DataLoadError(stage, 'Learning Resources transport failed; inspect environment connectivity') from exc
        except ConnectionError as exc:
            raise metadata.DataLoadError(stage,
                'HTTP connection closed without response; request outcome is uncertain.') from exc


def get_bytes(url, auth, *, stage):
    return request_bytes(url, auth, stage=stage, accept='*/*')


def decode_json(body, stage):
    """Decode a Learning response without including its payload in errors."""
    try:
        return json.loads(body.decode('utf-8', errors='replace'))
    except json.JSONDecodeError:
        # Unknown response data may contain credentials or personal values that
        # are absent from the known-secrets list. Keep the complete body out.
        raise metadata.DataLoadError(stage, 'Server returned a malformed JSON response.') from None


def get_json(url, auth, *, stage, framework_version=None):
    options = {'framework_version': framework_version} if framework_version is not None else {}
    return decode_json(request_bytes(url, auth, stage=stage, **options), stage)


def post_json(url, payload, auth, *, stage):
    import upload_and_initiate as loader
    body = request_bytes(url, auth, stage=stage, method='POST',
        data=json.dumps(payload).encode('utf-8'), content_type=loader.MEDIA_TYPE,
        refresh_http_statuses=frozenset())
    return decode_json(body, stage) if body.strip() else {}


def post_once(url, payload, auth, *, stage):
    return post_json(url, payload, auth, stage=stage)


def upload_once(url, prepared, auth, *, document_account=None,
                security_group='FAFusionImportExport', primary_content_type='application/zip'):
    learning_security.safe_filename(prepared.file_name)
    from learning_core import session_module
    # The public Core upload owns multipart encoding and its write-once request.
    # Its Learning-scoped metadata facade selects direct routing when required.
    return session_module().upload_once(url, prepared, auth,
        document_account=document_account, security_group=security_group,
        primary_content_type=primary_content_type)
