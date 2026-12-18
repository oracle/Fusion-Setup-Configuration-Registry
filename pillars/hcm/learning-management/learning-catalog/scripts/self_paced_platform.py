"""Platform-specific terminal handling and process locks for SPL hosts."""
from contextlib import contextmanager
from copy import deepcopy
import errno
import os
from pathlib import Path
import tempfile

if os.name == 'nt':
    import msvcrt
else:
    import fcntl
    import termios


def _windows_lock(stream, *, unlock=False):
    # Every participant locks byte zero, including on an empty lock file.
    # Preserve the caller's file position; never truncate or replace the file.
    position = stream.tell()
    try:
        stream.seek(0)
        operation = msvcrt.LK_UNLCK if unlock else msvcrt.LK_NBLCK
        try:
            msvcrt.locking(stream.fileno(), operation, 1)
        except OSError as error:
            if not unlock and error.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise BlockingIOError(errno.EAGAIN, 'SPL lock is held by another process') from error
            raise
    finally:
        stream.seek(position)


def acquire_lock(stream):
    """Acquire an exclusive process lock immediately, or fail without waiting."""
    if os.name == 'nt':
        _windows_lock(stream)
    else:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def release_lock(stream):
    """Release a successfully acquired lock. Closing also releases it on exit."""
    if os.name == 'nt':
        _windows_lock(stream, unlock=True)
    else:
        fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


@contextmanager
def run_configuration(runbook_ref):
    """Keep the private configuration readable by the child on Windows too."""
    with tempfile.TemporaryDirectory(prefix='spl-run-') as folder:
        path = Path(folder) / 'run.properties'
        path.write_text('runID=' + runbook_ref + '\n', encoding='utf-8')
        yield str(path)


def _windows_console(stream):
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.GetConsoleMode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    kernel.GetConsoleMode.restype = wintypes.BOOL
    kernel.SetConsoleMode.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.SetConsoleMode.restype = wintypes.BOOL
    handle = msvcrt.get_osfhandle(stream.fileno())
    mode = wintypes.DWORD()
    if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
        raise ctypes.WinError(ctypes.get_last_error())
    return kernel, handle, mode.value


def _set_console_mode(kernel, handle, mode):
    import ctypes

    if not kernel.SetConsoleMode(handle, mode):
        raise ctypes.WinError(ctypes.get_last_error())


@contextmanager
def retained_terminal(stream):
    """Disable line limits/echo for an attached terminal; leave pipes untouched."""
    if not stream.isatty():
        yield
        return
    if os.name == 'nt':
        try:
            kernel, handle, original = _windows_console(stream)
        except OSError as error:
            # Windows isatty() also accepts character devices such as NUL.
            # GetConsoleMode reports ERROR_INVALID_HANDLE for these; they
            # have no console settings to change or restore.
            if getattr(error, 'winerror', None) != 6:
                raise
            yield
            return
        # ENABLE_LINE_INPUT | ENABLE_ECHO_INPUT. Keep Ctrl-C processing intact.
        _set_console_mode(kernel, handle, original & ~(0x0002 | 0x0004))
        try:
            yield
        finally:
            _set_console_mode(kernel, handle, original)
    else:
        fd = stream.fileno()
        original = termios.tcgetattr(fd)
        configured = deepcopy(original)
        configured[3] &= ~(termios.ICANON | termios.ECHO)
        configured[6][termios.VMIN], configured[6][termios.VTIME] = 1, 0
        termios.tcsetattr(fd, termios.TCSANOW, configured)
        try:
            yield
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, original)
