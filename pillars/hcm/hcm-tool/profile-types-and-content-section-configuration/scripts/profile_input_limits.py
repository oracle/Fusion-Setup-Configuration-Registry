"""Profile-local bounded archive and coordinate admission.

Like Learning's learning_processing adapter, reuse Core's terminable parser
and actual-decompression accounting. Capture checked members once; downstream
CRC checks and repeated reads never inflate the input again. No Fusion calls.
"""
from __future__ import annotations

import contextvars
import functools
import hashlib
import io
import time
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "core/data-loader/scripts"))
import processing_limits as core

# Local ceilings cannot be increased by environment configuration.
CEILINGS = {
    "file.maxBytes": 20 * 1024 * 1024,
    "zip.maxCompressedBytes": 20 * 1024 * 1024,
    "zip.maxTotalExpandedBytes": 50 * 1024 * 1024,
    "zip.maxEntries": 2000,
    "zip.processingTimeoutSeconds": 30,
    "zip.maxNestedDepth": 0,
    "xlsx.maxXmlPartBytes": 16 * 1024 * 1024,
    "xlsx.maxTotalXmlBytes": 50 * 1024 * 1024,
    "xlsx.maxRowsPerWorksheet": 10000,
    "xlsx.maxColumnsPerWorksheet": 256,
    "xlsx.maxWorksheets": 64,
    "xlsx.maxPopulatedCellsPerWorkbook": 200000,
    "csv.maxRecordsPerFile": 50000,
    "csv.maxFieldsPerRecord": 256,
    "csv.maxFieldBytes": 128 * 1024,
    "csv.maxRecordBytes": 1024 * 1024,
}
MAX_RATIO = 1000
MAX_DENSE_CELLS = 200000


_captures = contextvars.ContextVar("profile_checked_archives", default=None)


def scoped(function):
    """Share immutable captures only for one operation, never across requests."""
    @functools.wraps(function)
    def checked(*args, **kwargs):
        if _captures.get() is not None:
            return function(*args, **kwargs)
        token = _captures.set({})
        try:
            return function(*args, **kwargs)
        finally:
            _captures.reset(token)
    return checked


def coordinates(reference, *, max_column=256, max_row=10000):
    # Borrow CAP's bounded ASCII grammar, before integer conversion.
    if not isinstance(reference, str) or len(reference) > 10:
        raise ValueError("Invalid or excessive worksheet coordinate.")
    match = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,6})", reference)
    if match is None:
        raise ValueError("Invalid worksheet coordinate.")
    column = 0
    for letter in match[1]:
        column = column * 26 + ord(letter) - 64
        if column > min(max_column, 16384):
            raise ValueError("Worksheet column exceeds the supported bounds.")
    row = int(match[2])
    if row > min(max_row, 1048576):
        raise ValueError("Worksheet row exceeds the supported bounds.")
    return row, column


def row_number(value, *, maximum=10000):
    return coordinates("A" + str(value), max_row=maximum)[0]


class CapturedArchive(zipfile.ZipFile):
    def __init__(self, content, members):
        super().__init__(io.BytesIO(content))
        self.members = members

    def read(self, name, pwd=None):
        if pwd:
            raise ValueError("Encrypted Profile archives are unsupported.")
        return self.members[name.filename if isinstance(name, zipfile.ZipInfo) else name]

    def testzip(self):
        # All members already passed actual-byte, CRC and size checks in Core.
        return None

    def open(self, *args, **kwargs):
        raise ValueError("Use captured Profile archive members.")


def _check_capture_deadline(limits, started):
    """Bound the Profile capture across reads, using only public Core contracts."""
    seconds = limits["zip.processingTimeoutSeconds"]
    elapsed = time.monotonic() - started
    if elapsed >= seconds:
        raise core.Error("process-timeout", "Profile ZIP processing deadline exceeded.",
                         response={"failureClass": "process timeout", "limit": seconds,
                                   "observed": elapsed, "source": "Profile ZIP"})


def open_archive(path, error=ValueError):
    try:
        configured = core.current_limits()
        limits = core.Limits(tuple((key, min(value, CEILINGS.get(key, value)))
                                   for key, value in configured.values))
        started = time.monotonic()
        content = core.read_source(Path(path), limits)
        key = (hashlib.sha256(content).digest(), limits)
        cache = _captures.get()
        if cache is not None and key in cache:
            return CapturedArchive(content, cache[key])
        # Metadata admission precedes any CRC scan or decompression.
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            limits.check("zip.maxEntries", len(infos), "Profile ZIP")
            seen, expanded = set(), 0
            for info in infos:
                name = info.filename
                if name.casefold() in seen:
                    raise ValueError("Archive has duplicate member names.")
                if (not name or "\\" in name
                        or PurePosixPath(name).is_absolute() or ":" in name
                        or any(p in {"", ".", ".."} for p in name.rstrip("/").split("/"))):
                    raise ValueError("Archive has an unsafe member path.")
                if (stat.S_ISLNK(info.external_attr >> 16) or info.flag_bits & 1
                        or info.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}):
                    raise ValueError("Encrypted, linked or unsupported Profile ZIP member.")
                seen.add(name.casefold())
                limits.check("file.maxBytes", info.file_size, "Profile ZIP member")
                expanded += info.file_size
                limits.check("zip.maxTotalExpandedBytes", expanded, "Profile ZIP")
                if info.file_size > MAX_RATIO * max(1, info.compress_size):
                    raise ValueError("Profile ZIP member exceeds the expansion ratio limit.")
        with core.GuardedZip(content, "Profile ZIP", limits=limits) as archive:
            members = {}
            for info in archive.infolist():
                _check_capture_deadline(limits, started)
                members[info.filename] = archive.read(info)
            _check_capture_deadline(limits, started)
        # At most three 50 MiB captures per operation. Further captures are
        # still independently bounded; they simply are not retained in cache.
        if cache is not None and len(cache) < 3:
            cache[key] = members
        return CapturedArchive(content, members)
    except (core.Error, OSError, ValueError, RuntimeError, zipfile.BadZipFile,
            NotImplementedError) as exc:
        raise error("Profile archive failed bounded input validation: " + str(exc)) from exc


def xml(archive, member):
    # CAP-style complexity checks while constructing, never after tree allocation.
    class Tree(ET.TreeBuilder):
        def __init__(self):
            super().__init__()
            self.nodes = self.depth = 0

        def start(self, tag, attrs):
            self.nodes += 1
            self.depth += 1
            if self.nodes > 100000 or self.depth > 64:
                raise ValueError("Profile XML exceeds the complexity budget.")
            return super().start(tag, attrs)

        def end(self, tag):
            self.depth -= 1
            return super().end(tag)

    raw = archive.read(member)
    probe = raw.replace(b"\x00", b"").upper()
    if b"<!DOCTYPE" in probe or b"<!ENTITY" in probe:
        raise ValueError("Profile XML declarations are unsupported.")
    return ET.fromstring(raw, parser=ET.XMLParser(target=Tree()))
