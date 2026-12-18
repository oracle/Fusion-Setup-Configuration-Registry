#!/usr/bin/env python3
"""ABO prerequisite reads over the public Core OAuth/HTTP services.

Core owns OAuth, HTTP requests, redirects, response reads and authentication
retry through its public CPQ CLI. This adapter selects only ABO prerequisite
endpoints and validates their JSON business results. Writes remain delegated
to the approved Core Data Loader workflow.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "core" / "auth" / "fusion-oauth-authentication" / "scripts").is_dir():
            return candidate
    raise RuntimeError("Could not locate the FSCR repository root.")


CORE_ROOT = _find_repo_root(Path(__file__).resolve())
AUTH_SCRIPTS_PATH = CORE_ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts"
sys.path.insert(0, str(AUTH_SCRIPTS_PATH))

from fusion_auth import (  # noqa: E402
    DEFAULT_CALLBACK_TIMEOUT_SECONDS,
    pkce_enabled,
    read_properties,
)


CPQ_COMMERCE_SETTINGS_PATH = "/rest/v19/commerceUISettings"
CPQ_COMMERCE_PROCESS_PATH_PREFIX = "/rest/v19/commerceProcesses/"
CPQ_FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_PATH = (
    "/rest/v19/settings/COMMERCE/defineFieldsForModifyActionFunction"
)


# CPQ may return a useful, operator-facing business explanation for an HTTP
# failure.  Keep that benefit without turning the error path into a response
# body/logging channel.  Only a small, allowlisted JSON subset is considered,
# it is bounded before JSON parsing, and anything that looks credential-like
# is discarded rather than reported.
_MAX_PROVIDER_ERROR_BODY_BYTES = 16 * 1024
_MAX_PROVIDER_ERROR_MESSAGE_CHARS = 600
_MAX_PROVIDER_ERROR_CODE_CHARS = 128
_SAFE_PROVIDER_MESSAGE_KEYS = (
    "Error",
    "message",
    "Message",
    "error_description",
    "errorDescription",
    "title",
    "detail",
    "error",
)
_SAFE_PROVIDER_CODE_KEYS = ("errorCode", "error_code", "code")
_SENSITIVE_PROVIDER_TEXT = re.compile(
    r"\b(?:access[_ -]?token|refresh[_ -]?token|id[_ -]?token|token|secret|password|authorization|bearer|basic|client[_ -]?id)\b",
    re.IGNORECASE,
)
_SAFE_PROVIDER_CODE = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,127}\Z")


class CpqClientError(RuntimeError):
    """Base class for safe CPQ transport failures."""


class CpqConfigurationError(CpqClientError):
    """Raised before an HTTP request when CPQ configuration is unsafe or incomplete."""


class CpqResponseError(CpqClientError):
    """Raised when a CPQ response does not match the expected JSON contract."""


class CpqTransportError(CpqClientError):
    """Raised for CPQ connectivity failures before a response is available."""


class CpqHttpError(CpqClientError):
    """A safe HTTP failure that never exposes a raw CPQ response body."""

    def __init__(
        self,
        *,
        status_code: int,
        method: str,
        path: str,
        diagnostic_ids: Mapping[str, str],
        provider_message: str | None = None,
        provider_code: str | None = None,
    ) -> None:
        self.provider_message = _safe_provider_message(provider_message)
        self.provider_code = _safe_provider_code(provider_code)
        rendered = f"CPQ returned HTTP {status_code} for {method} {path}."
        details: list[str] = []
        if self.provider_message:
            details.append(f"Oracle CPQ message: {self.provider_message}")
        if self.provider_code and self.provider_code not in (self.provider_message or ""):
            details.append(f"Oracle CPQ code: {self.provider_code}")
        if details:
            rendered += " " + ". ".join(details) + "."
        super().__init__(rendered)
        self.status_code = status_code
        self.method = method
        self.path = path
        self.diagnostic_ids = dict(diagnostic_ids)


@dataclass(frozen=True)
class OAuthOptions:
    """OAuth options passed to the existing shared OAuth implementation."""

    redirect_url: str | None = None
    auth_code: str | None = None
    code_verifier: str | None = None
    open_browser: bool = True
    callback_timeout: int = DEFAULT_CALLBACK_TIMEOUT_SECONDS


@dataclass(frozen=True)
class CpqResponse:
    """Safe CPQ JSON response metadata exposed to an FDOS caller."""

    method: str
    path: str
    status: int
    payload: dict[str, Any]
    diagnostic_ids: dict[str, str]
    retry_count: int | None = None

    def audit_summary(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "endpoint_path": self.path,
            "http_status": self.status,
            "retry_count": self.retry_count,
            "diagnostic_ids": self.diagnostic_ids,
        }


def validate_cpq_base_url(value: str) -> str:
    """Derive the external CPQ context root from canonical ``restBaseUrl``.

    The canonical REST client already defines ``restBaseUrl`` as the Fusion
    site root.  Programmatic CPQ consumers use that same property and append
    the fixed ``/cpq`` context; they do not introduce a second host setting.
    """

    parsed = urllib.parse.urlsplit(value.strip())
    try:
        port = parsed.port
    except ValueError as exc:
        raise CpqConfigurationError("restBaseUrl has an invalid port.") from exc
    if parsed.scheme != "https" or not parsed.hostname:
        raise CpqConfigurationError("restBaseUrl must be an HTTPS URL with a host.")
    if parsed.username or parsed.password:
        raise CpqConfigurationError("restBaseUrl must not contain credentials.")
    if parsed.query or parsed.fragment:
        raise CpqConfigurationError("restBaseUrl must not contain a query or fragment.")
    context_path = parsed.path.rstrip("/")
    if context_path:
        raise CpqConfigurationError(
            "restBaseUrl must be the Fusion site root without a path: https://<host>"
        )
    if port not in {None, 443}:
        raise CpqConfigurationError("restBaseUrl must use the default HTTPS port.")
    return urllib.parse.urlunsplit(("https", parsed.netloc, "/cpq", "", ""))


def validate_cpq_read_options(properties: Mapping[str, str], *, timeout: int,
                              oauth_options: OAuthOptions) -> None:
    """Check ABO invocation limits and compatibility with the public Core CLI.

    Core owns required OAuth properties and scope mapping. Its CLI has no manual
    code-verifier argument, so reject unsupported input rather than dropping it.
    """
    if not isinstance(timeout, int) or not 1 <= timeout <= 300:
        raise CpqConfigurationError("timeout must be an integer between 1 and 300 seconds.")
    if oauth_options.code_verifier or (oauth_options.auth_code and pkce_enabled(properties)):
        raise CpqConfigurationError(
            "The Core CPQ CLI does not support manual PKCE code/verifier input. "
            "Use Core's interactive PKCE login instead.")


def _safe_provider_message(value: Any) -> str | None:
    """Return a bounded provider business message only when it is safe to show."""

    if not isinstance(value, str):
        return None
    normalized = " ".join(value.split())
    if not normalized or _SENSITIVE_PROVIDER_TEXT.search(normalized):
        return None
    if len(normalized) > _MAX_PROVIDER_ERROR_MESSAGE_CHARS:
        normalized = normalized[:_MAX_PROVIDER_ERROR_MESSAGE_CHARS].rstrip() + "…"
    return normalized


def _safe_provider_code(value: Any) -> str | None:
    """Return a compact provider error identifier when it is safe to retain."""

    if not isinstance(value, str):
        return None
    normalized = value.strip()
    if (
        not normalized
        or len(normalized) > _MAX_PROVIDER_ERROR_CODE_CHARS
        or _SENSITIVE_PROVIDER_TEXT.search(normalized)
        or not _SAFE_PROVIDER_CODE.fullmatch(normalized)
    ):
        return None
    return normalized


def _first_safe_provider_message(payload: Mapping[str, Any]) -> str | None:
    for key in _SAFE_PROVIDER_MESSAGE_KEYS:
        message = _safe_provider_message(payload.get(key))
        if message:
            return message
    return None


def _first_safe_provider_code(payload: Mapping[str, Any]) -> str | None:
    for key in _SAFE_PROVIDER_CODE_KEYS:
        code = _safe_provider_code(payload.get(key))
        if code:
            return code
    return None


def safe_provider_error_details(body: str) -> tuple[str | None, str | None]:
    """Select bounded business diagnostics from Core's public HTTP exception."""
    if len(body.encode("utf-8")) > _MAX_PROVIDER_ERROR_BODY_BYTES:
        return None, None
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return None, None
    if not isinstance(payload, Mapping):
        return None, None
    message = _first_safe_provider_message(payload)
    code = _first_safe_provider_code(payload)
    nested = payload.get("error")
    if isinstance(nested, Mapping):
        message = message or _first_safe_provider_message(nested)
        code = code or _first_safe_provider_code(nested)
    return message, code


