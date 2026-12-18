"""Bind Profile read-only helpers to Core's public metadata module by path."""
import importlib.util
from pathlib import Path
import sys


_path = (Path(__file__).resolve().parents[5] /
         "core/data-loader/scripts/data_loader_metadata.py").resolve(strict=True)
metadata = sys.modules.get("data_loader_metadata")
if metadata is not None:
    if Path(getattr(metadata, "__file__", "")).resolve() != _path:
        raise ImportError("Core metadata module has an unexpected origin")
else:
    _spec = importlib.util.spec_from_file_location("data_loader_metadata", _path)
    if _spec is None or _spec.loader is None:
        raise ImportError("Core metadata module is unavailable")
    metadata = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = metadata
    try:
        _spec.loader.exec_module(metadata)
    except BaseException:
        sys.modules.pop(_spec.name, None)
        raise
