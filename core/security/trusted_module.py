"""Load source-only FSCR modules from a trusted checkout.

The running FSCR code, Python installation and checkout location are trust
anchors. Check every directory below that location and the source file. The
POSIX policy trusts root and the effective user, with no group/other writes.
macOS also rejects extended ACL entries granting writes. Windows trusts the
process user, Local System and Administrators, with no other write grants.
"""

from __future__ import annotations

import builtins
from contextlib import ExitStack
import errno
from importlib.machinery import ModuleSpec
from importlib.util import module_from_spec
import os
from pathlib import Path
import stat
import sys


def _check_macos_acl(fd):
    import ctypes

    library = ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
    pointer = ctypes.c_void_p
    library.acl_get_fd_np.argtypes = (ctypes.c_int, ctypes.c_int)
    library.acl_get_fd_np.restype = pointer
    library.acl_get_entry.argtypes = (pointer, ctypes.c_int, ctypes.POINTER(pointer))
    library.acl_get_tag_type.argtypes = (pointer, ctypes.POINTER(ctypes.c_int))
    library.acl_get_permset_mask_np.argtypes = (pointer, ctypes.POINTER(ctypes.c_uint64))
    library.acl_free.argtypes = (pointer,)
    acl = library.acl_get_fd_np(fd, 0x100)  # ACL_TYPE_EXTENDED
    if not acl:
        if ctypes.get_errno() == errno.ENOENT:
            return
        raise ImportError("Cannot verify the module path's macOS ACL.")

    # Data, delete, append, delete-child, attributes, xattrs, ACL and owner.
    write_permissions = sum(1 << bit for bit in (2, 4, 5, 6, 8, 10, 12, 13))
    try:
        entry = pointer()
        index = 0  # ACL_FIRST_ENTRY
        while library.acl_get_entry(acl, index, ctypes.byref(entry)) == 0:
            tag = ctypes.c_int()
            permissions = ctypes.c_uint64()
            if (library.acl_get_tag_type(entry, ctypes.byref(tag)) != 0
                    or library.acl_get_permset_mask_np(entry, ctypes.byref(permissions)) != 0
                    or tag.value not in {1, 2}):
                raise ImportError("Cannot verify a module path's macOS ACL entry.")
            if tag.value == 1 and permissions.value & write_permissions:  # ACL_EXTENDED_ALLOW
                raise ImportError("The module path has a write grant in its macOS ACL.")
            index = -1  # ACL_NEXT_ENTRY
        if ctypes.get_errno() != errno.EINVAL:  # Darwin reports EINVAL at the end.
            raise ImportError("Cannot finish verifying the module path's macOS ACL.")
    finally:
        library.acl_free(acl)


def _read_posix(root, relative):
    trusted_owners = {0, os.geteuid()}
    flags = os.O_RDONLY | os.O_NOFOLLOW

    def open_checked(stack, path, *, parent=None, directory=False):
        open_flags = flags | (os.O_DIRECTORY if directory else os.O_NONBLOCK)
        fd = os.open(path, open_flags, dir_fd=parent)
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        expected_type = stat.S_ISDIR if directory else stat.S_ISREG
        if (not expected_type(info.st_mode) or info.st_uid not in trusted_owners
                or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)):
            raise ImportError("The module path has an untrusted type, owner, or write permission.")
        if sys.platform == "darwin":
            _check_macos_acl(fd)
        return fd

    with ExitStack() as stack:
        parent = open_checked(stack, root, directory=True)
        for part in relative.parts[:-1]:
            parent = open_checked(stack, part, parent=parent, directory=True)
        fd = open_checked(stack, relative.name, parent=parent)
        with open(fd, "rb", closefd=False) as source:
            return source.read()


def _windows_writes_are_trusted(descriptor, trusted_sids, security, write_mask):
    acl = descriptor.GetSecurityDescriptorDacl()
    if descriptor.GetSecurityDescriptorOwner() not in trusted_sids or acl is None:
        return False
    for index in range(acl.GetAceCount()):
        (kind, flags), permissions, *details = acl.GetAce(index)
        if flags & security.INHERIT_ONLY_ACE:
            continue
        if kind in {security.ACCESS_DENIED_ACE_TYPE, security.ACCESS_DENIED_OBJECT_ACE_TYPE}:
            continue
        if kind not in {security.ACCESS_ALLOWED_ACE_TYPE, security.ACCESS_ALLOWED_OBJECT_ACE_TYPE}:
            return False
        if permissions & write_mask and details[-1] not in trusted_sids:
            return False
    return True