def properties_fingerprint(properties: Mapping[str, str]) -> str:
    """Bind a child CLI invocation to the profile checked by the workflow."""
    return hashlib.sha256(json.dumps(dict(properties), sort_keys=True).encode()).hexdigest()


def _decode_json_object(content: bytes, *, method: str, path: str) -> dict[str, Any]:
    if not content.strip():
        return {}
    try:
        parsed = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CpqResponseError(f"CPQ returned a non-JSON response for {method} {path}.") from exc
    if not isinstance(parsed, dict):
        raise CpqResponseError(f"CPQ returned a non-object JSON response for {method} {path}.")
    return parsed


def validate_abo_read_path(path: str) -> str:
    """Allow only this task's fixed settings and one encoded process name."""

    if not isinstance(path, str) or not path.startswith("/rest/v19/"):
        raise CpqConfigurationError("CPQ transport requires a relative /rest/v19/ path.")
    if any(character in path for character in ("\\", "\x00", "\r", "\n")):
        raise CpqConfigurationError("CPQ endpoint path is malformed.")
    parsed = urllib.parse.urlsplit(path)
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment or parsed.path != path:
        raise CpqConfigurationError("CPQ endpoint path must not contain a host, query, or fragment.")
    if "//" in path or "/../" in path or path.endswith("/.."):
        raise CpqConfigurationError("CPQ endpoint path is malformed.")
    if path in {CPQ_COMMERCE_SETTINGS_PATH, CPQ_FUSION_ABO_DELTA_ACTION_LIBRARY_FUNCTION_PATH}:
        return path
    if path.startswith(CPQ_COMMERCE_PROCESS_PATH_PREFIX):
        encoded = path[len(CPQ_COMMERCE_PROCESS_PATH_PREFIX):]
        name = urllib.parse.unquote(encoded)
        if (name and len(name) <= 255 and name not in {".", ".."}
                and not any(ord(c) < 32 or ord(c) == 127 or c in "/\\%" for c in name)
                and urllib.parse.quote(name, safe="") == encoded):
            return path
    raise CpqConfigurationError("CPQ read is outside the Fusion ABO prerequisite endpoints.")


