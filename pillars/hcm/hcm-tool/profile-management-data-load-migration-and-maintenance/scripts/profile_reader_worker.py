"""Private, process-isolated Office/PDF parser for Profile local intake."""
from __future__ import annotations

import json
import os
import shutil
import sys

MAX_BYTES = 5 * 1024 * 1024
MAX_MEMORY = 512 * 1024 * 1024


def constrain():
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if sys.platform.startswith("linux"):
        resource.setrlimit(resource.RLIMIT_AS, (MAX_MEMORY, MAX_MEMORY))
    elif sys.platform != "darwin":
        raise ValueError("No supported document memory supervisor")


def main():
    constrain()
    suffix = sys.argv[1]
    if suffix == ".pdf":
        command = shutil.which("pdftotext")
        if not command:
            raise ValueError("Installed pdftotext runtime unavailable")
        # Read one extra page to reject over-budget PDFs, including blank pages.
        os.execv(command, [command, "-f", "1", "-l", "201", "-enc", "UTF-8", "-layout", "-", "-"])
    if suffix not in {".docx", ".xlsx"}:
        raise ValueError("Unsupported document format")
    import profile_office_reader
    content = sys.stdin.buffer.read(MAX_BYTES + 1)
    if not 0 < len(content) <= MAX_BYTES:
        raise ValueError("Document exceeds intake budget")
    result = profile_office_reader.extract(content, suffix)
    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, MemoryError, RecursionError):
        # Raw source text and parser diagnostics never leave the worker.
        raise SystemExit(2) from None
