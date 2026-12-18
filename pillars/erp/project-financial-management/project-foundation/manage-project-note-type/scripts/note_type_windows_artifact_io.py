"""Handle-based workspace access for Project Note Type on native Windows."""

# Adapted from Manage Action Controls, FSCR merge request 4344.

from contextlib import contextmanager, nullcontext
import ctypes as c
from ctypes import wintypes as w
import ntpath
import os
from pathlib import PureWindowsPath
import re
import stat


class _FileInformation(c.Structure):
    _fields_ = [
        ("attributes", w.DWORD), ("created", w.FILETIME), ("accessed", w.FILETIME),
        ("written", w.FILETIME), ("volume", w.DWORD), ("size_high", w.DWORD),
        ("size_low", w.DWORD), ("links", w.DWORD), ("index_high", w.DWORD), ("index_low", w.DWORD),
    ]


class _SecurityAttributes(c.Structure):
    _fields_ = [("length", w.DWORD), ("descriptor", c.c_void_p), ("inherit_handle", w.BOOL)]


class _AccessAce(c.Structure):
    _fields_ = [("kind", w.BYTE), ("flags", w.BYTE), ("size", w.WORD),
                ("mask", w.DWORD), ("sid_start", w.DWORD)]


_READ_CONTROL = 0x00020000
_READ_ATTRIBUTES = 0x80
_GENERIC_READ = 0x80000000
_GENERIC_WRITE = 0x40000000
# Generic write/all, DELETE, WRITE_DAC, WRITE_OWNER, and file mutation rights.
_WRITE_RIGHTS = 0x500D0156
_INHERIT_ONLY_ACE = 0x08
_WIN_LOCAL_SYSTEM = 22
_WIN_ADMINISTRATORS = 26


def check_path(path):
    is_reserved = getattr(ntpath, "isreserved", lambda name: PureWindowsPath(name).is_reserved())
    for part in path.parts[1:]:
        if part.endswith((" ", ".")) or re.search(r'[<>:"/\\|?*\x00-\x1f]', part) or is_reserved(part):
            raise ValueError("Project and artifact names must be ordinary Windows path components.")


