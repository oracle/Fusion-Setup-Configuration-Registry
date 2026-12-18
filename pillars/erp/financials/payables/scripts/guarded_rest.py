#!/usr/bin/env python3
"""Apply the Payables actor policy around the unchanged public Core REST CLI."""

from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import sys
import json
import threading
from urllib.parse import urlsplit


REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
CLIENT_DIRECTORY = REPOSITORY_ROOT / "core/fusion-api/rest-api-client/scripts"
AUTH_DIRECTORY = REPOSITORY_ROOT / "core/auth/fusion-oauth-authentication/scripts"
TASK_CODES = ("AP_MANAGE_PAYABLES_LOOKUPS", "AP_MANAGE_PAYABLES_PROFILE_OPTIONS")
_ACTIVE = False
BOSS_TAXONOMY = "/api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes"


class RestActorGuardError(ValueError):
    """The selected Core request cannot satisfy the Payables actor contract."""


def _require_origin(module, expected: Path) -> None:
    try:
        source = Path(module.__file__).resolve(strict=True)
        specification = Path(module.__spec__.origin).resolve(strict=True)
        target = expected.resolve(strict=True)
    except (AttributeError, OSError, TypeError):
        raise RestActorGuardError("A required helper has no trusted source origin.") from None
    if source != target or specification != target or target != expected or not source.is_relative_to(REPOSITORY_ROOT):
        raise RestActorGuardError("A required helper is outside its trusted repository path.")


