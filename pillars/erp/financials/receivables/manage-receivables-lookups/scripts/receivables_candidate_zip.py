"""Prepare Receivables FSM candidates from a project export and reviewed design."""

from contextlib import contextmanager
import os
from pathlib import Path
import runpy
import secrets
import stat


REPO = Path(__file__).resolve().parents[6]
ARTIFACT_PREFLIGHT = REPO / "core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py"


@contextmanager
def _directory(path):
    """Open an absolute directory component by component without following links."""
    if os.open not in os.supports_dir_fd or not all(
        hasattr(os, flag) for flag in ("O_DIRECTORY", "O_NOFOLLOW")
    ):
        raise ValueError("Candidate preparation requires no-follow directory descriptors")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor, flags)
    try:
        for component in path.parts[1:]:
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def _source_file(source, project, areas):
    source = Path(source)
    if ".." in source.parts:
        raise ValueError("Candidate input paths must omit parent traversal")
    source = Path(os.path.abspath(source))
    if not any(project / area in source.parents for area in areas):
        raise ValueError("Candidate input must be inside its designated project area")
    with _directory(source.parent) as parent:
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        descriptor = os.open(source.name, flags, dir_fd=parent)
        with os.fdopen(descriptor, "rb") as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Candidate input must be a regular project file with one link")
            yield handle


@contextmanager
def candidate_files(template, design, destination, project_root):
    """Yield target-template, design, and staged ZIP streams for one candidate."""
    if Path(destination).suffix.lower() != ".zip":
        raise ValueError("Select a new ZIP destination")
    if not {os.link, os.unlink} <= os.supports_dir_fd or os.link not in os.supports_follow_symlinks:
        raise ValueError("Candidate publication requires no-follow directory descriptors and exclusive linking")

    validate_destination = runpy.run_path(str(ARTIFACT_PREFLIGHT))["validate_artifact_path"]
    destination = validate_destination(destination, project_root)
    project = Path(os.path.abspath(project_root))

    with _directory(destination.parent) as parent:
        with _source_file(template, project, ("exports",)) as target_template, _source_file(
            design, project, ("artifacts", "blueprints")
        ) as reviewed_design:
            name = f".receivables-candidate-{secrets.token_hex(16)}.tmp"
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
            descriptor = os.open(name, flags, 0o600, dir_fd=parent)
            try:
                with os.fdopen(descriptor, "wb") as output:
                    yield target_template, reviewed_design, output
                    output.flush()
                    os.fsync(output.fileno())
                validate_destination(destination, project_root)
                with _directory(destination.parent) as current:
                    if not os.path.samestat(os.fstat(parent), os.fstat(current)):
                        raise ValueError("Output folder changed during candidate preparation")
                    os.link(name, destination.name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
            finally:
                os.unlink(name, dir_fd=parent)
