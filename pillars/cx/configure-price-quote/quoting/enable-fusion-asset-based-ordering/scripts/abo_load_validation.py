"""Content guard for the fixed ABO REST loads, independent of Core internals.

Core owns conversion and upload. This module inspects only its frozen ZIP, not
the editable workbook. The trusted caller supplies business expectations derived
independently of the archive and binds the returned digest to Core's approval.
It does not authenticate a hostile host or replace Core's approval protocol.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile
import zlib


# These fixed loads contain at most four rows, not general customer imports.
MAX_ARCHIVE_BYTES = 1024 * 1024
MAX_EXPANDED_BYTES = 4 * 1024 * 1024
MAX_LINES = 256
MAX_COLUMNS = 256


class AboLoadValidationError(ValueError):
    """A non-waivable local approval blocker; never include source values."""


def _reject():
    raise AboLoadValidationError(
        "The frozen ABO load is invalid or differs from the approved configuration. "
        "Stop this load and obtain fresh preparation, validation and approval.")


def _snapshot(path: Path, root: Path) -> bytes:
    """Read one bounded regular file through project-anchored directory handles."""
    original_root = Path(os.path.abspath(root))
    root = root.resolve(strict=True)
    absolute = Path(os.path.abspath(path))
    try:
        relative = absolute.relative_to(original_root)
    except ValueError:
        # macOS exposes /private/var through /var. Canonicalize only the
        # project anchor; descendants are still opened with O_NOFOLLOW.
        for ancestor in absolute.parents:
            if ancestor.resolve(strict=True) == root:
                relative = absolute.relative_to(ancestor)
                break
        else:
            _reject()
    if not relative.parts or any(part in {".", ".."} for part in relative.parts):
        _reject()
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in relative.parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        descriptor = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(descriptor, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_ARCHIVE_BYTES:
                _reject()
            content = source.read(MAX_ARCHIVE_BYTES + 1)
            if not content or len(content) > MAX_ARCHIVE_BYTES:
                _reject()
            return content
    finally:
        os.close(directory)


def _fields(line: str) -> list[str]:
    # Core's documented DAT representation escapes literal pipes as \|.
    fields, current = [], []
    index = 0
    while index < len(line):
        char = line[index]
        if char == "\\" and index + 1 < len(line) and line[index + 1] == "|":
            current.append("|")
            index += 2
            continue
        if char == "|":
            fields.append("".join(current))
            current = []
        else:
            current.append(char)
        index += 1
    fields.append("".join(current))
    if len(fields) > MAX_COLUMNS + 2:
        _reject()
    return fields


def _rows(content: bytes) -> dict[str, list[dict[str, str]]]:
    text = content.decode("utf-8-sig")
    if any(ord(char) < 32 and char not in "\r\n" for char in text):
        _reject()
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        _reject()
    headers, sections = {}, {}
    for line in lines:
        if not line:
            continue
        values = _fields(line)
        if len(values) < 3:
            _reject()
        directive, section, *cells = values
        if directive == "METADATA":
            if (section in headers or not section or not cells
                    or any(not key or key != key.strip() for key in cells)
                    or len(set(cells)) != len(cells)):
                _reject()
            headers[section] = cells
            sections[section] = []
        elif directive == "MERGE":
            if section not in headers or len(cells) != len(headers[section]):
                _reject()
            sections[section].append(dict(zip(headers[section], cells)))
        else:
            _reject()  # SET, DELETE and any other executable instructions.
    return sections


def _canonical_rows(section, rows):
    result = []
    for row in rows:
        normalized = {key: value for key, value in row.items() if value != ""}
        if any(not isinstance(key, str) or not isinstance(value, str)
               for key, value in normalized.items()):
            _reject()
        if section == "publish" and "entities" in normalized:
            entities = json.loads(normalized["entities"])
            if (not isinstance(entities, list) or not entities
                    or any(not isinstance(entity, str) for entity in entities)
                    or len(set(entities)) != len(entities)):
                _reject()
            normalized["entities"] = json.dumps(entities, separators=(",", ":"))
        result.append(json.dumps(normalized, sort_keys=True, ensure_ascii=True))
    return sorted(result)  # Preserve multiplicity; never collapse duplicate rows.


def validate_frozen_load(path: Path, *, project_root: Path,
                         archive_sha256: str, expected: dict) -> str:
    """Match the digest and all records of one frozen, single-object DAT ZIP."""
    try:
        if (not isinstance(archive_sha256, str)
                or not re.fullmatch(r"[a-fA-F0-9]{64}", archive_sha256)
                or expected.get("business_object") not in {"CpqCommerceSettings", "publish"}
                or not isinstance(expected.get("sections"), dict)
                or not expected["sections"]
                or expected["business_object"] not in expected["sections"]):
            _reject()
        content = _snapshot(Path(path), Path(project_root))
        digest = hashlib.sha256(content).hexdigest()
        if digest != archive_sha256.lower():
            _reject()
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            if len(members) != 1:
                _reject()
            member = members[0]
            name = PurePosixPath(member.filename)
            mode = member.external_attr >> 16
            if (member.is_dir() or len(name.parts) != 1 or name.is_absolute()
                    or "\\" in member.filename or "\x00" in member.orig_filename
                    or name.suffix.lower() != ".dat"
                    or (stat.S_IFMT(mode) and not stat.S_ISREG(mode))
                    or member.flag_bits & 1
                    or member.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}
                    or not 0 < member.file_size <= MAX_EXPANDED_BYTES):
                _reject()
            with archive.open(member) as source:
                data = source.read(MAX_EXPANDED_BYTES + 1)
                if len(data) > MAX_EXPANDED_BYTES or len(data) != member.file_size:
                    _reject()
            actual = _rows(data)
        if set(actual) != set(expected["sections"]):
            _reject()
        for section, rows in expected["sections"].items():
            if _canonical_rows(section, actual[section]) != _canonical_rows(section, rows):
                _reject()
        return digest
    except AboLoadValidationError:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError,
            zipfile.BadZipFile, NotImplementedError, EOFError, zlib.error):
        _reject()
