"""Windows artifact writes relative to retained, no-reparse directory handles.

Only local drive paths are supported. There is deliberately no path-based
fallback if the native operations, sharing locks, or filesystem reject a call.
API contracts:
https://learn.microsoft.com/windows/win32/api/winternl/nf-winternl-ntcreatefile
https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile
https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information
"""

from __future__ import annotations

import ctypes as c
import uuid
from contextlib import ExitStack, contextmanager
from pathlib import PureWindowsPath
from typing import Iterator


# Fixed-width Windows types also keep ABI tests meaningful on non-Windows hosts.
ULONG = c.c_uint32
HANDLE = c.c_void_p
NTSTATUS = c.c_int32
WCHAR = c.c_uint16
FILE_OPEN = 1
FILE_CREATE = 2
FILE_OPEN_IF = 3
FILE_DIRECTORY_FILE = 0x00000001
FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020
FILE_NON_DIRECTORY_FILE = 0x00000040
FILE_OPEN_REPARSE_POINT = 0x00200000
FILE_ATTRIBUTE_DIRECTORY = 0x10
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
FILE_READ_ATTRIBUTES = 0x80
FILE_READ_DATA = 1
FILE_TRAVERSE = 0x20
SYNCHRONIZE = 0x00100000
DELETE = 0x00010000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 1
FILE_SHARE_WRITE = 2
OBJ_CASE_INSENSITIVE = 0x40
OBJ_DONT_REPARSE = 0x1000


class _UnicodeString(c.Structure):
    _fields_ = [("Length", c.c_uint16), ("MaximumLength", c.c_uint16),
                ("Buffer", c.POINTER(WCHAR))]


class _ObjectAttributes(c.Structure):
    _fields_ = [("Length", ULONG), ("RootDirectory", HANDLE),
                ("ObjectName", c.POINTER(_UnicodeString)), ("Attributes", ULONG),
                ("SecurityDescriptor", c.c_void_p),
                ("SecurityQualityOfService", c.c_void_p)]


class _StatusUnion(c.Union):
    _fields_ = [("Status", NTSTATUS), ("Pointer", c.c_void_p)]


class _IoStatus(c.Structure):
    _fields_ = [("Result", _StatusUnion), ("Information", c.c_size_t)]


class _AttributeTag(c.Structure):
    _fields_ = [("Attributes", ULONG), ("ReparseTag", ULONG)]


class _RenameInfo(c.Structure):
    _fields_ = [("ReplaceIfExists", c.c_ubyte), ("RootDirectory", HANDLE),
                ("FileNameLength", ULONG), ("FileName", WCHAR * 1)]


def _component(name: str) -> str:
    if (not name or name in {".", ".."} or name.endswith((" ", "."))
            or any(ch in name for ch in '\\/:\x00<>|?*')):
        raise ValueError("Windows artifact names must be single regular path components")
    return name


