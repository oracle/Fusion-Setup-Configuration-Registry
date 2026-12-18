"""Bounded reads and exclusive persistence of this task's retained evidence.

Callers select and validate project roots; these operations pin every canonical
ancestor through the I/O, so a later directory swap cannot redirect a write.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import stat
import sys


def _absolute(path):
    path = Path(path).absolute()
    if ".." in path.parts:
        raise ValueError("EVIDENCE_PATH_TRAVERSAL")
    # These OS-managed macOS prefixes are outside the project trust boundary.
    # Resolve only that prefix, never a user-controlled ancestor or log value.
    if sys.platform == "darwin" and len(path.parts) > 1 and path.parts[1] in {"var", "tmp", "etc"}:
        prefix = Path(path.anchor) / path.parts[1]
        path = prefix.resolve(strict=True).joinpath(*path.parts[2:])
    return path


@contextmanager
def _windows_file(path, *, directory=False, create=False):
    # Denying delete sharing pins the name and prevents ancestor replacement.
    import ctypes
    from ctypes import wintypes
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD,
                               wintypes.HANDLE]
    api.CreateFileW.restype = wintypes.HANDLE
    api.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, wintypes.LPVOID]
    api.GetFileInformationByHandle.restype = wintypes.BOOL
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    api.CloseHandle.restype = wintypes.BOOL

    class Info(ctypes.Structure):
        _fields_ = [("attributes", wintypes.DWORD), ("created", wintypes.FILETIME),
                    ("accessed", wintypes.FILETIME), ("written", wintypes.FILETIME),
                    ("volume", wintypes.DWORD), ("size_high", wintypes.DWORD),
                    ("size_low", wintypes.DWORD), ("links", wintypes.DWORD),
                    ("index_high", wintypes.DWORD), ("index_low", wintypes.DWORD)]

    handle = api.CreateFileW(str(path), 0 if directory else (0xC0000000 if create else 0x80000000),
                             3 if directory or create else 1, None, 1 if create else 3,
                             0x00200000 | (0x02000000 if directory else 0), None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    transferred = False
    try:
        info = Info()
        if not api.GetFileInformationByHandle(handle, ctypes.byref(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        if info.attributes & 0x400 or bool(info.attributes & 0x10) != directory:
            raise ValueError("EVIDENCE_ALIAS_OR_TYPE_HELD")
        if directory:
            yield None
        else:
            import msvcrt
            descriptor = msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_RDWR if create else os.O_RDONLY))
            transferred = True
            try:
                yield descriptor
            finally:
                os.close(descriptor)
    finally:
        if not transferred:
            api.CloseHandle(handle)


@contextmanager
def _parent(path, *, create=False):
    path = _absolute(path)
    if os.name == "nt":
        from contextlib import ExitStack
        with ExitStack() as locks:
            current = Path(path.anchor)
            locks.enter_context(_windows_file(current, directory=True))
            for part in path.parent.parts[1:]:
                current /= part
                if create:
                    try:
                        current.mkdir(mode=0o700)
                    except FileExistsError:
                        pass
                locks.enter_context(_windows_file(current, directory=True))
            yield None
        return
    if not (hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
            and os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd):
        raise ValueError("SAFE_EVIDENCE_IO_UNAVAILABLE")
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def _file(path, *, create=False, parents=False):
    path = _absolute(path)
    with _parent(path, create=parents) as parent:
        if os.name == "nt":
            with _windows_file(path, create=create) as descriptor:
                yield descriptor
            return
        flags = os.O_RDWR | os.O_CREAT | os.O_EXCL if create else os.O_RDONLY
        descriptor = os.open(path.name, flags | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0),
                             0o600, dir_fd=parent)
        try:
            yield descriptor
        finally:
            os.close(descriptor)


def read_evidence(path, limit=32 * 1024 * 1024):
    with _file(path) as descriptor:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise ValueError("EVIDENCE_REGULAR_BOUNDED_FILE_REQUIRED")
        with os.fdopen(os.dup(descriptor), "rb") as stream:
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise ValueError("EVIDENCE_SIZE_LIMIT")
        return data


@contextmanager
def new_evidence(path, *, parents=False):
    """Expose a pinned new regular file; subprocess callers may inherit its fd."""
    with _file(path, create=True, parents=parents) as descriptor:
        with os.fdopen(os.dup(descriptor), "w+b") as stream:
            yield stream
            stream.flush()
            os.fsync(stream.fileno())


def write_evidence(path, content, *, parents=False):
    with new_evidence(path, parents=parents) as stream:
        stream.write(content)


def new_evidence_directory(path):
    path = _absolute(path)
    with _parent(path, create=True) as parent:
        if os.name == "nt":
            path.mkdir(mode=0o700)
        else:
            os.mkdir(path.name, mode=0o700, dir_fd=parent)
