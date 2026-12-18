"""OS adapters for catalog files and child processes; no Fusion operations.

POSIX flags/permissions remain authoritative on POSIX. Windows requires pywin32
for handle-based file validation, private ACLs and process-tree containment.
Missing Windows support fails closed; chmod bits are never treated as an ACL.
"""
import errno
import os
from pathlib import Path
import stat
import subprocess
import sys
import threading
import time

WINDOWS = os.name == 'nt'
__all__ = ['WINDOWS', 'owned', 'open_file', 'mkdir_private', 'protect_new_file',
           'sync_directory', 'replace', 'lock_descriptor', 'popen', 'kill_tree',
           'close_process', 'windows_pipe_bytes']


def _api():
    try:
        import win32api, win32con, win32file, win32security, pywintypes
    except ImportError as exc:
        raise RuntimeError('Windows catalog file/process support requires pywin32') from exc
    return win32api, win32con, win32file, win32security, pywintypes


def _sid(api):
    token = api[3].OpenProcessToken(api[0].GetCurrentProcess(), api[1].TOKEN_QUERY)
    try:
        return api[3].GetTokenInformation(token, api[3].TokenUser)[0]
    finally:
        token.Close()


def _security(api):
    security = api[3]
    sid = _sid(api)
    acl = security.ACL()
    for owner in (sid, security.CreateWellKnownSid(security.WinLocalSystemSid, None)):
        acl.AddAccessAllowedAce(security.ACL_REVISION, 0x1F01FF, owner)
    descriptor = security.SECURITY_DESCRIPTOR()
    descriptor.SetSecurityDescriptorOwner(sid, False)
    descriptor.SetSecurityDescriptorDacl(True, acl, False)
    descriptor.SetSecurityDescriptorControl(security.SE_DACL_PROTECTED, security.SE_DACL_PROTECTED)
    attributes = api[4].SECURITY_ATTRIBUTES()
    attributes.SECURITY_DESCRIPTOR = descriptor
    return attributes


def _win_call(function, *args):
    """Keep existing OSError/FileExistsError handling at the pillar boundary."""
    try:
        return function(*args)
    except Exception as error:
        code = getattr(error, 'winerror', None)
        if code is None:
            raise
        import ctypes
        raise ctypes.WinError(code) from None


