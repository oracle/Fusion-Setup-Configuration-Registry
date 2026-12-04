"""Bind the two Payables workflows to the actor resolved by Core for a token.

Core owns authentication, its cache and all HTTP. This in-memory policy gate
only checks the selected workflow's acting account before business requests.
The optional Core object is a trusted caller/test dependency, never user input.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
from typing import Any


REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
TASK_CODES = frozenset({
    "AP_MANAGE_PAYABLES_LOOKUPS",
    "AP_MANAGE_PAYABLES_PROFILE_OPTIONS",
})
SELF_DETAILS = "/hcmRestApi/resources/11.13.18.05/selfDetails"
_AUTH_FILE = Path("core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
_REST_FILE = Path("core/fusion-api/rest-api-client/scripts/rest_client_common.py")


class ActorIdentityError(ValueError):
    """The selected Payables actor could not be safely established."""


def _username(value: Any) -> str:
    if (not isinstance(value, str) or not value or value != value.strip()
            or any(ord(char) < 32 or ord(char) == 127 for char in value)):
        raise ActorIdentityError("The authenticated account identity is invalid.")
    return value


def _trusted_file(relative: Path) -> Path:
    path = REPOSITORY_ROOT / relative
    resolved = path.resolve(strict=True)
    if resolved != path or not resolved.is_relative_to(REPOSITORY_ROOT) or not resolved.is_file():
        raise ActorIdentityError("The governed Core identity dependency is unavailable.")
    return resolved


def _module(name: str, path: Path):
    cached = sys.modules.get(name)
    if cached is not None:
        origin = getattr(cached, "__file__", None)
        spec_origin = getattr(getattr(cached, "__spec__", None), "origin", None)
        if (not origin or not spec_origin or Path(origin).resolve(strict=True) != path
                or Path(spec_origin).resolve(strict=True) != path):
            raise ActorIdentityError("The governed Core identity dependency is unavailable.")
        return cached
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ActorIdentityError("The governed Core identity dependency is unavailable.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def _load_core():
    """Load only the fixed public Core modules, preserving search-path state."""
    original_path = sys.path[:]
    try:
        auth_file = _trusted_file(_AUTH_FILE)
        rest_file = _trusted_file(_REST_FILE)
        _module("fusion_auth", auth_file)
        return _module("rest_client_common", rest_file)
    except Exception:
        raise ActorIdentityError("The governed Core identity dependency is unavailable.") from None
    finally:
        sys.path[:] = original_path


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ActorIdentityError("The authenticated account response is invalid.")
        result[key] = value
    return result


def _response_username(content: bytes, status: int) -> str:
    if type(status) is not int or status != 200 or not isinstance(content, bytes):
        raise ActorIdentityError("The authenticated account response is invalid.")
    try:
        body = json.loads(content.decode("utf-8"), object_pairs_hook=_unique_object)
    except Exception:
        raise ActorIdentityError("The authenticated account response is invalid.") from None
    if not isinstance(body, dict):
        raise ActorIdentityError("The authenticated account response is invalid.")
    if "Username" in body:
        if "items" in body or ("hasMore" in body and body["hasMore"] is not False):
            raise ActorIdentityError("The authenticated account response is ambiguous.")
        return _username(body["Username"])
    items = body.get("items")
    if (not isinstance(items, list) or len(items) != 1 or not isinstance(items[0], dict)
            or body.get("hasMore") is not False):
        raise ActorIdentityError("The authenticated account response is ambiguous.")
    return _username(items[0].get("Username"))


class ActorGate:
    """Verify one acting account within one immutable Payables service context."""

    def __init__(self, task_code: str, expected_username: str | None = None, core=None):
        if not isinstance(task_code, str) or task_code not in TASK_CODES:
            raise ActorIdentityError("The authenticated-account gate requires a supported Payables task.")
        self._task_code = task_code
        self._expected_username = None if expected_username is None else _username(expected_username)
        self._core = core
        self._uses_default_core = core is None
        self._username = None
        self._properties = None
        self._context = None
        self._verified_token = None

    @property
    def task_code(self) -> str:
        return self._task_code

    @property
    def expected_username(self) -> str | None:
        return self._expected_username

    @property
    def username(self) -> str:
        if self._username is None:
            raise ActorIdentityError("The authenticated account has not been verified.")
        return self._username

    def verify_boss_reference(self, fusion_props, fusion_token, boss_props, boss_token):
        """Bind a read-only BOSS reference to a verified Fusion workflow.

        This is a service-context check, not independent proof of a BOSS user's
        identity. Only the Lookups taxonomy read may use this exception. It
        cannot supply a token or identity receipt to a mutation or loader.
        """
        try:
            if self.task_code != "AP_MANAGE_PAYABLES_LOOKUPS":
                raise ActorIdentityError("BOSS references are limited to the Lookups workflow.")
            self.verify(fusion_props, fusion_token)
            fusion_snapshot = dict(fusion_props)
            boss_snapshot = dict(boss_props)
            expected = self._core.props_with_scope_property(fusion_snapshot, "boss_scope")
            fusion_context = self._core.request_context(fusion_snapshot, fusion_token)
            boss_context = self._core.request_context(boss_snapshot, boss_token)
            if (boss_snapshot != expected or fusion_context.service != "standard"
                    or boss_context.service != "boss"
                    or fusion_context.origin != boss_context.origin
                    or fusion_context.scope_fingerprint == boss_context.scope_fingerprint
                    or not isinstance(boss_token, str) or not boss_token
                    or boss_token == fusion_token):
                raise ActorIdentityError("The BOSS reference context does not match the Fusion workflow.")
            if (dict(fusion_props) != fusion_snapshot or dict(boss_props) != boss_snapshot
                    or self._core.request_context(boss_props, boss_token) != boss_context):
                raise ActorIdentityError("The selected authenticated context changed.")
            return boss_token
        except ActorIdentityError:
            raise
        except Exception:
            raise ActorIdentityError("The BOSS reference context could not be verified through Core.") from None

    def verify(self, props: dict[str, str], token: str) -> str:
        """Return the identical token after checking its context and acting account.

        The same token object can reuse only this gate's in-memory observation.
        A replacement token is resolved again and must retain the bound actor.
        Caller identity properties are not evidence of the authenticated account.
        """
        try:
            if (not isinstance(props, dict) or not props
                    or any(not isinstance(key, str) or not isinstance(value, str)
                           for key, value in props.items())
                    or not isinstance(token, str) or not token):
                raise ActorIdentityError("The selected authenticated context is invalid.")
            selected = dict(props)
            requested = dict(selected)
            if self._uses_default_core:
                self._core = _load_core()
            # Core validates BoundAccessToken acquisition context on every call,
            # including a memoized observation. Preserve issuer/client fields too.
            context = self._core.request_context(selected, token)
            if selected != requested or dict(props) != requested:
                raise ActorIdentityError("The selected authenticated context changed.")
            if self._properties is None:
                self._properties = dict(selected)
                self._context = context
            elif selected != self._properties or context != self._context:
                raise ActorIdentityError("The selected authenticated context changed.")
            if token is self._verified_token:
                return token
            url = self._core.build_url(selected, SELF_DETAILS, {"fields": "Username"})
            content, _headers, status = self._core.request_bytes(
                selected, url, method="GET", access_token=token,
                headers={"Accept": "application/json"}, json_body=None, timeout=120,
            )
            actual = _response_username(content, status)
            expected = self._username or self._expected_username
            if expected is not None and actual != expected:
                raise ActorIdentityError("The authenticated account does not match the selected workflow.")
            # A provider must not change the selected profile during the read.
            final_context = self._core.request_context(selected, token)
            if (selected != self._properties or dict(props) != self._properties
                    or final_context != self._context):
                raise ActorIdentityError("The selected authenticated context changed.")
            self._username = actual
            self._verified_token = token
            return token
        except ActorIdentityError:
            raise
        except Exception:
            raise ActorIdentityError("The authenticated account could not be verified through Core.") from None
