#!/usr/bin/env python3
"""Apply the Collections profile actor policy around the unchanged public Core REST CLI."""

from __future__ import annotations

import argparse
import copy
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import sys
import threading


REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
CLIENT_DIRECTORY = REPOSITORY_ROOT / "core/fusion-api/rest-api-client/scripts"
AUTH_DIRECTORY = REPOSITORY_ROOT / "core/auth/fusion-oauth-authentication/scripts"
TASK_CODES = ("IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION",)
_ACTIVE = False


class RestActorGuardError(ValueError):
    """The selected Core request cannot satisfy the Collections profile actor contract."""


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


def load_core_client():
    """Load only the fixed Core REST entry point and its public dependencies."""
    original_path = list(sys.path)
    try:
        _load_module("fusion_auth", AUTH_DIRECTORY / "fusion_auth.py")
        _load_module("rest_client_common", CLIENT_DIRECTORY / "rest_client_common.py")
        return _load_module("collections_callback_core_rest_client", CLIENT_DIRECTORY / "fusion_rest_client.py")
    finally:
        sys.path[:] = original_path


def run_client(client, gate, *, prepared=None) -> int:
    """Run Core with every acquired or refreshed token checked by the same gate.

    The caller owns the existing request preview and approval. For a write,
    reuse the gate from preflight and supply its approved actor as the explicit
    expected username. Token arguments may be supplied only in process.
    """
    global _ACTIVE
    if _ACTIVE or threading.current_thread() is not threading.main_thread() or threading.active_count() != 1:
        raise RestActorGuardError("Run the Collections profile REST adapter in a dedicated, single-threaded process.")
    if gate.task_code not in TASK_CODES:
        raise RestActorGuardError("Select the Collections profile Lookups or Profile Options task.")
    _require_origin(client, CLIENT_DIRECTORY / "fusion_rest_client.py")
    common = sys.modules.get("rest_client_common")
    _require_origin(common, CLIENT_DIRECTORY / "rest_client_common.py")
    _require_origin(sys.modules.get("fusion_auth"), AUTH_DIRECTORY / "fusion_auth.py")
    if client.run_client is not common.run_client:
        raise RestActorGuardError("The Core entry point is not bound to its trusted public client.")
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            args = common.build_parser(description="Collections profile Core REST request", default_token_cache="auto").parse_args()
    except SystemExit:
        raise RestActorGuardError("The Core request arguments are invalid.") from None
    policy = _load_module("collections_callback_policy", Path(__file__).with_name("profile_policy.py"))
    policy.validate_invocation(args, prepared)
    if args.service != "standard":
        raise RestActorGuardError("This Collections profile task requires the standard Fusion REST service.")
    if args.output is not None:
        raise RestActorGuardError("Persist Collections profile responses through the declared project artifact services, not the Core --output option.")
    if not isinstance(gate.expected_username, str) or not gate.expected_username.strip():
        raise RestActorGuardError("Select the acting account before authentication or a business request.")
    gate.bind_profile(args.properties)
    if args.method in {"POST", "PUT", "PATCH", "DELETE"}:
        if not isinstance(gate.expected_username, str) or not gate.expected_username.strip():
            raise RestActorGuardError("A mutation requires the actor bound to its existing approved preview.")
        if not args.access_token:
            raise RestActorGuardError("A mutation requires the preflight token supplied in process.")
    original_get_token = common.get_token

    def verified_token(props, options, *, force_login=False):
        gate.bind_profile(options.properties)
        selected = copy.copy(options)
        if not options.access_token:
            selected.token_cache = gate.cache_path(props, options.properties, options.token_cache)
        elif options.token_cache not in (None, "auto"):
            raise RestActorGuardError("Explicit-token operations cannot select another cache.")
        token = original_get_token(props, selected, force_login=force_login)
        return gate.verify(props, token)

    if prepared is not None:
        prepared.consume()
    _ACTIVE = True
    common.get_token = verified_token
    try:
        return client.main()
    finally:
        common.get_token = original_get_token
        _ACTIVE = False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a Core REST request with the Collections profile authenticated-actor gate.",
        epilog="Remaining arguments are passed to the existing Core Fusion REST client.",
    )
    parser.add_argument("--task-code", required=True, choices=TASK_CODES)
    parser.add_argument("--expected-username", required=True, help="Account selected by the workflow; never an identity override.")
    local, remainder = parser.parse_known_args()
    client = load_core_client()
    common = sys.modules["rest_client_common"]
    # Core accepts option abbreviations. Inspect its parsed value, without
    # allowing parser errors to echo an explicit credential from process argv.
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            native = common.build_parser(description="Collections profile Core REST request", default_token_cache="auto").parse_args(remainder)
    except SystemExit:
        raise RestActorGuardError("The Core request arguments are invalid.") from None
    if native.access_token is not None:
        raise RestActorGuardError("Pass explicit tokens only through the in-process run_client interface.")
    actor = _load_module("collections_callback_authenticated_actor", Path(__file__).with_name("authenticated_actor.py"))
    gate = actor.ActorGate(local.task_code, expected_username=local.expected_username)
    original_arguments = sys.argv
    try:
        sys.argv = [str(CLIENT_DIRECTORY / "fusion_rest_client.py"), *remainder]
        return run_client(client, gate)
    finally:
        sys.argv = original_arguments


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError):
        print("Collections profile REST request stopped; retain sanitized Core diagnostics and review the actor contract.", file=sys.stderr)
        raise SystemExit(2)