def _read_windows(root, relative):
    try:
        import msvcrt
        import ntsecuritycon as rights
        import pywintypes
        import win32api
        import win32con
        import win32file
        import win32security as security
    except ImportError as exc:
        raise ImportError("Verifying Windows module paths requires pywin32.") from exc

    try:
        token = security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
        try:
            current_user = security.GetTokenInformation(token, security.TokenUser)[0]
        finally:
            token.Close()
        trusted_sids = (current_user, security.CreateWellKnownSid(security.WinLocalSystemSid, None),
                        security.CreateWellKnownSid(security.WinBuiltinAdministratorsSid, None))
        write_mask = (rights.FILE_WRITE_DATA | rights.FILE_APPEND_DATA | rights.FILE_WRITE_EA
                      | rights.FILE_WRITE_ATTRIBUTES | rights.FILE_DELETE_CHILD | rights.DELETE
                      | rights.WRITE_DAC | rights.WRITE_OWNER | rights.GENERIC_WRITE | rights.GENERIC_ALL)

        def open_checked(stack, path, *, directory=False):
            access = rights.READ_CONTROL | rights.FILE_READ_ATTRIBUTES
            if not directory:
                access |= rights.FILE_GENERIC_READ
            handle = win32file.CreateFile(
                str(path), access, win32file.FILE_SHARE_READ, None, win32file.OPEN_EXISTING,
                win32file.FILE_FLAG_OPEN_REPARSE_POINT | win32file.FILE_FLAG_BACKUP_SEMANTICS, None,
            )
            stack.callback(handle.Close)
            attributes = win32file.GetFileInformationByHandle(handle)[0]
            if (attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or bool(attributes & stat.FILE_ATTRIBUTE_DIRECTORY) != directory
                    or win32file.GetFileType(handle) != win32file.FILE_TYPE_DISK):
                raise ImportError("The module path is redirected or has an unexpected file type.")
            descriptor = security.GetSecurityInfo(
                handle, security.SE_FILE_OBJECT,
                security.OWNER_SECURITY_INFORMATION | security.DACL_SECURITY_INFORMATION,
            )
            if not _windows_writes_are_trusted(descriptor, trusted_sids, security, write_mask):
                raise ImportError("The module path has an untrusted Windows owner or write grant.")
            return handle

        with ExitStack() as stack:
            # Retain directory handles without FILE_SHARE_DELETE while opening children.
            parent = root
            open_checked(stack, parent, directory=True)
            for part in relative.parts[:-1]:
                parent /= part
                open_checked(stack, parent, directory=True)
            handle = open_checked(stack, parent / relative.name)
            fd = msvcrt.open_osfhandle(int(handle), os.O_RDONLY | os.O_BINARY)
            handle.Detach()  # The descriptor now owns the checked handle.
            with os.fdopen(fd, "rb") as source:
                return source.read()
    except pywintypes.error as exc:
        raise ImportError("Cannot safely open the Windows module path.") from exc


def _read_source(root, relative):
    root, relative = Path(root), Path(relative)
    if (not root.is_absolute() or ".." in root.parts or relative.anchor
            or relative.suffix != ".py" or ".." in relative.parts
            or any(":" in part or "\\" in part for part in relative.parts)):
        raise ImportError("Expected a Python source path inside the checkout.")
    try:
        if os.name == "nt":
            return _read_windows(root, relative)
        if os.name == "posix":
            return _read_posix(root, relative)
    except OSError as exc:
        raise ImportError(f"Cannot safely open checkout module {relative.as_posix()}.") from exc
    raise ImportError("Module path verification is unavailable on this platform.")


def verify_bootstrap(root, source):
    """Check the pinned helper's installation before loading any dependencies."""
    actual = _read_source(root, "core/security/trusted_module.py")
    if actual.replace(b"\r\n", b"\n") != source:
        raise ImportError("The FSCR module loader changed during startup.")


def load_trusted_module(root, relative, name, *, local_imports=None):
    """Read and compile checked source, ignoring bytecode and cached modules."""
    source = _read_source(root, relative)
    path = str(Path(root) / relative)
    module = module_from_spec(ModuleSpec(name, loader=None, origin=path))
    module.__file__ = path
    if local_imports:
        def import_local(target, globals=None, locals=None, fromlist=(), level=0):
            if level == 0 and target in local_imports:
                return local_imports[target]
            return builtins.__import__(target, globals, locals, fromlist, level)

        module.__dict__["__builtins__"] = dict(vars(builtins), __import__=import_local)

    previous = sys.modules.get(name)
    old_path = sys.path[:]
    sys.modules[name] = module
    try:
        exec(compile(source, path, "exec", dont_inherit=True), module.__dict__)
    except BaseException:
        if previous is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = previous
        raise
    finally:
        sys.path[:] = old_path
    return module
