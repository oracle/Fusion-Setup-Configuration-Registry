#!/usr/bin/env python3
"""Learning version-only adapter for Environment Information's Core route."""
from __future__ import annotations

import argparse
import contextlib
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
from learning_security import checked_properties

ROOT = Path(__file__).resolve().parents[5]
CORE_SCRIPTS = ROOT / 'core/fusion-api/rest-api-client/scripts'
ENDPOINT = '/api/fusion-common/topologymanager/v1/environmentInfo'
SKILL_ID = 'shared.baseline-assessment.topology-manager.environment-info'
DEFAULT_PROPERTIES = ROOT / 'core/auth/fusionEnv.properties'


class EnvironmentInfoError(ValueError):
    def __init__(self, failure_class, message, http_status=None):
        super().__init__(message)
        self.failure_class = failure_class
        self.http_status = http_status


def core_provider():
    if str(CORE_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(CORE_SCRIPTS))
    import rest_client_common
    return rest_client_common


def request_plan(properties=DEFAULT_PROPERTIES, *, core=None):
    core = core or core_provider()
    try:
        props = checked_properties(core.read_properties(Path(properties)))
        core.require_props(props, ['environment', 'restBaseUrl', 'fusion_common_scope'])
        scoped = core.service_auth_properties(props, base_url_property='restBaseUrl',
                                             scope_property='fusion_common_scope')
        url = core.build_url(scoped, ENDPOINT, {})
    except (ValueError, KeyError, OSError):
        raise EnvironmentInfoError('input_validation',
            'Valid Fusion environment properties and fusion_common_scope are required.') from None
    parsed = urlsplit(url)
    origin = f'https://{parsed.netloc}'
    return {'sourceSkill': SKILL_ID, 'method': 'GET', 'url': url,
            'environmentOrigin': origin, 'service': 'fusion-common',
            'requestedFields': ['releaseVersion', 'releaseName'], 'externalMutation': False}


def read_environment_version(properties=DEFAULT_PROPERTIES, *, timeout=30,
                             callback_timeout=300, open_browser=True, core=None):
    """One safe read, with Core auth/origin policy and one 401/403 refresh.

    Return only target binding, observation time and version fields. No raw
    topology data or successful-response artifact is retained.
    """
    if not 1 <= timeout <= 60 or not 1 <= callback_timeout <= 300:
        raise EnvironmentInfoError('input_validation', 'Invalid read or OAuth callback timeout.')
    core = core or core_provider()
    plan = request_plan(properties, core=core)
    print('Request preview\nGET ' + plan['url'] +
          '\nFields: releaseVersion, releaseName\nExpected: current FA release details', file=sys.stderr)
    try:
        props = checked_properties(core.read_properties(Path(properties)))
        scoped = core.service_auth_properties(props, base_url_property='restBaseUrl',
                                             scope_property='fusion_common_scope')
        if core.build_url(scoped, ENDPOINT, {}) != plan['url']:
            raise EnvironmentInfoError('input_validation', 'Configured target changed before the read.')
        for attempt in range(2):
            # Keep Core login progress out of the machine-readable result.
            with contextlib.redirect_stdout(sys.stderr):
                token = core.get_access_token(scoped, token_cache='auto',
                    force_login=bool(attempt), callback_timeout=callback_timeout,
                    open_browser=open_browser)
            try:
                content, _, status = core.request_bytes(scoped, plan['url'], method='GET',
                    access_token=token, headers={}, json_body=None, timeout=timeout)
                break
            except core.FusionHttpError as error:
                if attempt == 0 and error.status_code in (401, 403):
                    continue
                raise EnvironmentInfoError(
                    'auth_authz' if error.status_code in (401, 403) else 'fusion_api',
                    'Environment Information GET failed; service response suppressed.',
                    error.status_code) from None
        if status != 200:
            raise EnvironmentInfoError('fusion_api', 'Environment Information did not return HTTP 200.', status)
        # Bind even a successful response to the still-selected target.
        current = checked_properties(core.read_properties(Path(properties)))
        if current.get('restBaseUrl') != props.get('restBaseUrl'):
            raise EnvironmentInfoError('input_validation', 'Configured target changed during the read.')
        data = json.loads(content)
        if not isinstance(data, dict) or not isinstance(data.get('releaseVersion'), str) or not data['releaseVersion'].strip():
            raise EnvironmentInfoError('fusion_api', 'Required releaseVersion was not returned.')
        if data.get('releaseName') is not None and not isinstance(data['releaseName'], str):
            raise EnvironmentInfoError('fusion_api', 'Invalid releaseName in Environment Information response.')
        fields = {key: data[key] for key in ('releaseVersion', 'releaseName')
                  if isinstance(data.get(key), str) and data[key].strip()}
        return {'sourceSkill': SKILL_ID, 'environmentOrigin': plan['environmentOrigin'],
                'observedAt': datetime.now(timezone.utc).isoformat(),
                'environment_version_details': fields}
    except EnvironmentInfoError:
        raise
    except core.FusionHttpError as error:
        raise EnvironmentInfoError('auth_authz', 'Fusion Common OAuth failed; response suppressed.',
                                   error.status_code) from None
    except (TimeoutError, OSError):
        raise EnvironmentInfoError('transport_environment', 'Environment Information read could not complete.') from None
    except (ValueError, TypeError, KeyError, RuntimeError):
        raise EnvironmentInfoError('fusion_api', 'Environment Information or authentication returned invalid data.') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--properties', type=Path, default=DEFAULT_PROPERTIES)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--live', action='store_true', help='Execute the declared read-only version lookup.')
    mode.add_argument('--dry-run', action='store_true', help='Show the local request plan without authentication.')
    parser.add_argument('--timeout', type=int, default=30)
    parser.add_argument('--no-open-browser', action='store_true')
    args = parser.parse_args(argv)
    try:
        result = (read_environment_version(args.properties, timeout=args.timeout,
                  open_browser=not args.no_open_browser) if args.live else request_plan(args.properties))
        print(json.dumps(result, indent=2))
        return 0
    except EnvironmentInfoError as error:
        print(json.dumps({'status': 'unverified', 'failureClass': error.failure_class,
                          'httpStatus': error.http_status, 'message': str(error)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
