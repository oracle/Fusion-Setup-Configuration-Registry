"""Path policy for offline Transaction Tax package builders.

Input files must come from the active project workspace or the task's retained
test area. Outputs are limited to project artifact directories and the task's
test area. File creation uses directory descriptors, no-follow opens, and
exclusive publication so a path swap cannot redirect or overwrite an output.
"""

from __future__ import annotations

import os
import io
import secrets
import stat
from pathlib import Path, PurePosixPath
from typing import Iterable
import zipfile
from xml.etree import ElementTree


TASK_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = TASK_ROOT.parents[3]
PROJECT_ROOT = REPOSITORY_ROOT / "project"
PROJECT_ARTIFACT_DIRS = ("artifacts", "exports", "baselines", "decisions", "blueprints")
MAX_SETUP_BYTES = 32 * 1024 * 1024
TASK_TEST_ROOTS = {
    "transaction-tax": TASK_ROOT / "noship" / "tests" / "transaction-tax",
    "manage-taxes": TASK_ROOT / "noship" / "tests" / "manage-taxes",
    "manage-tax-jurisdictions": TASK_ROOT / "noship" / "tests" / "manage-tax-jurisdictions",
    "manage-tax-rates-and-tax-recovery-rates": TASK_ROOT / "noship" / "tests" / "manage-tax-rates-and-tax-recovery-rates",
    "manage-tax-formulas": TASK_ROOT / "noship" / "tests" / "manage-tax-formulas",
    "manage-tax-regimes": TASK_ROOT / "noship" / "tests" / "manage-tax-regimes",
    "manage-tax-statuses": TASK_ROOT / "noship" / "tests" / "manage-tax-statuses" / "runs",
}


