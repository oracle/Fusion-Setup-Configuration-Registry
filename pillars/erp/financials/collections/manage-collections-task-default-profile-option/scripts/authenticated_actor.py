"""Bind the Collections Task Default Profile Option workflows to the actor resolved by Core for a token.

Core owns authentication, cache I/O and all HTTP. This task policy selects
Core's explicit cache path and checks the acting account before business requests.
The optional Core object is a trusted caller/test dependency, never user input.
"""

from __future__ import annotations

import importlib.util
import hashlib
import json
from pathlib import Path
import sys
from typing import Any


REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
TASK_CODES = frozenset({
    "IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION",
})
SELF_DETAILS = "/hcmRestApi/resources/11.13.18.05/selfDetails"
_AUTH_FILE = Path("core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
_REST_FILE = Path("core/fusion-api/rest-api-client/scripts/rest_client_common.py")


class ActorIdentityError(ValueError):
    """The selected Profile actor could not be safely established."""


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
    """Verify one acting account within one immutable Profile service context."""

    def __init__(self, task_code: str, expected_username: str | None = None, core=None):
        if not isinstance(task_code, str) or task_code not in TASK_CODES:
            raise ActorIdentityError("The authenticated-account gate requires a supported Profile task.")
        self._task_code = task_code
        self._expected_username = None if expected_username is None else _username(expected_username)
        self._core = core
        self._uses_default_core = core is None
        self._username = None
        self._properties = None
        self._context = None
        self._verified_token = None
        self._profile_path = None
        self._cache_properties = None

    def bind_profile(self, properties_path) -> str:
        """Retain the selected configuration identity without reading its contents."""
        try:
            profile = str(Path(_username(properties_path)).expanduser().resolve())
        except (OSError, RuntimeError, TypeError, ValueError):
            raise ActorIdentityError("Select one explicit authentication configuration.") from None
        if self._profile_path is not None and profile != self._profile_path:
            raise ActorIdentityError("The selected authentication configuration changed.")
        self._profile_path = profile
        return profile

    def cache_path(self, props, properties_path, requested_cache=None) -> str:
        """Select Core storage for this task, actor, configuration and OAuth context.

        The requested account is a partition key, not identity proof. verify()
        must validate the actual same-token account before any business request.
        Never open, create, copy or inspect a credential cache here.
        """
        try:
            actor = _username(self._expected_username)
            profile = self.bind_profile(properties_path)
            selected = dict(props)
            if (not selected or any(not isinstance(k, str) or not isinstance(v, str)
                                    for k, v in selected.items())
                    or self._properties is not None and selected != self._properties
                    or self._cache_properties is not None and selected != self._cache_properties):
                raise ActorIdentityError("The selected authenticated context changed.")
            auth = _module("fusion_auth", _trusted_file(_AUTH_FILE))
            binding = {"task": self.task_code, "actor": actor, "configuration": profile,
                       "environment": selected.get("environment"),
                       "oauth_context": auth.token_cache_key(selected)}
            digest = hashlib.sha256(json.dumps(binding, sort_keys=True).encode("utf-8")).hexdigest()
            path = str(auth.token_cache_path(
                selected, str(auth.AUTH_HOME / "collections-profile-values" / (digest + ".json"))))
            if requested_cache not in (None, "auto", path):
                raise ActorIdentityError("Use the task-selected isolated Core cache.")
            self._cache_properties = selected
            return path
        except ActorIdentityError:
            raise
        except Exception:
            raise ActorIdentityError("The isolated Core cache selection could not be verified.") from None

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
            if self._cache_properties is not None and selected != self._cache_properties:
                raise ActorIdentityError("The selected authenticated context changed.")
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
