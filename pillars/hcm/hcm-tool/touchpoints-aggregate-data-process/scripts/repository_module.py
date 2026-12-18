"""Load a repository helper from an explicit path, preserving module identity."""

import importlib.util
from pathlib import Path
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[5]


def load_repo_module(relative_path):
    """Load a fixed repository path under its existing Python module name."""
    path = REPOSITORY_ROOT / relative_path
    if not path.is_relative_to(REPOSITORY_ROOT) or path.resolve(strict=True) != path or not path.is_file():
        raise ImportError(f"Expected a regular repository module at {relative_path}")

    name = path.stem
    if name in sys.modules:
        existing = sys.modules[name]
        origin = getattr(existing, "__file__", None)
        if origin is None or Path(origin).resolve() != path:
            raise ImportError(f"Unexpected origin for repository module {name}")
        return existing

    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load repository module {relative_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        if sys.modules.get(name) is module:
            del sys.modules[name]
        raise
    return module