class CpqOAuthTransport:
    """Compatibility name for the ABO-only Core CLI adapter; owns no HTTP."""

    def __init__(self, oauth_properties: Mapping[str, str], *,
                 properties_path: Path | None = None, token_cache: str | None = None,
                 timeout: int = 60, oauth_options: OAuthOptions | None = None) -> None:
        self._oauth_options = oauth_options or OAuthOptions()
        validate_cpq_read_options(oauth_properties, timeout=timeout, oauth_options=self._oauth_options)
        self._base_url = validate_cpq_base_url(oauth_properties.get("restBaseUrl", ""))
        self._profile_fingerprint = properties_fingerprint(oauth_properties)
        self._properties_path = Path(properties_path).resolve() if properties_path is not None else None
        self._token_cache = token_cache
        self._timeout = timeout
        self._force_login = False

    @classmethod
    def from_properties_file(cls, properties_path: Path, **options) -> "CpqOAuthTransport":
        try:
            properties = read_properties(properties_path)
        except (OSError, ValueError):
            raise CpqConfigurationError("Unable to read the local CPQ OAuth properties file.") from None
        return cls(properties, properties_path=properties_path, **options)

    @property
    def base_url(self) -> str:
        return self._base_url

    def request_fresh_login(self) -> None:
        """Ask Core to force login on the next allowed read; do not log in here."""
        self._force_login = True

    def get_json(self, path: str) -> CpqResponse:
        """Delegate one ABO GET to Core; only Core may retry authentication."""
        path = validate_abo_read_path(path)
        if self._properties_path is None:
            raise CpqConfigurationError("The selected OAuth properties file is required for Core CPQ reads.")
        command = [sys.executable, str(Path(__file__).with_name("cpq_core_read.py")), path,
                   "--properties", str(self._properties_path),
                   "--expected-profile", self._profile_fingerprint,
                   "--timeout", str(self._timeout)]
        options = self._oauth_options
        for flag, value in (("--token-cache", self._token_cache), ("--auth-code", options.auth_code),
                            ("--redirect-url", options.redirect_url),
                            ("--callback-timeout", options.callback_timeout)):
            if value is not None:
                command.extend([flag, str(value)])
        if not options.open_browser:
            command.append("--no-open-browser")
        if self._force_login:
            command.append("--force-login")
        self._force_login = False
        try:
            # Inherit stdin/stderr for Core's interactive login. The child emits
            # only a sanitized business-result envelope to stdout.
            result = subprocess.run(command, stdout=subprocess.PIPE, text=True, check=False)
        except OSError:
            raise CpqTransportError(f"Unable to start Core CPQ GET {path}.") from None
        try:
            envelope = json.loads(result.stdout)
            if not isinstance(envelope, dict):
                raise ValueError()
        except (TypeError, ValueError):
            raise CpqResponseError("Core CPQ read returned no valid result envelope.") from None
        kind = envelope.get("kind")
        if kind == "http_error" and result.returncode == 1:
            status = envelope.get("status")
            if type(status) is int and 100 <= status <= 599:
                raise CpqHttpError(status_code=status, method="GET", path=path, diagnostic_ids={},
                                   provider_message=envelope.get("message"), provider_code=envelope.get("code"))
        if kind == "configuration_error":
            raise CpqConfigurationError("Core CPQ configuration or selected profile is invalid; check local OAuth setup.")
        if kind == "response_error":
            raise CpqResponseError(f"CPQ returned an invalid business JSON object for GET {path}.")
        if result.returncode or kind != "success":
            raise CpqTransportError(f"Core CPQ read failed for GET {path}; check connectivity and OAuth setup.")
        status, payload = envelope.get("status"), envelope.get("payload")
        if type(status) is not int or not 200 <= status < 300 or not isinstance(payload, dict):
            raise CpqResponseError("Core CPQ read returned invalid status or business data.")
        # The CLI does not expose response headers or structured retry counts.
        # Unknown metadata stays unknown; never invent request IDs or retries.
        return CpqResponse(method="GET", path=path, status=status, payload=payload, diagnostic_ids={})
