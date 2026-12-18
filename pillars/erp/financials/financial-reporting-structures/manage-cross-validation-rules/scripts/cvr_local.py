"""Local cross-validation rule file preparation and report evidence. No network."""

import argparse
from collections import defaultdict
from contextlib import ExitStack, contextmanager
import csv
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit
import uuid
import xml.etree.ElementTree as ET
import zipfile


REPO = Path(__file__).resolve().parents[6]
TASK_PATH = Path(__file__).resolve().parents[1].relative_to(REPO / "pillars")
CSV_NAME = "GlCrossValidationRulesInt.csv"
ZIP_NAME = "GlCrossValidationRules.zip"
XLSM_NAME = "CrossValidationRulesImportTemplate.xlsm"
MAX_BYTES = 16 * 1024 * 1024
ORACLE_HOSTS = {"docs.oracle.com", "www.oracle.com", "download.oracle.com"}


class LocalError(ValueError):
    """A failure message safe to return without source rows or payloads."""


class PersistenceError(LocalError):
    """The requested artifact could not be published in its approved root."""


def require(condition, message):
    if not condition:
        raise LocalError(message)


def plain_directory(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
            "An artifact path component is a link, reparse point, or non-directory.")
    return info


@contextmanager
def windows_pin(path):
    """Hold a directory open without delete sharing so it cannot be swapped."""
    import ctypes
    from ctypes import wintypes

    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    api.CreateFileW.restype = wintypes.HANDLE
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    # Read attributes, share reads and writes only, open the directory itself.
    handle = api.CreateFileW(str(path), 0x80, 3, None, 3, 0x02200000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        plain_directory(path)
        yield
    finally:
        api.CloseHandle(handle)


@contextmanager
def output_directory(root, subfolders):
    """Walk approved directories without following links, then claim a fresh run."""
    require(root.is_absolute() and ".." not in root.parts,
            "An approved absolute artifact root is required.")
    if os.name == "nt":
        require(re.fullmatch(r"[A-Za-z]:", root.drive) and root.root == "\\",
                "Use an approved local Windows drive for artifact output.")
    else:
        require(os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW"),
                "This host does not support no-follow directory access.")
    current = Path(root.anchor)
    descriptor = None
    held = []
    run = "cvr-" + uuid.uuid4().hex
    with ExitStack() as stack:
        def enter(create):
            nonlocal descriptor
            if os.name == "nt":
                if create:
                    try:
                        current.mkdir()
                    except FileExistsError:
                        if current.name == run:
                            raise
                stack.enter_context(windows_pin(current))
                return

            parent = descriptor
            if create:
                try:
                    os.mkdir(current.name, mode=0o700, dir_fd=parent)
                except FileExistsError:
                    if current.name == run:
                        raise
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            descriptor = (os.open(current, flags) if parent is None
                          else os.open(current.name, flags, dir_fd=parent))
            stack.callback(os.close, descriptor)
            held.append((current, descriptor))

        enter(False)
        for part in root.parts[1:]:
            current /= part
            enter(False)
        for part in (*subfolders, run):
            current /= part
            enter(True)

        def check():
            for path, fd in held:
                require(os.path.samestat(plain_directory(path), os.fstat(fd)),
                        "The artifact directory changed during publication.")

        check()
        yield current, descriptor, check
        check()


def publish(root, subfolders, files):
    require(set(files) in ({CSV_NAME, ZIP_NAME}, {XLSM_NAME}),
            "Use only the fixed task artifact names.")
    with output_directory(root, subfolders) as (directory, parent, check):
        for name, data in files.items():
            # All names come from constants at the call sites, never input or URL metadata.
            check()
            if parent is None:
                stream = (directory / name).open("xb")
            else:
                fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=parent)
                stream = os.fdopen(fd, "wb")
            with stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                visible = (directory / name).lstat()
                require(stat.S_ISREG(visible.st_mode) and
                        os.path.samestat(visible, os.fstat(stream.fileno())),
                        "The artifact file changed during publication.")
        return {name: str(directory / name) for name in files}


def project_output(project_id):
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", project_id or "")
            and not project_id.endswith("."),
            "Select an existing project by its single directory name.")
    require(not re.fullmatch(r"(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", project_id.split(".")[0]),
            "The project name is reserved on Windows.")
    return REPO / "project" / project_id / "artifacts", (*TASK_PATH.parts, "current")


def delivery_output(root):
    root = Path(root)
    require(root.is_absolute() and ".." not in root.parts,
            "Use the absolute delivery root provided by the host.")
    require(not root.resolve(strict=True).is_relative_to(REPO),
            "A standalone delivery root must be outside the repository.")
    return root, ()


def native_input(mode, content):
    if mode == "generate":
        rows = json.loads(content)
        require(isinstance(rows, list) and rows and all(
            isinstance(row, list) and len(row) == 14 and all(isinstance(cell, str) for cell in row)
            for row in rows), "Generated records must be a nonempty JSON list of 14-string rows.")
        output = io.StringIO(newline="")
        csv.writer(output).writerows(rows)
        content = output.getvalue().encode("utf-8")
    require(0 < len(content) <= MAX_BYTES, "Native CSV is empty or exceeds the local preparation limit.")
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(CSV_NAME, content)
    return {CSV_NAME: content, ZIP_NAME: output.getvalue()}


def workbook_url(url):
    require(isinstance(url, str) and not re.search(r"[\s\\\x00-\x1f\x7f]", url),
            "Invalid official workbook link.")
    link = urlsplit(url)
    require(link.scheme == "https" and link.hostname in ORACLE_HOSTS
            and link.netloc.lower() in {link.hostname, f"{link.hostname}:443"}
            and not link.query and not link.fragment and link.path.rsplit("/", 1)[-1] == XLSM_NAME,
            "Use a documented official Oracle HTTPS workbook link.")
    return f"https://{link.hostname}{link.path}"