def _handle(path, access, disposition, *, private=False, directory=False):
    api = _api()
    path = Path(os.path.abspath(path))
    for part in (path, *path.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('Reparse points are not supported for catalog artifacts')
    flags = api[1].FILE_FLAG_OPEN_REPARSE_POINT
    if directory:
        flags |= api[1].FILE_FLAG_BACKUP_SEMANTICS
    handle = _win_call(api[2].CreateFile, str(path), access | api[1].FILE_READ_ATTRIBUTES, api[1].FILE_SHARE_READ | api[1].FILE_SHARE_WRITE,
                             _security(api) if private else None, disposition, flags, None)
    try:
        attributes = api[2].GetFileInformationByHandle(handle)[0]
        if attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or bool(attributes & stat.FILE_ATTRIBUTE_DIRECTORY) != directory:
            raise ValueError('Unexpected catalog artifact type')
        final = api[2].GetFinalPathNameByHandle(handle, 0)
        if final.startswith('\\\\?\\UNC\\'):
            final = '\\\\' + final[8:]
        elif final.startswith('\\\\?\\'):
            final = final[4:]
        if os.path.normcase(os.path.abspath(final)) != os.path.normcase(str(path)):
            raise ValueError('Catalog artifact path changed during open')
        if private:
            _check_acl(handle, api)
        return handle
    except BaseException:
        handle.Close()
        raise


def _check_acl(handle, api, *, owner_only=True):
    security = api[3]
    descriptor = security.GetSecurityInfo(handle, security.SE_FILE_OBJECT,
        security.OWNER_SECURITY_INFORMATION | security.DACL_SECURITY_INFORMATION)
    sid = _sid(api)
    if descriptor.GetSecurityDescriptorOwner() != sid:
        raise ValueError('Catalog artifact must be owned by the current user')
    if not owner_only:
        return
    acl = descriptor.GetSecurityDescriptorDacl()
    if acl is None:
        raise ValueError('Private catalog artifact has unrestricted access')
    allowed = (sid, security.CreateWellKnownSid(security.WinLocalSystemSid, None))
    for index in range(acl.GetAceCount()):
        ace = acl.GetAce(index)
        if ace[0][0] == security.ACCESS_DENIED_ACE_TYPE:
            continue
        if ace[0][0] != security.ACCESS_ALLOWED_ACE_TYPE or (ace[1] and ace[2] not in allowed):
            raise ValueError('Private catalog artifact grants access to another identity')


def owned(path, *, private=False, info=None):
    if not WINDOWS:
        info = info if info is not None else Path(path).stat()
        return info.st_uid == os.getuid() and (not private or info.st_mode & 0o077 == 0)
    api = _api()
    handle = _handle(path, api[1].READ_CONTROL, api[1].OPEN_EXISTING, directory=Path(path).is_dir())
    try:
        _check_acl(handle, api, owner_only=private)
        return True
    finally:
        handle.Close()


def open_file(path, flags, mode=0o600, *, private=False):
    """Return a CRT descriptor; never follow a final link/reparse point."""
    if not WINDOWS:
        if flags & os.O_CREAT:
            return os.open(path, flags | os.O_NOFOLLOW, mode)
        return os.open(path, flags | os.O_NOFOLLOW)
    api = _api()
    import msvcrt
    access = api[1].GENERIC_READ | api[1].READ_CONTROL
    if flags & (os.O_WRONLY | os.O_RDWR):
        access |= api[1].GENERIC_WRITE
    disposition = api[1].CREATE_NEW if flags & os.O_EXCL else (
        api[1].OPEN_ALWAYS if flags & os.O_CREAT else api[1].OPEN_EXISTING)
    handle = _handle(path, access, disposition, private=private)
    raw = handle.Detach()
    try:
        return msvcrt.open_osfhandle(raw, (flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND)) | os.O_BINARY)
    except BaseException:
        api[0].CloseHandle(raw)
        raise


def mkdir_private(path):
    if not WINDOWS:
        Path(path).mkdir(mode=0o700)
    else:
        api = _api()
        _win_call(api[2].CreateDirectory, str(path), _security(api))
        owned(path, private=True)


def sync_directory(path):
    # Windows has no POSIX directory-fsync contract. Each writer flushes its file;
    # replacement below uses Windows' write-through move. Never replay on error.
    if WINDOWS:
        return
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def protect_new_file(path):
    """Restrict a caller-created, still-empty private staging file before writing."""
    if WINDOWS:
        api = _api()
        handle = _handle(path, api[1].READ_CONTROL | api[1].WRITE_DAC, api[1].OPEN_EXISTING)
        try:
            _check_acl(handle, api, owner_only=False)
            descriptor = _security(api).SECURITY_DESCRIPTOR
            api[3].SetSecurityInfo(handle, api[3].SE_FILE_OBJECT,
                api[3].DACL_SECURITY_INFORMATION | api[3].PROTECTED_DACL_SECURITY_INFORMATION,
                None, None, descriptor.GetSecurityDescriptorDacl(), None)
            _check_acl(handle, api)
        finally:
            handle.Close()


def replace(source, destination):
    if WINDOWS:
        api = _api()
        _win_call(api[2].MoveFileEx, str(source), str(destination), api[1].MOVEFILE_REPLACE_EXISTING | api[1].MOVEFILE_WRITE_THROUGH)
    else:
        os.replace(source, destination)


