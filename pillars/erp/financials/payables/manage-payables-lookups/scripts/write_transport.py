"""Payables origin preflight over the existing single-request Core transport."""

from __future__ import annotations

import importlib.util
import ipaddress
from pathlib import Path
import re
import urllib.parse
import urllib.request


_CORE_PATH = Path(__file__).resolve().parents[6] / "core/fusion-api/rest-api-client/scripts/trusted_http.py"
_SPEC = importlib.util.spec_from_file_location("_payables_core_trusted_http", _CORE_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError("The declared Core REST transport dependency is unavailable.")
CORE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(CORE)
DestinationError = CORE.DestinationError


def validate_approved_origin(url: str) -> tuple[str, str, int]:
    """Require a bare trusted origin without normalizing away supplied parts."""
    origin = CORE.https_origin(url)
    parsed = urllib.parse.urlsplit(url)
    if parsed.path or "?" in url or "#" in url:
        raise DestinationError("Approved origins must not contain a path, query, or fragment.")
    host = origin[1]
    try:
        ipaddress.ip_address(host)
    except ValueError:
        labels = host.removesuffix(".").split(".")
        if (len(host.removesuffix(".")) > 253 or all(label.isdigit() for label in labels)
                or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                       for label in labels)):
            raise DestinationError("Approved origins must contain a valid DNS hostname or IP address.")
    return origin


def validate_destination(url: str, approved_origin: str) -> str:
    """Preflight the resource before the caller attaches credentials."""
    validate_approved_origin(approved_origin)
    return CORE.validate_destination(url, approved_origin)


def open_authenticated(request: urllib.request.Request, *, approved_origin: str,
                       actor_gate=None, properties=None, access_token=None, **transport_options):
    """Verify the approved actor/token, then delegate one request to Core."""
    validate_destination(request.full_url, approved_origin)
    if (actor_gate is None or actor_gate.task_code != "AP_MANAGE_PAYABLES_LOOKUPS"
            or not actor_gate.expected_username or not isinstance(properties, dict)
            or not access_token):
        raise ValueError("A verified account bound to the approved Lookup preview is required.")
    if validate_approved_origin(properties.get("restBaseUrl", "")) != validate_approved_origin(approved_origin):
        raise DestinationError("The request origin does not match the verified account context.")
    authorization = [value for headers in (request.headers, request.unredirected_hdrs)
                     for name, value in headers.items() if name.casefold() == "authorization"]
    if authorization != [f"Bearer {access_token}"]:
        raise ValueError("The request must use exactly the account-verified token.")
    actor_gate.verify(properties, access_token)
    return CORE.open_authenticated(request, approved_origin=approved_origin, **transport_options)
