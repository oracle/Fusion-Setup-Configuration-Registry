"""Pin the selected project export directory while publishing a verified FBDI ZIP."""
from contextlib import ExitStack, contextmanager
import os
from pathlib import Path, PureWindowsPath
import secrets
import stat

PROJECTS = Path(__file__).resolve().parents[6] / "project"


def component(name):
    """Require one portable name, including when running on a POSIX host."""
    windows = PureWindowsPath(name)
    return (name not in ("", ".", "..") and Path(name).name == windows.name == name
            and not windows.is_reserved() and not name.endswith((" ", "."))
            and not any(ord(c) < 32 or c in '<>:"|?*' for c in name))


def selected_project(project_id):
    active = os.environ.get("FDOS_PROJECT_ID")
    if project_id and active and active != project_id:
        raise ValueError("Project selection conflicts with FDOS_PROJECT_ID")
    project_id = project_id or active
    if project_id is None:
        candidates = [p.name for p in PROJECTS.iterdir() if not p.name.startswith("_")
                      and not p.is_symlink() and (p / "state/project-state.json").is_file()]
        if len(candidates) != 1:
            raise ValueError("Supply --project-id for the active Run Book project")
        project_id, = candidates
    if not component(project_id) or project_id.startswith("_"):
        raise ValueError("Invalid project identifier")
    return project_id


def pin_windows_directory(path, stack):
    """Prevent path replacement while path-based Windows file operations run."""
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_dir = kernel.CreateFileW
    open_dir.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                         wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
    open_dir.restype = wintypes.HANDLE
    # Read attributes, share read only, OPEN_EXISTING, BACKUP_SEMANTICS | OPEN_REPARSE_POINT.
    handle = open_dir(str(path), 0x80, 1, None, 3, 0x02200000, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    close = kernel.CloseHandle
    close.argtypes = (wintypes.HANDLE,)
    stack.callback(close, handle)
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Project export directories must be real directories")


@contextmanager
def export_directory(project_id, output):
    exports = PROJECTS / selected_project(project_id) / "exports"
    if output.parent == Path("."):
        output = exports / output
    if not output.is_absolute():
        output = Path.cwd() / output
    if (not output.is_relative_to(exports) or ".." in output.parts
            or output.suffix.lower() != ".zip" or not component(output.name)
            or not all(component(part) for part in output.parent.relative_to(exports).parts)):
        raise ValueError("Choose a ZIP inside the active project's exports directory")
    with ExitStack() as stack:
        if os.name == "nt":
            for parent in reversed(output.parents):
                if parent != Path(output.anchor):
                    pin_windows_directory(parent, stack)
            directory = None
        else:
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            directory = os.open(output.anchor, flags)
            stack.callback(os.close, directory)
            for part in output.parent.parts[1:]:
                directory = os.open(part, flags, dir_fd=directory)
                stack.callback(os.close, directory)
        yield output, directory


def publish(output, directory, content):
    """Publish a complete private file by an exclusive link in the pinned directory."""
    temporary = ".daily-rates-" + secrets.token_hex(16) + ".tmp"
    name = output.name
    if directory is None:
        temporary = output.parent / temporary
        name = output
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0),
                 0o600, dir_fd=directory)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
        os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
    finally:
        os.unlink(temporary, dir_fd=directory)
