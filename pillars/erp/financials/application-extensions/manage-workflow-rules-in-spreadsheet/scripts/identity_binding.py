"""SRC compatibility wrapper around the unchanged public core OAuth services.

The optional subject is caller-supplied correlation context, not verified
identity. Authentication and target trust remain owned by core OAuth.
"""
import hashlib
import json
from pathlib import Path

from runtime_safety import import_helper

ROOT = Path(__file__).resolve().parents[6]


def profile_digest(props):
    fields = ("environment", "restBaseUrl", "clientId", "redirectUrl", "pkce", "scope", "erp_scope")
    values = {key: props.get(key) for key in fields}
    return hashlib.sha256(json.dumps(values, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class SubjectCheckError(ValueError):
    failure_class = 'authorization_or_privilege'


def require_subject(props, expected_subject):
    if expected_subject is None:
        return None
    if (not isinstance(expected_subject, str) or not expected_subject.strip()
            or expected_subject != expected_subject.strip()
            or any(ord(c) < 32 for c in expected_subject)):
        raise ValueError('SRC subject context must be nonempty text without control characters')
    return expected_subject


def acquire(props, args, expected_subject=None, *, provider=None, force_login=False):
    """Acquire a core-managed token without an additional scope or UserInfo call."""
    require_subject(props, expected_subject)
    if provider is None:
        rest = import_helper('rest_client_common', ROOT / 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        provider = rest.get_token
    try:
        return provider(props, args, force_login=force_login)
    except Exception:
        raise SubjectCheckError('SRC authentication failed; reconcile the selected principal before execution') from None
