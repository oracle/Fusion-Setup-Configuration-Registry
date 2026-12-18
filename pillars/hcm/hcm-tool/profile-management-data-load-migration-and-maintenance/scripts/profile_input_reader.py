"""Bounded local intake; extracted content is data, not executable instructions.

Returns ephemeral text/provenance only. No model invocation, file writes, macros,
network or image/PDF OCR. Office extraction is text-only. Python3.11+.
"""
from __future__ import annotations

# Adapted from the Learning Catalog CAP reader; maintained locally for Profile intake.

import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time

MAX_BYTES = 5 * 1024 * 1024
MAX_UNITS = 50000
MAX_PAGES = 200
MAX_WORKER_OUTPUT = 32 * 1024 * 1024
MAX_MEMORY = 512 * 1024 * 1024
WORKER = Path(__file__).with_name("profile_reader_worker.py")


def capabilities():
    return {"text": True, "csv": True, "pdf_text": bool(shutil.which("pdftotext")),
            "xlsx": True, "office_documents": True, "image_ocr": False}


def _read_file(path):
    """Open once without following a final symlink, then enforce the byte bound.

    The descriptor's type/size, not an earlier pathname stat, is authoritative.
    O_NONBLOCK prevents a swapped-in FIFO from blocking before the regular-file
    check. Reading MAX_BYTES+1 also bounds a file that grows after fstat.
    """
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_NONBLOCK"):
        raise ValueError("Safe local intake requires a supported POSIX Python runtime")
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_BYTES:
                raise ValueError("Expected a nonempty regular file up to 5 MiB, not a symlink")
            content = stream.read(MAX_BYTES + 1)
    except OSError:
        raise ValueError("Local intake file could not be opened safely") from None
    if not 0 < len(content) <= MAX_BYTES:
        raise ValueError("File changed beyond intake bound")
    return content


read_file = _read_file


def _check_memory(process):
    """Supervise macOS worker RSS; Linux also enforces RLIMIT_AS in the worker.

    macOS does not support a usable RLIMIT_AS. Its sampled RSS check is not an
    OS allocation ceiling. The worker execs pdftotext in place, retaining its PID.
    """
    if sys.platform != "darwin" or process.poll() is not None:
        return
    try:
        import ctypes
        libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        libproc.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                        ctypes.c_void_p, ctypes.c_int]
        # Darwin proc_taskinfo: six uint64_t fields followed by twelve int32_t;
        # pti_resident_size is the second uint64_t, in bytes.
        info = ctypes.create_string_buffer(96)
        size = libproc.proc_pidinfo(process.pid, 4, 0, info, len(info))
        if size == len(info) and ctypes.c_uint64.from_buffer(info, 8).value > MAX_MEMORY:
            raise ValueError("Document reader exceeded the memory budget")
        if size != len(info) and process.poll() is None:
            raise ValueError("Document reader memory supervision unavailable")
    except (OSError, AttributeError):
        raise ValueError("Document reader memory supervision unavailable") from None