def lock_descriptor(fd, *, unlock=False):
    if not WINDOWS:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_UN if unlock else fcntl.LOCK_EX | fcntl.LOCK_NB)
        return
    import msvcrt
    position = os.lseek(fd, 0, os.SEEK_CUR)
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        try:
            msvcrt.locking(fd, msvcrt.LK_UNLCK if unlock else msvcrt.LK_NBLCK, 1)
        except OSError as error:
            if not unlock and error.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise BlockingIOError(errno.EAGAIN, 'Catalog operation is already running') from error
            raise
    finally:
        os.lseek(fd, position, os.SEEK_SET)


def popen(command, **options):
    if not WINDOWS:
        return subprocess.Popen(command, **options)
    # The bootstrap cannot start the target until it is assigned to our job.
    # os.read consumes exactly the gate byte without buffering request input.
    api = _api()
    import win32job
    if options.get('stdin') != subprocess.PIPE:
        raise ValueError('Contained catalog process requires piped input')
    job = win32job.CreateJobObject(None, None)
    options.pop('start_new_session', None)
    bootstrap = 'import os,subprocess,sys; gate=os.read(0,1); sys.exit(subprocess.call(sys.argv[1:]) if gate==b"!" else 125)'
    process = None
    try:
        limits = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
        limits['BasicLimitInformation']['LimitFlags'] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, limits)
        process = subprocess.Popen([sys.executable, '-c', bootstrap, *command], **options)
        handle = api[0].OpenProcess(api[1].PROCESS_SET_QUOTA | api[1].PROCESS_TERMINATE, False, process.pid)
        try:
            win32job.AssignProcessToJobObject(job, handle)
        finally:
            handle.Close()
        process._catalog_job = job
        process.stdin.write('!' if options.get('text') else b'!')
        process.stdin.flush()
        return process
    except BaseException:
        try:
            if process is not None:
                process.kill()
                process.communicate(timeout=5)
        finally:
            job.Close()
        raise


def kill_tree(process):
    if WINDOWS:
        import win32job
        win32job.TerminateJobObject(process._catalog_job, 1)
    else:
        import signal
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def close_process(process):
    if not WINDOWS:
        return
    job = getattr(process, '_catalog_job', None)
    if job is not None:
        job.Close()


def windows_pipe_bytes(command, content, timeout, limit):
    """Bounded duplex pipes; Windows selectors do not support pipe handles."""
    process = popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL, bufsize=0, start_new_session=True)
    output, errors = bytearray(), []
    done, overflow = threading.Event(), threading.Event()
    def write():
        try:
            view = memoryview(content)
            while view:
                count = process.stdin.write(view[:65536])
                if not count:
                    break
                view = view[count:]
        except BrokenPipeError:
            pass
        except OSError as error:
            errors.append(error)
        finally:
            process.stdin.close()
    def read():
        try:
            while True:
                chunk = process.stdout.read(min(65536, limit - len(output) + 1))
                if not chunk:
                    break
                output.extend(chunk)
                if len(output) > limit:
                    overflow.set()
                    break
        except OSError as error:
            errors.append(error)
        finally:
            done.set()
    workers = [threading.Thread(target=write, daemon=True), threading.Thread(target=read, daemon=True)]
    deadline = time.monotonic() + timeout
    try:
        for worker in workers:
            worker.start()
        if not done.wait(max(0, deadline-time.monotonic())):
            raise TimeoutError('PDF reader timed out')
        if overflow.is_set():
            raise ValueError('PDF extracted text exceeds bound')
        if process.wait(timeout=max(0, deadline-time.monotonic())) or errors:
            raise ValueError('PDF is unreadable/protected')
        return bytes(output)
    finally:
        # Includes descendants still holding a pipe after the bootstrap exits.
        try:
            kill_tree(process)
            process.wait(timeout=5)
            for worker in workers:
                if worker.ident is not None:
                    worker.join(timeout=5)
        finally:
            for stream in (process.stdin, process.stdout):
                stream.close()
            close_process(process)
