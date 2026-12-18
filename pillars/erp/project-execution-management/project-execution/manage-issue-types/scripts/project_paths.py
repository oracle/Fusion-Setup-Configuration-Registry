"""Resolve local Manage Issue Types artifacts inside the selected project."""


class ProjectPathError(ValueError):
    def __init__(self, field, message):
        super().__init__(message)
        self.field = field


def resolve_project_root(path):
    try:
        root = path.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ProjectPathError("project_root", "Use the active project's existing directory.") from None
    if not root.is_dir() or root == root.parent:
        raise ProjectPathError("project_root", "Use the active project's existing directory.")
    return root


def project_archive(root, path, field, *, output=False):
    """Return the canonical path of a contained input or a new output."""
    try:
        if output:
            parent = path.parent.resolve(strict=True)
            candidate = parent / path.name
        else:
            candidate = path.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ProjectPathError(field, "Use a valid ZIP path inside the active project.") from None

    if candidate == root or not candidate.is_relative_to(root):
        raise ProjectPathError(field, "Use a ZIP path inside the active project.")
    if output:
        if path.name in {"", ".."} or not parent.is_dir() or candidate.is_symlink() or candidate.exists():
            raise ProjectPathError(field, "Choose a new ZIP path in an existing project directory.")
    elif not candidate.is_file():
        raise ProjectPathError(field, "Select an existing ZIP file inside the active project.")
    return candidate
