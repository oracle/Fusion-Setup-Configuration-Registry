#!/usr/bin/env python3
"""Task-bound entry point for the Collections parent consumer safeguards."""
from pathlib import Path
import importlib.util
import sys


def main():
    path = Path(__file__).resolve().parents[2] / 'scripts/consumer_security.py'
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('The Collections parent security dependency is unavailable or linked.')
    name = '_collections_consumer_security_bootstrap'
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise ValueError('The Collections parent security dependency is unavailable.')
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            sys.modules.pop(name, None)
            raise
    elif (Path(getattr(module, '__file__', '')).resolve() != path
          or Path(getattr(getattr(module, '__spec__', None), 'origin', '')).resolve() != path):
        raise ValueError('The Collections parent dependency has an unexpected origin.')
    return module.entrypoint(Path(__file__), 'manage-collections-scoring-and-strategy-assignments', 'guarded_fsm_adapter')


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        print('Collections consumer boundary failed; no retry was attempted.', file=sys.stderr)
        raise SystemExit(2)
