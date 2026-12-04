"""Bank Charges artifact publication; no authentication or Fusion requests."""
from contextlib import contextmanager
from contextvars import ContextVar
import ctypes
import os
from pathlib import Path
import stat
import sys
import uuid


class ArtifactError(ValueError):
    pass


class ArtifactExistsError(FileExistsError, ArtifactError):
    pass


_ROOT = ContextVar('bank_charges_project_root', default=None)


def absolute(path):
    path = Path(path)
    if '..' in path.parts:
        raise ArtifactError('Parent traversal is not allowed in artifact paths.')
    path = path.absolute()
    # macOS exposes these OS-owned aliases. Do not resolve user-controlled links.
    if sys.platform == 'darwin' and path.parts[1:2] in [('var',), ('tmp',)]:
        path = Path('/private').joinpath(*path.parts[1:])
    return path


@contextmanager
def artifact_scope(project_root):
    """Select the caller's project root for this operation, without global leakage."""
    if project_root is None:
        yield
        return
    root = absolute(project_root)
    with directory(root):
        token = _ROOT.set(root)
        try:
            yield
        finally:
            _ROOT.reset(token)


def root():
    selected = _ROOT.get()
    if selected is None:
        raise ArtifactError('Select --project-root before writing artifacts.')
    return selected


@contextmanager
def directory(path, *, create=False):
    """Walk from / using directory descriptors; never follow a linked component."""
    if (os.name != 'posix' or not hasattr(os, 'O_NOFOLLOW')
            or not all(fn in os.supports_dir_fd for fn in (os.open, os.mkdir, os.link, os.unlink))):
        raise ArtifactError('Safe artifact writes require POSIX directory-descriptor support.')
    path = absolute(path)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor, flags)
    try:
        for component in path.parts[1:]:
            if create:
                try:
                    os.mkdir(component, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor
    finally:
        os.close(descriptor)


def output_path(path):
    result = absolute(path)
    if result == root() or not result.is_relative_to(root()):
        raise ArtifactError('Artifact output must be inside the selected project root.')
    return result


def validate_output(path):
    path = output_path(path)
    # Validate existing ancestors without creating directories during preflight.
    ancestor = path.parent
    while not ancestor.exists() and not ancestor.is_symlink():
        ancestor = ancestor.parent
    with directory(ancestor):
        pass
    if path.exists() or path.is_symlink():
        raise ArtifactExistsError('Refusing to overwrite existing output: ' + str(path))
    return path


def _publish_open_file(stream, parent, name):
    """Create a complete destination from the held descriptor, never a stage name.

    macOS fclonefileat and Linux procfs linkat both refuse an existing target.
    Unsupported kernels/filesystems fail closed; no pathname-copy fallback.
    """
    if sys.platform == 'darwin':
        libc = ctypes.CDLL(None, use_errno=True)
        try:
            clone = libc.fclonefileat
        except AttributeError as exc:
            raise ArtifactError('Descriptor-based file cloning is unavailable.') from exc
        clone.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32)
        clone.restype = ctypes.c_int
        # CLONE_NOOWNERCOPY: retain current-user ownership, not source ownership.
        if clone(stream.fileno(), parent, os.fsencode(name), 0x0002) != 0:
            error = ctypes.get_errno()
            raise OSError(error, os.strerror(error), name)
    elif sys.platform.startswith('linux'):
        os.link('/proc/self/fd/' + str(stream.fileno()), name,
                dst_dir_fd=parent, follow_symlinks=True)
    else:
        raise ArtifactError('Safe artifact publication requires macOS file cloning or Linux procfs.')


@contextmanager
def staged_output(path):
    """Publish complete bytes atomically, relative to the pinned parent descriptor.

    The temporary file stays in an owner-only directory in the selected project.
    The source name is protected from actors with access only to the output
    directory. Publication uses the open descriptor even if the name changes
    after validation. Failed operations retain their private staging directory.
    """
    path = validate_output(path)
    with directory(path.parent, create=True) as parent:
        staging_name = '.bank-charges-' + uuid.uuid4().hex + '.staging'
        os.mkdir(staging_name, mode=0o700, dir_fd=parent)
        staging = os.open(staging_name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                          dir_fd=parent)
        try:
            directory_identity = os.fstat(staging)
            if directory_identity.st_uid != os.geteuid() or stat.S_IMODE(directory_identity.st_mode) != 0o700:
                raise ArtifactError('Staging directory must be owned by this user with mode 0700.')
            temporary = 'payload.partial'
            fd = os.open(temporary, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=staging)
            with os.fdopen(fd, 'w+b') as stream:
                yield stream
                stream.flush()
                os.fsync(stream.fileno())
                # Detect interference before publication; the final operation
                # uses the held descriptor so a later name swap cannot win.
                current_directory = os.fstat(staging)
                if (current_directory.st_uid != os.geteuid()
                        or stat.S_IMODE(current_directory.st_mode) != 0o700):
                    raise ArtifactError('Staging directory permissions changed.')
                held = os.fstat(stream.fileno())
                named = os.stat(temporary, dir_fd=staging, follow_symlinks=False)
                if (not stat.S_ISREG(named.st_mode) or named.st_uid != os.geteuid()
                        or stat.S_IMODE(named.st_mode) != 0o600 or named.st_nlink != 1
                        or (named.st_dev, named.st_ino) != (held.st_dev, held.st_ino)):
                    raise ArtifactError('Staged artifact was replaced or its permissions changed.')
                _publish_open_file(stream, parent, path.name)
                # Leave an unexpectedly replaced entry untouched during cleanup.
                try:
                    remaining = os.stat(temporary, dir_fd=staging, follow_symlinks=False)
                except FileNotFoundError:
                    return
                if (remaining.st_dev, remaining.st_ino) != (held.st_dev, held.st_ino):
                    return
                os.unlink(temporary, dir_fd=staging)
            # Do not remove an entry replaced by another writer in the parent.
            named_directory = os.stat(staging_name, dir_fd=parent, follow_symlinks=False)
            if (named_directory.st_dev, named_directory.st_ino) == (directory_identity.st_dev, directory_identity.st_ino):
                os.rmdir(staging_name, dir_fd=parent)
        finally:
            os.close(staging)


def write_bytes(path, data):
    with staged_output(path) as stream:
        stream.write(data)
