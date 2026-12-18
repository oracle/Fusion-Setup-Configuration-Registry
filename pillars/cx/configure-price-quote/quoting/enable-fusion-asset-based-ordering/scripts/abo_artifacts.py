"""Shared persistence boundary for ABO checkpoints and explicitly selected outputs.

This factors the coordinator's existing no-follow writer so all task outputs use
its directory/link protections. Project callers must supply their selected root.
An optional CLI output explicitly selects one file and permits replacing only
that regular, single-link file. No path is resolved through user-supplied links.
"""
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
import os
import stat
import uuid


class ArtifactPersistenceError(RuntimeError):
    """Unsafe or unavailable local artifact destination."""


@contextmanager
def artifact_directory(project_root: Path, directory: Path, *, create: bool = False) -> Iterator[int]:
    """Pin a directory inside one existing project, refusing redirected components.

    Walk from the filesystem anchor with O_NOFOLLOW, not a resolved user path.
    Only descendants of the existing project may be created. All writes use
    the returned descriptor so replacing a pathname cannot redirect them.
    """
    root, destination = Path(project_root).absolute(), Path(directory).absolute()
    if ".." in root.parts or ".." in destination.parts:
        raise ArtifactPersistenceError("Unsafe project artifact path: parent traversal is not allowed.")
    try:
        relative = destination.relative_to(root)
    except ValueError as exc:
        raise ArtifactPersistenceError("Artifact path must remain inside the selected project.") from exc
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
        raise ArtifactPersistenceError("Safe project persistence requires POSIX no-follow directory operations.")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = None
    try:
        descriptor = os.open(root.anchor, flags)
        for part, may_create in [(part, False) for part in root.parts[1:]] + [
            (part, create) for part in relative.parts
        ]:
            if may_create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
    except OSError as exc:
        if descriptor is not None:
            os.close(descriptor)
        raise ArtifactPersistenceError(
            "Unsafe or unavailable project artifact directory; symbolic links are not allowed. "
            "Stop and reconcile the existing workspace; do not recreate or retry the workflow."
        ) from exc
    try:
        yield descriptor
    finally:
        os.close(descriptor)


def verify_artifact_directory(project_root: Path, directory: Path, descriptor: int) -> None:
    """Detect a renamed/replaced parent before publishing or entering a lock."""
    with artifact_directory(project_root, directory) as current:
        expected, actual = os.fstat(descriptor), os.fstat(current)
        if (expected.st_dev, expected.st_ino) != (actual.st_dev, actual.st_ino):
            raise ArtifactPersistenceError("Project artifact directory changed; stop and reconcile without retrying.")


def regular_artifact_file(descriptor: int, name: str) -> os.stat_result | None:
    try:
        entry = os.stat(name, dir_fd=descriptor, follow_symlinks=False)
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(entry.st_mode) or entry.st_nlink != 1:
        raise ArtifactPersistenceError("Project artifact must be a regular file without symbolic or hard links.")
    return entry


def persist_text(path: Path, rendered: str, *, project_root: Path, exclusive: bool) -> bool:
    """Publish a complete ABO artifact through a pinned parent directory."""
    with artifact_directory(project_root, path.parent, create=True) as directory:
        existing = regular_artifact_file(directory, path.name)
        if exclusive and existing is not None:
            verify_artifact_directory(project_root, path.parent, directory)
            return False
        temporary = f".{path.name}.{uuid.uuid4().hex}.tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=directory)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(rendered)
                handle.flush()
                os.fsync(handle.fileno())
            verify_artifact_directory(project_root, path.parent, directory)
            regular_artifact_file(directory, path.name)
            if exclusive:
                try:
                    os.link(temporary, path.name, src_dir_fd=directory,
                            dst_dir_fd=directory, follow_symlinks=False)
                except FileExistsError:
                    regular_artifact_file(directory, path.name)
                    return False
            else:
                # Replaces the entry itself, never follows a raced-in symlink.
                os.replace(temporary, path.name, src_dir_fd=directory, dst_dir_fd=directory)
        finally:
            try:
                os.unlink(temporary, dir_fd=directory)
            except FileNotFoundError:
                pass
        os.fsync(directory)
        verify_artifact_directory(project_root, path.parent, directory)
    return True


def _output_scope(path_value: str | Path) -> tuple[Path, Path]:
    path = Path(path_value).absolute()
    if ".." in path.parts:
        raise ArtifactPersistenceError("Output paths must not contain parent traversal.")
    root = path.parent
    while not os.path.lexists(root):
        root = root.parent
    return path, root


def validate_output(path_value: str | Path | None) -> None:
    """Check an explicitly selected CLI output before external work; do not create it."""
    if path_value is None:
        return
    path, root = _output_scope(path_value)
    with artifact_directory(root, root) as directory:
        # Check the leaf when its parent already exists. The actual writer checks
        # every component again and pins descriptors against subsequent races.
        if path.parent == root:
            regular_artifact_file(directory, path.name)


def write_output(path_value: str | Path, rendered: str) -> None:
    """Atomically replace an explicitly selected regular output, refusing links."""
    path, root = _output_scope(path_value)
    persist_text(path, rendered, project_root=root, exclusive=False)
