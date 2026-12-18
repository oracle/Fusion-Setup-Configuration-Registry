"""Check submission-policy artifact and export paths before any file I/O."""

import json
from pathlib import Path
import re


REPOSITORY = Path(__file__).resolve().parents[6]
ACTIVE_STATUSES = {"initialized", "in_progress", "blocked", "ready_for_review"}


def project_path(value, root, kind, *, existing=False):
    path = Path(value).absolute()
    base = root / kind
    if ".." in path.parts or base not in path.parents:
        raise ValueError(f"Use a path under the active project's {kind} folder.")
    if any(part.is_symlink() for part in (path, *path.parents)) or path.resolve() != path:
        raise ValueError("Project paths must be canonical and free of symbolic links.")
    if any(part.exists() and not part.is_dir() for part in path.parents):
        raise ValueError("Project path ancestors must be directories.")
    if existing and not path.is_file():
        raise ValueError(f"The selected project {kind} file must exist.")
    if not existing and path.exists():
        raise ValueError("Choose a new project artifact path.")
    return path


def active_project(project_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", project_id):
        raise ValueError("Select one initialized project ID.")
    root = REPOSITORY / "project" / project_id
    state_path = project_path(root / "state/project-state.json", root, "state", existing=True)
    if state_path.stat().st_size > 1024 * 1024:
        raise ValueError("Project state is too large.")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if (not isinstance(state, dict) or state.get("project_id") != project_id
            or state.get("status") not in ACTIVE_STATUSES):
        raise ValueError("Select an initialized project with an active authoring lifecycle.")
    return root
