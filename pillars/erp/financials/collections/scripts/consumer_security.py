"""Fixed Collections consumer routes; Core retains transport, cache and approval.

This module contains no FSM package engine and accepts no arbitrary helper path.
It is shipped by the Collections parent, required by the thin task entry points.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import importlib.abc
import importlib.util
from pathlib import Path
import os
import stat
import sys
import threading
import zipfile

AREA = Path(__file__).resolve().parents[1]
REPOSITORY = AREA.parents[3]
TASKS = {
    'manage-aging-methods': 'IEX_MANAGE_AGING_METHODS',
    'manage-collections-lookups': 'IEX_MANAGE_COLLECTIONS_LOOKUPS',
    'manage-collections-methods': 'ORA_IEX_MANAGE_COLLECTIONS_METHODS',
    'manage-collections-preferences': 'IEX_MANAGE_COLLECTIONS_PREFERENCES',
    'manage-collections-scoring': 'ORA_IEX_MANAGE_COLLECTIONS_SCORING',
    'manage-collections-scoring-and-strategy-assignments': 'ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS',
    'manage-collections-scoring-data-points': 'ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS',
    'manage-collections-strategies': 'ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES',
    'manage-collections-strategy-tasks': 'ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS',
    'manage-collectors': 'IEX_MANAGE_COLLECTORS',
    'manage-dunning-configurations': 'IEX_MANAGE_DUNNING_CONFIGURATIONS',
}
COMPONENTS = frozenset({'authenticated_actor', 'guarded_task_export', 'guarded_data_loader',
                        'loader_output_paths', 'guarded_fsm_adapter'})


@dataclass(frozen=True)
class Binding:
    slug: str
    code: str
    root: Path
    task_root: Path


def trusted_file(path, root=REPOSITORY):
    path = Path(path)
    try:
        valid = path.resolve(strict=True) == path and path.is_relative_to(root) and path.is_file()
    except (OSError, RuntimeError):
        valid = False
    if not valid:
        raise ValueError('The selected consumer helper must retain its fixed repository origin.')
    return path


def binding_for(slug):
    if slug not in TASKS:
        raise ValueError('Unknown Collections task.')
    trusted_file(AREA / slug / 'scripts/fsm_task_adapter.py')
    return Binding(slug, TASKS[slug], REPOSITORY, AREA / slug)


def _origin(module, path):
    origin = getattr(module, '__file__', None)
    spec = getattr(getattr(module, '__spec__', None), 'origin', None)
    try:
        return (isinstance(origin, str) and isinstance(spec, str)
                and Path(origin).resolve(strict=True) == path and Path(spec).resolve(strict=True) == path)
    except (OSError, RuntimeError):
        return False


def load_fixed(name, path, *, binding=None):
    path = trusted_file(path)
    cached = sys.modules.get(name)
    if cached is not None:
        if not _origin(cached, path) or (binding is not None and getattr(cached, 'BINDING', None) != binding):
            raise ValueError('A cached Collections helper has an unexpected origin or task binding.')
        return cached
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None or Path(spec.origin) != path:
        raise ValueError('The selected Collections helper is unavailable.')
    module = importlib.util.module_from_spec(spec)
    if binding is not None:
        module.BINDING = binding
        module.load_component = lambda component: load_component(binding, component)
        module.load_runtime = lambda: load_runtime(binding)
        module.input_identity = input_identity
        module.archive_paths = archive_paths
        module.require_task_package = lambda path: require_task_package(binding, path)
        module.native_dependencies = native_dependencies
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        if sys.modules.get(name) is module:
            sys.modules.pop(name, None)
        raise
    return module


def load_component(binding, component):
    if binding != binding_for(binding.slug) or component not in COMPONENTS:
        raise ValueError('The consumer component and task must be explicitly registered.')
    name = '_collections_' + binding.slug.replace('-', '_') + '_' + component
    return load_fixed(name, AREA / 'scripts/consumer_security_support' / (component + '.py'), binding=binding)


def load_runtime(binding):
    if binding != binding_for(binding.slug):
        raise ValueError('The runtime must belong to a registered Collections task.')
    name = '_collections_runtime_' + binding.slug.replace('-', '_')
    return load_fixed(name, binding.task_root / 'scripts/fsm_task_adapter.py')


def input_identity(value):
    """Explicit sources may be external, but never linked or non-regular."""
    path = Path(value).expanduser()
    if '..' in path.parts:
        raise ValueError('Source paths must not contain parent traversal.')
    path = Path(os.path.abspath(path))
    if path.resolve(strict=True) != path:
        raise ValueError('Source paths must be canonical and must not follow links.')
    parent = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            os.close(parent)
            parent = child
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('An explicit source must be a single-link regular file.')
            return path, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def archive_paths(path):
    """Inspect names/types without extracting a task or reference archive."""
    from pathlib import PurePosixPath, PureWindowsPath
    input_identity(path)
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > 1000:
            raise ValueError('The source archive has too many members.')
        for member in infos:
            name = member.filename.replace('\\', '/')
            kind = stat.S_IFMT(member.external_attr >> 16)
            if (PurePosixPath(name).is_absolute() or PureWindowsPath(name).drive
                    or '..' in PurePosixPath(name).parts or kind not in {0, stat.S_IFREG, stat.S_IFDIR}):
                raise ValueError('Unsafe archive path or linked/special member.')


def require_task_package(binding, path):
    """Delegate the selected task's identity/schema checks to its own runtime."""
    archive_paths(path)
    runtime = load_runtime(binding)
    contract = runtime._load_contract(binding.task_root / 'e2e-adapter.json')
    if contract['task']['code'] != binding.code:
        raise ValueError('The installed descriptor belongs to another task.')
    return runtime._read_package(Path(path), contract)