def validate_setup_archive(content: bytes) -> None:
    """Inspect bounded CSV/XML members in memory; never extract or execute content."""
    if len(content) > MAX_SETUP_BYTES:
        raise ValueError("Setup ZIP exceeds the 32 MiB input limit")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        entries = archive.infolist()
        if len(entries) > 1000 or sum(entry.file_size for entry in entries) > MAX_SETUP_BYTES:
            raise ValueError("Setup ZIP exceeds member or expanded-size limits")
        names = [entry.filename.casefold() for entry in entries]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate setup ZIP members")
        for entry in entries:
            name = PurePosixPath(entry.filename)
            mode = entry.external_attr >> 16
            if (name.is_absolute() or '..' in name.parts or '\\' in entry.filename
                    or ':' in entry.filename or entry.flag_bits & 1
                    or stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError("Unsafe setup ZIP member")
            if entry.is_dir():
                continue
            if name.suffix.lower() != '.csv' and name.name != 'ASM_SETUP_CSV_METADATA.xml':
                raise ValueError("Setup ZIP may contain only CSV data and setup metadata XML")
            with archive.open(entry) as stream:
                raw = stream.read(MAX_SETUP_BYTES + 1)
            if len(raw) > MAX_SETUP_BYTES:
                raise ValueError("Setup ZIP member exceeds expanded-size limit")
            text = raw.decode('utf-8-sig')
            if '\x00' in text:
                raise ValueError("Setup members must be UTF-8 text, without embedded binary content")
            if name.suffix.lower() == '.xml':
                if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
                    raise ValueError("Setup metadata must not define XML entities or a DTD")
                try:
                    ElementTree.fromstring(text)
                except ElementTree.ParseError as exc:
                    raise ValueError("Invalid setup metadata XML") from exc


def require_single_workspace(paths: Iterable[Path | None], task: str) -> None:
    """Keep one candidate's files in the same selected project or task test area."""
    identities = set()
    for supplied in paths:
        if supplied is None or str(supplied) == '-':
            continue
        path = Path(supplied).expanduser().resolve(strict=False)
        if path.is_relative_to(PROJECT_ROOT):
            relative = path.relative_to(PROJECT_ROOT)
            if not relative.parts or relative.parts[0] == '_template':
                raise ValueError('Select one initialized project workspace')
            identities.add(('project', relative.parts[0]))
        elif path.is_relative_to(TASK_TEST_ROOTS[task].resolve()):
            identities.add(('test', task))
        else:
            raise ValueError('Candidate files must stay in the selected workspace')
    if len(identities) > 1:
        raise ValueError('Candidate files must not mix projects or runtime/test workspaces')


def _checked_root(path: Path) -> Path:
    """Validate every workspace-root component before canonicalization."""
    repository = REPOSITORY_ROOT.resolve(strict=True)
    lexical = Path(os.path.abspath(path))
    relative = lexical.relative_to(repository)
    current = repository
    for part in relative.parts:
        current /= part
        if stat.S_ISLNK(current.lstat().st_mode):
            raise ValueError("Approved workspace roots must not traverse symlinks.")
    return lexical


def approved_roots(task: str, *, for_output: bool) -> list[Path]:
    """Return existing canonical workspace roots for one Transaction Tax task."""
    if task not in TASK_TEST_ROOTS:
        raise ValueError(f"Unknown Transaction Tax task path policy: {task}")
    roots: list[Path] = []
    if PROJECT_ROOT.exists() or PROJECT_ROOT.is_symlink():
        _checked_root(PROJECT_ROOT)
    if for_output:
        if PROJECT_ROOT.is_dir():
            for project in PROJECT_ROOT.iterdir():
                if not project.is_dir() or project.name == "_template":
                    continue
                _checked_root(project)
                for folder in PROJECT_ARTIFACT_DIRS:
                    candidate = project / folder
                    if candidate.is_dir():
                        roots.append(_checked_root(candidate))
    else:
        if PROJECT_ROOT.is_dir():
            for project in PROJECT_ROOT.iterdir():
                if project.is_dir() and project.name != "_template":
                    roots.append(_checked_root(project))
    test_root = TASK_TEST_ROOTS[task]
    if test_root.is_dir():
        roots.append(_checked_root(test_root))
    repository = REPOSITORY_ROOT.resolve(strict=True)
    for root in roots:
        if not root.is_relative_to(repository):
            raise ValueError("Approved Transaction Tax workspace root resolves outside the repository.")
    return roots


def _target(path: Path, roots: Iterable[Path], *, label: str) -> tuple[Path, tuple[str, ...]]:
    supplied = Path(path).expanduser()
    if ".." in supplied.parts:
        raise ValueError(f"{label} path must not contain parent traversal components.")
    lexical = Path(os.path.abspath(supplied))
    for supplied_root in roots:
        root = _checked_root(Path(supplied_root))
        lexical_root = Path(os.path.abspath(supplied_root))
        try:
            relative = lexical.relative_to(lexical_root)
        except ValueError:
            continue
        if not relative.parts or any(part in ("", ".", "..") for part in relative.parts):
            raise ValueError(f"{label} path must name a file beneath an approved workspace root.")
        current = lexical_root
        for part in relative.parts:
            current = current / part
            try:
                mode = current.lstat().st_mode
            except FileNotFoundError:
                continue
            if stat.S_ISLNK(mode):
                raise ValueError(f"{label} path must not traverse symlinks.")
        resolved = lexical.resolve(strict=False)
        if not resolved.is_relative_to(root):
            raise ValueError(f"{label} path resolves outside its approved workspace root.")
        canonical_relative = resolved.relative_to(root)
        if not canonical_relative.parts:
            raise ValueError(f"{label} path must name a file beneath an approved workspace root.")
        return root, canonical_relative.parts
    raise ValueError(f"{label} path must be inside an approved project artifact or task test directory.")


def validate_input_file(path: Path, task: str, *, label: str) -> Path:
    """Resolve an existing regular input file under an approved read root."""
    roots = approved_roots(task, for_output=False)
    root, parts = _target(path, roots, label=label)
    result = root.joinpath(*parts)
    try:
        mode = result.lstat().st_mode
    except FileNotFoundError as exc:
        raise ValueError(f"{label} file does not exist.") from exc
    if not stat.S_ISREG(mode):
        raise ValueError(f"{label} must be a regular file, not a symlink or special file.")
    # Preserve the caller's lexical alias (for example macOS /var) so a later
    # read can independently repeat containment checks from that same path.
    return Path(os.path.abspath(Path(path).expanduser()))


def validate_output_path(path: Path, task: str, *, label: str) -> tuple[Path, tuple[str, ...]]:
    """Check an output path before work begins; its parent may not exist yet."""
    roots = approved_roots(task, for_output=True)
    return _target(path, roots, label=label)


def ensure_output_absent(path: Path, task: str, *, label: str) -> None:
    """Reject an existing leaf, including dangling symlinks, before building."""
    roots = approved_roots(task, for_output=True)
    root, parts = _target(path, roots, label=label)
    parent = root.joinpath(*parts[:-1])
    if not parent.exists():
        return
    parent_fd, filename = _open_parent(root, parts, create=False)
    try:
        try:
            os.stat(filename, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return
        raise FileExistsError(f"Refusing to overwrite existing {label}.")
    finally:
        os.close(parent_fd)

def _open_parent(root: Path, parts: tuple[str, ...], *, create: bool) -> tuple[int, str]:
    required = ("O_DIRECTORY", "O_NOFOLLOW")
    if any(not hasattr(os, flag) for flag in required) or os.open not in getattr(os, "supports_dir_fd", set()):
        raise OSError("Secure output creation requires directory-descriptor and no-follow support on this platform.")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    repository = REPOSITORY_ROOT.resolve(strict=True)
    canonical_root = _checked_root(Path(root))
    root_parts = canonical_root.relative_to(repository).parts
    descriptor = os.open(repository, directory_flags)
    try:
        for component in root_parts:
            child = os.open(component, directory_flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        for component in parts[:-1]:
            try:
                child = os.open(component, directory_flags, dir_fd=descriptor)
            except FileNotFoundError:
                if not create:
                    raise
                os.mkdir(component, mode=0o700, dir_fd=descriptor)
                child = os.open(component, directory_flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor, parts[-1]
    except Exception:
        os.close(descriptor)
        raise


def write_bytes_no_replace(path: Path, content: bytes, task: str, *, label: str) -> Path:
    """Atomically publish bytes beneath an approved root without following or replacing links."""
    roots = approved_roots(task, for_output=True)
    root, parts = _target(path, roots, label=label)
    parent_fd, filename = _open_parent(root, parts, create=True)
    temp_name = f".{filename}.{secrets.token_hex(12)}.building"
    temp_fd = None
    try:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        temp_fd = os.open(temp_name, flags, 0o600, dir_fd=parent_fd)
        with os.fdopen(temp_fd, "wb") as stream:
            temp_fd = None
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        # link() is atomic and fails if the destination already exists.
        os.link(temp_name, filename, src_dir_fd=parent_fd, dst_dir_fd=parent_fd, follow_symlinks=False)
        os.unlink(temp_name, dir_fd=parent_fd)
        os.fsync(parent_fd)
    except Exception:
        if temp_fd is not None:
            os.close(temp_fd)
        try:
            os.unlink(temp_name, dir_fd=parent_fd)
        except FileNotFoundError:
            pass
        raise
    finally:
        os.close(parent_fd)
    return root.joinpath(*parts)


def read_bytes(path: Path, task: str, *, label: str) -> bytes:
    """Read an approved regular file through a no-follow descriptor."""
    roots = approved_roots(task, for_output=False)
    root, parts = _target(path, roots, label=label)
    parent_fd, filename = _open_parent(root, parts, create=False)
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        fd = os.open(filename, flags, dir_fd=parent_fd)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError(f"{label} must be a regular file.")
            with os.fdopen(fd, "rb") as stream:
                fd = -1
                content = stream.read(MAX_SETUP_BYTES + 1)
                if len(content) > MAX_SETUP_BYTES:
                    raise ValueError(f"{label} exceeds the 32 MiB input limit.")
                return content
        finally:
            if fd >= 0:
                os.close(fd)
    finally:
        os.close(parent_fd)
