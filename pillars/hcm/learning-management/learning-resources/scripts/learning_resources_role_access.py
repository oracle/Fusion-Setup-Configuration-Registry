"""Learning Resources functional-access adapter around its local assessment engine."""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request

REPOSITORY = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import learning_resources_identity as identity
sys.path.insert(0, str(REPOSITORY / "core/auth/fusion-oauth-authentication/scripts"))
import learning_resources_transport as fusion_auth
_spec = importlib.util.spec_from_file_location("learning_resources_local_role_access", Path(__file__).with_name("learning_resources_privilege_engine.py"))
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)
DEFAULT_PRIVILEGES = core.DEFAULT_PRIVILEGES
DELIVERED_ROLE = core.DELIVERED_ROLE
AssessmentFailure = core.AssessmentFailure


def _load_runtime():
    return REPOSITORY, fusion_auth


def assess(*, request_json, **kwargs):
    def compatible_request(method, path, *, query=None):
        query = dict(query or {})
        if path == "/hcmRestApi/scim/Users":
            query.pop("attributes", None)
            query["filter"] = "userName eq " + json.dumps(kwargs["username"].strip())
        return request_json(method, path, query=query)
    result = core.assess(request_json=compatible_request, **kwargs)
    if result.get("diagnostics") == ["principal_input_required"]:
        result.update(diagnostics=["login_required"], nextAction="Sign in to Fusion so the authenticated username can be resolved automatically")
    return result


def safe_request_failure(exc):
    """Retain useful request errors without echoing arbitrary server content."""
    status = getattr(exc, "status_code", getattr(exc, "code", None))
    code = "authentication_failed" if status == 401 else "authorization_denied" if status == 403 else "fusion_request_failed"
    message = f"Fusion access assessment failed (HTTP {status})" if isinstance(status, int) else "Fusion access assessment transport failed"
    try:
        raw = exc.read(8192) if hasattr(exc, "read") else getattr(exc, "body", "")[:8192]
        payload = json.loads(raw)
        # Only emit a recognized metadata-validation message, never raw user data.
        for error in payload.get("Errors", []):
            description = error.get("description", "")
            if isinstance(description, str) and re.fullmatch(r"Attribute [A-Za-z][A-Za-z0-9_]{0,63} is not a valid attribute", description):
                message += ": " + description
                break
    except (ValueError, TypeError, AttributeError):
        pass
    return AssessmentFailure(code, message)


def main(argv=None):
    repository, auth = _load_runtime()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", help="Optional assertion against the authenticated username; never overrides login")
    parser.add_argument("--target")
    parser.add_argument("--resource-type", required=True,
                        choices=("learningTrainingSuppliers", "learningClassrooms", "learningInstructors"))
    parser.add_argument("--row-id", action="append", required=True)
    parser.add_argument("--required-privilege", action="append", default=[])
    parser.add_argument("--audit-report")
    parser.add_argument("--properties", default=str(repository / "core/auth/fusionEnv.properties"))
    parser.add_argument("--token-cache", default="auto")
    parser.add_argument("--no-open-browser", action="store_true")
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args(argv)
    props = learning_security.checked_properties(auth.read_properties(Path(args.properties)))
    auth.require_props(props, ["restBaseUrl", "scope"])
    target = (args.target or props["restBaseUrl"]).rstrip("/")
    if target != props["restBaseUrl"].rstrip("/"):
        print(json.dumps({"schemaVersion": 1, "outcome": "unverified",
                          "diagnostics": ["target_mismatch"],
                          "nextAction": "Use the configured Fusion target"}))
        return 2
    token = auth.get_access_token(props, token_cache=args.token_cache,
                                  open_browser=not args.no_open_browser)
    try:
        principal = identity.resolve_authenticated_principal(props, token,
                         expected_username=args.username, timeout=args.timeout)
    except identity.PrincipalResolutionError as exc:
        result = assess(target=target, username=None,
                        required_privileges=args.required_privilege or DEFAULT_PRIVILEGES,
                        resource_type=args.resource_type, affected_row_ids=args.row_id,
                        request_json=None)
        result.update(diagnostics=[exc.code], nextAction=str(exc))
        print(json.dumps(result, indent=2))
        return 1

    def request_json(method, path, *, query=None, body=None):
        url = target + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        auth.require_authorized_rest_url(props, url)
        headers = {"Authorization": "Bearer " + token, "Accept": "application/json",
                   "REST-Framework-Version": "9"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with auth.authorized_urlopen(props, request, timeout=args.timeout) as response:
                return json.loads(response.read())
        except Exception as exc:
            raise safe_request_failure(exc) from exc

    result = assess(target=target, username=principal["userName"],
                    required_privileges=args.required_privilege or DEFAULT_PRIVILEGES,
                    resource_type=args.resource_type, affected_row_ids=args.row_id,
                    request_json=request_json, audit_report=args.audit_report)
    print(json.dumps(result, indent=2))
    return 0 if result["outcome"] == "satisfied" else 1


if __name__ == "__main__":
    raise SystemExit(main())
