"""Local, bounded input processing. No network, disk spill, or approval state.

Workers exchange length-prefixed frames over a private socket. Socket deadlines
cover input transfer, parsing and output transfer; cleanup always joins the child.
Only immutable source bytes and numeric limits are sent to the worker.
"""
from __future__ import annotations

import codecs
import bz2
import lzma
import contextlib
import contextvars
import functools
import hashlib
import io
import itertools
import json
import multiprocessing
import socket
import struct
import sys
import time
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from xml.etree import ElementTree as ET

try:
    from compression import zstd
except ImportError:  # Other ZIP methods remain available on older Python builds.
    zstd = None

try:
    import data_loader_metadata as metadata
except ModuleNotFoundError:
    from scripts import data_loader_metadata as metadata

# CLI and package consumers must share the same ContextVars and limit snapshot.
# Several Data Loader entry points support both import styles in one process.
if __name__ in {"processing_limits", "scripts.processing_limits"}:
    sys.modules.setdefault("processing_limits", sys.modules[__name__])
    sys.modules.setdefault("scripts.processing_limits", sys.modules[__name__])

CONFIG = Path(__file__).resolve().parents[1] / "config/env.properties"
CHUNK = 64 * 1024
KEYS = (
    "file.maxBytes", "zip.maxCompressedBytes", "zip.maxTotalExpandedBytes",
    "zip.maxEntries", "zip.processingTimeoutSeconds", "zip.maxNestedDepth",
    "xlsx.maxRowsPerWorksheet", "xlsx.maxColumnsPerWorksheet", "xlsx.maxWorksheets",
    "csv.maxRecordsPerFile", "csv.maxFieldsPerRecord", "csv.maxFieldBytes",
    "csv.maxRecordBytes", "xlsx.maxXmlPartBytes", "xlsx.maxTotalXmlBytes",
    "xlsx.maxPopulatedCellsPerWorkbook", "xlsx.maxSharedStrings", "xlsx.maxSharedStringBytes",
)
Error = metadata.DataLoadError


@dataclass(frozen=True)
class Limits:
    values: tuple[tuple[str, int], ...]

    def __deepcopy__(self, memo):
        return self

    @functools.cached_property
    def _mapping(self):
        return MappingProxyType(dict(self.values))

    def __getitem__(self, key):
        return self._mapping[key]

    def check(self, key, observed, source):
        if observed > self[key]:
            self.exceeded(key, observed, source)

    def exceeded(self, key, observed, source):
        limit = self[key]
        raise Error("file-validation", f"{source}: {key} limit {limit}; observed {observed}.",
                    response={"property": key, "limit": limit, "observed": observed,
                              "source": str(source), "failureClass": "input validation"})


def read_limits(path=None):
    path = Path(path or CONFIG)
    values = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith(("#", "!")) or "=" not in line:
                continue
            key, value = (part.strip() for part in line.split("=", 1))
            if key not in KEYS:
                continue
            if key in values or not value.isascii() or not value.isdecimal() or len(value) > 18:
                raise Error("input-validation", f"Invalid or duplicate processing property: {key}.")
            number = int(value)
            if number < (0 if key == "zip.maxNestedDepth" else 1):
                raise Error("input-validation", f"Invalid processing property: {key}.")
            values[key] = number
    except (OSError, UnicodeError) as exc:
        raise Error("input-validation", f"Cannot read processing limits: {path}") from exc
    missing = set(KEYS) - values.keys()
    if missing:
        raise Error("input-validation", "Missing processing properties: " + ", ".join(sorted(missing)))
    return Limits(tuple((key, values[key]) for key in KEYS))


_limits = contextvars.ContextVar("data_loader_processing_limits", default=None)
_validated = contextvars.ContextVar("data_loader_validated_archives", default=None)


def current_limits():
    return _limits.get() or read_limits()


@contextlib.contextmanager
def scope(limits=None):
    """Snapshot properties once; nested calls reuse the active session limits."""
    selected = limits or _limits.get() or read_limits()
    token = _limits.set(selected)
    cache_token = _validated.set({}) if _validated.get() is None else None
    try:
        yield selected
    finally:
        _limits.reset(token)
        if cache_token is not None:
            _validated.reset(cache_token)


