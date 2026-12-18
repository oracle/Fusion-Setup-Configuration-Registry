"""Local filesystem and helper-loading guards for the SRC adapters."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[6]
SCRIPTS = Path(__file__).resolve().parent


def reject_links(path):
    if '..' in Path(path).parts:
        raise ValueError('Paths must not contain traversal')
    path = Path(os.path.abspath(path))
    for item in (*reversed(path.parents), path):
        if item.is_symlink() or getattr(item, 'is_junction', lambda: False)():
            raise ValueError('Paths must not contain symlinks or junctions')
        if item != path and item.exists() and not item.is_dir():
            raise ValueError('Path ancestor is not a directory')
    return path


def helper_path(path):
    """Only repository core services and this skill's Python helpers are executable."""
    if '..' in Path(path).parts:
        raise ValueError('Helper path must not contain traversal')
    path = Path(os.path.abspath(path))
    if not (path.is_relative_to(ROOT / 'core') or path.is_relative_to(SCRIPTS)):
        raise ValueError('Helper must be inside repository core or SRC scripts')
    reject_links(path)
    if path.suffix != '.py' or not path.is_file():
        raise ValueError('Require a regular repository Python helper')
    return path


def load_helper(name, path):
    path = helper_path(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    previous = sys.modules.get(name)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        if previous is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = previous
        raise
    return module


def import_helper(name, path):
    """Reject a cached same-name module from a different source directory."""
    path = helper_path(path)
    if name != path.stem:
        raise ValueError('Imported helper name must match the declared source file')
    existing = sys.modules.get(name)
    if existing is not None and Path(getattr(existing, '__file__', '')).absolute() != path:
        raise ValueError('Cached helper origin differs from the declared service')
    if existing is not None:
        return existing
    sys.path.insert(0, str(path.parent))
    return load_helper(name, path)


def write_artifact(path, content, *, replace=False):
    """Create evidence exclusively, or atomically replace an owned checkpoint.

    Callers still own project containment and approval. Never follow an existing
    output link; replacement uses an unpredictable, exclusively created file.
    """
    path = reject_links(path)
    data = content.encode('utf-8') if isinstance(content, str) else content
    if not replace:
        with path.open('xb') as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        return
    if path.exists() and not path.is_file():
        raise ValueError('Checkpoint destination must be a regular file')
    descriptor, temporary = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        reject_links(path)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
