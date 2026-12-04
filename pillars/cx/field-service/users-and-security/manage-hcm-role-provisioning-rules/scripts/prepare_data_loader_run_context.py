#!/usr/bin/env python3
"""Create the Field Service task-owned Data Loader Run Book context."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import secrets
import stat
from typing import Any


TASK_PATH = Path(
    "artifacts/pillars/cx/field-service/users-and-security/"
    "manage-hcm-role-provisioning-rules/current/data-loader-run-context.properties"
)
RUNBOOK_RESPONSE_PATH = Path("state/runbook/current/create-runbook-response.json")


def positive_worker_journey_id(value: Any) -> str:
    """Return a valid Fusion WorkerJourneyId without exposing it in output."""

    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError("Run Book response has no valid workerJourneyId.")
    normalized = str(value).strip()
    if not normalized.isascii() or not normalized.isdecimal() or int(normalized) < 1:
        raise ValueError("Run Book response has no valid workerJourneyId.")
    return normalized


@contextmanager
def _context_directory(project_root: Path, destination: Path, *, create: bool = False):
    """Open this task's selected project path without following descendants."""
    root, destination = project_root.absolute(), destination.absolute()
    if '..' in destination.parts or not destination.is_relative_to(root):
        raise ValueError('Run context paths must remain inside the selected project.')
    parts = destination.relative_to(root).parts
    if not parts:
        raise ValueError('Run context paths must identify a file.')
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts[:-1]:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor, parts[-1]
    finally:
        os.close(descriptor)


def _read_context_file(directory: int, name: str, *, limit: int) -> bytes:
    descriptor = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
    with os.fdopen(descriptor, 'rb') as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise ValueError('Run context input must be a bounded regular single-link file.')
        data = source.read(limit + 1)
        if len(data) > limit:
            raise ValueError('Run context input exceeds its size limit.')
        return data


def read_worker_journey_id(response_path: Path, *, project_root: Path | None = None) -> str:
    """Read the sole Run Book identifier required by Data Loader."""

    try:
        with _context_directory(project_root or response_path.parent, response_path) as (directory, name):
            response = json.loads(_read_context_file(directory, name, limit=1024 * 1024))
    except (OSError, ValueError) as error:
        raise ValueError("Run Book response artifact is unavailable or invalid.") from error
    if not isinstance(response, dict):
        raise ValueError("Run Book response artifact must be a JSON object.")
    return positive_worker_journey_id(response.get("workerJourneyId"))


def write_run_context(output_path: Path, worker_journey_id: str, *, project_root: Path) -> None:
    """Atomically write a minimal, project-owned runID context."""

    data = f'runID={positive_worker_journey_id(worker_journey_id)}\n'.encode('ascii')
    with _context_directory(project_root, output_path, create=True) as (directory, name):
        temporary = '.run-context-' + secrets.token_hex(16)
        published = False
        staged = None
        try:
            descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=directory)
            with os.fdopen(descriptor, 'wb') as target:
                target.write(data)
                target.flush()
                os.fsync(target.fileno())
                staged = os.fstat(target.fileno())
            try:
                os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                published = True
            except FileExistsError:
                if _read_context_file(directory, name, limit=len(data)) != data:
                    raise FileExistsError('Run context already exists with different content.') from None
            os.unlink(temporary, dir_fd=directory)
            with _context_directory(project_root, output_path) as (current, visible_name):
                opened, visible = os.fstat(directory), os.fstat(current)
                if ((opened.st_dev, opened.st_ino) != (visible.st_dev, visible.st_ino)
                        or _read_context_file(current, visible_name, limit=len(data)) != data):
                    raise ValueError('Run context directory changed during publication.')
        except BaseException:
            if published:
                try:
                    visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if (visible.st_dev, visible.st_ino) == (staged.st_dev, staged.st_ino):
                        os.unlink(name, dir_fd=directory)
                except FileNotFoundError:
                    pass
            raise
        finally:
            try:
                os.unlink(temporary, dir_fd=directory)
            except FileNotFoundError:
                pass


def _project_path(path: Path, root: Path, alias: Path, message: str) -> Path:
    path = path.absolute()
    try:
        relative = path.relative_to(alias) if path.is_relative_to(alias) else path.relative_to(root)
        if '..' in relative.parts:
            raise ValueError('Project traversal is not allowed.')
    except ValueError as error:
        raise ValueError(message) from error
    return root / relative


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Prepare the task-owned Data Loader Run Book context."
    )
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--runbook-response", type=Path)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        project_root = args.project_root.resolve(strict=True)
    except OSError as error:
        raise ValueError("Project root must be an existing directory.") from error
    if not project_root.is_dir():
        raise ValueError("Project root must be an existing directory.")
    alias = args.project_root.absolute()
    response_path = _project_path(
        args.runbook_response if args.runbook_response is not None else project_root / RUNBOOK_RESPONSE_PATH,
        project_root, alias, 'Run Book response must remain inside the project.',
    )
    output_path = _project_path(
        args.output if args.output is not None else project_root / TASK_PATH,
        project_root, alias, 'Data Loader run context must remain inside the project.',
    )
    write_run_context(output_path, read_worker_journey_id(response_path, project_root=project_root),
                      project_root=project_root)
    print(json.dumps({"prepared": True, "run_context": str(output_path)}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        print(json.dumps({"prepared": False, "error": str(error)}))
        raise SystemExit(2)