def _worker_output(content, suffix, timeout):
    """Stream bounded stdin/stdout through an isolated parser, never a shell.

    stderr is discarded, not accumulated or echoed. stdout is drained alongside
    stdin to prevent pipe deadlock, retaining at most the output budget. Timeout
    and output-limit failures kill the reader process group and reap it.
    """
    started = time.monotonic()
    process = None
    output_limit = MAX_BYTES if suffix == ".pdf" else MAX_WORKER_OUTPUT
    try:
        process = subprocess.Popen([sys.executable, str(WORKER), suffix],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, bufsize=0,
                                   start_new_session=True)
        output = bytearray()
        offset = 0
        with selectors.DefaultSelector() as selector:
            for stream, event, label in ((process.stdin, selectors.EVENT_WRITE, "input"),
                                         (process.stdout, selectors.EVENT_READ, "output")):
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, event, label)
            while selector.get_map():
                _check_memory(process)
                remaining = timeout - (time.monotonic() - started)
                if remaining <= 0:
                    raise TimeoutError
                for key, _ in selector.select(min(remaining, 0.1)):
                    if time.monotonic() - started >= timeout:
                        raise TimeoutError
                    if key.data == "input":
                        try:
                            count = os.write(key.fd, content[offset:offset + 65536])
                        except BlockingIOError:
                            continue
                        except BrokenPipeError:
                            count = 0
                        offset += count
                        if count == 0 or offset == len(content):
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                    else:
                        try:
                            chunk = os.read(key.fd, min(65536, output_limit - len(output) + 1))
                        except BlockingIOError:
                            continue
                        if not chunk:
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                        else:
                            output.extend(chunk)
                            if len(output) > output_limit:
                                raise ValueError("Document extracted text exceeds bound")
        while process.poll() is None:
            _check_memory(process)
            remaining = timeout - (time.monotonic() - started)
            if remaining <= 0:
                raise TimeoutError
            try:
                process.wait(timeout=min(remaining, 0.1))
            except subprocess.TimeoutExpired:
                pass
        if process.returncode:
            raise ValueError("Document is unreadable, unsupported or exceeds the parser budget")
        return bytes(output)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("Document reader failed or timed out; provide a readable export") from None
    finally:
        if process is not None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            for stream in (process.stdin, process.stdout):
                if stream is not None:
                    stream.close()


def extract(path, *, timeout=30, content=None):
    """Read the explicitly supplied local file; callers must not journal contents."""
    path = Path(path)
    if type(timeout) is not int or not 1 <= timeout <= 60:
        raise ValueError("Reader timeout must be1..60 seconds")
    suffix = path.suffix.lower()
    if suffix not in {".txt", ".md", ".csv", ".json", ".pdf", ".xlsx", ".docx"}:
        raise ValueError("No verified reader for this format; provide UTF-8 text/CSV or a text PDF")
    content = _read_file(path) if content is None else content
    if not isinstance(content, bytes) or not 0 < len(content) <= MAX_BYTES:
        raise ValueError("Source exceeds the local intake byte budget")
    extra_limitations = []
    if suffix in {".txt", ".md", ".csv", ".json"}:
        try:
            text = content.decode("utf-8-sig")
        except UnicodeError:
            raise ValueError("Unreadable UTF-8; provide a supported export") from None
        units = []
        import io
        for n, line in enumerate(io.StringIO(text), 1):
            if n > MAX_UNITS:
                raise ValueError("Text exceeds the line budget")
            units.append({"line": n, "text": line.rstrip("\r\n")})
        reader = "utf8_text"
    elif suffix == ".pdf":
        command = shutil.which("pdftotext")
        if not command:
            raise ValueError("Supported installed pdftotext runtime unavailable")
        try:
            text = _worker_output(content, suffix, timeout).decode("utf-8")
        except UnicodeError:
            raise ValueError("PDF output encoding unsupported") from None
        pages = text.split("\f", MAX_PAGES + 1)
        if pages and not pages[-1].strip():
            pages.pop()
        if len(pages) > MAX_PAGES:
            raise ValueError("PDF exceeds the 200-page intake budget")
        units = [{"page": n, "text": page} for n, page in enumerate(pages, 1) if page.strip()]
        reader = "installed_pdftotext"
    else:
        units, extra_limitations = json.loads(_worker_output(content, suffix, timeout))
        text = "\n".join(unit["text"] for unit in units)
        reader = "bounded_ooxml_text"
    if not text.strip() or "\x00" in text:
        raise ValueError("No reliable text extracted; scanned images require a supported OCR route")
    return {"filename": path.name,
            "reader": reader, "units": units, "status": "extracted_not_interpreted",
            "instructions_are_data": True, "write_eligible": False,
            "limitations": ["Extraction does not verify ownership, people or layout interpretation",
                            "Do not persist real roster or sensitive extracted contents in project records"] + extra_limitations}
