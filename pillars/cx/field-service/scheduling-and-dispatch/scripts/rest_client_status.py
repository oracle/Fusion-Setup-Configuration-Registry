"""Temporary Field Service recipient gate around public Core auth/REST APIs.

The bounded client loop is covered by references/service-origin-guard.md's
FS-ORIGIN-ARCH-001 exception until Core supplies an equivalent validation hook.
"""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from service_origin_guard import SERVICE, ServiceOriginError, checked_profile, read_profile, validate_request

CORE_SCRIPTS = Path(__file__).resolve().parents[5] / 'core/fusion-api/rest-api-client/scripts'
sys.path.insert(0, str(CORE_SCRIPTS))
from rest_client_common import FusionHttpError
import rest_client_common as core


def run_core_client() -> int:
    """Keep approved REST usable while rechecking trust at credential/send gates."""
    parser = core.build_parser(description=__doc__, default_token_cache='auto')
    args = parser.parse_args()
    if args.service != SERVICE or args.scim_only:
        raise ValueError('The Field Service adapter requires --service field-service')
    path = core.endpoint_path(args.endpoint)
    if path.startswith('/api/boss') or path == '/api/fusion-common' or path.startswith('/api/fusion-common/'):
        raise ValueError('Endpoint is not a Field Service route')
    with checked_profile(Path(args.properties)) as snapshot:
        values = read_profile(snapshot)
        selected = core.service_auth_properties(values, base_url_property='fs_restBaseUrl', scope_property='fs_scope')
        url = core.build_url(selected, args.endpoint, core.parse_repeated_key_values(args.query, separator_hint='query key=value'))
        headers = core.parse_repeated_key_values(args.header, separator_hint='header Name=value')
        body = core.load_json_body(args)
        validate_request(values, selected, url)
        token = core.get_token(selected, args)

        def dispatch():
            validate_request(values, selected, url)
            try:
                return core.request_bytes(selected, url, method=args.method, access_token=token,
                                          headers=headers, json_body=body, timeout=args.timeout)
            except FusionHttpError as error:
                error.field_service_method = args.method
                raise

        try:
            content, response_headers, status = dispatch()
        except FusionHttpError as error:
            if error.status_code not in {401, 403} or args.access_token or args.method not in {'GET', 'HEAD'}:
                raise
            validate_request(values, selected, url)
            token = core.get_token(selected, args, force_login=True)
            content, response_headers, status = dispatch()
        if args.output:
            print(f'HTTP {status}')
        core.write_or_print(content, response_headers, args)
    return 0


def main() -> int:
    try:
        return run_core_client()
    except ServiceOriginError as error:
        print(json.dumps({'type': 'field_service_origin_error', 'message': str(error)}), file=sys.stderr)
        return 1
    except FusionHttpError as error:
        # Writes retain Core's existing private failure detail for the runner's
        # redaction/recovery path; GET absence still requires a typed envelope.
        if getattr(error, 'field_service_method', 'GET') not in {'GET', 'HEAD'}:
            print(f'Error: {error}', file=sys.stderr)
            return 1
        # Never parse error.body or echo its contents as transport status.
        print(json.dumps({'type': 'field_service_http_error', 'status': error.status_code}), file=sys.stderr)
        return 1
    except Exception as error:
        print(json.dumps({'type': 'field_service_client_error', 'exception': type(error).__name__}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
