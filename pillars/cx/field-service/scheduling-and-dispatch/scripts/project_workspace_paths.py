"""Public, descriptor-based local project I/O; no Fusion calls or initialization."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import stat
import time

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
AREAS = {'artifacts', 'baselines', 'exports', 'decisions', 'blueprints', 'state'}
MAX_APPEND_BYTES = 1024 * 1024


class WorkspacePathError(ValueError):
    """A project identity or destination is outside the supported boundary."""


class WorkspacePersistenceError(OSError):
    """Local I/O could not be confirmed; reconcile before retrying reporting."""


class ProjectWorkspace:
    """Contained I/O for an existing project; writes never follow symlinks.

    repository_root is a trusted code-level injection point for isolated tests.
    It is not accepted from workbooks. POSIX directory-descriptor support is
    required; unsupported platforms fail before writes rather than weakening it.
    """
    def __init__(self, project_id, *, repository_root=REPOSITORY_ROOT, require_initialized=True):
        if not isinstance(project_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', project_id) or project_id in {'.', '..'}:
            raise WorkspacePathError('project_id must be a single initialized project workspace name.')
        if not hasattr(os, 'O_NOFOLLOW') or os.open not in os.supports_dir_fd:
            raise WorkspacePathError('Secure directory-descriptor project I/O is unavailable on this platform.')
        self.repository_alias = Path(repository_root).absolute()
        self.repository = self.repository_alias.resolve()
        self.project_id = project_id
        self.path = self.repository / 'project' / project_id
        with self._project_fd():
            pass
        if require_initialized:
            for name in ('state/project-state.json', 'artifacts/artifact-index.json'):
                if not isinstance(self.read_json(name), dict):
                    raise WorkspacePathError('Initialized project state and artifact index must be JSON objects.')

    @contextmanager
    def _project_fd(self):
        descriptor = os.open(self.repository, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for component in ('project', self.project_id):
                child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            yield descriptor
        finally:
            os.close(descriptor)

    def relative(self, destination):
        """Return a validated relative project path without creating anything."""
        destination = Path(destination)
        if '..' in destination.parts:
            raise WorkspacePathError('Project paths cannot contain traversal.')
        if destination.is_absolute():
            for project in (self.path, self.repository_alias / 'project' / self.project_id):
                try:
                    destination = destination.relative_to(project)
                    break
                except ValueError:
                    continue
            else:
                raise WorkspacePathError('Destination is outside the selected project workspace.')
        parts = destination.parts
        if len(parts) < 2 or parts[0] not in AREAS or any(part in {'', '.', '..'} or '\\' in part for part in parts):
            raise WorkspacePathError('Destination must be a file inside a supported project area.')
        return destination

    @contextmanager
    def _parent_fd(self, destination, *, create=False):
        relative = self.relative(destination)
        with self._project_fd() as project:
            descriptor = os.dup(project)
            try:
                for component in relative.parts[:-1]:
                    if create:
                        try:
                            os.mkdir(component, mode=0o700, dir_fd=descriptor)
                        except FileExistsError:
                            pass
                    child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                    os.close(descriptor)
                    descriptor = child
                yield descriptor, relative.name
            finally:
                os.close(descriptor)

    def validate_destination(self, destination):
        """Preflight existing components, including dangling symlinks."""
        relative = self.relative(destination)
        with self._project_fd() as project:
            descriptor = os.dup(project)
            try:
                for component in relative.parts[:-1]:
                    try:
                        child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                    except FileNotFoundError:
                        return self.path / relative
                    os.close(descriptor)
                    descriptor = child
                try:
                    info = os.stat(relative.name, dir_fd=descriptor, follow_symlinks=False)
                except FileNotFoundError:
                    return self.path / relative
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise WorkspacePathError('Project destination must be a regular single-link file.')
                return self.path / relative
            finally:
                os.close(descriptor)

    def read_text(self, destination, *, missing_ok=False, max_bytes=1024*1024):
        try:
            with self._parent_fd(destination) as (directory, name):
                descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
                with os.fdopen(descriptor, 'rb') as source:
                    info = os.fstat(source.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > max_bytes:
                        raise WorkspacePathError('Project input must be a bounded regular single-link file.')
                    self._assert_current_file(destination, directory, name, info)
                    data = source.read(max_bytes + 1)
                    if len(data) > max_bytes:
                        raise WorkspacePathError('Project input exceeds the read limit.')
                    self._assert_current_file(destination, directory, name, info)
                    return data.decode('utf-8')
        except FileNotFoundError:
            if missing_ok:
                return ''
            raise WorkspacePathError('Initialized project state and artifact index are required.') from None

    def read_json(self, destination):
        try:
            return json.loads(self.read_text(destination))
        except (ValueError, UnicodeError) as error:
            raise WorkspacePathError('Project JSON input is missing or invalid.') from error

    def _assert_current_parent(self, destination, directory):
        # A pinned descriptor prevents symlink traversal but can refer to a
        # directory that has since been moved outside the selected project.
        try:
            with self._parent_fd(destination) as (current, _):
                opened = os.fstat(directory)
                visible = os.fstat(current)
                if (opened.st_dev, opened.st_ino) != (visible.st_dev, visible.st_ino):
                    raise WorkspacePersistenceError('Project destination changed during persistence.')
        except OSError as error:
            raise WorkspacePersistenceError('Project destination changed during persistence.') from error

    def _assert_current_file(self, destination, directory, name, expected, *, links=1):
        """Use the same namespace/identity check for reads, writes and appends."""
        self._assert_current_parent(destination, directory)
        try:
            visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except OSError as error:
            raise WorkspacePersistenceError('Project file changed during persistence.') from error
        if (not stat.S_ISREG(visible.st_mode) or visible.st_nlink != links
                or (visible.st_dev, visible.st_ino) != (expected.st_dev, expected.st_ino)):
            raise WorkspacePersistenceError('Project file changed during persistence.')

    @staticmethod
    def _same_file(directory, name, expected):
        try:
            actual = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            return False
        return (actual.st_dev, actual.st_ino) == (expected.st_dev, expected.st_ino)

    def write_json(self, destination, value, *, replace=False):
        """Publish complete JSON atomically; append-only unless replace is explicit."""
        data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
        with self._parent_fd(destination, create=True) as (directory, name):
            temporary = '.fscr-' + secrets.token_hex(16)
            backup = None
            keep_backup = False
            staged = None
            try:
                previous = None
                try:
                    info = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise WorkspacePathError('Refusing an unsafe project destination.')
                    if not replace:
                        raise FileExistsError('Append-only project output already exists.')
                    previous = info
                except FileNotFoundError:
                    pass
                descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
                with os.fdopen(descriptor, 'wb') as target:
                    target.write(data)
                    target.flush()
                    os.fsync(target.fileno())
                    staged = os.fstat(target.fileno())
                self._assert_current_parent(destination, directory)
                if previous is not None:
                    backup = temporary + '-before'
                    os.link(name, backup, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                    if not self._same_file(directory, backup, previous):
                        raise WorkspacePersistenceError('Project destination changed before replacement.')
                self._assert_current_parent(destination, directory)
                if replace:
                    os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
                else:
                    os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                self._assert_current_file(destination, directory, name, staged, links=1 if replace else 2)
            except BaseException:
                # Undo only our own publication through the pinned descriptor;
                # never unlink a competing writer's output or follow a link.
                if staged is not None and self._same_file(directory, name, staged):
                    if backup is not None and self._same_file(directory, backup, previous):
                        try:
                            os.replace(backup, name, src_dir_fd=directory, dst_dir_fd=directory)
                        except OSError as error:
                            # A failed rollback must not delete the only saved
                            # prior version when staging files are cleaned up.
                            keep_backup = True
                            if self._same_file(directory, name, staged):
                                os.unlink(name, dir_fd=directory)
                            raise WorkspacePersistenceError('Previous project output retained for recovery; repair storage before retrying.') from error
                    else:
                        os.unlink(name, dir_fd=directory)
                raise
            finally:
                for leftover in (temporary, None if keep_backup else backup):
                    if leftover is not None:
                        try:
                            os.unlink(leftover, dir_fd=directory)
                        except FileNotFoundError:
                            pass
        return self.path / self.relative(destination)

    def append_text(self, destination, text, *, header=''):
        """Append once under a file lock; never truncate an existing log on error.

        A failed append may have written bytes before a storage/namespace fault.
        Callers must report failure and reconcile, rather than replay the row.
        """
        try:
            import fcntl
        except ImportError as error:
            raise WorkspacePathError('Secure project log locking is unavailable.') from error
        if not callable(getattr(os, 'pread', None)):
            raise WorkspacePathError('Secure project log recovery is unavailable.')
        if not isinstance(text, str) or not isinstance(header, str):
            raise WorkspacePathError('Project log text and header must be strings.')
        if len(text) + len(header) > MAX_APPEND_BYTES:
            raise WorkspacePathError('Project log append exceeds its size limit.')
        row = text.encode('utf-8')
        heading = header.encode('utf-8')
        if len(row) + len(heading) > MAX_APPEND_BYTES:
            raise WorkspacePathError('Project log append exceeds its size limit.')
        with self._parent_fd(destination, create=True) as (directory, name):
            flags = os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK
            created = False
            try:
                descriptor = os.open(name, flags | os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
                created = True
            except FileExistsError:
                descriptor = os.open(name, flags | os.O_WRONLY, dir_fd=directory)
            # Unbuffered writes prevent an exception/close from flushing a row
            # after its namespace check has already failed.
            with os.fdopen(descriptor, 'wb', buffering=0) as target:
                info = os.fstat(target.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise WorkspacePathError('Refusing unsafe project append destination.')
                deadline = time.monotonic() + 2
                while True:
                    try:
                        fcntl.flock(target.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        if time.monotonic() >= deadline:
                            raise WorkspacePersistenceError('Project log is busy; append was not attempted.') from None
                        time.sleep(0.01)
                try:
                    data = b''
                    written = 0
                    try:
                        info = os.fstat(target.fileno())
                        self._assert_current_file(destination, directory, name, info)
                        data = (heading if info.st_size == 0 else b'') + row
                        if data:
                            written = os.write(target.fileno(), data)
                            if written != len(data):
                                raise WorkspacePathError('Project log append was incomplete.')
                        self._assert_current_file(destination, directory, name, info)
                        os.fsync(target.fileno())
                        self._assert_current_file(destination, directory, name, info)
                    except BaseException as error:
                        if created:
                            # Remove only a provably owned new log. Preserve an
                            # existing log or any concurrent/uncertain bytes.
                            try:
                                current = os.fstat(target.fileno())
                                if (current.st_nlink == 1 and current.st_size == written
                                        and self._same_file(directory, name, info)
                                        and os.pread(target.fileno(), written, 0) == data[:written]):
                                    os.unlink(name, dir_fd=directory)
                            except OSError:
                                pass
                        if isinstance(error, (OSError, ValueError)):
                            raise WorkspacePersistenceError('Project log append was not confirmed; reconcile its contents before retrying.') from error
                        raise
                finally:
                    fcntl.flock(target.fileno(), fcntl.LOCK_UN)
        return self.path / self.relative(destination)