@contextmanager
def native_dependencies(kind):
    """Pin the declared providers without accepting alternate repository roots.

    Only fixed provider modules are intercepted. Standard-library and installed
    dependencies remain the trusted Python environment's responsibility.
    """
    if threading.active_count() != 1 or threading.current_thread() is not threading.main_thread():
        raise ValueError('Use a dedicated single-threaded consumer process.')
    if os.environ.get('FDOS_ROOT') and Path(os.environ['FDOS_ROOT']).resolve() != REPOSITORY:
        raise ValueError('FDOS_ROOT must identify the selected repository.')
    folders = [REPOSITORY/'core/auth/fusion-oauth-authentication/scripts',
               REPOSITORY/'core/fusion-api/rest-api-client/scripts']
    if kind == 'loader':
        folders += [REPOSITORY/'core/data-loader/scripts']
    elif kind == 'export':
        folders += [REPOSITORY/'shared/setup-export/task-level-export/scripts',
                    REPOSITORY/'shared/setup-export/fsm-csv-export/scripts',
                    REPOSITORY/'core/project-mgmt/scripts']
    else:
        raise ValueError('Unsupported native provider route.')
    expected = {}
    for directory in folders:
        for path in directory.glob('*.py'):
            if path.name == '__init__.py':
                continue
            trusted_file(path)
            if path.stem in expected and expected[path.stem] != path:
                # The public task exporter owns this shared name; its path
                # helper supplies the engine's required auth/root interface.
                if (kind == 'export' and path.stem == 'fusion_skill_paths'
                        and expected[path.stem] == REPOSITORY/'shared/setup-export/task-level-export/scripts/fusion_skill_paths.py'
                        and path == REPOSITORY/'shared/setup-export/fsm-csv-export/scripts/fusion_skill_paths.py'):
                    continue
                raise ValueError('Ambiguous provider module name.')
            expected[path.stem] = path
    for name, path in expected.items():
        if name in sys.modules and not _origin(sys.modules[name], path):
            raise ValueError('A cached native provider has an unexpected origin.')

    class FixedProviders(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname in expected:
                file = trusted_file(expected[fullname])
                return importlib.util.spec_from_file_location(fullname, file)
            return None

    def provider(name):
        """Load a provider only from this route's verified repository map."""
        if name not in expected:
            raise ValueError('The native provider is not declared for this route.')
        return load_fixed(name, expected[name])

    previous_path, previous_meta = list(sys.path), list(sys.meta_path)
    present = set(sys.modules)
    try:
        sys.path[:0] = [str(path) for path in folders]
        sys.meta_path.insert(0, FixedProviders())
        yield provider
        for name, path in expected.items():
            if name in sys.modules and not _origin(sys.modules[name], path):
                raise ValueError('A native provider changed its origin.')
    except BaseException:
        for name in expected.keys() - present:
            sys.modules.pop(name, None)
        raise
    finally:
        sys.path[:] = previous_path
        sys.meta_path[:] = previous_meta


def entrypoint(wrapper_file, slug, component):
    """Only task-owned wrappers select these fixed routes; no arbitrary paths."""
    binding = binding_for(slug)
    names = {'guarded_fsm_adapter', 'guarded_task_export', 'guarded_data_loader'}
    if component not in names:
        raise ValueError('Unsupported Collections consumer entry point.')
    trusted_file(Path(wrapper_file))
    if Path(wrapper_file) != binding.task_root / 'scripts' / (component + '.py'):
        raise ValueError('The wrapper belongs to another task.')
    return load_component(binding, component).main()
