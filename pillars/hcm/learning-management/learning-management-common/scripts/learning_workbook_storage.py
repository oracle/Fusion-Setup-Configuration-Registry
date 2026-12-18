"""Private workbook staging with POSIX ownership or Windows SID/DACL checks."""

from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import stat
import sys
import tempfile
from types import SimpleNamespace


def is_windows():
    return sys.platform == 'win32'


def _windows_api():
    try:
        import win32api
        import win32con
        import win32file
        import win32security
        import ntsecuritycon
    except ImportError as exc:
        raise OSError('Private Windows workbook staging requires pywin32 in this Python environment') from exc
    return SimpleNamespace(api=win32api, constants=win32con, files=win32file,
                           security=win32security, rights=ntsecuritycon)


def _user_sid(api):
    token = api.security.OpenProcessToken(api.api.GetCurrentProcess(), api.constants.TOKEN_QUERY)
    try:
        return api.security.GetTokenInformation(token, api.security.TokenUser)[0]
    finally:
        token.Close()


def _private_acl(api, user_sid, *, directory):
    acl = api.security.ACL()
    flags = api.constants.OBJECT_INHERIT_ACE | api.constants.CONTAINER_INHERIT_ACE if directory else 0
    system_sid = api.security.CreateWellKnownSid(api.security.WinLocalSystemSid, None)
    for sid in (user_sid,) if user_sid == system_sid else (user_sid, system_sid):
        acl.AddAccessAllowedAceEx(api.security.ACL_REVISION_DS, flags, api.rights.FILE_ALL_ACCESS, sid)
    return acl


def _check_acl(path, *, directory):
    api = _windows_api()
    user_sid = _user_sid(api)
    security = api.security
    descriptor = security.GetNamedSecurityInfo(str(path), security.SE_FILE_OBJECT,
        security.OWNER_SECURITY_INFORMATION | security.DACL_SECURITY_INFORMATION)
    if descriptor.GetSecurityDescriptorOwner() != user_sid:
        raise ValueError('Private workbook storage must be owned by the current user')
    control, _ = descriptor.GetSecurityDescriptorControl()
    if directory and not control & security.SE_DACL_PROTECTED:
        raise ValueError('Private workbook directory requires a protected DACL')
    acl = descriptor.GetSecurityDescriptorDacl()
    if acl is None or not acl.GetAceCount():
        raise ValueError('Private workbook storage requires a nonempty DACL')
    system_sid = security.CreateWellKnownSid(security.WinLocalSystemSid, None)
    inherited = security.INHERITED_ACE
    inheritance = api.constants.OBJECT_INHERIT_ACE | api.constants.CONTAINER_INHERIT_ACE
    user_access = False
    for index in range(acl.GetAceCount()):
        ace = acl.GetAce(index)
        if len(ace) != 3:
            raise ValueError('Unsupported private workbook ACE')
        (kind, flags), mask, sid = ace
        if (kind != security.ACCESS_ALLOWED_ACE_TYPE or sid not in (user_sid, system_sid)
                or mask != api.rights.FILE_ALL_ACCESS or flags & ~(inheritance | inherited)
                or directory and flags & inheritance != inheritance):
            raise ValueError('Private workbook DACL must grant inheritable access only to the current user and SYSTEM')
        user_access |= sid == user_sid
    if not user_access:
        raise ValueError('Private workbook DACL does not grant current-user access')
    return api, user_sid


def _path(path):
    path = Path(os.path.abspath(Path(path).expanduser()))
    if is_windows():
        for parent in reversed((path, *path.parents)):
            try:
                info = parent.lstat()
            except FileNotFoundError:
                continue
            if getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError('Reparse points are not allowed in private workbook paths')
    return path


def _owned(path, *, directory=False):
    path = _path(path)
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
            or not directory and info.st_nlink != 1):
        raise ValueError('Private workbook storage requires a real directory or single-link regular file')
    if is_windows():
        _check_acl(path, directory=directory)
    elif info.st_uid != os.getuid():
        raise ValueError('Private workbook storage must be owned by the current user')
    return path, info


def validate_directory(path):
    path, info = _owned(path, directory=True)
    if not is_windows() and stat.S_IMODE(info.st_mode) != 0o700:
        raise ValueError('Private workbook directory requires mode 0700')
    return path


def validate_file(path):
    path, info = _owned(path)
    if not is_windows() and stat.S_IMODE(info.st_mode) != 0o600:
        raise ValueError('Private workbook file requires mode 0600')
    return path


def secure_file(path):
    path, _ = _owned(path)
    validate_directory(path.parent)
    if is_windows():
        api, user_sid = _check_acl(path, directory=False)
        security = api.security
        security.SetNamedSecurityInfo(str(path), security.SE_FILE_OBJECT,
            security.DACL_SECURITY_INFORMATION | security.PROTECTED_DACL_SECURITY_INFORMATION,
            None, None, _private_acl(api, user_sid, directory=False), None)
    else:
        path.chmod(0o600)
    return validate_file(path)


def create_directory(*, prefix, directory=None):
    if not prefix or Path(prefix).name != prefix or '/' in prefix or '\\' in prefix:
        raise ValueError('Private workbook directory prefix must be a simple name')
    parent = _path(directory if directory is not None else tempfile.gettempdir())
    if is_windows():
        api = _windows_api()
        user_sid = _user_sid(api)
        descriptor = api.security.SECURITY_DESCRIPTOR()
        descriptor.SetSecurityDescriptorOwner(user_sid, False)
        descriptor.SetSecurityDescriptorDacl(True, _private_acl(api, user_sid, directory=True), False)
        descriptor.SetSecurityDescriptorControl(api.security.SE_DACL_PROTECTED, api.security.SE_DACL_PROTECTED)
        attributes = api.security.SECURITY_ATTRIBUTES()
        attributes.SECURITY_DESCRIPTOR = descriptor
        attributes.bInheritHandle = False
        path = parent / (prefix + secrets.token_hex(16))
        api.files.CreateDirectory(str(path), attributes)
    else:
        path = Path(tempfile.mkdtemp(prefix=prefix, dir=parent))
        path.chmod(0o700)
    return validate_directory(path)


def remove_directory(path):
    path = validate_directory(path)
    children = list(path.iterdir())
    for child in children:
        _owned(child)
    for child in children:
        _owned(child)
        child.unlink()
    path.rmdir()


@contextmanager
def temporary_directory(*, prefix, directory=None):
    path = create_directory(prefix=prefix, directory=directory)
    try:
        yield path
    finally:
        remove_directory(path)


def publish_file(source, destination):
    source = validate_file(source)
    destination = _path(destination)
    try:
        _owned(destination)
    except FileNotFoundError:
        pass
    source.replace(destination)
    validate_file(destination)
