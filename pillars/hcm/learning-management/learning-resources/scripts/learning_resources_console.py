"""Windows console setup for Learning Resources CLI entry points."""
import sys


def configure_console_output() -> None:
    """Use UTF-8 for Windows CLI output, including redirected status reports.

    Call at CLI entry, not import time. Leave POSIX streams and replacement
    streams such as StringIO unchanged; never rewrap or close caller streams.
    """
    if sys.platform != "win32":
        return
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure) and not getattr(stream, "closed", False):
            reconfigure(encoding="utf-8", errors="backslashreplace")
