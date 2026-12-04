"""Validate and publish policy artifacts inside an initialized FSCR project.

Validation is pure preflight. Publishers pin no-follow directory handles and
atomically publish private complete files without overwrite. No Fusion calls
or artifact-index changes occur here.
"""
import argparse
import ctypes
import errno
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import secrets
import sys

TASK_MODULE_SUFFIX = ('pillars', 'erp', 'financials', 'expenses',
    'manage-policies-by-expense-category', 'scripts', 'project_artifact_paths.py')


def _repository_root(module_path):
    """Recognize this task's exact repository layout, never a nearby ancestor.

    A flat materialized test/read-only module may be imported at any depth.
    Such a copy cannot authorize default writes or discover a root from cwd.
    """
    source = Path(module_path).resolve()
    if tuple(source.parts[-len(TASK_MODULE_SUFFIX):]) != TASK_MODULE_SUFFIX:
        return None
    return source.parents[len(TASK_MODULE_SUFFIX)-1]


REPOSITORY_ROOT = _repository_root(__file__)
INITIALIZED_STATUSES = frozenset({'initialized', 'in_progress', 'blocked', 'ready_for_review'})
SAFE_IO = (all(hasattr(os, key) for key in ('O_DIRECTORY', 'O_NOFOLLOW'))
           and all(fn in os.supports_dir_fd for fn in (os.open, os.mkdir, os.link, os.stat, os.unlink, os.rmdir)))


class ArtifactPathError(ValueError):
    pass


class ArtifactPersistenceError(OSError):
    pass


def _absolute(value):
    if value is None or not str(value).strip() or '..' in Path(value).parts:
        raise ArtifactPathError('Explicit project and artifact paths without traversal are required')
    return Path(os.path.abspath(value))


def _reject_symlinks(path):
    for item in (*reversed(path.parents), path):
        if item.is_symlink():
            raise ArtifactPathError('Artifact paths must not contain symlinks')
        if item.exists() and item != path and not item.is_dir():
            raise ArtifactPathError('Artifact path ancestor is not a directory')


def validate_artifact_path(destination, project_root, *, repository_root=REPOSITORY_ROOT, new=True):
    """Require a new descendant of project/<id>/artifacts, before any writes.

    repository_root is a code-level injection point for isolated task unit tests;
    production callers/CLI always use this module's repository root.
    """
    if repository_root is None:
        raise ArtifactPathError('Artifact writes require this task\'s exact FSCR repository layout; a flat materialized copy has no repository write authority')
    project, output = _absolute(project_root), _absolute(destination)
    repository = _absolute(repository_root)
    if project.parent != repository/'project' or project.name.startswith('_'):
        raise ArtifactPathError('Project root must identify an initialized project/<project_id> workspace')
    _reject_symlinks(project)
    if not project.is_dir():
        raise ArtifactPathError('Project workspace does not exist')
    state_path = project/'state/project-state.json'
    _reject_symlinks(state_path)
    try:
        if state_path.stat().st_size > 1024*1024:
            raise ArtifactPathError('Project state is too large')
        state = json.loads(state_path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ArtifactPathError('Initialized project state is required') from error
    if not isinstance(state, dict) or state.get('status') not in INITIALIZED_STATUSES:
        raise ArtifactPathError('Initialized project state is required')
    artifacts = project/'artifacts'
    if artifacts not in output.parents and not (not new and output == artifacts):
        raise ArtifactPathError('Output must be inside the selected project artifacts directory')
    _reject_symlinks(output)
    if new and output.exists():
        raise ArtifactPathError('Output path already exists')
    return output


@contextmanager
def artifact_directory(destination, project_root):
    """Pin every ancestor; never reopen a validated output pathname."""
    path = validate_artifact_path(destination, project_root, new=False)
    if not SAFE_IO:
        raise OSError('Safe directory-relative policy publication is unavailable')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        fd = os.open(path.anchor, flags)
        stack.callback(os.close, fd)
        for part in path.parts[1:]:
            try:
                os.mkdir(part, mode=0o700, dir_fd=fd)
            except FileExistsError:
                pass
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def publish_bytes(directory, name, content):
    """Publish complete bytes to a new filename."""
    if Path(name).name != name or name in ('', '.', '..'):
        raise ArtifactPathError('A single artifact filename is required')
    temporary = '.policy-' + secrets.token_hex(16) + '.tmp'
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
    try:
        stream = os.fdopen(fd, 'wb')
        fd = None
        with stream:
            if stream.write(content) != len(content):
                raise OSError('Incomplete policy artifact write')
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
    finally:
        if fd is not None:
            os.close(fd)
        os.unlink(temporary, dir_fd=directory)


def rename_bundle(staging, parent, destination):
    """Atomically move the complete bundle into a previously unused name."""
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == 'darwin':
        rename, flags = getattr(libc, 'renameatx_np', None), 4  # RENAME_EXCL
    elif sys.platform.startswith('linux'):
        rename, flags = getattr(libc, 'renameat2', None), 1  # RENAME_NOREPLACE
    else:
        rename = None
    if rename is None:
        raise OSError(errno.ENOTSUP, 'Exclusive directory publication is unavailable')
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(staging, b'bundle', parent, os.fsencode(destination), flags) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def publish_artifacts(destination, project_root, files):
    """Prepare a private bundle and publish the complete directory once."""
    destination = validate_artifact_path(destination, project_root)
    try:
        with artifact_directory(destination.parent, project_root) as parent:
            stage_name = '.policy-bundle-' + secrets.token_hex(16)
            os.mkdir(stage_name, mode=0o700, dir_fd=parent)
            try:
                flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                staging = os.open(stage_name, flags, dir_fd=parent)
                try:
                    os.mkdir('bundle', mode=0o700, dir_fd=staging)
                    try:
                        bundle = os.open('bundle', flags, dir_fd=staging)
                        try:
                            for name, content in files.items():
                                publish_bytes(bundle, name, content)
                            rename_bundle(staging, parent, destination.name)
                        finally:
                            os.close(bundle)
                    finally:
                        # Only reopen the private source name. After rename it
                        # disappears, even if interrupted after the syscall.
                        try:
                            remaining = os.open('bundle', flags, dir_fd=staging)
                        except FileNotFoundError:
                            pass
                        else:
                            try:
                                for name in os.listdir(remaining):
                                    os.unlink(name, dir_fd=remaining)
                            finally:
                                os.close(remaining)
                            os.rmdir('bundle', dir_fd=staging)
                finally:
                    os.close(staging)
            finally:
                os.rmdir(stage_name, dir_fd=parent)
    except OSError as error:
        raise ArtifactPersistenceError('Policy artifacts could not be safely persisted; use a new directory on a filesystem that supports exclusive rename') from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        destination = validate_artifact_path(args.output, args.project_root)
        print(json.dumps({'status':'validated_artifact_destination','output':str(destination),'writes':0}))
        return 0
    except (ArtifactPathError, OSError):
        print(json.dumps({'status':'blocked','failure_class':'input_validation',
            'message':'Select a new nonsymlinked artifact destination in an initialized project workspace'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
