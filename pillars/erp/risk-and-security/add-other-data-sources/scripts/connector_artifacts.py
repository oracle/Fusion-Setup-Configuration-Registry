"""Contain connector approval artifacts within the selected project workspace."""

from __future__ import annotations

import json
import os
import stat
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from connector_artifacts_windows import WindowsArtifactDirectory, windows_artifact_directory


def _is_link(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & 0x400  # Windows reparse point
    )


def artifact_path(project_root: str | Path, path: str | Path) -> Path:
    root = Path(project_root).resolve(strict=True)
    candidate = Path(path).absolute()
    if ".." in candidate.parts or not candidate.is_relative_to(root):
        raise ValueError("artifact path must remain inside the selected project workspace")
    current = root
    for part in candidate.relative_to(root).parts:
        current /= part
        if _is_link(current):
            raise ValueError("artifact path must not contain a symlink or reparse point")
    # Native Windows operations below walk each component without following
    # reparses. A second path-based resolve can fail or change namespace spelling
    # for an existing long path, even though the handle traversal accepts it.
    if os.name != "nt" and not candidate.resolve().is_relative_to(root):
        raise ValueError("artifact path resolves outside the selected project workspace")
    return candidate


@contextmanager
def artifact_directory(project_root: str | Path, path: Path,
                       *, create: bool = False) -> Iterator[int | WindowsArtifactDirectory]:
    """Retain validated directory handles until every write has finished."""
    directory = artifact_path(project_root, path)
    root = Path(project_root).resolve(strict=True)
    if os.name == "nt":
        with windows_artifact_directory(root, directory, create=create) as handle:
            yield handle
        return
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, flags)
    try:
        for part in directory.relative_to(root).parts:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def _write_new_text(directory_fd: int | WindowsArtifactDirectory, name: str, contents: str) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if isinstance(directory_fd, WindowsArtifactDirectory):
        directory_fd.write_new_text(name, contents)
        return
    fd = os.open(name, flags | os.O_NOFOLLOW, 0o600, dir_fd=directory_fd)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(contents)
        handle.flush()
        os.fsync(handle.fileno())


def write_new_text(path: Path, contents: str, project_root: str | Path) -> None:
    destination = artifact_path(project_root, path)
    with artifact_directory(project_root, destination.parent) as fd:
        _write_new_text(fd, destination.name, contents)


def read_artifact_text(path: Path, project_root: str | Path) -> str:
    source = artifact_path(project_root, path)
    with artifact_directory(project_root, source.parent) as directory:
        if isinstance(directory, WindowsArtifactDirectory):
            return directory.read_text(source.name)
        descriptor = os.open(source.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                             dir_fd=directory)
        with os.fdopen(descriptor, "r", encoding="utf-8") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                raise ValueError("approval artifact must be a regular file")
            return handle.read()


def artifact_client_path(path: Path, project_root: str | Path) -> str:
    """Use extended Windows spelling only at the client's file-I/O boundary.

    Approval envelopes, hashes and displayed artifact paths keep their original
    spelling. The subprocess reads the same payload bytes written above.
    """
    candidate = artifact_path(project_root, path)
    if os.name == "nt":
        if (len(candidate.drive) != 2 or candidate.drive[1] != ":"
                or not candidate.drive[0].isascii() or not candidate.drive[0].isalpha()):
            raise ValueError("Windows artifact client paths require a local drive")
        return "\\\\?\\" + str(candidate)
    return str(candidate)


def new_preview_directory(current: Path, project_root: str | Path) -> Path:
    pointer = artifact_path(project_root, current / "latest-approval.json")
    if pointer.exists() and not pointer.is_file():
        raise ValueError("current approval pointer must be a regular file")
    versions = artifact_path(project_root, current / "approvals")
    with artifact_directory(project_root, versions, create=True) as fd:
        name = "preview-" + uuid.uuid4().hex
        if isinstance(fd, WindowsArtifactDirectory):
            fd.mkdir(name)
        else:
            os.mkdir(name, mode=0o700, dir_fd=fd)
    return versions / name


def publish_current_pointer(current: Path, value: dict,
                            project_root: str | Path) -> Path:
    pointer = artifact_path(project_root, current / "latest-approval.json")
    with artifact_directory(project_root, current) as fd:
        if isinstance(fd, WindowsArtifactDirectory):
            fd.publish_pointer(pointer.name, json.dumps(value, ensure_ascii=False, indent=2) + "\n")
            return pointer
        try:
            existing = os.stat(pointer.name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            if (not stat.S_ISREG(existing.st_mode)
                    or getattr(existing, "st_file_attributes", 0) & 0x400):
                raise ValueError("current approval pointer must be a regular file")
        temporary = ".latest-approval-" + uuid.uuid4().hex
        created = False
        try:
            _write_new_text(fd, temporary, json.dumps(value, ensure_ascii=False, indent=2) + "\n")
            created = True
            # Replaces the directory entry itself; never follows its target.
            os.replace(temporary, pointer.name, src_dir_fd=fd, dst_dir_fd=fd)
        finally:
            if created:
                try:
                    os.unlink(temporary, dir_fd=fd)
                except FileNotFoundError:
                    pass
    return pointer