class WindowsArtifactIO:
    def __init__(self, root):
        pointer = c.c_void_p
        out_pointer = c.POINTER(pointer)
        self.kernel = c.WinDLL("kernel32.dll", use_last_error=True, winmode=0x800)
        self.security = c.WinDLL("advapi32.dll", use_last_error=True, winmode=0x800)
        for library, signatures in (
            (self.kernel, {
                "CreateFileW": ([w.LPCWSTR, w.DWORD, w.DWORD, pointer, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE),
                "GetFileInformationByHandle": ([w.HANDLE, c.POINTER(_FileInformation)], w.BOOL),
                "GetFileType": ([w.HANDLE], w.DWORD),
                "GetDriveTypeW": ([w.LPCWSTR], w.UINT),
                "GetCurrentProcess": ([], w.HANDLE),
                "CloseHandle": ([w.HANDLE], w.BOOL),
                "LocalFree": ([pointer], pointer),
            }),
            (self.security, {
                "OpenProcessToken": ([w.HANDLE, w.DWORD, c.POINTER(w.HANDLE)], w.BOOL),
                "GetTokenInformation": ([w.HANDLE, c.c_int, pointer, w.DWORD, c.POINTER(w.DWORD)], w.BOOL),
                "GetSecurityInfo": ([w.HANDLE, c.c_int, w.DWORD, out_pointer, out_pointer,
                                     out_pointer, out_pointer, out_pointer], w.DWORD),
                "EqualSid": ([pointer, pointer], w.BOOL),
                "IsWellKnownSid": ([pointer, c.c_int], w.BOOL),
                "GetAclInformation": ([pointer, pointer, w.DWORD, c.c_int], w.BOOL),
                "GetAce": ([pointer, w.DWORD, out_pointer], w.BOOL),
                "ConvertSidToStringSidW": ([pointer, out_pointer], w.BOOL),
                "ConvertStringSecurityDescriptorToSecurityDescriptorW": (
                    [w.LPCWSTR, w.DWORD, out_pointer, c.POINTER(w.DWORD)], w.BOOL
                ),
            }),
        ):
            for name, (args, result) in signatures.items():
                function = getattr(library, name)
                function.argtypes, function.restype = args, result

        if not re.fullmatch(r"[A-Za-z]:", root.drive) or self.kernel.GetDriveTypeW(root.anchor) != 3:  # DRIVE_FIXED
            raise ValueError("Use a project on a local fixed Windows drive.")
        token, required = w.HANDLE(), w.DWORD()
        if not self.security.OpenProcessToken(self.kernel.GetCurrentProcess(), 8, c.byref(token)):  # TOKEN_QUERY
            raise c.WinError(c.get_last_error())
        try:
            # TokenUser contains a SID pointer into the returned buffer.
            self.security.GetTokenInformation(token, 1, None, 0, c.byref(required))
            if not required.value:
                raise c.WinError(c.get_last_error())
            self.token_user = c.create_string_buffer(required.value)
            if not self.security.GetTokenInformation(token, 1, self.token_user, required, c.byref(required)):
                raise c.WinError(c.get_last_error())
            self.owner = c.cast(self.token_user, c.POINTER(pointer)).contents.value
        finally:
            self.kernel.CloseHandle(token)

    def trusted_sid(self, sid):
        return self.security.EqualSid(sid, self.owner) or any(
            self.security.IsWellKnownSid(sid, principal) for principal in (_WIN_LOCAL_SYSTEM, _WIN_ADMINISTRATORS)
        )

    def check_permissions(self, handle, *, directory):
        owner, dacl, descriptor = c.c_void_p(), c.c_void_p(), c.c_void_p()
        # SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION.
        error = self.security.GetSecurityInfo(handle, 1, 5, c.byref(owner), None,
                                              c.byref(dacl), None, c.byref(descriptor))
        if error:
            raise c.WinError(error)
        try:
            if not owner or not dacl or not self.trusted_sid(owner) or (
                directory and not self.security.EqualSid(owner, self.owner)
            ):
                raise ValueError("Project artifacts must have a trusted owner and permissions.")
            acl_info = (w.DWORD * 3)()  # ACL_SIZE_INFORMATION
            if not self.security.GetAclInformation(dacl, acl_info, c.sizeof(acl_info), 2):
                raise c.WinError(c.get_last_error())
            for index in range(acl_info[0]):
                address = c.c_void_p()
                if not self.security.GetAce(dacl, index, c.byref(address)):
                    raise c.WinError(c.get_last_error())
                ace = _AccessAce.from_address(address.value)
                if ace.flags & _INHERIT_ONLY_ACE or ace.kind in (1, 6):  # access denied
                    continue
                # Check ordinary allow entries. Unrecognized allow formats fail closed.
                if ace.kind != 0 or ace.size < 16 or (
                    ace.mask & _WRITE_RIGHTS
                    and not self.trusted_sid(address.value + _AccessAce.sid_start.offset)
                ):
                    raise ValueError("Project artifacts must not grant writes to other principals.")
        finally:
            self.kernel.LocalFree(descriptor)

    @contextmanager
    def output_permissions(self):
        sid_string, descriptor = c.c_void_p(), c.c_void_p()
        if not self.security.ConvertSidToStringSidW(self.owner, c.byref(sid_string)):
            raise c.WinError(c.get_last_error())
        try:
            # Protected, non-inherited DACL granting full access to the current user and SYSTEM.
            sddl = f"D:P(A;;FA;;;{c.wstring_at(sid_string)})(A;;FA;;;SY)"
            if not self.security.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                sddl, 1, c.byref(descriptor), None
            ):
                raise c.WinError(c.get_last_error())
            yield c.byref(_SecurityAttributes(c.sizeof(_SecurityAttributes), descriptor, False))
        finally:
            self.kernel.LocalFree(sid_string)
            if descriptor:
                self.kernel.LocalFree(descriptor)

    @contextmanager
    def open(self, path, *, directory=False, project_owned=True, create=False):
        import msvcrt

        check_path(path)
        access = _READ_ATTRIBUTES | _READ_CONTROL
        if not directory:
            access |= _GENERIC_WRITE if create else _GENERIC_READ
        flags = 0x00200000 | (0x02000000 if directory else 0x80)  # OPEN_REPARSE_POINT and directory/normal attributes
        with self.output_permissions() if create else nullcontext() as permissions:
            # Retain ancestors without delete or write sharing; protect new output until closed.
            handle = self.kernel.CreateFileW(str(path), access, 0 if create else 1, permissions,
                                             1 if create else 3, flags, None)  # CREATE_NEW or OPEN_EXISTING
            if handle == w.HANDLE(-1).value:
                raise c.WinError(c.get_last_error())
        try:
            info = _FileInformation()
            if not self.kernel.GetFileInformationByHandle(handle, c.byref(info)):
                raise c.WinError(c.get_last_error())
            if (info.attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or bool(info.attributes & stat.FILE_ATTRIBUTE_DIRECTORY) != directory
                    or self.kernel.GetFileType(handle) != 1  # FILE_TYPE_DISK
                    or (not directory and info.links != 1)):
                raise ValueError("Artifact paths must use ordinary directories and single-link regular files.")
            if project_owned:
                self.check_permissions(handle, directory=directory)
            if directory:
                yield None
                return
            fd = msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_WRONLY if create else os.O_RDONLY))
            handle = None  # The descriptor owns the native handle.
            with os.fdopen(fd, "wb" if create else "rb") as stream:
                yield stream
        finally:
            if handle is not None:
                self.kernel.CloseHandle(handle)