def workbook_next(latest=None, fallback=None, attempted=()):
    require(isinstance(attempted, (list, tuple)), "Attempted workbook URLs must be a list.")
    attempted = {workbook_url(url) for url in attempted}
    for stage, url in (("latest", latest), ("26D fallback", fallback)):
        if url is not None and workbook_url(url) not in attempted:
            return {"status": "retrieve", "stage": stage, "url": workbook_url(url)}
    return {"status": "unavailable", "preparation_options": ["simple Excel/CSV", "natural-language CSV/ZIP"]}


def verified_workbook(content):
    # Inspect only bounded package metadata. Do not extract or execute members.
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        members = archive.infolist()
        require(len(members) <= 1000 and sum(m.file_size for m in members) <= MAX_BYTES
                and len({m.filename for m in members}) == len(members),
                "Workbook archive exceeds the inspection limit or has duplicate members.")
        for member in members:
            require(not member.filename.startswith("/") and
                    not re.search(r"[\\:]", member.filename) and
                    ".." not in member.filename.split("/") and
                    not stat.S_ISLNK(member.external_attr >> 16) and not member.flag_bits & 1,
                    "Workbook includes an unsafe archive entry.")
        metadata = []
        for name in ("[Content_Types].xml", "xl/workbook.xml"):
            require(archive.getinfo(name).file_size <= 1024 * 1024,
                    "Workbook metadata exceeds the inspection limit.")
            xml = archive.read(name)
            require(not re.search(br"<!DOCTYPE|<!ENTITY", xml.replace(b"\x00", b"")),
                    "Workbook metadata contains an unsupported XML declaration.")
            metadata.append(ET.fromstring(xml))
        types, book = metadata
        require(any(node.get("PartName") == "/xl/workbook.xml" and node.get("ContentType") ==
                    "application/vnd.ms-excel.sheet.macroEnabled.main+xml" for node in types)
                and "xl/vbaProject.bin" in archive.namelist()
                and any(node.tag == "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet"
                        and node.get("name") == "GL_CROSS_VALIDATION_RULES_INT" for node in book.iter()),
                "The response is not the expected cross-validation XLSM.")
        require(archive.testzip() is None, "Workbook archive is damaged.")
    return {XLSM_NAME: content}


ERROR_COLUMNS = {"error", "errors", "error details", "import error", "import errors",
                 "validation error", "validation errors"}
REPORT_COLUMNS = {"name", "rule name", "rule code", "chart of accounts code", "load request id",
                  "condition filter segment code", "validation filter segment code", "rule error message"}


def diagnose_csv(content):
    """Extract explicit CSV diagnostics. Leave ambiguous or plain text to review."""
    rows = csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
    for header in rows:
        columns = [column.strip().casefold() for column in header]
        errors = [i for i, column in enumerate(columns) if column in ERROR_COLUMNS]
        if errors and REPORT_COLUMNS.intersection(columns):
            break
    else:
        return {"status": "needs_review", "reason": "No explicit CSV diagnostic column."}
    if len(errors) != 1:
        return {"status": "needs_review", "reason": "Multiple possible diagnostic columns."}
    groups = defaultdict(list)
    records = affected = 0
    for row in rows:
        if not any(cell.strip() for cell in row):
            continue
        if len(row) != len(header):
            return {"status": "needs_review", "reason": "Report width does not match the header."}
        records += 1
        # A continuation line can be part of one diagnostic. Split only at a
        # distinctly marked server code and preserve line breaks within a group.
        diagnostic = row[errors[0]].strip()
        messages = dict.fromkeys(re.split(r"\r?\n(?=\s*(?:ORA|FLEX|GL)-\d+\b)", diagnostic)) if diagnostic else ()
        affected += bool(messages)
        for message in messages:
            groups[message].append(records)
    return {"status": "parsed", "report_records": records, "affected_records": affected,
            "diagnostics": [{"message": message, "report_rows": refs} for message, refs in groups.items()]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["generate", "wrap", "workbook-next", "save-workbook", "diagnose-csv"])
    parser.add_argument("--project-id")
    parser.add_argument("--delivery-root", type=Path)
    parser.add_argument("--workbook-url", help="Verified final Oracle URL after redirects")
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "Local input exceeds the processing limit.")
        if args.operation == "workbook-next":
            result = workbook_next(**json.loads(data))
        elif args.operation == "diagnose-csv":
            result = diagnose_csv(data)
        else:
            if args.operation == "save-workbook":
                require(bool(args.project_id) != bool(args.delivery_root),
                        "Select either a project or an approved standalone delivery root.")
                workbook_url(args.workbook_url)
                files = verified_workbook(data)
            else:
                require(args.delivery_root is None, "Native file preparation requires a project.")
                files = native_input(args.operation, data)
            try:
                root, folders = (delivery_output(args.delivery_root) if args.delivery_root
                                 else project_output(args.project_id))
                paths = publish(root, folders, files)
            except (OSError, LocalError):
                raise PersistenceError("Artifact persistence failed. Check the approved root and use a fresh run.") from None
            result = {"status": "saved", "paths": paths}
        print(json.dumps(result))
        return 0
    except (ValueError, TypeError, OSError, KeyError, RuntimeError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        message = str(error) if isinstance(error, LocalError) else "Local input is unusable or the file could not be processed."
        failure_class = "artifact_persistence" if isinstance(error, PersistenceError) else "input_validation"
        print(json.dumps({"status": "failed", "failure_class": failure_class, "message": message}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
