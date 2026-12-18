"""Resolve the Profile task's public Core/shared helpers by repository path."""
import importlib.util
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[5]
PUBLIC_MODULES = {
    "fusion_auth": "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py",
    "fusion_rest_client": "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py",
    "fsm_csv_export_engine": "shared/setup-export/fsm-csv-export/scripts/fsm_csv_export_engine.py",
}


def load_public_module(name):
    if name not in PUBLIC_MODULES:
        raise ImportError("Helper is outside the Profile task's public dependencies")
    path = (ROOT / PUBLIC_MODULES[name]).resolve(strict=True)
    if not path.is_relative_to(ROOT.resolve()):
        raise ImportError("Profile dependency is outside the repository")
    cached = sys.modules.get(name)
    if cached is not None:
        if Path(getattr(cached, "__file__", "")).resolve() != path:
            raise ImportError("Profile dependency has an unexpected origin")
        return cached
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError("Profile dependency is unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module