def scoped(function):
    @functools.wraps(function)
    def wrapped(*args, **kwargs):
        source = args[0] if args else None
        if isinstance(source, (tuple, list)) and source:
            source = source[0]
        with scope(getattr(source, "limits", None)):
            return function(*args, **kwargs)
    return wrapped


def read_source(path, limits=None):
    limits = limits or getattr(path, "limits", None) or current_limits()
    keys = ["file.maxBytes"]
    if path.suffix.lower() in {".zip", ".xlsx"}:
        keys.append("zip.maxCompressedBytes")
    if hasattr(path, "content"):
        data = path.content
        for key in keys:
            limits.check(key, len(data), str(path))
        return data
    with Path(path).open("rb") as stream:
        size = Path(path).stat().st_size
        for key in keys:
            limits.check(key, size, str(path))
        result = io.BytesIO()
        ceiling = min(limits[key] for key in keys)
        while True:
            chunk = stream.read(min(CHUNK, ceiling - result.tell() + 1))
            if not chunk:
                return result.getvalue()
            for key in keys:
                limits.check(key, result.tell() + len(chunk), str(path))
            result.write(chunk)


def _deadline(limits, source, started):
    elapsed = time.monotonic() - started
    if elapsed >= limits["zip.processingTimeoutSeconds"]:
        raise Error("process-timeout", f"{source}: zip.processingTimeoutSeconds limit "
                    f"{limits['zip.processingTimeoutSeconds']}; observed {elapsed:.3f} seconds.",
                    response={"property": "zip.processingTimeoutSeconds", "source": str(source),
                              "limit": limits["zip.processingTimeoutSeconds"], "observed": elapsed,
                              "failureClass": "process timeout"})


@dataclass
class Budget:
    limits: Limits
    source: str
    expanded: int = 0
    entries: int = 0
    started: float = 0

    def __post_init__(self):
        self.started = self.started or time.monotonic()

    def check_time(self):
        _deadline(self.limits, self.source, self.started)


def _central_directory(content, budget, source):
    """Count actual central records before ZipFile allocates its ZipInfo list.

    Use the stdlib's bounded EOCD/ZIP64 decoder, then walk fixed-size headers
    directly in the captured bytes, without copying the central directory.
    """
    end = zipfile._EndRecData(io.BytesIO(content))
    if not end:
        raise zipfile.BadZipFile("File is not a ZIP archive")
    budget.limits.check("zip.maxEntries", budget.entries + end[zipfile._ECD_ENTRIES_TOTAL], source)
    size = end[zipfile._ECD_SIZE]
    start = end[zipfile._ECD_LOCATION] - size
    if end[zipfile._ECD_SIGNATURE] == zipfile.stringEndArchive64:
        start -= zipfile.sizeEndCentDir64 + zipfile.sizeEndCentDir64Locator
    stop = start + size
    if start < 0 or stop > len(content):
        raise zipfile.BadZipFile("Invalid central directory bounds")
    position, count = start, 0
    while position < stop:
        budget.check_time()
        if position + 46 > stop or content[position:position + 4] != b"PK\x01\x02":
            raise zipfile.BadZipFile("Invalid central directory entry")
        name, extra, comment = struct.unpack_from("<HHH", content, position + 28)
        position += 46 + name + extra + comment
        count += 1
        budget.limits.check("zip.maxEntries", budget.entries + count, source)
    if position != stop:
        raise zipfile.BadZipFile("Truncated central directory")
    budget.entries += count


