"""Project-bound export paths and exclusive writes, without Fusion operations.

Adapted from mananda-fscr's setup_csv_safety path checks/exclusive creation.
Unlike a generic output directory, an export must belong to an initialized
project. Directory handles prevent ancestor replacement during persistence.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import stat

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
INITIALIZED = {'initialized', 'in_progress', 'blocked', 'ready_for_review'}


def absolute_path(value):
    if value is None or not str(value).strip() or '..' in Path(value).parts:
        raise ValueError('Export paths must be explicit and contain no traversal')
    path = os.path.abspath(value)
    # Normalize Windows long-path spellings consistently, including repository
    # comparisons. Preserve long-path support for generated FSM filenames.
    if os.name == 'nt' and not path.startswith('\\\\?\\'):
        path = '\\\\?\\UNC\\' + path[2:] if path.startswith('\\\\') else '\\\\?\\' + path
    return Path(path)


def reject_links(path):
    for item in (*reversed(path.parents), path):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError('Export paths must not contain symlinks or reparse points')
        if item != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError('Export path ancestor is not a directory')


def project_exports_root(project_id):
    if not isinstance(project_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', project_id):
        raise ValueError('Project ID must be one project directory name')
    project = absolute_path(REPOSITORY_ROOT) / 'project' / project_id
    state = project / 'state/project-state.json'
    reject_links(state)
    try:
        if not project.is_dir() or state.stat().st_size > 1024 * 1024:
            raise ValueError('Invalid project state')
        data = json.loads(state.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError('Export requires an initialized project workspace') from exc
    if not isinstance(data, dict) or data.get('status') not in INITIALIZED or data.get('project_id') != project_id:
        raise ValueError('Export requires matching initialized project state')
    return project / 'exports'


def validate_export_directory(destination, project_id=None):
    path = absolute_path(destination)
    projects = absolute_path(REPOSITORY_ROOT) / 'project'
    if project_id is None:
        try:
            project_id = path.relative_to(projects).parts[0]
        except (ValueError, IndexError) as exc:
            raise ValueError('Export output must be inside a selected project exports directory') from exc
    root = project_exports_root(project_id)
    if path != root and root not in path.parents:
        raise ValueError('Export output must stay inside the selected project exports directory')
    reject_links(path)
    if path.exists() and not path.is_dir():
        raise ValueError('Export output directory is not a directory')
    return path


def validate_export_file(destination, project_id=None):
    path = absolute_path(destination)
    validate_export_directory(path.parent, project_id)
    reject_links(path)
    if path.exists():
        raise FileExistsError('Export output already exists; select a new destination')
    return path


@contextmanager
def directory_handle(directory):
    """Create descendants while holding non-following ancestor handles."""
    if os.name == 'nt':
        import ctypes
        from ctypes import wintypes
        api = ctypes.WinDLL('kernel32', use_last_error=True)
        create = api.CreateFileW
        create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                           ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
        create.restype = wintypes.HANDLE
        close = api.CloseHandle
        close.argtypes = [wintypes.HANDLE]
        query = api.GetFileInformationByHandleEx
        query.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        handles = []
        try:
            for item in (*reversed(directory.parents), directory):
                if not item.exists():
                    item.mkdir()
                # OPEN_REPARSE_POINT + BACKUP_SEMANTICS; omit FILE_SHARE_DELETE
                # so a checked ancestor cannot be renamed/replaced during write.
                # FILE_LIST_DIRECTORY is required for delete-share protection;
                # a metadata-only handle does not participate in share checks.
                handle = create(str(item), 0x81, 3, None, 3, 0x02200000, None)
                if handle == ctypes.c_void_p(-1).value:
                    raise ctypes.WinError(ctypes.get_last_error())
                handles.append(handle)
                attrs = (wintypes.DWORD * 2)()
                if not query(handle, 9, ctypes.byref(attrs), ctypes.sizeof(attrs)):
                    raise ctypes.WinError(ctypes.get_last_error())
                if attrs[0] & 0x400 or not attrs[0] & 0x10:
                    raise ValueError('Export ancestor is linked or not a directory')
            yield None
        finally:
            for handle in reversed(handles):
                close(handle)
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
            yield descriptor
        finally:
            os.close(descriptor)


def write_export_file(destination, content):
    path = validate_export_file(destination)
    with directory_handle(path.parent) as parent:
        validate_export_file(path)  # Recheck project, links and conflict at persistence.
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
        descriptor = os.open(path if parent is None else path.name, flags, 0o600,
                             **({} if parent is None else {'dir_fd': parent}))
        with os.fdopen(descriptor, 'wb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('Export output must be a single-link regular file')
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    return path
