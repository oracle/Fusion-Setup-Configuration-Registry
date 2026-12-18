"""Project-bound evidence for the Period Profile and Spread Curve producers.

Core validates prospective artifact destinations; these native ZIP producers own
their evidence snapshots and exclusive persistence, as its public contract states.
This is not a general project, export, import or artifact registry service.
"""
import importlib.util
import json
import os
from pathlib import Path
import stat

REPOSITORY = Path(__file__).resolve().parents[5]
_path = REPOSITORY/'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py'
if _path.resolve() != _path:
    raise ValueError('PLANNING_PRODUCER_PATH_MUST_BE_TRUSTED')
_spec = importlib.util.spec_from_file_location('planning_core_artifact_paths', _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)
ROLES = {'template':'exports', 'baseline':'exports', 'after':'exports',
         'readback':'exports', 'archive':'artifacts', 'request':'artifacts',
         'context':'artifacts', 'calendar_lookup':'artifacts',
         'language_lookup':'artifacts', 'preparation_report':'artifacts',
         'captured_session':'artifacts'}


class PlanningEvidence:
    """Hold one explicitly selected project through all ZIP evidence operations."""
    def __init__(self, project_root, task):
        if task not in {'PJO_MANAGE_PERIOD_PROFILES', 'PJO_MANAGE_SPREAD_CURVES'}:
            raise ValueError('UNSUPPORTED_PLANNING_PACKAGE_TASK')
        if not hasattr(os,'O_NOFOLLOW') or not hasattr(os,'O_DIRECTORY') or os.open not in os.supports_dir_fd:
            raise ValueError('SECURE_ARTIFACT_IO_UNAVAILABLE')
        self.project = Path(os.path.abspath(project_root))
        if '..' in Path(project_root).parts or self.project.parent != REPOSITORY/'project' or self.project.name.startswith('_'):
            raise ValueError('SELECT_INITIALIZED_REPOSITORY_PROJECT')
        self.fd = self._directory(self.project)
        try:
            self.identity = os.fstat(self.fd)
            self.state_bytes = self._read('state/project-state.json', 1024*1024)
            state = json.loads(self.state_bytes)
            if not isinstance(state,dict) or state.get('project_id') != self.project.name or state.get('status') not in _core.INITIALIZED_STATUSES:
                raise ValueError('INITIALIZED_SELECTED_PROJECT_REQUIRED')
        except Exception:
            self.close()
            raise

    @staticmethod
    def _directory(path):
        fd = os.open(path.anchor, os.O_RDONLY|os.O_DIRECTORY)
        try:
            for part in path.parts[1:]:
                child = os.open(part, os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = child
            return fd
        except Exception:
            os.close(fd)
            raise

    def _parent(self, relative):
        parts = Path(relative).parts
        if not parts or Path(relative).is_absolute() or '..' in parts:
            raise ValueError('PLANNING_EVIDENCE_PATH_INVALID')
        fd = os.dup(self.fd)
        try:
            for part in parts[:-1]:
                child = os.open(part, os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = child
            return fd, parts[-1]
        except Exception:
            os.close(fd)
            raise

    def _read(self, relative, limit):
        parent, name = self._parent(relative)
        try:
            fd = os.open(name, os.O_RDONLY|os.O_NOFOLLOW|getattr(os,'O_NONBLOCK',0), dir_fd=parent)
            with os.fdopen(fd, 'rb') as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > limit:
                    raise ValueError('BOUNDED_SINGLE_LINK_EVIDENCE_REQUIRED')
                data = stream.read(limit+1)
                after = os.fstat(stream.fileno())
                if len(data) > limit or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                    raise ValueError('PLANNING_EVIDENCE_CHANGED_OR_OVERSIZED')
                return data
        finally:
            os.close(parent)

    def check_identity(self):
        current = self._directory(self.project)
        try:
            info = os.fstat(current)
            if (info.st_dev,info.st_ino) != (self.identity.st_dev,self.identity.st_ino):
                raise ValueError('SELECTED_PROJECT_REPLACED')
        finally:
            os.close(current)
        if self._read('state/project-state.json',1024*1024) != self.state_bytes:
            raise ValueError('SELECTED_PROJECT_STATE_CHANGED')

    def role_path(self, role, source):
        if role not in ROLES or '..' in Path(source).parts:
            raise ValueError('PLANNING_EVIDENCE_ROLE_INVALID')
        path = Path(os.path.abspath(source))
        try:
            relative = path.relative_to(self.project)
        except ValueError:
            raise ValueError('PLANNING_EVIDENCE_OUTSIDE_SELECTED_PROJECT') from None
        if len(relative.parts) < 2 or relative.parts[0] != ROLES[role]:
            raise ValueError('PLANNING_EVIDENCE_ROLE_DIRECTORY_MISMATCH')
        return relative

    def snapshot(self, inputs):
        """Validate every role before opening any domain evidence file."""
        paths = {role:self.role_path(role,path) for role,path in inputs.items() if path is not None}
        self.check_identity()
        data = {role:self._read(path,128*1024*1024 if role in {'template','baseline','archive','after','readback'} else 16*1024*1024)
                for role,path in paths.items()}
        self.check_identity()
        return data

    def output(self, destination):
        self.check_identity()
        if Path(destination).suffix.lower() != '.zip':
            raise ValueError('PLANNING_NATIVE_ZIP_DESTINATION_REQUIRED')
        return _core.validate_artifact_path(destination, self.project)

    def write(self, destination, data):
        path = self.output(destination)
        parent, name = self._parent(path.relative_to(self.project))
        try:
            self.check_identity()
            # Ensure the held destination parent is still the selected path.
            current = self._directory(path.parent)
            try:
                held, named = os.fstat(parent), os.fstat(current)
                if (held.st_dev,held.st_ino) != (named.st_dev,named.st_ino):
                    raise ValueError('PLANNING_OUTPUT_DIRECTORY_REPLACED')
            finally:
                os.close(current)
            fd = os.open(name, os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW, 0o600, dir_fd=parent)
            with os.fdopen(fd,'wb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            self.check_identity()
        finally:
            os.close(parent)

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        self.close()


# Bounded snapshots used by the existing qualified-export/lookup adapters.
def read_private_bytes(source, limit=128 * 1024 * 1024):
    """Read a bounded single-link snapshot without following any path ancestor."""
    path = Path(source).absolute()
    if '..' in path.parts:
        raise ValueError('ARTIFACT_PATH_NOT_CANONICAL')
    if (not hasattr(os, 'O_NOFOLLOW') or not hasattr(os, 'O_DIRECTORY')
            or os.open not in os.supports_dir_fd):
        raise ValueError('SECURE_ARTIFACT_IO_UNAVAILABLE')
    parent = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent)
            os.close(parent)
            parent = child
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW
                             | getattr(os, 'O_NONBLOCK', 0), dir_fd=parent)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
                raise ValueError('ARTIFACT_MUST_BE_BOUNDED_REGULAR_SINGLE_LINK')
            data = stream.read(limit + 1)
            if len(data) > limit:
                raise ValueError('ARTIFACT_SIZE_BOUND_EXCEEDED')
            return data
    finally:
        os.close(parent)


def read_private_text(source, encoding='utf-8', limit=16 * 1024 * 1024):
    return read_private_bytes(source, limit).decode(encoding)



def write_private_bytes(destination, content):
    path = Path(destination)
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('ARTIFACT_PATH_NOT_CANONICAL')
    if (not hasattr(os, 'O_NOFOLLOW') or not hasattr(os, 'O_DIRECTORY')
            or os.open not in os.supports_dir_fd):
        raise ValueError('SECURE_ARTIFACT_IO_UNAVAILABLE')
    parent = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent)
            os.close(parent)
            parent = child
        descriptor = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                             | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, 'wb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('ARTIFACT_MUST_BE_REGULAR_SINGLE_LINK')
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(parent)