def member_chunks(archive, member, budget, source):
    """Decode actual compressed bytes, never ZipExtFile's size-truncated output.

    ZipFile.open validates local headers, names, overlap and encryption. Its
    shared compressed stream is then consumed with bounded decompressors. The
    stdlib BZIP2/LZMA/Zstandard path does not bound decompressor output, and its
    advertised-size truncation can hide a forged uncompressed length.
    """
    limits = budget.limits
    limits.check("file.maxBytes", member.file_size, source)
    limits.check("zip.maxTotalExpandedBytes", budget.expanded + member.file_size, source)
    is_zstd = member.compress_type == 93
    supported = {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED, zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA, 93}
    if member.compress_type not in supported:
        raise Error("file-validation", f"{source}: unsupported ZIP compression method {member.compress_type}.")
    if is_zstd and (zstd is None or not hasattr(zipfile, "ZIP_ZSTANDARD")):
        raise Error("input-validation", f"{source}: Zstandard ZIP processing requires Python 3.14 or newer with compression.zstd available.")
    observed = checksum = 0
    remaining = member.compress_size
    with archive.open(member) as verified:
        # This is the already-header-validated compressed stream, before the
        # stdlib decoder applies file_size truncation. No extraction is involved.
        raw = verified._fileobj

        def compressed(size):
            nonlocal remaining
            data = raw.read(min(size, remaining))
            remaining -= len(data)
            if not data and remaining:
                raise zipfile.BadZipFile(f"Truncated compressed member: {source}")
            return data

        def capacity():
            return min(CHUNK, limits["file.maxBytes"] - observed + 1,
                       limits["zip.maxTotalExpandedBytes"] - budget.expanded + 1)

        decoder = None
        if member.compress_type == zipfile.ZIP_DEFLATED:
            decoder = zlib.decompressobj(-zlib.MAX_WBITS)
        elif member.compress_type == zipfile.ZIP_BZIP2:
            decoder = bz2.BZ2Decompressor()
        elif member.compress_type == zipfile.ZIP_LZMA:
            header = compressed(4)
            if len(header) != 4 or struct.unpack_from('<H', header, 2)[0] != 5:
                raise zipfile.BadZipFile(f"Invalid LZMA properties: {source}")
            properties = compressed(5)
            if len(properties) != 5 or properties[0] >= 225:
                raise zipfile.BadZipFile(f"Invalid LZMA properties: {source}")
            setting = properties[0]
            dictionary = max(4096, struct.unpack_from('<I', properties, 1)[0])
            limits.check("file.maxBytes", dictionary, f"{source}:LZMA dictionary")
            decoder = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[{
                'id': lzma.FILTER_LZMA1, 'dict_size': dictionary,
                'lc': setting % 9, 'lp': (setting // 9) % 5, 'pb': setting // 45}])
        elif is_zstd:
            # The library expresses its history-window ceiling in powers of two.
            # Round up the configured file limit, with the library's 1 KiB floor.
            parameter = zstd.DecompressionParameter.window_log_max
            lower, upper = parameter.bounds()
            options = {parameter: max(lower, min(upper, (limits['file.maxBytes'] - 1).bit_length()))}
            decoder = zstd.ZstdDecompressor(options=options)

        pending = b''
        while remaining or pending or (decoder is not None and not decoder.eof
                and hasattr(decoder, 'needs_input') and not decoder.needs_input):
            budget.check_time()
            if decoder is None:
                chunk = compressed(capacity())
            elif member.compress_type == zipfile.ZIP_DEFLATED:
                data = pending or compressed(CHUNK)
                chunk = decoder.decompress(data, capacity())
                pending = decoder.unconsumed_tail
            else:
                data = (pending or compressed(CHUNK)) if decoder.needs_input else b''
                pending = b''
                chunk = decoder.decompress(data, max_length=capacity())
            observed += len(chunk)
            budget.expanded += len(chunk)
            limits.check("file.maxBytes", observed, source)
            limits.check("zip.maxTotalExpandedBytes", budget.expanded, source)
            checksum = zlib.crc32(chunk, checksum)
            if chunk:
                yield chunk
            if decoder is not None and decoder.eof:
                if is_zstd and (decoder.unused_data or remaining):
                    # Each frame gets the same memory ceiling; byte budgets and
                    # the deadline span all frames in the ZIP member.
                    pending = decoder.unused_data
                    decoder = zstd.ZstdDecompressor(options=options)
                    continue
                if decoder.unused_data or remaining:
                    raise zipfile.BadZipFile(f"Compressed length does not match member data: {source}")
                break
        eos_required = member.compress_type != zipfile.ZIP_LZMA or bool(member.flag_bits & 2)
        if decoder is not None and eos_required and not decoder.eof:
            raise zipfile.BadZipFile(f"Truncated compressed member: {source}")
        if observed != member.file_size or checksum != member.CRC:
            raise zipfile.BadZipFile(f"Actual size or CRC does not match ZIP metadata: {source}")


def csv_rows_local(chunks, limits, source):
    """Strict RFC-style CSV, accounting before appending decoded field content.

    Field bytes count decoded UTF-8 values. Record bytes count source syntax,
    including embedded newlines, excluding BOM and the terminating CR/LF pair.
    Blank records and the header count toward the record limit.
    """
    decoder = codecs.getincrementaldecoder("utf-8-sig")("strict")
    field = io.StringIO()
    row = []
    state = "start"
    field_bytes = record_bytes = records = 0
    skip_lf = False
    started = time.monotonic()

    def append(character):
        nonlocal field_bytes
        field_bytes += len(character.encode("utf-8"))
        limits.check("csv.maxFieldBytes", field_bytes, f"{source}, record {records + 1}, field {len(row) + 1}")
        field.write(character)

    def finish_field():
        nonlocal field, field_bytes
        limits.check("csv.maxFieldsPerRecord", len(row) + 1, f"{source}, record {records + 1}")
        row.append(field.getvalue())
        field.seek(0)
        field.truncate()
        field_bytes = 0

    for data in itertools.chain(chunks, (None,)):
        _deadline(limits, source, started)
        text = decoder.decode(data or b"", final=data is None)
        for character in text:
            if skip_lf:
                skip_lf = False
                if character == "\n":
                    continue
            end_record = character in "\r\n" and state != "quoted"
            if not end_record:
                record_bytes += len(character.encode("utf-8"))
                limits.check("csv.maxRecordBytes", record_bytes, f"{source}, record {records + 1}")
            if end_record:
                if record_bytes or row or state != "start":
                    finish_field()
                records += 1
                limits.check("csv.maxRecordsPerFile", records, source)
                yield row
                row = []
                state = "start"
                record_bytes = 0
                skip_lf = character == "\r"
            elif state == "quoted":
                if character == '"':
                    state = "after_quote"
                else:
                    append(character)
            elif state == "after_quote":
                if character == '"':
                    append(character)
                    state = "quoted"
                elif character == ",":
                    finish_field()
                    limits.check("csv.maxFieldsPerRecord", len(row) + 1, f"{source}, record {records + 1}")
                    state = "start"
                else:
                    raise Error("file-validation", f"Unable to parse CSV file {source}: invalid character after closing quote in record {records + 1}.")
            elif character == ",":
                finish_field()
                limits.check("csv.maxFieldsPerRecord", len(row) + 1, f"{source}, record {records + 1}")
                state = "start"
            elif character == '"' and state == "start":
                state = "quoted"
            else:
                append(character)
                state = "unquoted"
    if state == "quoted":
        raise Error("file-validation", f"Unable to parse CSV file {source}: unterminated quoted CSV field.")
    if record_bytes or row or state != "start":
        finish_field()
        records += 1
        limits.check("csv.maxRecordsPerFile", records, source)
        yield row


def _coordinates(reference, limits, source):
    import re
    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", reference)
    if not match:
        raise Error("file-validation", f"{source}: invalid XLSX coordinate {reference[:80]}.")
    # Never construct enormous integers from malicious coordinate strings.
    digits = match[2]
    if len(digits) > 100:
        limits.exceeded("xlsx.maxRowsPerWorksheet", f"{digits[:40]}... ({len(digits)} digits)", source)
    row, column = int(digits), 0
    limits.check("xlsx.maxRowsPerWorksheet", row, source)
    if len(match[1]) > 32:
        limits.exceeded("xlsx.maxColumnsPerWorksheet", f"{match[1][:32]}... ({len(match[1])} column letters)", source)
    for char in match[1]:
        column = column * 26 + ord(char) - 64
    limits.check("xlsx.maxColumnsPerWorksheet", column, source)
    return row, column


class XmlScan:
    def __init__(self, limits, source, totals):
        self.limits, self.source, self.totals = limits, source, totals
        self.parser = ET.XMLPullParser(events=("start", "end"))
        self.stack = []
        self.tail = b""
        self.size = 0
        self.worksheet = False
        self.shared_item = False
        self.kind = None
        self.row_position = 0

    def feed(self, chunk):
        self.size += len(chunk)
        self.totals["xml"] += len(chunk)
        self.limits.check("xlsx.maxXmlPartBytes", self.size, self.source)
        self.limits.check("xlsx.maxTotalXmlBytes", self.totals["xml"], self.source)
        # NUL removal also detects UTF-16/32 declarations across chunk boundaries.
        probe = self.tail + chunk.replace(b"\0", b"")
        if b"<!DOCTYPE" in probe or b"<!ENTITY" in probe:
            raise Error("file-validation", f"{self.source}: XML entity/DOCTYPE declarations are forbidden.")
        self.tail = probe[-16:]
        self.parser.feed(chunk)
        for event, element in self.parser.read_events():
            tag = element.tag.rsplit("}", 1)[-1]
            if event == "start":
                if not self.stack:
                    self.kind = tag
                    self.worksheet = tag == "worksheet"
                    if self.worksheet:
                        self.totals["worksheets"] += 1
                        self.limits.check("xlsx.maxWorksheets", self.totals["worksheets"], self.source)
                self.stack.append(element)
                if self.worksheet:
                    if tag == "dimension":
                        for coordinate in element.get("ref", "").split(":"):
                            _coordinates(coordinate, self.limits, self.source)
                    elif tag == "row":
                        self.row_position = (_coordinates("A" + element.get("r"), self.limits, self.source)[0]
                                             if element.get("r") else self.row_position + 1)
                        self.limits.check("xlsx.maxRowsPerWorksheet", self.row_position, self.source)
                    elif tag == "c":
                        row, _column = _coordinates(element.get("r", ""), self.limits, self.source)
                        self.row_position = max(self.row_position, row)
                        self.totals["cells"] += 1
                        self.limits.check("xlsx.maxPopulatedCellsPerWorkbook", self.totals["cells"], self.source)
                if tag == "sheet" and self.kind == "workbook":
                    self.totals["sheet_refs"] += 1
                    self.limits.check("xlsx.maxWorksheets", self.totals["sheet_refs"], self.source)
                if tag == "si" and self.kind == "sst":
                    self.shared_item = True
                    self.totals["strings"] += 1
                    self.limits.check("xlsx.maxSharedStrings", self.totals["strings"], self.source)
            else:
                if tag == "t" and self.shared_item:
                    self.totals["string_bytes"] += len((element.text or "").encode("utf-8"))
                    self.limits.check("xlsx.maxSharedStringBytes", self.totals["string_bytes"], self.source)
                if tag == "si":
                    self.shared_item = False
                self.stack.pop()
                if self.stack:
                    self.stack[-1].remove(element)
                element.clear()

    def close(self):
        self.parser.close()


IGNORED_MACOS_ARCHIVE_DIRECTORIES = frozenset({"_macosx", "__macosx"})
COMPANION_FOLDERS = frozenset({"ClobFiles", "BlobFiles"})


def _is_ignored_macos_archive_member(member_name: str) -> bool:
    """Recognize macOS metadata without discarding unrelated hidden content."""
    parts = member_name.split("/")
    return any(part.casefold() in IGNORED_MACOS_ARCHIVE_DIRECTORIES for part in parts[:-1]) or (
        bool(parts[-1]) and (parts[-1] == ".DS_Store" or parts[-1].startswith("._")))


def _is_ignored_normal_archive_member(member_name: str) -> bool:
    """Omit OS metadata files, without excluding similarly named directories."""
    return _is_ignored_macos_archive_member(member_name) or (
        member_name.rsplit("/", 1)[-1].casefold() in {"desktop.ini", "thumbs.db"})


def _is_hidden_archive_member(member_name: str) -> bool:
    return any(part.startswith(".") and part not in {".", ".."}
               for part in member_name.split("/"))


def _is_companion_member(name: str) -> bool:
    return name.split("/", 1)[0] in COMPANION_FOLDERS and "/" in name


def scan_zip(content, limits, source, budget=None, depth=0, *, inspect_content=True):
    budget = budget or Budget(limits, source)
    limits.check("file.maxBytes", len(content), source)
    limits.check("zip.maxCompressedBytes", len(content), source)
    limits.check("zip.maxNestedDepth", depth, source)
    _central_directory(content, budget, source)
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        infos = archive.infolist()
        # Preflight every entry, including ignored files and directories.
        for item in infos:
            limits.check("file.maxBytes", item.file_size, f"{source}:{item.filename}")
            if item.flag_bits & 1:
                raise Error("file-validation", f"{source}:{item.filename}: encrypted archives are unsupported.")
        limits.check("zip.maxTotalExpandedBytes", budget.expanded + sum(i.file_size for i in infos), source)
        is_xlsx = "xl/workbook.xml" in archive.namelist()
        totals = dict(xml=0, cells=0, strings=0, string_bytes=0, worksheets=0, sheet_refs=0)
        for item in infos:
            label = f"{source}:{item.filename}"
            # Match Loader selection, but never skip decompression/integrity or
            # archive budgets. Attachments remain opaque even inside nested ZIPs.
            inspect_member = inspect_content and not (
                item.is_dir() or _is_ignored_normal_archive_member(item.filename)
                or _is_hidden_archive_member(item.filename) or _is_companion_member(item.filename))
            chunks = iter(member_chunks(archive, item, budget, label))
            first = next(chunks, b"")
            chunks = itertools.chain((first,), chunks)
            nested = first.startswith((b"PK\x03\x04", b"PK\x05\x06"))
            if nested and not item.is_dir():
                limits.check("zip.maxNestedDepth", depth + 1, label)
                data = io.BytesIO()
                for chunk in chunks:
                    limits.check("zip.maxCompressedBytes", data.tell() + len(chunk), label)
                    data.write(chunk)
                scan_zip(data.getvalue(), limits, label, budget, depth + 1, inspect_content=inspect_member)
            elif (inspect_content and is_xlsx and not _is_ignored_normal_archive_member(item.filename)
                  and item.filename.lower().endswith((".xml", ".rels"))):
                # XLSX package parts (including _rels/.rels and dot-named
                # worksheet targets) are XML, not loose hidden business files.
                scanner = XmlScan(limits, label, totals)
                for chunk in chunks:
                    scanner.feed(chunk)
                scanner.close()
            elif inspect_member and item.filename.lower().endswith(".csv"):
                for _row in csv_rows_local(chunks, limits, label):
                    pass
            else:
                for _chunk in chunks:
                    pass


class _Channel:
    """An absolute deadline, including fragmented frames and slow transfers."""
    def __init__(self, sock, deadline):
        self.sock, self.deadline = sock, deadline

    def _remaining(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Parsing deadline expired")
        self.sock.settimeout(remaining)

    def sendall(self, data):
        self._remaining()
        self.sock.sendall(data)

    def recv(self, size):
        self._remaining()
        return self.sock.recv(size)


def _send(sock, content):
    sock.sendall(struct.pack("!I", len(content)))
    sock.sendall(content)


def _receive(sock):
    def exact(count):
        result = bytearray()
        while len(result) < count:
            chunk = sock.recv(count - len(result))
            if not chunk:
                raise EOFError("Parsing worker closed its connection.")
            result.extend(chunk)
        return bytes(result)
    size = struct.unpack("!I", exact(4))[0]
    if size > CHUNK:
        raise Error("file-validation", "Parsing worker exceeded its communication frame limit.")
    return exact(size)


def _send_json(sock, value):
    # Stream serialization instead of creating a second complete JSON string.
    buffer = bytearray()
    for piece in json.JSONEncoder(ensure_ascii=True, separators=(",", ":")).iterencode(value):
        raw = piece.encode("ascii")
        for offset in range(0, len(raw), CHUNK):
            buffer.extend(raw[offset:offset + CHUNK])
            if len(buffer) >= CHUNK:
                _send(sock, buffer[:CHUNK])
                del buffer[:CHUNK]
    if buffer:
        _send(sock, buffer)
    _send(sock, b"")


def _receive_json(sock, ceiling):
    result = io.BytesIO()
    while chunk := _receive(sock):
        if result.tell() + len(chunk) > ceiling:
            raise Error("file-validation", "Parsing worker exceeded its result byte budget.")
        result.write(chunk)
    return json.loads(result.getvalue())


def _worker(sock):
    raw_socket = sock
    try:
        request = _receive_json(sock, CHUNK)
        limits = Limits(tuple(tuple(item) for item in request["limits"]))
        source, operation = request["source"], request["operation"]
        sock = _Channel(sock, time.monotonic() + limits["zip.processingTimeoutSeconds"])
        content = io.BytesIO()
        while chunk := _receive(sock):
            limits.check("file.maxBytes", content.tell() + len(chunk), source)
            content.write(chunk)
        data = content.getvalue()
        del content
        with scope(limits):
            if operation == "zip":
                scan_zip(data, limits, source)
            elif operation == "archive":
                if not request.get("validated"):
                    scan_zip(data, limits, source)
                with zipfile.ZipFile(io.BytesIO(data)) as archive:
                    _send_json(sock, {"ready": True})
                    while True:
                        # Metadata lookups and approval are caller work. Idle
                        # time between bounded reads is not parser execution.
                        raw_socket.settimeout(None)
                        command = _receive_json(raw_socket, CHUNK)
                        sock.deadline = time.monotonic() + limits["zip.processingTimeoutSeconds"]
                        if command.get("close"):
                            break
                        member = archive.infolist()[command["read"]]
                        for chunk in member_chunks(archive, member, Budget(limits, source), f"{source}:{member.filename}"):
                            _send_json(sock, {"data": True})
                            _send(sock, chunk)
                        _send_json(sock, {"member_end": True})
            elif operation == "csv":
                for row in csv_rows_local((data[i:i + CHUNK] for i in range(0, len(data), CHUNK)), limits, source):
                    _send_json(sock, {"row": row})
            elif operation == "xlsx":
                scan_zip(data, limits, source)
                try:
                    import xlsx_sample_workbook as workbook
                except ModuleNotFoundError:
                    from scripts import xlsx_sample_workbook as workbook
                for event in workbook._workbook_events(data, source, request.get("adf_rest_dates", False)):
                    _send_json(sock, event)
            else:
                raise Error("input-validation", "Unsupported local parsing operation.")
        _send_json(sock, {"done": True})
    except BaseException as exc:
        try:
            error = exc if isinstance(exc, Error) else Error("file-validation", f"Unable to parse input: {type(exc).__name__}: {exc}")
            _send_json(sock, {"error": error.as_dict()})
        except (OSError, EOFError):
            pass
    finally:
        raw_socket.close()


def worker_events(operation, content, source, *, limits=None, **options):
    limits = limits or current_limits()
    limits.check("file.maxBytes", len(content), source)
    started = time.monotonic()
    parent, child = socket.socketpair()
    channel = _Channel(parent, started + limits["zip.processingTimeoutSeconds"])
    process = multiprocessing.get_context("spawn").Process(target=_worker, args=(child,), daemon=True)
    try:
        process.start()
        child.close()
        def remaining():
            _deadline(limits, source, started)
            parent.settimeout(max(.001, limits["zip.processingTimeoutSeconds"] - (time.monotonic() - started)))
        remaining()
        _send_json(channel, {"operation": operation, "source": str(source), "limits": limits.values, **options})
        for index in range(0, len(content), CHUNK):
            remaining()
            _send(channel, content[index:index + CHUNK])
        _send(channel, b"")
        while True:
            remaining()
            # Worst-case JSON escaping plus per-cell indexing overhead, bounded
            # by the corresponding input/record/part budget, never by row count.
            ceiling = 6 * (limits["csv.maxRecordBytes"] if operation == "csv" else limits["xlsx.maxXmlPartBytes"]) + CHUNK
            value = _receive_json(channel, ceiling)
            if "error" in value:
                error = value["error"]
                raise Error(error["stage"], error["error"], response=error.get("response"))
            if value.get("done"):
                return
            if value.get("data"):
                value["chunk"] = _receive(channel)
            command = yield value
            if operation == "archive" and (value.get("ready") or value.get("member_end")):
                started = time.monotonic()
                channel.deadline = started + limits["zip.processingTimeoutSeconds"]
                _send_json(channel, command or {"close": True})
    except (TimeoutError, socket.timeout) as exc:
        elapsed = max(time.monotonic() - started, limits["zip.processingTimeoutSeconds"])
        raise Error("process-timeout", f"{source}: zip.processingTimeoutSeconds limit "
                    f"{limits['zip.processingTimeoutSeconds']}; observed {elapsed:.3f} seconds.",
                    response={"failureClass": "process timeout", "property": "zip.processingTimeoutSeconds",
                              "limit": limits["zip.processingTimeoutSeconds"], "observed": elapsed,
                              "source": str(source)}) from exc
    except (EOFError, OSError) as exc:
        raise Error("file-validation", f"{source}: local parsing worker failed before completion.") from exc
    finally:
        parent.close()
        child.close()
        if process.pid is not None:
            process.join(timeout=.1)
            if process.is_alive():
                process.terminate()
                process.join(timeout=1)
            if process.is_alive():
                process.kill()
                process.join()
            process.close()


def csv_rows(content, source):
    with contextlib.closing(worker_events("csv", content, source)) as events:
        for event in events:
            yield event["row"]


class GuardedZip(zipfile.ZipFile):
    """Metadata in the caller; all inflation stays in a terminable worker."""
    def __init__(self, content, source="ZIP", *, limits=None):
        self.fp = None
        self._events = None
        self.limits = limits or current_limits()
        self.source = str(source)
        self.limits.check("file.maxBytes", len(content), self.source)
        self.limits.check("zip.maxCompressedBytes", len(content), self.source)
        key = (hashlib.sha256(content).digest(), self.limits)
        cache = _validated.get()
        self._events = worker_events("archive", content, source, limits=self.limits,
                                     validated=cache is not None and key in cache)
        try:
            next(self._events)
            if cache is not None:
                cache[key] = True
            super().__init__(io.BytesIO(content))
        except BaseException as exc:
            self.close()
            if isinstance(exc, Error) and "BadZipFile:" in str(exc) and not exc.response:
                raise zipfile.BadZipFile(str(exc)) from exc
            raise

    def read(self, name, pwd=None):
        if pwd:
            raise Error("file-validation", "Encrypted archives are unsupported.")
        member = name if isinstance(name, zipfile.ZipInfo) else self.getinfo(name)
        result = io.BytesIO()
        event = self._events.send({"read": self.infolist().index(member)})
        while not event.get("member_end"):
            chunk = event["chunk"]
            self.limits.check("file.maxBytes", result.tell() + len(chunk), f"{self.source}:{member.filename}")
            result.write(chunk)
            event = next(self._events)
        return result.getvalue()

    def open(self, *args, **kwargs):
        raise Error("file-validation", "Use bounded archive.read(); raw member streams are not exposed.")

    def close(self):
        if self._events is not None:
            self._events.close()
            self._events = None
        super().close()


class BoundedOutput(io.BytesIO):
    def __init__(self, limits=None, source="generated ZIP"):
        super().__init__()
        self.limits, self.source = limits or current_limits(), source

    def write(self, value):
        for key in ("file.maxBytes", "zip.maxCompressedBytes"):
            self.limits.check(key, self.tell() + len(value), self.source)
        return super().write(value)


class TextOutput:
    """Bound generated DAT before retaining each additional line."""
    def __init__(self, source="generated DAT"):
        self.buffer = io.StringIO()
        self.size = 0
        self.limits = current_limits()
        self.source = source

    def line(self, value):
        addition = ("\n" if self.size else "") + value
        self.size += len(addition.encode("utf-8"))
        self.limits.check("file.maxBytes", self.size, self.source)
        self.buffer.write(addition)

    def getvalue(self):
        return self.buffer.getvalue()
