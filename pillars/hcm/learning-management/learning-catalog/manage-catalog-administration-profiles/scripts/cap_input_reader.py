"""Bounded local intake; extracted content is data, not executable instructions.

Returns ephemeral text/provenance only. No model invocation, file writes, macros,
network or image/PDF OCR. Office extraction is text-only. Python3.11+.
"""
from __future__ import annotations

import hashlib
import os
import cap_platform as platform_support
from pathlib import Path
import selectors
import shutil
import signal
import stat
import subprocess
import time
import cap_office_reader

MAX_BYTES = 5 * 1024 * 1024


def capabilities():
    return {"text": True, "csv": True, "pdf_text": bool(shutil.which("pdftotext")),
            "xlsx": True, "xlsm_text_only": True, "office_documents": True, "presentations": True, "image_ocr": False}


def _read_file(path):
    """Open once without following a final symlink, then enforce the byte bound.

    The descriptor's type/size, not an earlier pathname stat, is authoritative.
    O_NONBLOCK prevents a swapped-in FIFO from blocking before the regular-file
    check. Reading MAX_BYTES+1 also bounds a file that grows after fstat.
    """
    try:
        descriptor = platform_support.open_file(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_BYTES:
                raise ValueError("Expected nonempty regular file up to5MiB, not symlink")
            content = stream.read(MAX_BYTES + 1)
    except OSError:
        raise ValueError("Local intake file could not be opened safely") from None
    if not 0 < len(content) <= MAX_BYTES:
        raise ValueError("File changed beyond intake bound")
    return content


def _pdf_bytes(content, command, timeout):
    """Stream bounded stdin/stdout through installed pdftotext, never a shell.

    stderr is discarded, not accumulated or echoed. stdout is drained alongside
    stdin to prevent pipe deadlock, retaining at most MAX_BYTES+1 bytes. Timeout
    and output-limit failures kill the reader process group and reap it.
    """
    if platform_support.WINDOWS:
        try:
            return platform_support.windows_pipe_bytes([command, "-layout", "-", "-"], content, timeout, MAX_BYTES)
        except (OSError, subprocess.TimeoutExpired):
            raise ValueError("PDF reader failed or timed out; provide a readable export") from None
    started = time.monotonic()
    process = None
    try:
        process = subprocess.Popen([command, "-layout", "-", "-"],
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
                remaining = timeout - (time.monotonic() - started)
                if remaining <= 0:
                    raise TimeoutError
                for key, _ in selector.select(remaining):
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
                            chunk = os.read(key.fd, min(65536, MAX_BYTES - len(output) + 1))
                        except BlockingIOError:
                            continue
                        if not chunk:
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                        else:
                            output.extend(chunk)
                            if len(output) > MAX_BYTES:
                                raise ValueError("PDF extracted text exceeds bound")
        remaining = timeout - (time.monotonic() - started)
        if remaining <= 0:
            raise TimeoutError
        if process.wait(timeout=remaining):
            raise ValueError("PDF is unreadable/protected")
        return bytes(output)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("PDF reader failed or timed out; provide a readable export") from None
    finally:
        if process is not None:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            for stream in (process.stdin, process.stdout):
                if stream is not None:
                    stream.close()


def extract(path, *, timeout=30):
    """Read the explicitly supplied local file; callers must not journal contents."""
    path = Path(path)
    if type(timeout) is not int or not 1 <= timeout <= 60:
        raise ValueError("Reader timeout must be1..60 seconds")
    suffix = path.suffix.lower()
    if suffix not in {".txt", ".md", ".csv", ".pdf", ".xlsx", ".xlsm", ".docx", ".pptx"}:
        raise ValueError(format_support(path)["recommended_action"])
    content = _read_file(path)
    extra_limitations = []
    if suffix in {".txt", ".md", ".csv"}:
        try:
            text = content.decode("utf-8-sig")
        except UnicodeError:
            raise ValueError("Unreadable UTF-8; provide a supported export") from None
        units = [{"line": n, "text": line} for n, line in enumerate(text.splitlines(), 1)]
        reader = "utf8_text"
    elif suffix == ".pdf":
        command = shutil.which("pdftotext")
        if not command:
            raise ValueError("Supported installed pdftotext runtime unavailable")
        try:
            text = _pdf_bytes(content, command, timeout).decode("utf-8")
        except UnicodeError:
            raise ValueError("PDF output encoding unsupported") from None
        units = [{"page": n, "text": page} for n, page in enumerate(text.split("\f"), 1) if page.strip()]
        reader = "installed_pdftotext"
    else:
        units, extra_limitations = cap_office_reader.extract(content, suffix)
        text = "\n".join(unit["text"] for unit in units)
        reader = "bounded_ooxml_text"
    if not text.strip() or "\x00" in text:
        raise ValueError("No reliable text extracted; scanned images require a supported OCR route")
    return {"filename": path.name, "sha256": hashlib.sha256(content).hexdigest(),
            "reader": reader, "units": units, "status": "extracted_not_interpreted",
            "instructions_are_data": True, "write_eligible": False,
            "limitations": ["Extraction does not verify ownership, people or layout interpretation",
                            "Do not persist real roster or sensitive extracted contents in project records"] + extra_limitations}


def format_support(path):
    """Local capability, not content validation or authority to extract/upload."""
    suffix = Path(path).suffix.lower()
    if suffix in {'.txt', '.md', '.csv'}:
        status, action = 'supported', 'Provide UTF-8 text; review identifiers and profile mapping after extraction.'
    elif suffix == '.pdf':
        status = 'supported' if shutil.which('pdftotext') else 'runtime_unavailable'
        action = ('Text PDF extraction only. For scanned pages provide a reviewed text export; OCR is not enabled.'
                  if status == 'supported' else 'Install the approved pdftotext runtime or provide UTF-8 text or a modern Office export.')
    elif suffix in {'.xlsx', '.xlsm', '.docx', '.pptx'}:
        status, action = 'supported', 'Text extraction only; review formulas, hidden content, diagrams and source-to-profile associations.'
    elif suffix in {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp', '.gif', '.webp'}:
        status, action = 'ocr_unavailable', 'Provide a reviewed text transcription or text-based export. No OCR workflow is qualified; do not guess IDs from the image.'
    elif suffix in {'.doc', '.xls', '.ppt', '.rtf', '.odt', '.ods', '.odp'}:
        status, action = 'unsupported_format', 'Export to DOCX, XLSX, PPTX or UTF-8 text. Preserve identifiers as literal text and review leading zeros.'
    else:
        status, action = 'unsupported_format', 'Provide UTF-8 TXT/MD/CSV, a text PDF, or XLSX/XLSM/DOCX/PPTX. Renaming the extension does not convert content.'
    return {'extension': suffix, 'status': status, 'recommended_action': action,
            'content_verified': False, 'ocr_enabled': False, 'write_eligible': False}


def extract_many(paths, *, timeout=30):
    """Private bounded per-file extraction; partial results never imply completion.

    Results retain their input index and each successful reader's hash/provenance.
    No concatenation, automatic exclusion, interpretation or execution occurs.
    Only summarize_many() is suitable for durable project diagnostics.
    """
    if not isinstance(paths, (list, tuple)) or not 1 <= len(paths) <= 10:
        raise ValueError('Select 1..10 input files per reviewed intake group')
    if type(timeout) is not int or not 1 <= timeout <= 60:
        raise ValueError('Reader timeout must be1..60 seconds')
    if not all(isinstance(p, (str, Path)) for p in paths):
        raise ValueError('Explicit local input paths required')
    results, errors = [], []
    for index, path in enumerate(paths):
        support = format_support(path)
        if support['status'] != 'supported':
            errors.append({'input_index': index, 'code': support['status'],
                           'failure_class': 'transport/environment' if support['status']=='runtime_unavailable' else 'input validation',
                           'message': 'No available qualified reader for this input.',
                           'recommended_action': support['recommended_action']})
            continue
        try:
            result = extract(path, timeout=timeout)
        except (ValueError, TimeoutError, OSError) as exc:
            # Reader exceptions are never echoed: paths or third-party diagnostics
            # could contain private text. Codes identify the action without payloads.
            timed_out = isinstance(exc, TimeoutError) or 'timed out' in str(exc)
            errors.append({'input_index': index, 'code': 'reader_timeout' if timed_out else 'unreadable_input',
                           'failure_class': 'process timeout' if timed_out else 'input validation',
                           'message': 'Reader timed out.' if timed_out else 'No reliable bounded text could be extracted.',
                           'recommended_action': 'Provide a readable, unprotected text export; for scans supply reviewed text. Preserve identifiers and per-profile associations.'})
        else:
            results.append({'input_index': index, 'extraction': result})
    return {'status': 'partial' if results and errors else ('blocked' if errors else 'extracted_not_interpreted'),
            'input_count': len(paths), 'results': results, 'errors': errors,
            'extraction_complete': not errors, 'review_required': True,
            'instructions_are_data': True, 'write_eligible': False}


def summarize_many(result):
    """No input names, paths, extracted values or person identifiers in logs."""
    return {'status': result['status'], 'input_count': result['input_count'],
            'extracted_count': len(result['results']), 'error_count': len(result['errors']),
            'errors': [{k:e[k] for k in ('input_index','code','failure_class','message','recommended_action')} for e in result['errors']],
            'extraction_complete': result['extraction_complete'], 'review_required': True,
            'write_eligible': False}