def _load_module(name: str, source: Path):
    cached = sys.modules.get(name)
    if cached is not None:
        _require_origin(cached, source)
        return cached
    if source.resolve(strict=True) != source or not source.is_relative_to(REPOSITORY_ROOT):
        raise RestActorGuardError("A required helper is outside the trusted repository.")
    spec = importlib.util.spec_from_file_location(name, source)
    if spec is None or spec.loader is None:
        raise RestActorGuardError("A required public helper is unavailable.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def load_core_client(reference_service="standard"):
    """Load only the fixed Core REST entry point and its public dependencies."""
    original_path = list(sys.path)
    try:
        _load_module("fusion_auth", AUTH_DIRECTORY / "fusion_auth.py")
        _load_module("rest_client_common", CLIENT_DIRECTORY / "rest_client_common.py")
        if reference_service == "boss":
            return _load_module("payables_core_boss_client", CLIENT_DIRECTORY / "boss-rest_client.py")
        if reference_service != "standard":
            raise RestActorGuardError("Select a supported Payables reference service.")
        return _load_module("payables_core_rest_client", CLIENT_DIRECTORY / "fusion_rest_client.py")
    finally:
        sys.path[:] = original_path


def _validate_lookup_patch(args, gate, evidence):
    message = "Only an approved, validated Payables parent Meaning or Description PATCH is allowed."
    if (args.method != "PATCH" or args.scim_only or args.query
            or not isinstance(evidence, dict) or not isinstance(evidence.get("preview"), dict)):
        raise RestActorGuardError(message)
    preview = evidence["preview"]
    target = preview.get("targetKey")
    if not isinstance(target, dict):
        raise RestActorGuardError(message)
    policy = _load_module("payables_lookup_patch_policy", Path(__file__).parent.parent
                          / "manage-payables-lookups/scripts/check_configuration_context.py")
    result = policy.check_configuration_context(preview, evidence.get("parentPages"),
                                                lookup_type=target.get("LookupType"),
                                                view_application_id=target.get("ViewApplicationId"))
    request = result.get("core_request")
    if not request or request != evidence.get("approvedRequest"):
        raise RestActorGuardError(message)
    if request["authenticatedUsername"] != gate.expected_username or args.endpoint != request["endpoint"]:
        raise RestActorGuardError(message)
    if bool(args.body) == bool(args.body_file):
        raise RestActorGuardError(message)
    try:
        raw_body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else args.body
        body = json.loads(raw_body, object_pairs_hook=policy.CONTEXT._unique_json_object,
                          parse_constant=policy.CONTEXT._invalid_json_constant)
    except (OSError, ValueError, RecursionError):
        raise RestActorGuardError(message) from None
    if body != request["body"] or args.header:
        raise RestActorGuardError(message)
    # Freeze the verified body in process so Core cannot reopen a changed file.
    return request, json.dumps(body, ensure_ascii=True, allow_nan=False)


def run_client(client, gate, *, reference_service="standard", approved_lookup_patch=None) -> int:
    """Run Core with every acquired or refreshed token checked by the same gate.

    The caller owns the existing request preview and approval. For a write,
    reuse the gate from preflight and supply its approved actor as the explicit
    expected username. Token arguments may be supplied only in process.
    """
    global _ACTIVE
    if _ACTIVE or threading.current_thread() is not threading.main_thread() or threading.active_count() != 1:
        raise RestActorGuardError("Run the Payables REST adapter in a dedicated, single-threaded process.")
    if gate.task_code not in TASK_CODES:
        raise RestActorGuardError("Select the Payables Lookups or Profile Options task.")
    if reference_service not in {"standard", "boss"}:
        raise RestActorGuardError("Select a supported Payables reference service.")
    filename = "boss-rest_client.py" if reference_service == "boss" else "fusion_rest_client.py"
    _require_origin(client, CLIENT_DIRECTORY / filename)
    common = sys.modules.get("rest_client_common")
    _require_origin(common, CLIENT_DIRECTORY / "rest_client_common.py")
    _require_origin(sys.modules.get("fusion_auth"), AUTH_DIRECTORY / "fusion_auth.py")
    if client.run_client is not common.run_client:
        raise RestActorGuardError("The Core entry point is not bound to its trusted public client.")
    args = common.build_parser(description="Payables Core REST request", default_token_cache="auto").parse_args()
    if args.service != "standard":
        raise RestActorGuardError("These Payables tasks require the standard Fusion REST service.")
    if reference_service == "boss":
        endpoint = urlsplit(args.endpoint)
        if (gate.task_code != "AP_MANAGE_PAYABLES_LOOKUPS" or args.method != "GET"
                or endpoint.path != BOSS_TAXONOMY or endpoint.fragment
                or args.body is not None or args.body_file is not None or args.scim_only
                or args.access_token is not None or args.auth_code is not None
                or args.token_cache != "auto"):
            raise RestActorGuardError("BOSS is limited to Core-authenticated Lookups taxonomy GETs with separate automatic caches.")
    if gate.task_code == "AP_MANAGE_PAYABLES_LOOKUPS" and (
            args.method != "GET" or args.body is not None or args.body_file is not None):
        lookup_request, lookup_body = _validate_lookup_patch(args, gate, approved_lookup_patch)
    else:
        lookup_request, lookup_body = None, None
    if args.output is not None:
        raise RestActorGuardError("Persist Payables responses through the declared project artifact services, not the Core --output option.")
    if args.method in {"POST", "PUT", "PATCH", "DELETE"}:
        if not isinstance(gate.expected_username, str) or not gate.expected_username.strip():
            raise RestActorGuardError("A mutation requires the actor bound to its existing approved preview.")
        if not args.access_token:
            raise RestActorGuardError("A mutation requires the preflight token supplied in process.")
    original_get_token = common.get_token
    original_read_properties = common.read_properties
    original_load_json_body = common.load_json_body
    selected_profile = None

    def read_selected_properties(path):
        nonlocal selected_profile
        props = original_read_properties(path)
        if selected_profile is None:
            selected_profile = dict(props)
        elif props != selected_profile:
            raise RestActorGuardError("The selected authentication properties changed.")
        return props

    def verified_token(props, options, *, force_login=False):
        if reference_service == "boss":
            # Core passed BOSS-scoped properties. Re-read the same source to
            # select Fusion scope without recovering it from a BOSS token.
            fusion_props = read_selected_properties(Path(args.properties))
            expected_boss = common.props_with_scope_property(fusion_props, "boss_scope")
            if props != expected_boss:
                raise RestActorGuardError("The selected environment or authentication properties changed.")
            identity_options = argparse.Namespace(**vars(options))
            identity_options.access_token = None
            fusion_token = original_get_token(fusion_props, identity_options, force_login=force_login)
            gate.verify(fusion_props, fusion_token)
            token = original_get_token(props, options, force_login=force_login)
            # A refresh/login must not change the selected profile mid-read.
            read_selected_properties(Path(args.properties))
            return gate.verify_boss_reference(fusion_props, fusion_token, props, token)
        if lookup_request is not None:
            policy = sys.modules["payables_lookup_patch_policy"]
            if policy._origin(props.get("restBaseUrl")) != policy._origin(lookup_request["origin"]):
                raise RestActorGuardError("The Core target differs from the approved Payables PATCH origin.")
        token = original_get_token(props, options, force_login=force_login)
        return gate.verify(props, token)

    _ACTIVE = True
    common.get_token = verified_token
    if lookup_body is not None:
        common.load_json_body = lambda _options: json.loads(lookup_body)
    if reference_service == "boss":
        common.read_properties = read_selected_properties
    try:
        return client.main()
    finally:
        common.get_token = original_get_token
        common.load_json_body = original_load_json_body
        common.read_properties = original_read_properties
        _ACTIVE = False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a Core REST request with the Payables authenticated-actor gate.",
        epilog="Remaining arguments are passed to the existing Core Fusion REST client.",
    )
    parser.add_argument("--task-code", required=True, choices=TASK_CODES)
    parser.add_argument("--expected-username", help="Account selected by the workflow; never an identity override.")
    parser.add_argument("--reference-service", choices=("standard", "boss"), default="standard",
                        help="boss selects the read-only Lookups taxonomy exception, not a write route.")
    local, remainder = parser.parse_known_args()
    client = load_core_client(local.reference_service)
    common = sys.modules["rest_client_common"]
    # Core accepts option abbreviations. Inspect its parsed value, without
    # allowing parser errors to echo an explicit credential from process argv.
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            native = common.build_parser(description="Payables Core REST request", default_token_cache="auto").parse_args(remainder)
    except SystemExit:
        raise RestActorGuardError("The Core request arguments are invalid.") from None
    if native.access_token is not None:
        raise RestActorGuardError("Pass explicit tokens only through the in-process run_client interface.")
    actor = _load_module("payables_authenticated_actor", Path(__file__).with_name("authenticated_actor.py"))
    gate = actor.ActorGate(local.task_code, expected_username=local.expected_username)
    original_arguments = sys.argv
    try:
        sys.argv = [str(client.__file__), *remainder]
        if local.reference_service == "boss":
            return run_client(client, gate, reference_service="boss")
        return run_client(client, gate)
    finally:
        sys.argv = original_arguments


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError):
        print("Payables REST request stopped; retain sanitized Core diagnostics and review the actor contract.", file=sys.stderr)
        raise SystemExit(2)
