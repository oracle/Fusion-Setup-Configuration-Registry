"""Local artifact guards shared by offline Absence evidence and DAT adapters.

These are the existing Absence adapter's path and exclusive-write checks.
Keeping them separate lets evidence-only resolvers use them without importing
Data Loader, authentication, or source-generation providers.
"""

from __future__ import annotations

import os
from pathlib import Path
import sys


class SourceContractError(ValueError):
    """The supplied local contract or artifact cannot be used safely."""


def checked_local_path(path: Path | str, *, must_exist: bool = True, directory: bool = False) -> Path:
    """Check a caller-selected local path without following user-controlled aliases.

    The routed caller still selects the approved project workspace. This check
    does not grant access to an unrelated path. macOS's fixed system aliases
    are normalized before checking user-controlled components.
    """
    selected = Path(path).expanduser()
    if ".." in selected.parts:
        raise SourceContractError("Local artifact paths must not contain parent traversal.")
    selected = Path(os.path.abspath(selected))
    if sys.platform == "darwin":
        for alias, target in ((Path("/var"), Path("/private/var")),
                              (Path("/tmp"), Path("/private/tmp"))):
            if selected.is_relative_to(alias) and alias.is_symlink() and alias.resolve() == target:
                selected = target / selected.relative_to(alias)
                break
    for component in (selected, *selected.parents):
        junction = getattr(component, "is_junction", None)
        if component.is_symlink() or (junction is not None and junction()):
            raise SourceContractError("Local artifact paths must not contain symlinks or junctions.")
        if os.name == "nt" and component.exists():
            if getattr(component.lstat(), "st_file_attributes", 0) & 0x400:
                raise SourceContractError("Local artifact paths must not contain reparse redirects.")
    if must_exist:
        if not (selected.is_dir() if directory else selected.is_file()):
            raise SourceContractError("Selected local artifact has a missing or unsupported file type.")
    elif selected.exists() and not (selected.is_dir() if directory else selected.is_file()):
        raise SourceContractError("Selected local artifact has an unsupported file type.")
    return selected


def write_new_artifact(path: Path | str, content: bytes) -> None:
    """Create a private, exclusive artifact at the caller's checked destination.

    The selected workspace must be controlled by the user: portable path checks
    do not protect against concurrent replacement of ancestor directories.
    """
    selected = checked_local_path(path, must_exist=False)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(selected, flags, 0o600)
    with os.fdopen(descriptor, "wb") as output:
        output.write(content)
        output.flush()
        os.fsync(output.fileno())
