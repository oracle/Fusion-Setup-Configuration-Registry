"""Contained, create-only export storage for an explicitly selected project."""
from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path
import re
import secrets
import stat

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]


def safe_component(value: str) -> str:
    """Validate one portable path/filename component without rewriting it."""
    reserved = {'CON', 'PRN', 'AUX', 'NUL', *(f'COM{i}' for i in range(1, 10)), *(f'LPT{i}' for i in range(1, 10))}
    if (not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', value)
            or value.endswith('.') or value.split('.')[0].upper() in reserved):
        raise ValueError('Export identifiers must be safe single path components')
    return value


def _absolute(path):
    path = Path(path)
    if '..' in path.parts:
        raise ValueError('Export paths must not contain traversal')
    return Path(os.path.abspath(path))


def _reject_link(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 1024:
        raise ValueError('Export paths must not contain links or reparse points')


def project_exports_root(project_id, *, repository_root=REPOSITORY_ROOT):
    """Resolve an existing selected project's exports root without following links."""
    safe_component(project_id)
    repository = _absolute(repository_root)
    project = repository / 'project' / project_id
    for item in (*reversed(project.parents), project, project / 'exports'):
        _reject_link(item)
    if not project.is_dir():
        raise ValueError('The selected project workspace does not exist')
    return project / 'exports'


def validate_export_directory(directory, *, project_id=None, repository_root=REPOSITORY_ROOT):
    """Require a directory inside the selected project's exports tree."""
    repository, directory = _absolute(repository_root), _absolute(directory)
    try:
        parts = directory.relative_to(repository / 'project').parts
    except ValueError as error:
        raise ValueError('Exports must stay under the selected project exports directory') from error
    if len(parts) < 2 or parts[1] != 'exports':
        raise ValueError('Exports must stay under the selected project exports directory')
    if project_id is not None and parts[0] != project_id:
        raise ValueError('Export destination belongs to another project')
    root = project_exports_root(parts[0], repository_root=repository)
    for item in (*reversed(directory.parents), directory):
        _reject_link(item)
        if item.exists() and not item.is_dir():
            raise ValueError('Export path ancestor must be a directory')
    if not directory.resolve().is_relative_to(root.resolve()):
        raise ValueError('Export destination escaped the selected project')
    return directory


@contextmanager
def _locked_windows_directory(directory, *, root=REPOSITORY_ROOT):
    """Pin ancestors against replacement while creating/publishing an export."""
    import ctypes
    from ctypes import wintypes
    api = ctypes.WinDLL('kernel32', use_last_error=True)
    api.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    api.CreateFileW.restype = wintypes.HANDLE
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    handles = []
    try:
        root = _absolute(root)
        relative = directory.relative_to(root)
        items = [root]
        for part in relative.parts:
            items.append(items[-1] / part)
        for item in items:
            if not item.exists():
                try:
                    item.mkdir()
                except FileExistsError:
                    pass
            # OPEN_EXISTING, BACKUP_SEMANTICS|OPEN_REPARSE_POINT; no delete sharing.
            handle = api.CreateFileW(str(item), 0x80000000, 3, None, 3, 0x02200000, None)
            if handle == wintypes.HANDLE(-1).value:
                raise ctypes.WinError(ctypes.get_last_error())
            handles.append(handle)
            _reject_link(item)
            if not item.is_dir():
                raise ValueError('Export ancestor is not a directory')
        yield
    finally:
        for handle in reversed(handles):
            api.CloseHandle(handle)


def write_export_bytes(directory, filename, content, *, project_id=None, repository_root=REPOSITORY_ROOT):
    """Publish a new file atomically, refusing overwrite and link traversal.

    POSIX traverses no-follow directory descriptors. Windows pins directory
    handles without delete sharing. Hard-link publication fails closed if the
    filesystem cannot provide atomic create-only publication.
    """
    directory = validate_export_directory(directory, project_id=project_id, repository_root=repository_root)
    safe_component(filename)
    temporary = '.fscr-export-' + secrets.token_hex(16)
    destination = directory / filename
    if os.name == 'nt':
        with _locked_windows_directory(directory, root=repository_root):
            validate_export_directory(directory, project_id=project_id, repository_root=repository_root)
            staged = directory / temporary
            created = False
            try:
                with staged.open('xb') as handle:
                    created = True
                    handle.write(content)
                    handle.flush()
                    os.fsync(handle.fileno())
                _reject_link(destination)
                os.link(staged, destination)
            finally:
                if created:
                    staged.unlink(missing_ok=True)
    else:
        descriptor = os.open(directory.anchor, os.O_RDONLY | os.O_DIRECTORY)
        try:
            for part in directory.parts[1:]:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            created = False
            try:
                target = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=descriptor)
                created = True
                with os.fdopen(target, 'wb') as handle:
                    handle.write(content)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.link(temporary, filename, src_dir_fd=descriptor, dst_dir_fd=descriptor, follow_symlinks=False)
                os.fsync(descriptor)
            finally:
                if created:
                    os.unlink(temporary, dir_fd=descriptor)
        finally:
            os.close(descriptor)
    return destination