class _WindowsAPI:
    """Small ctypes boundary; all opens either return checked handles or fail."""

    def __init__(self) -> None:
        # Restrict DLL lookup to the Windows system directory.
        self.nt = c.WinDLL("ntdll.dll", use_last_error=True, winmode=0x800)
        self.kernel = c.WinDLL("kernel32.dll", use_last_error=True, winmode=0x800)
        self.nt.NtCreateFile.argtypes = [c.POINTER(HANDLE), ULONG,
            c.POINTER(_ObjectAttributes), c.POINTER(_IoStatus), c.c_void_p,
            ULONG, ULONG, ULONG, ULONG, c.c_void_p, ULONG]
        self.nt.NtCreateFile.restype = NTSTATUS
        self.nt.NtSetInformationFile.argtypes = [HANDLE, c.POINTER(_IoStatus),
                                                c.c_void_p, ULONG, ULONG]
        self.nt.NtSetInformationFile.restype = NTSTATUS
        self.nt.RtlNtStatusToDosError.argtypes = [NTSTATUS]
        self.nt.RtlNtStatusToDosError.restype = ULONG
        self.kernel.GetFileInformationByHandleEx.argtypes = [HANDLE, c.c_int,
                                                           c.c_void_p, ULONG]
        self.kernel.GetFileInformationByHandleEx.restype = c.c_int
        self.kernel.WriteFile.argtypes = [HANDLE, c.c_void_p, ULONG,
                                         c.POINTER(ULONG), c.c_void_p]
        self.kernel.WriteFile.restype = c.c_int
        self.kernel.ReadFile.argtypes = [HANDLE, c.c_void_p, ULONG,
                                        c.POINTER(ULONG), c.c_void_p]
        self.kernel.ReadFile.restype = c.c_int
        self.kernel.FlushFileBuffers.argtypes = [HANDLE]
        self.kernel.FlushFileBuffers.restype = c.c_int
        self.kernel.CloseHandle.argtypes = [HANDLE]
        self.kernel.CloseHandle.restype = c.c_int

    def _status(self, status: int) -> None:
        if status == 0x103:  # STATUS_PENDING is not a completed synchronous call.
            raise OSError("Windows artifact operation unexpectedly remained pending")
        if status < 0:
            raise c.WinError(self.nt.RtlNtStatusToDosError(status))

    def close(self, handle: int) -> None:
        if not self.kernel.CloseHandle(handle):
            raise c.WinError(c.get_last_error())

    def open(self, parent: int | None, name: str, *, directory: bool,
             disposition: int = FILE_OPEN, writable: bool = False,
             readable: bool = False) -> int:
        if parent is not None:
            _component(name)
        encoded = name.encode("utf-16-le")
        if len(encoded) > 65532:
            raise ValueError("Windows artifact name is too long")
        storage = (WCHAR * (len(encoded) // 2 + 1))()
        c.memmove(storage, encoded, len(encoded))
        text = _UnicodeString(len(encoded), len(encoded) + 2, storage)
        attributes = _ObjectAttributes(c.sizeof(_ObjectAttributes), parent,
            c.pointer(text), OBJ_CASE_INSENSITIVE | (OBJ_DONT_REPARSE if parent else 0),
            None, None)
        access = FILE_READ_ATTRIBUTES | SYNCHRONIZE
        access |= FILE_TRAVERSE if directory else 0
        access |= (GENERIC_WRITE | DELETE) if writable else 0
        access |= FILE_READ_DATA if readable else 0
        options = FILE_SYNCHRONOUS_IO_NONALERT | FILE_OPEN_REPARSE_POINT
        options |= FILE_DIRECTORY_FILE if directory else FILE_NON_DIRECTORY_FILE
        handle, io = HANDLE(), _IoStatus()
        # Denying delete sharing keeps ancestors from being renamed/replaced.
        # Write sharing permits the filesystem's internal rename-target open;
        # children are still opened relative to handles without reparsing.
        # Files are exclusive; no pathname is reopened for writing.
        self._status(self.nt.NtCreateFile(c.byref(handle), access,
            c.byref(attributes), c.byref(io), None, 0x80,
            (FILE_SHARE_READ | FILE_SHARE_WRITE) if directory else 0,
            disposition, options, None, 0))
        try:
            info = _AttributeTag()
            if not self.kernel.GetFileInformationByHandleEx(handle, 9,
                    c.byref(info), c.sizeof(info)):
                raise c.WinError(c.get_last_error())
            if info.Attributes & FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("Windows artifact handle must not be a reparse point")
            if bool(info.Attributes & FILE_ATTRIBUTE_DIRECTORY) != directory:
                raise ValueError("Windows artifact handle has the wrong file type")
        except BaseException:
            self.close(handle.value)
            raise
        return handle.value

    def read(self, handle: int) -> bytes:
        chunks = []
        buffer = c.create_string_buffer(1024 * 1024)
        while True:
            received = ULONG()
            if not self.kernel.ReadFile(handle, buffer, len(buffer),
                                        c.byref(received), None):
                raise c.WinError(c.get_last_error())
            if received.value > len(buffer):
                raise OSError("Windows artifact read returned an invalid byte count")
            if not received.value:
                return b"".join(chunks)
            chunks.append(buffer.raw[:received.value])

    def write(self, handle: int, data: bytes) -> None:
        offset = 0
        while offset < len(data):
            chunk = data[offset:offset + 1024 * 1024]
            buffer, written = c.create_string_buffer(chunk), ULONG()
            if not self.kernel.WriteFile(handle, buffer, len(chunk),
                                         c.byref(written), None):
                raise c.WinError(c.get_last_error())
            if not 0 < written.value <= len(chunk):
                raise OSError("Windows artifact write made invalid progress")
            offset += written.value
        if not self.kernel.FlushFileBuffers(handle):
            raise c.WinError(c.get_last_error())

    def replace(self, handle: int, parent: int, name: str) -> None:
        encoded = _component(name).encode("utf-16-le")
        size = c.sizeof(_RenameInfo) + len(encoded)
        storage = c.create_string_buffer(size)
        info = _RenameInfo.from_buffer(storage)
        info.ReplaceIfExists, info.RootDirectory = 1, parent
        info.FileNameLength = len(encoded)
        c.memmove(c.addressof(storage) + _RenameInfo.FileName.offset, encoded, len(encoded))
        io = _IoStatus()
        self._status(self.nt.NtSetInformationFile(handle, c.byref(io), storage, size, 10))

    def delete(self, handle: int) -> None:
        remove, io = c.c_ubyte(1), _IoStatus()
        self._status(self.nt.NtSetInformationFile(handle, c.byref(io),
                                                 c.byref(remove), c.sizeof(remove), 13))


class WindowsArtifactDirectory:
    """Operations confined to one live directory handle."""

    def __init__(self, api: _WindowsAPI, handle: int):
        self.api, self.handle = api, handle

    def mkdir(self, name: str) -> None:
        child = self.api.open(self.handle, _component(name), directory=True,
                              disposition=FILE_CREATE)
        self.api.close(child)

    def write_new_text(self, name: str, contents: str) -> None:
        handle = self.api.open(self.handle, _component(name), directory=False,
                               disposition=FILE_CREATE, writable=True)
        try:
            self.api.write(handle, contents.encode("utf-8"))
        finally:
            self.api.close(handle)

    def read_text(self, name: str) -> str:
        handle = self.api.open(self.handle, _component(name), directory=False,
                               readable=True)
        try:
            return self.api.read(handle).decode("utf-8")
        finally:
            self.api.close(handle)

    def publish_pointer(self, name: str, contents: str) -> None:
        _component(name)
        try:
            existing = self.api.open(self.handle, name, directory=False)
        except FileNotFoundError:
            pass
        else:
            self.api.close(existing)
        temporary = ".latest-approval-" + uuid.uuid4().hex
        handle = self.api.open(self.handle, temporary, directory=False,
                               disposition=FILE_CREATE, writable=True)
        renamed = False
        try:
            self.api.write(handle, contents.encode("utf-8"))
            # Rename the held file into the held directory. Replacing a target
            # entry does not follow it, even if it changed after inspection.
            self.api.replace(handle, self.handle, name)
            renamed = True
        finally:
            try:
                if not renamed:
                    self.api.delete(handle)
            finally:
                self.api.close(handle)


@contextmanager
def windows_artifact_directory(root: PureWindowsPath, directory: PureWindowsPath,
                               *, create: bool = False) -> Iterator[WindowsArtifactDirectory]:
    """Traverse from a local drive root one component/handle at a time."""
    if (len(root.drive) != 2 or not root.drive[0].isascii()
            or not root.drive[0].isalpha() or root.drive[1] != ":"
            or not root.is_absolute() or not directory.is_relative_to(root)
            or ".." in directory.parts):
        raise ValueError("Windows artifacts require a contained absolute local-drive path")
    api = _WindowsAPI()
    with ExitStack() as cleanup:
        def retain(parent: int | None, name: str, **kwargs) -> int:
            handle = api.open(parent, name, **kwargs)
            cleanup.callback(api.close, handle)
            return handle

        handle = retain(None, "\\??\\" + root.anchor, directory=True)
        # Never create a missing project root or its ancestors.
        for part in root.parts[1:]:
            handle = retain(handle, _component(part), directory=True)
        for part in directory.relative_to(root).parts:
            handle = retain(handle, _component(part), directory=True,
                disposition=FILE_OPEN_IF if create else FILE_OPEN)
        yield WindowsArtifactDirectory(api, handle)
