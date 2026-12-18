"""Temporary Field Service recipient authorization; Core still owns OAuth/HTTP.

Trust is read only through Core's private policy reader. This module never
enrolls a destination or treats the selected profile as an approval source.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import stat
import sys
import tempfile
from urllib.parse import urlsplit

CORE = Path(__file__).resolve().parents[5] / 'core'
sys.path.insert(0, str(CORE / 'auth/fusion-oauth-authentication/scripts'))
sys.path.insert(0, str(CORE / 'fusion-api/rest-api-client/scripts'))
import fusion_auth
from trusted_http import validate_destination

SERVICE = 'field-service'
MAX_PROFILE_BYTES = 1024 * 1024
TRUST_MESSAGE = (
    'Field Service destination is not independently trusted. Have the environment '
    'administrator verify the Fusion enrollment and service_origins.field-service '
    'in the private OAuth trust policy; never enroll from the selected profile.'
)


class ServiceOriginError(ValueError):
    """No fingerprint, token acquisition or REST call is authorized."""


def validate_profile(values: dict[str, str]) -> None:
    """Require the selected service origin to match independent enrollment."""
    try:
        if any(key.startswith('_') for key in values):
            raise ValueError('Reserved profile key')
        policy = fusion_auth.load_oauth_trust_policy()
        entry = policy['environments'][values['environment']]
        approved = entry['service_origins'][SERVICE]
        if not isinstance(approved, str) or not approved or not entry.get('fusion_origin'):
            raise ValueError('Independent Fusion and service pins are required')
        pin = urlsplit(approved)
        if pin.path not in ('', '/') or pin.query or pin.fragment or '?' in approved or '#' in approved:
            raise ValueError('Service pin must be an origin, not a resource URL')
        validate_destination(values['fs_restBaseUrl'], approved)
        # Core checks issuer/client/standard Fusion identity; reserved keys were
        # rejected above, before Core can use them as internal routing state.
        fusion_auth.oauth_endpoints(values)
        selected = fusion_auth.oauth_service_properties(values, SERVICE)
        validate_destination(selected['restBaseUrl'], approved)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise ServiceOriginError(TRUST_MESSAGE) from error


def read_profile(path: Path) -> dict[str, str]:
    try:
        return fusion_auth.read_properties(path)
    except (OSError, ValueError) as error:
        raise ServiceOriginError('Selected Field Service profile could not be read or parsed.') from error


def snapshot_profile(source: Path, destination: Path) -> Path:
    """Copy bounded regular input once; the checked bytes are sent to Core."""
    try:
        descriptor = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, 'rb') as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_PROFILE_BYTES:
                raise ValueError('Profile must be a bounded regular file')
            contents = handle.read(MAX_PROFILE_BYTES + 1)
            if len(contents) > MAX_PROFILE_BYTES:
                raise ValueError('Profile exceeds size limit')
        descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, 'wb') as handle:
            handle.write(contents)
    except (OSError, ValueError) as error:
        raise ServiceOriginError('Selected Field Service profile could not be privately snapshotted.') from error
    return destination


@contextmanager
def checked_profile(source: Path):
    """Re-read private trust on every invocation; never reuse a trust decision."""
    with tempfile.TemporaryDirectory(prefix='field-service-transport-') as folder:
        snapshot = snapshot_profile(source, Path(folder) / 'checked.properties')
        validate_profile(read_profile(snapshot))
        yield snapshot


def validate_request(values: dict[str, str], effective: dict[str, str], url: str) -> None:
    """Authorize the actual Core request against the checked raw profile."""
    validate_profile(values)
    try:
        expected = fusion_auth.oauth_service_properties(values, SERVICE)
        if (fusion_auth.request_context(effective) != fusion_auth.request_context(expected)
                or any(effective.get(key) != values.get(key) for key in ('environment', 'clientId'))):
            raise ValueError('Core request context differs from checked profile')
        validate_destination(url, expected['restBaseUrl'])
    except (ValueError, KeyError, TypeError) as error:
        raise ServiceOriginError(TRUST_MESSAGE) from error
