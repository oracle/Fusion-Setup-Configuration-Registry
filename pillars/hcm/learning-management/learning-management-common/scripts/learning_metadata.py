"""Core metadata facade with Learning profile checks and request routing."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
import data_loader_metadata as core
import learning_security


def __getattr__(name):
    return getattr(core, name)


def read_config(*args, **kwargs):
    # Core configuration creates a lazy OAuthSession; no token acquisition or
    # request occurs before these authored properties have been checked.
    return learning_security.checked_config(core.read_config(*args, **kwargs))


def request_json(url, auth, *, stage, method='GET', data=None, content_type=None,
                 sensitive_values=(), refresh_http_statuses=frozenset({401, 403})):
    """Select Learning routing for the existing public Core request boundary.

    Core session functions retain encoding and submission. Their imports select
    this facade; public Core modules and their globals are never replaced.
    """
    import learning_resources_transport as transport
    if transport.routing_decision(url)['route'] == 'normal':
        return core.request_json(url, auth, stage=stage, method=method, data=data,
            content_type=content_type, sensitive_values=sensitive_values,
            refresh_http_statuses=refresh_http_statuses)
    body = transport.request_bytes(url, auth, stage=stage, method=method, data=data,
        content_type=content_type, refresh_http_statuses=refresh_http_statuses)
    return transport.decode_json(body, stage)
