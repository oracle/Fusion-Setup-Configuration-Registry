#!/usr/bin/env python3
"""Prepare hierarchy-only FBDI input locally; never authenticate or submit.

Python 3.10+, standard library only. See references/local-preparation.md.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
import sys
import uuid
import zipfile

CSV_NAME = "GlSegmentHierInterface.csv"
VALUES_NAME = "GlSegmentValuesInterface.csv"
ZIP_NAME = "glsegmentvaluesandhierarchy.zip"
MAX_BYTES = 64 * 1024 * 1024
MAX_RATIO = 1000
REPO = Path(__file__).resolve().parents[6]


class PreparationError(ValueError):
    """A local contract failure safe to report without source data."""


def require(condition, message):
    if not condition:
        raise PreparationError(message)


def text(value, field, *, blank=False):
    require(isinstance(value, str) and "\x00" not in value, field + " must be text without NUL.")
    require(blank or bool(value.strip()), field + " is required.")
    return value


def integer(value, field, low, high):
    require(not isinstance(value, bool) and isinstance(value, (str, int))
            and re.fullmatch(r"[0-9]+", str(value)) is not None, field + " must be an integer.")
    result = int(value)
    require(low <= result <= high, field + " is outside the supported range.")
    return result


def date(value, field):
    text(value, field)
    require(re.fullmatch(r"\d{4}([/-])\d{2}\1\d{2}", value) is not None,
            field + " must use YYYY/MM/DD or YYYY-MM-DD.")
    try:
        return datetime.strptime(value.replace("-", "/"), "%Y/%m/%d").date()
    except ValueError:
        raise PreparationError(field + " is not a valid date.") from None


def read_bytes(path):
    require(path.is_file() and path.stat().st_size <= MAX_BYTES, "Source must be a file of at most 64 MiB.")
    content = path.read_bytes()
    require(len(content) <= MAX_BYTES, "Source exceeds 64 MiB.")
    return content


def read_json(source):
    content = sys.stdin.buffer.read(MAX_BYTES + 1) if source == "-" else read_bytes(Path(source))
    require(len(content) <= MAX_BYTES, "JSON input exceeds 64 MiB.")
    try:
        result = json.loads(content.decode("utf-8-sig"))
    except (ValueError, UnicodeError):
        raise PreparationError("Input must be valid UTF-8 JSON.") from None
    require(isinstance(result, dict), "JSON input must be an object.")
    return result


def resolved_evidence(evidence):
    require(isinstance(evidence, dict), "Exact lookup evidence is required.")
    value_set = evidence.get("value_set")
    require(isinstance(value_set, dict), "Value-set lookup evidence is required.")
    code = text(value_set.get("ValueSetCode"), "ValueSetCode")
    require(len(code) <= 60, "ValueSetCode exceeds 60 characters.")
    maximum = integer(value_set.get("MaximumLength"), "MaximumLength", 1, 150)
    values = evidence.get("values")
    require(isinstance(values, list) and values, "Hierarchy-value lookup evidence is required.")
    indexed = {}
    for row in values:
        require(isinstance(row, dict), "Lookup value must be an object.")
        node = text(row.get("Value"), "Lookup Value")
        require(node not in indexed, "Duplicate exact value lookup result.")
        require(row.get("SummaryFlag") in ("Y", "N") and row.get("EnabledFlag") in ("Y", "N"),
                "Lookup flags must be Y or N.")
        indexed[node] = row
    return code, maximum, indexed


def validate_csv(content, evidence):
    code, maximum, values = resolved_evidence(evidence)
    try:
        decoded = content.decode("utf-8-sig")
    except UnicodeError:
        raise PreparationError("CSV must be UTF-8 text.") from None
    require("\x00" not in decoded, "CSV contains NUL.")
    count = 0
    for count, row in enumerate(csv.reader(io.StringIO(decoded, newline=""), strict=True), 1):
        if len(row) == 11 and not row[-1].strip():
            row = row[:10]  # Validation view only; retain the original bytes.
        require(len(row) == 10, f"CSV row {count}: expected ten fields and an optional blank eleventh.")
        require(row[0] == code, f"CSV row {count}: Value Set Code differs from exact lookup.")
        text(row[1], "Tree Code")
        text(row[2], "Tree Version Name")
        start = date(row[3], "Start date")
        require(not row[4] or date(row[4], "End date") >= start, "End date precedes start date.")
        node, parent = text(row[5], "Value"), text(row[6], "Parent")
        require(node in values, f"CSV row {count}: exact value lookup evidence is missing.")
        require(len(node) <= maximum and (parent == "None" or len(parent) <= maximum),
                f"CSV row {count}: Value or Parent exceeds MaximumLength.")
        integer(row[7], "Level", 1, 31)
        if row[9]:
            integer(row[9], "Sort Order", 1, sys.maxsize)
    require(count > 0, "CSV has no rows.")
    return count


def supplied_members(content):
    """Inspect without extracting; capture hierarchy bytes, never values bytes."""
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        infos = archive.infolist()
        require(1 <= len(infos) <= 2, "ZIP must contain only hierarchy and optional values CSV members.")
        names, hierarchy = set(), None
        total = 0
        for info in infos:
            name = info.filename
            folded = name.casefold()
            require(not PurePosixPath(name).is_absolute() and not PureWindowsPath(name).drive
                    and "/" not in name and "\\" not in name and name not in (".", "..")
                    and "\x00" not in name, "ZIP members must be safe root-level filenames.")
            require(folded not in names, "ZIP contains duplicate case-insensitive members.")
            names.add(folded)
            require(folded in (CSV_NAME.casefold(), VALUES_NAME.casefold()), "Unexpected ZIP member.")
            require(not info.is_dir() and not info.flag_bits & 1 and not stat.S_ISLNK(info.external_attr >> 16),
                    "ZIP contains an unsafe or encrypted member.")
            total += info.file_size
            require(total <= MAX_BYTES and info.file_size <= max(info.compress_size, 1) * MAX_RATIO,
                    "ZIP exceeds the uncompressed size or compression-ratio limit.")
            if folded == CSV_NAME.casefold():
                hierarchy = info
        require(hierarchy is not None, "ZIP has no hierarchy CSV member.")
        return archive.read(hierarchy), len(infos) == 1 and hierarchy.filename == CSV_NAME


def build_zip(content):
    require(len(content) <= MAX_BYTES, "CSV exceeds 64 MiB.")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        member = zipfile.ZipInfo(CSV_NAME, date_time=(1980, 1, 1, 0, 0, 0))
        member.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(member, content)
    result = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as archive:
        require(archive.namelist() == [CSV_NAME] and archive.read(CSV_NAME) == content,
                "Generated ZIP differs from validated CSV bytes.")
    return result


def review(request):
    require(isinstance(request, dict) and not set(request) - {"metadata", "nodes", "lookup_evidence", "label_prefix"},
            "Unknown request field or invalid request.")
    metadata = request.get("metadata")
    require(isinstance(metadata, dict), "Hierarchy metadata is required.")
    require(not set(metadata) - {"value_set_code", "tree_code", "tree_version_name", "start_date", "end_date"},
            "Unknown hierarchy metadata field.")
    code, maximum, values = resolved_evidence(request.get("lookup_evidence"))
    require(metadata.get("value_set_code") == code, "Metadata differs from exact value-set lookup.")
    text(metadata.get("tree_code"), "Tree Code")
    text(metadata.get("tree_version_name"), "Tree Version Name")
    start = date(metadata.get("start_date"), "Start date")
    end = metadata.get("end_date", "")
    require(isinstance(end, str), "End date must be text.")
    require(not end or date(end, "End date") >= start, "End date precedes start date.")
    prefix = text(request.get("label_prefix", "Parent"), "Label prefix", blank=True)
    nodes = request.get("nodes")
    require(isinstance(nodes, list) and nodes, "Ordered hierarchy nodes are required.")
    indexed, rows = {}, []
    allowed = {"node", "parent", "source_reference", "label", "level", "template_position"}
    for order, node in enumerate(nodes, 1):
        require(isinstance(node, dict) and not set(node) - allowed, "Unknown node field or invalid node.")
        value = text(node.get("node"), "Node")
        parent = text(node.get("parent"), "Parent")
        require(value != "None" and value not in indexed, "Duplicate node or reserved root marker used as node.")
        require(value in values, f"Source row {order}: exact value lookup evidence is missing.")
        require(len(value) <= maximum and (parent == "None" or len(parent) <= maximum),
                f"Source row {order}: node or parent exceeds MaximumLength.")
        level = integer(node["level"], "Level", 1, 31) if "level" in node else None
        position = node.get("template_position")
        if position is not None:
            require(isinstance(position, str) and re.fullmatch(r"Parent(?:[1-9]|[12][0-9]|30)|Value", position),
                    "Template position must be Parent1 through Parent30 or Value.")
            mapped = 31 if position == "Value" else 31 - int(position[6:])
            require(level is None or level == mapped, "Level conflicts with Template Position.")
            level = mapped
        row = {"source_order": order, "source_reference": text(node.get("source_reference", str(order)),
                "Source Reference"), "node": value, "parent": parent, "fbdi_level": level,
                "template_position": position, "label": text(node.get("label", ""), "Label", blank=True),
                "label_source": "supplied" if node.get("label") else "blank"}
        rows.append(row)
        indexed[value] = row
    for row in rows:
        path, current = [], row
        while True:
            require(current["node"] not in path, "Generated hierarchy contains a cycle.")
            path.append(current["node"])
            require(len(path) <= 31, "Generated hierarchy exceeds 30 parent edges.")
            if current["parent"] == "None":
                break
            require(current["parent"] in indexed, "Generated hierarchy has a missing parent.")
            current = indexed[current["parent"]]
        row.update(root=current["node"], generation_from_root=len(path) - 1,
                   visual_depth=len(path) - 1, height_to_leaf=0)
    for row in sorted(rows, key=lambda item: item["generation_from_root"], reverse=True):
        if row["parent"] != "None":
            parent = indexed[row["parent"]]
            parent["height_to_leaf"] = max(parent["height_to_leaf"], row["height_to_leaf"] + 1)
    summaries_by_root = {row["node"]: [] for row in rows if row["parent"] == "None"}
    for row in rows:
        if values[row["node"]]["SummaryFlag"] == "Y":
            summaries_by_root[row["root"]].append(row)
    starting = {}
    for root, summaries in summaries_by_root.items():
        anchors = {row["fbdi_level"] - row["generation_from_root"] for row in summaries
                   if row["fbdi_level"] is not None}
        require(len(anchors) <= 1, "Supplied summary positions imply conflicting root starting levels.")
        starting[root] = next(iter(anchors)) if anchors else (
            30 - max(row["generation_from_root"] for row in summaries) if summaries else None)
    for row in rows:
        summary = values[row["node"]]["SummaryFlag"] == "Y"
        row["root_starting_level"] = starting[row["root"]]
        if row["fbdi_level"] is None:
            row["fbdi_level"] = starting[row["root"]] + row["generation_from_root"] if summary else 31
        integer(row["fbdi_level"], "Generated level", 1, 30 if summary else 31)
        if not row["label"] and summary:
            row["label"] = prefix + str(31 - row["fbdi_level"])
            row["label_source"] = "suggested"
    children = {}
    for row in rows:
        children.setdefault(row["parent"], []).append(row)
    tree, pending = [], list(reversed(children["None"]))
    while pending:
        row = pending.pop()
        tree.append("  " * row["visual_depth"] + row["node"])
        pending.extend(reversed(children.get(row["node"], [])))
    # A transient review binding; not loader approval, a credential, or proof of live lookups.
    binding = hashlib.sha256(json.dumps({"request": request, "review": rows}, sort_keys=True,
                                       ensure_ascii=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    return {"tree": "\n".join(tree), "rows": rows, "review_binding": binding}


def generated_csv(request, reviewed):
    metadata = request["metadata"]
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\r\n")
    for row in reviewed["rows"]:
        writer.writerow([metadata["value_set_code"], metadata["tree_code"], metadata["tree_version_name"],
                         date(metadata["start_date"], "Start date").isoformat().replace("-", "/"),
                         date(metadata["end_date"], "End date").isoformat().replace("-", "/") if metadata.get("end_date") else "",
                         row["node"], row["parent"], row["fbdi_level"], row["label"], ""])
        require(stream.tell() <= MAX_BYTES, "Generated CSV exceeds 64 MiB.")
    return stream.getvalue().encode("utf-8")


def verify_publication(output, content):
    """Verify the owned file descriptor, never a potentially replaced pathname."""
    output.flush()
    os.fsync(output.fileno())
    output.seek(0)
    actual = output.read(MAX_BYTES + 1)
    require(actual == content, "Published ZIP failed byte verification.")
    with zipfile.ZipFile(io.BytesIO(actual)) as archive:
        require(archive.namelist() == [CSV_NAME] and archive.testzip() is None,
                "Published ZIP failed member verification.")


def windows_api():
    """Load only system APIs; other hosts require no Windows dependencies."""
    import ctypes
    from ctypes import wintypes as w

    api = ctypes.WinDLL("kernel32", use_last_error=True)
    signatures = {
        "CreateFileW": ([w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE),
        "GetFileInformationByHandleEx": ([w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD], w.BOOL),
        "GetFinalPathNameByHandleW": ([w.HANDLE, w.LPWSTR, w.DWORD, w.DWORD], w.DWORD),
        "SetFileInformationByHandle": ([w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD], w.BOOL),
        "CloseHandle": ([w.HANDLE], w.BOOL),
    }
    for name, (arguments, result) in signatures.items():
        function = getattr(api, name)
        function.argtypes, function.restype = arguments, result
    return api


def check_windows_path(api, handle, path, *, directory):
    import ctypes
    from ctypes import wintypes as w

    info = (w.DWORD * 2)()  # FILE_ATTRIBUTE_TAG_INFO
    if not api.GetFileInformationByHandleEx(handle, 9, ctypes.byref(info), ctypes.sizeof(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    require(not info[0] & 0x400 and bool(info[0] & 0x10) == directory,
            "Publication path is a reparse point or has an unexpected type.")
    buffer = ctypes.create_unicode_buffer(32768)
    size = api.GetFinalPathNameByHandleW(handle, buffer, len(buffer), 0)
    if not size:
        raise ctypes.WinError(ctypes.get_last_error())
    require(size < len(buffer) and os.path.normcase(buffer.value.removeprefix("\\\\?\\"))
            == os.path.normcase(str(path)), "Publication directory changed during creation.")


def publish_windows(parent, content, create_run):
    import ctypes
    import msvcrt

    require(len(parent.drive) == 2 and parent.drive[1] == ":" and parent.root == "\\",
            "Publication requires an ordinary local-drive path on Windows.")
    api = windows_api()
    directories, handle = [], None

    def pin(path):
        # FILE_READ_ATTRIBUTES, share read/write but never delete/rename.
        opened = api.CreateFileW(str(path), 0x80, 3, None, 3, 0x02200000, None)
        if opened == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        directories.append((opened, path))
        check_windows_path(api, opened, path, directory=True)

    def check_directories():
        for opened, path in directories:
            check_windows_path(api, opened, path, directory=True)

    try:
        pin(parent)
        if create_run:
            parent = parent / ("fscr-hierarchy-" + uuid.uuid4().hex)
            parent.mkdir(mode=0o777)  # Inherit approved Windows reader access.
            pin(parent)
        destination = parent / ZIP_NAME
        check_directories()
        # GENERIC_READ/WRITE + DELETE, CREATE_NEW, no sharing, no reparse following.
        handle = api.CreateFileW(str(destination), 0xC0010000, 0, None, 1, 0x00200080, None)
        if handle == ctypes.c_void_p(-1).value:
            handle = None
            raise ctypes.WinError(ctypes.get_last_error())
        descriptor = msvcrt.open_osfhandle(handle, os.O_RDWR | os.O_BINARY)
        handle = None  # The descriptor now owns the native handle.
        with os.fdopen(descriptor, "w+b") as output:
            try:
                check_directories()
                check_windows_path(api, msvcrt.get_osfhandle(output.fileno()), destination, directory=False)
                output.write(content)
                verify_publication(output, content)
                check_directories()
            except BaseException:
                # Mark precisely the still-open, exclusively owned file for deletion.
                delete = ctypes.c_ubyte(1)
                if not api.SetFileInformationByHandle(msvcrt.get_osfhandle(output.fileno()), 4,
                                                     ctypes.byref(delete), 1):
                    raise ctypes.WinError(ctypes.get_last_error())
                raise
        return str(destination)
    finally:
        if handle is not None:
            api.CloseHandle(handle)
        for opened, _ in reversed(directories):
            api.CloseHandle(opened)


def publish_posix(parent, content, create_run):
    """Create relative to pinned, no-follow directories; never unlink by path."""
    require(hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW"),
            "Publication requires no-follow directory descriptors.")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptors = [os.open(parent.anchor, flags)]
    components = list(parent.parts[1:])
    try:
        for component in components:
            descriptors.append(os.open(component, flags, dir_fd=descriptors[-1]))
        if create_run:
            component = "fscr-hierarchy-" + uuid.uuid4().hex
            os.mkdir(component, mode=0o700, dir_fd=descriptors[-1])
            descriptors.append(os.open(component, flags, dir_fd=descriptors[-1]))
            components.append(component)
            parent = parent / component

        def check_directories():
            for directory, child, component in zip(descriptors, descriptors[1:], components):
                require(os.path.samestat(os.fstat(child), os.stat(component, dir_fd=directory,
                                                                 follow_symlinks=False)),
                        "Publication directory changed during creation.")

        check_directories()
        descriptor = os.open(ZIP_NAME, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=descriptors[-1])
        with os.fdopen(descriptor, "w+b") as output:
            created = os.fstat(output.fileno())
            output.write(content)
            verify_publication(output, content)
            check_directories()
            require(os.path.samestat(created, os.stat(ZIP_NAME, dir_fd=descriptors[-1],
                                                     follow_symlinks=False)),
                    "Publication file changed during creation.")
        return str(parent / ZIP_NAME)
    finally:
        # POSIX has no portable unlink-if-inode-matches operation. On failure,
        # retain the mode-0600 file for controlled recovery rather than risk
        # deleting another entry between an identity check and unlink.
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def publish(destination, content, *, create_run=False):
    destination = Path(destination).expanduser()
    require(destination.is_absolute() and destination.name == ZIP_NAME,
            "Output must be an absolute path named " + ZIP_NAME + ".")
    parent = destination.parent.resolve(strict=True)
    require(parent != REPO and REPO not in parent.parents, "Temporary ZIP must be outside the repository/project.")
    return publish_windows(parent, content, create_run) if os.name == "nt" else publish_posix(parent, content, create_run)


def publish_in_run_directory(parent, content):
    """Create a run folder inheriting the selected parent's Windows access.

    Python's tempfile.mkdtemp/TemporaryDirectory use mode 0700, which recent
    Windows Python versions translate to a creator-only ACL. A separate loader
    process can then be denied access. Windows ignores mode 0777 and inherits
    the approved parent's ACL instead; POSIX retains owner-only mode 0700.
    """
    parent = Path(parent).expanduser()
    require(parent.is_absolute(), "Output directory must be an absolute approved transient parent.")
    parent = parent.resolve(strict=True)
    require(parent.is_dir() and parent != REPO and REPO not in parent.parents,
            "Output directory must be outside the repository/project.")
    return publish(parent / ZIP_NAME, content, create_run=True)


def prepare(*, request=None, source=None, evidence=None, dry_run=False, output=None,
            output_dir=None, confirmed_review=None):
    require((request is None) != (source is None), "Choose one generated request or direct source.")
    require(sum((bool(dry_run), output is not None, output_dir is not None)) == 1,
            "Select exactly one of dry-run, output ZIP or output directory.")
    if request is not None:
        reviewed = review(request)
        if dry_run:
            return {"status": "review_required", "zip_created": False, **reviewed}
        require(confirmed_review == reviewed["review_binding"],
                "Generated tree and table must be confirmed together; review binding is missing or changed.")
        content = generated_csv(request, reviewed)
        count = validate_csv(content, request["lookup_evidence"])
        passthrough = False
    else:
        source = Path(source).expanduser().resolve(strict=True)
        original = read_bytes(source)
        require(source.suffix.lower() in (".csv", ".zip"), "Source must be CSV or ZIP.")
        content, passthrough = supplied_members(original) if source.suffix.lower() == ".zip" else (original, False)
        count = validate_csv(content, evidence)
        if dry_run:
            return {"status": "local_validation_passed", "zip_created": False, "row_count": count}
        if passthrough:
            require(source.name == ZIP_NAME, "Native ZIP must use the canonical package basename.")
            require(read_bytes(source) == original, "Source ZIP changed during validation.")
            return {"status": "ready_for_core_data_loader", "archive_path": str(source),
                    "zip_created": False, "row_count": count, "live_validated": False, "submitted": False}
    package = build_zip(content)
    archive_path = publish_in_run_directory(output_dir, package) if output_dir is not None else publish(output, package)
    return {"status": "ready_for_core_data_loader", "archive_path": archive_path,
            "zip_created": True, "directory_created": output_dir is not None,
            "row_count": count, "live_validated": False, "submitted": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--request", help="Normalized generated-source JSON file, or - for stdin")
    source.add_argument("--source", type=Path, help="Direct CSV or ZIP; CSV bytes are preserved")
    parser.add_argument("--lookup-evidence", help="Exact lookup evidence JSON for direct input; file or -")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", action="store_true", help="Review/validate without writing CSV or ZIP")
    action.add_argument("--output-zip", type=Path, help="New transient ZIP; compliant native ZIPs stay in place")
    action.add_argument("--output-dir", type=Path,
                        help="Existing approved transient parent; create a run folder inheriting Windows permissions")
    parser.add_argument("--confirmed-review", help="Binding retained after user confirms generated tree and table")
    args = parser.parse_args(argv)
    try:
        require(not args.request or args.lookup_evidence is None,
                "Generated requests contain their own lookup_evidence.")
        result = prepare(request=read_json(args.request) if args.request else None, source=args.source,
                         evidence=read_json(args.lookup_evidence) if args.lookup_evidence else None,
                         dry_run=args.dry_run, output=args.output_zip, output_dir=args.output_dir,
                         confirmed_review=args.confirmed_review)
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except (PreparationError, OSError, ValueError, TypeError, KeyError, csv.Error,
            zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        failure = "artifact_persistence" if isinstance(error, OSError) else "input_validation"
        message = str(error) if isinstance(error, PreparationError) else "Unable to read, validate, or publish preparation input."
        print(json.dumps({"status": "blocked", "failure_class": failure, "message": message}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
