"""Resolve non-secret environment provenance with FSCR's shared configuration reader.

This helper never authenticates, reads token caches, or calls Fusion.
"""
import hashlib
import os
from pathlib import Path
import stat
from urllib.parse import urlsplit

REPOSITORY = Path(__file__).resolve().parents[5]
DEFAULT_PROPERTIES = REPOSITORY / 'core/auth/fusionEnv.properties'

# Pin the bootstrap source because these checkout scripts also run without an installed package.
_loader_path = REPOSITORY / "core/security/trusted_module.py"
if _loader_path.resolve() != _loader_path or not _loader_path.is_file():
    raise ImportError("The FSCR module loader is missing or redirected.")
with os.fdopen(os.open(_loader_path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
                      | getattr(os, "O_NONBLOCK", 0)), "rb") as _loader_stream:
    if not stat.S_ISREG(os.fstat(_loader_stream.fileno()).st_mode):
        raise ImportError("The FSCR module loader must be a regular file.")
    _loader_source = _loader_stream.read(65536).replace(b"\r\n", b"\n")
if hashlib.sha256(_loader_source).hexdigest() != "34e091dd2af0618a6e6f75605feb3ba4fa7a81dbc4eafa9c23f73535e5ce2a1c":
    raise ImportError("The FSCR module loader does not match the expected source.")
_loader = {"__name__": "_fscr_trusted_module"}
exec(compile(_loader_source, str(_loader_path), "exec", dont_inherit=True), _loader)
_loader["verify_bootstrap"](REPOSITORY, _loader_source)

def environment_from_properties(properties=None):
    path = Path(properties) if properties is not None else DEFAULT_PROPERTIES
    module = _loader["load_trusted_module"](
        REPOSITORY, "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py", "_rsc_fscr_auth",
    )
    props = module.read_properties(path)
    module.require_props(props, ['environment', 'restBaseUrl'])
    parsed = urlsplit(props['restBaseUrl'])
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment):
        raise ValueError('FSCR restBaseUrl must be an HTTPS URL without credentials, query, or fragment')
    # Use the configured origin, not a potentially nonunique environment label,
    # to prevent an assessment/catalog from crossing environments.
    host = parsed.hostname.lower()
    host = '[' + host + ']' if ':' in host else host
    port = parsed.port
    return 'https://' + host + (':' + str(port) if port not in (None, 443) else '')


def bind_request(request, properties=None):
    if not isinstance(request, dict):
        raise ValueError('Request must be an object')
    if 'applicationUser' in request:
        raise ValueError('Remove applicationUser from assessment input; FSCR core services manage authentication')
    environment = environment_from_properties(properties)
    if 'environment' in request and request['environment'] != environment:
        raise ValueError('Assessment environment does not match the selected FSCR configuration')
    return dict(request, environment=environment)
