#!/usr/bin/env python3
"""Normalize SIC business inputs locally. Never authenticate, package or submit."""
from __future__ import annotations

import argparse
import csv
from contextlib import ExitStack, contextmanager
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import sys
import stat
from urllib.parse import urlsplit
import zipfile
from xml.etree import ElementTree as ET

TASK = "EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES"
LOOKUP = "EXM_SIC_CODE"
FIELDS = ("LookupCode", "Meaning", "Description", "EnabledFlag", "StartDateActive",
          "EndDateActive", "SetCode", "ViewApplicationId", "DisplaySequence", "Tag")
CASE_FIELDS = ("Test ID", "Requested action", "Expected outcome", "Baseline evidence / existing row",
               "Cleanup or restore requirement", "Actual result", "Run evidence / process ID", "Notes")
MAX_BYTES = 5 * 1024 * 1024
MAX_ROWS = 10000
SAFE_OUTPUT_SUPPORTED = (all(hasattr(os, name) for name in ('O_DIRECTORY', 'O_NOFOLLOW'))
                         and all(fn in os.supports_dir_fd for fn in (os.open, os.mkdir, os.link, os.unlink)))


class InputError(ValueError):
    pass


@contextmanager
def sic_artifact_directory(path, *, create=False, exclusive=False):
    """Pin a SIC output directory without following any path component."""
    path = Path(path).absolute()
    if '..' in path.parts:
        raise InputError('SIC artifact paths must not traverse directories.')
    if not SAFE_OUTPUT_SUPPORTED:
        raise InputError('SIC persistence requires symlink-safe directory-relative file operations.')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        fd = os.open(path.anchor, flags)
        stack.callback(os.close, fd)
        for index, part in enumerate(path.parts[1:], 1):
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    if exclusive and index == len(path.parts) - 1:
                        raise
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def publish_sic_artifact(directory, name, content):
    """Publish complete bytes atomically, without replacing another artifact."""
    if Path(name).name != name or name in ('', '.', '..'):
        raise InputError('SIC artifact publication requires a single filename.')
    temporary = '.sic-' + secrets.token_hex(16) + '.tmp'
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                 0o600, dir_fd=directory)
    try:
        stream = os.fdopen(fd, 'wb')
        fd = None  # The stream now owns this descriptor.
        with stream:
            if stream.write(content) != len(content):
                raise OSError('Incomplete SIC artifact write.')
            stream.flush()
            os.fsync(stream.fileno())
        # Hard-link publication is atomic and fails if any destination exists,
        # including a dangling symlink. Both names are relative to pinned FDs.
        os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory,
                follow_symlinks=False)
    finally:
        if fd is not None:
            os.close(fd)
        os.unlink(temporary, dir_fd=directory)


def load_module(name, path, root):
    root = Path(root).resolve()
    path = Path(path).absolute()
    try:
        relative = path.relative_to(root)
    except ValueError:
        raise InputError('Artifact helper must remain in the selected repository.') from None
    if '..' in relative.parts:
        raise InputError('Invalid artifact helper path.')
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise InputError('Artifact helper paths must not contain symlinks.')
    checked = path.resolve(strict=True)
    if not checked.is_relative_to(root) or not checked.is_file():
        raise InputError('Artifact helper must remain in the selected repository.')
    spec = importlib.util.spec_from_file_location(name, checked)
    if spec is None or spec.loader is None or Path(spec.origin).resolve() != checked:
        raise InputError('Artifact helper origin does not match the selected repository.')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    if Path(module.__file__).resolve() != checked:
        raise InputError('Loaded artifact helper origin changed.')
    return module


def repository_root(explicit=None):
    candidates = [Path(explicit)] if explicit else [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents]
    for root in candidates:
        registry = root / "core/project-mgmt/artifact-registry-manager"
        provider = registry / "scripts/project_artifact_paths.py"
        if ((registry / "SKILL.md").is_file() or provider.exists() or provider.is_symlink()) and (root / "schemas/skill-manifest.schema.json").is_file():
            return root.resolve()
    raise InputError("Select the FSCR repository with --repo-root.")


def write_project_intake(repo, project_root, output, result):
    """Write one new SIC JSON artifact in an initialized project."""
    project = Path(project_root).absolute()
    destination = Path(output).absolute()
    for path in (project, destination):
        if ".." in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise InputError("SIC output paths must not traverse directories or contain symlinks.")
    projects = Path(repo).resolve() / "project"
    if project.parent != projects or project.name == "_template":
        raise InputError("Select an implementation project under this repository's project directory.")
    artifacts = project / "artifacts"
    state = project / "state" / "project-state.json"
    if (not artifacts.is_dir() or not state.is_file()
            or any(p.is_symlink() for p in (state, *state.parents))):
        raise InputError("Initialize the selected implementation project before writing SIC output.")
    if (not destination.is_relative_to(artifacts) or destination == artifacts
            or destination.suffix.lower() != ".json"):
        raise InputError("SIC output must be a new JSON file inside the selected project's artifacts directory.")
    if not SAFE_OUTPUT_SUPPORTED:
        raise InputError("SIC persistence requires symlink-safe directory-relative file operations.")
    # Never reopen a validated absolute pathname. Each component is opened
    # without following links, and creation stays anchored to those handles.
    content = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        def directory(name, parent=None):
            fd = os.open(name, flags, dir_fd=parent)
            stack.callback(os.close, fd)
            return fd

        parent = directory(project.anchor)
        for part in project.parts[1:]:
            parent = directory(part, parent)
        state_dir = directory("state", parent)
        marker = os.open("project-state.json", os.O_RDONLY | os.O_NOFOLLOW, dir_fd=state_dir)
        stack.callback(os.close, marker)
        if not stat.S_ISREG(os.fstat(marker).st_mode):
            raise InputError("The initialized project state must be a regular file.")
        parent = directory("artifacts", parent)
        relative = destination.relative_to(artifacts)
        for part in relative.parts[:-1]:
            try:
                os.mkdir(part, mode=0o700, dir_fd=parent)
            except FileExistsError:
                pass
            parent = directory(part, parent)
        publish_sic_artifact(parent, relative.name, content)


def origin(value):
    if not isinstance(value, str) or value != value.strip() or any(c.isspace() for c in value):
        raise InputError("Base URL must be a credential-free HTTPS origin.")
    try:
        u = urlsplit(value)
        port = u.port
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment or u.path not in ("", "/"):
            raise ValueError()
        if not re.fullmatch(r"[A-Za-z0-9.-]+", u.hostname) or ".." in u.hostname:
            raise ValueError()
    except ValueError:
        raise InputError("Base URL must be a credential-free HTTPS origin.") from None
    return "https://" + u.hostname.lower() + (":" + str(port) if port and port != 443 else "")


def checked_rows(headers, values, start):
    if len(headers) != len(set(headers)) or any(h not in FIELDS + CASE_FIELDS for h in headers):
        raise InputError("Input has duplicate or unsupported column names. Use the documented SIC columns.")
    if not {"LookupCode", "Meaning"}.issubset(headers):
        raise InputError("Input must contain LookupCode and Meaning columns.")
    rows = []
    for n, values_row in enumerate(values, start):
        if not any(str(v).strip() for v in values_row):
            continue
        if len(values_row) > len(headers) and any(values_row[len(headers):]):
            raise InputError("A row has more values than its header.")
        row = dict(zip(headers, values_row))
        # Formatted empty input rows can contain result/notes cells. Never execute them.
        if not any(row.get(k, "") for k in FIELDS + ("Requested action",)):
            continue
        rows.append((n, row))
    if len(rows) > MAX_ROWS:
        raise InputError("Input exceeds the 10000-row intake limit.")
    return rows


def sic_workbook_rows(source):
    """Read the two SIC input sheets as bounded literal data, without core internals."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    relationship_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

    def reject(message):
        raise InputError(message)

    with zipfile.ZipFile(source) as archive:
        infos = archive.infolist()
        names = {item.filename for item in infos}
        if len(infos) > 1000 or len(names) != len(infos) or sum(i.file_size for i in infos) > 20 * 1024 * 1024:
            reject("Workbook exceeds safe intake bounds or contains duplicate members.")
        trees = {}
        for item in infos:
            name = item.filename
            if (name.startswith("/") or "\\" in name or ".." in PurePosixPath(name).parts
                    or stat.S_ISLNK(item.external_attr >> 16) or item.flag_bits & 1):
                reject("Unsafe or encrypted workbook member.")
            if any(part in name.lower() for part in ("vbaproject", "macrosheet", "externallinks/", "embeddings/", "activex/", "connections.xml", "querytables/")):
                reject("Macros, external data and embedded objects are not supported in SIC input.")
            if name.endswith((".xml", ".rels")):
                payload = archive.read(item)
                # Normalize UTF-16 markup for the declaration check before XML parsing.
                markup = payload.replace(b"\x00", b"").upper()
                if b"<!DOCTYPE" in markup or b"<!ENTITY" in markup:
                    reject("Workbook XML must not contain document type or entity declarations.")
                try:
                    trees[name] = ET.fromstring(payload)
                except ET.ParseError:
                    reject("Workbook contains malformed XML.")
                if name.endswith(".rels") and any(r.get("TargetMode", "").lower() == "external" for r in trees[name]):
                    reject("External workbook relationships are not supported.")
        workbook = trees.get("xl/workbook.xml")
        relationships = trees.get("xl/_rels/workbook.xml.rels")
        if workbook is None or relationships is None:
            reject("Workbook sheet definitions are missing.")
        rels = {}
        for item in relationships:
            key = item.get("Id")
            if not key or key in rels:
                reject("Workbook has duplicate or missing relationship identifiers.")
            rels[key] = item
        sheets = workbook.findall("s:sheets/s:sheet", ns)
        sheet_names = [sheet.get("name") for sheet in sheets]
        if len(sheet_names) != len(set(sheet_names)) or not {"Test setup", "SIC inputs"} <= set(sheet_names):
            reject("Workbook needs unique Test setup and SIC inputs sheets.")
        props = workbook.find("s:workbookPr", ns)
        date1904 = props is not None and props.get("date1904") in {"1", "true"}
        styles = trees.get("xl/styles.xml")
        formats = {} if styles is None else {int(n.get("numFmtId")): n.get("formatCode", "") for n in styles.findall("s:numFmts/s:numFmt", ns)}
        xfs = [] if styles is None else styles.findall("s:cellXfs/s:xf", ns)
        shared_tree = trees.get("xl/sharedStrings.xml")
        strings = [] if shared_tree is None else ["".join(t.text or "" for t in si.findall(".//s:t", ns)) for si in shared_tree.findall("s:si", ns)]

        def cell_value(cell):
            if cell.find("s:f", ns) is not None or cell.get("t") == "e":
                reject("SIC workbook input must contain literal values, not formulas or Excel errors.")
            kind = cell.get("t", "n")
            value = cell.findtext("s:v", "", ns)
            if kind == "inlineStr":
                return "".join(t.text or "" for t in cell.findall("s:is//s:t", ns))
            if kind == "s":
                if not value.isdigit() or int(value) >= len(strings):
                    reject("Invalid workbook shared-string reference.")
                return strings[int(value)]
            if kind == "str" or value == "":
                return value
            if kind == "d":
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    reject("Use a date-only workbook value without a time component.")
                return date.fromisoformat(value).isoformat()
            if kind != "n":
                reject("SIC workbook cells must contain literal text or calendar dates.")
            try:
                number = Decimal(value)
                style = int(cell.get("s", "0"))
                if (style < 0 or (xfs and style >= len(xfs)) or (not xfs and style != 0)
                        or not number.is_finite() or number.adjusted() > 20):
                    raise ValueError()
                format_id = int(xfs[style].get("numFmtId", "0")) if xfs else 0
            except (ValueError, InvalidOperation):
                reject("Invalid workbook number or style reference.")
            code = formats.get(format_id, "")
            code = re.sub(r'\[\$[^\]]*\]|\[(?:black|blue|cyan|green|magenta|red|white|yellow)\]', '', code, flags=re.I)
            code = re.sub(r'"(?:[^"]|"")*"|\\.|_.|\*.', '', code).lower()
            calendar = format_id in {14, 15, 16, 17} or bool(re.fullmatch(r"[ymd\s/.,()\-]+", code) and "d" in code and ("m" in code or "y" in code))
            if calendar:
                epoch = date(1904, 1, 1) if date1904 else date(1899, 12, 31)
                if (number != number.to_integral_value() or number < (0 if date1904 else 1)
                        or number > (date.max - epoch).days + (0 if date1904 else 1) or (not date1904 and number == 60)):
                    reject("Excel dates must be real calendar days without a time component.")
                return (epoch + timedelta(days=int(number) - (1 if not date1904 and number > 60 else 0))).isoformat()
            # Retain the numeric type so intake rejects numeric codes instead of losing zeros.
            return int(number) if number == number.to_integral_value() else float(number)

        result = {}
        for sheet in sheets:
            if sheet.get("name") not in {"Test setup", "SIC inputs"}:
                continue
            rel = rels.get(sheet.get("{" + relationship_ns + "}id"))
            if rel is None or rel.get("Type") != relationship_ns + "/worksheet":
                reject("SIC input sheet does not identify a worksheet.")
            target = rel.get("Target", "")
            member = target.lstrip("/") if target.startswith("/") else "xl/" + target
            if ".." in PurePosixPath(member).parts or "\\" in member or not member.startswith("xl/worksheets/") or member not in trees:
                reject("Unsafe or missing SIC worksheet member.")
            rows, seen, width = {}, set(), 0
            for row in trees[member].findall("s:sheetData/s:row", ns):
                for cell in row.findall("s:c", ns):
                    address = cell.get("r", "")
                    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", address)
                    if not match or address in seen or row.get("r") != match[2]:
                        reject("Workbook contains invalid or duplicate cell coordinates.")
                    column = 0
                    for char in match[1]:
                        column = column * 26 + ord(char) - 64
                    index = int(match[2])
                    if index > MAX_ROWS + 100 or column > 64:
                        reject("Workbook used range exceeds the supported SIC intake bounds.")
                    seen.add(address)
                    rows.setdefault(index, {})[column] = cell_value(cell)
                    width = max(width, column)
            result[sheet.get("name")] = [tuple(rows.get(i, {}).get(c, "") for c in range(1, width + 1)) for i in range(1, max(rows, default=0) + 1)]
        return result["Test setup"], result["SIC inputs"]


def read_source(source, root):
    source = Path(source)
    if source.stat().st_size > MAX_BYTES:
        raise InputError("Input exceeds the 5 MiB intake limit.")
    context = {}
    if source.suffix.lower() == ".json":
        data = json.loads(source.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or set(data) - {"rows", "context"}:
            raise InputError("JSON must contain rows and optional context only.")
        context = data.get("context", {})
        if not isinstance(context, dict) or set(context) - {"environment", "base_url", "task_code", "lookup_type"}:
            raise InputError("JSON context contains unsupported fields; never include credentials.")
        raw = data.get("rows")
        if not isinstance(raw, list) or len(raw) > MAX_ROWS or any(not isinstance(r, dict) for r in raw):
            raise InputError("JSON rows must be an array of at most 10000 objects.")
        for r in raw:
            if set(r) - set(FIELDS + CASE_FIELDS):
                raise InputError("JSON row contains unsupported fields.")
        rows = list(enumerate(raw, 1))
    elif source.suffix.lower() == ".csv":
        with source.open(encoding="utf-8-sig", newline="") as f:
            records = list(csv.reader(f))
        if not records:
            raise InputError("CSV is empty.")
        rows = checked_rows(records[0], records[1:], 2)
    elif source.suffix.lower() == ".xlsx":
        setup, inputs = sic_workbook_rows(source)
        values = {}
        for row in setup:
            if len(row) >= 2 and row[0] in {"Environment", "Base URL", "Task code", "Lookup type"}:
                if row[0] in values:
                    raise InputError("Workbook has duplicate target/task settings.")
                values[row[0]] = row[1]
        context = {key: values.get(label, "") for key, label in (("environment", "Environment"), ("base_url", "Base URL"), ("task_code", "Task code"), ("lookup_type", "Lookup type"))}
        matches = [i for i, row in enumerate(inputs) if "LookupCode" in row and "Meaning" in row]
        if len(matches) != 1:
            raise InputError("Workbook must have exactly one SIC input header row.")
        i = matches[0]
        headers = list(inputs[i])
        while headers and headers[-1] == "":
            headers.pop()
        rows = checked_rows(headers, inputs[i + 1:], i + 2)
    else:
        raise InputError("Use an XLSX workbook, UTF-8 CSV or JSON input file.")
    if not rows:
        raise InputError("No SIC business input rows were found.")
    return context, rows


def prepare(source, environment, base_url, root, action=None, retarget_confirmed=False):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", environment):
        raise InputError("Supply a nonempty environment label without whitespace.")
    target = {"name": environment, "base_url": origin(base_url)}
    context, rows = read_source(source, root)
    for key, expected in (("task_code", TASK), ("lookup_type", LOOKUP)):
        if context.get(key) not in (None, "", expected):
            raise InputError("Input task or lookup type does not match this SIC skill.")
    differs = bool(context.get("environment") and context["environment"] != environment)
    if context.get("base_url"):
        differs |= origin(context["base_url"]) != target["base_url"]
    if differs and not retarget_confirmed:
        raise InputError("Input names a different environment. Correct it or explicitly use --retarget-confirmed after selecting the intended target.")
    output, errors, seen = [], [], set()
    for n, raw in rows:
        row_errors = []
        for key, val in raw.items():
            if not isinstance(val, str):
                row_errors.append({"row": n, "field": key, "message": "Supply literal text; preserve codes and identifiers as strings."})
            elif key in FIELDS + ("Requested action",) and val.startswith("="):
                row_errors.append({"row": n, "field": key, "message": "Formula inputs are not accepted; supply a literal value."})
        if row_errors:
            errors.extend(row_errors)
            continue
        selected = raw.get("Requested action", "").strip().lower() or action
        if selected != "create":
            errors.append({"row": n, "field": "Requested action", "message": "This intake handles create requests. Supply create explicitly; other operations need their own workflow."})
        elif action and raw.get("Requested action", "").strip() and raw["Requested action"].strip().lower() != action:
            errors.append({"row": n, "field": "Requested action", "message": "Row action conflicts with the explicitly supplied action."})
        values = {k: raw[k] for k in FIELDS if raw.get(k, "") != ""}
        for key in ("LookupCode", "Meaning"):
            if not values.get(key, "").strip():
                errors.append({"row": n, "field": key, "message": "Required by the SIC create intake contract."})
        for key, val in values.items():
            if val != val.strip() or any(ord(c) < 32 and c not in "\n\t" for c in val):
                errors.append({"row": n, "field": key, "message": "Remove boundary whitespace or unsupported control characters explicitly."})
        if values.get("EnabledFlag", "Y") not in ("Y", "N"):
            errors.append({"row": n, "field": "EnabledFlag", "message": "Use Y or N when supplied. Blank requests no default."})
        parsed = {}
        for key in ("StartDateActive", "EndDateActive"):
            if key in values:
                try:
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", values[key]):
                        raise ValueError()
                    parsed[key] = date.fromisoformat(values[key])
                except ValueError:
                    errors.append({"row": n, "field": key, "message": "Use a valid YYYY-MM-DD date or an Excel date cell."})
        if len(parsed) == 2 and parsed["EndDateActive"] < parsed["StartDateActive"]:
            errors.append({"row": n, "field": "EndDateActive", "message": "The requested end date precedes the start date."})
        for key in ("ViewApplicationId", "DisplaySequence"):
            if key in values and not re.fullmatch(r"-?\d+", values[key]):
                errors.append({"row": n, "field": key, "message": "Use an integer encoded as text when supplied."})
        identity = tuple(values.get(k, "") for k in ("LookupCode", "ViewApplicationId", "SetCode"))
        if identity in seen:
            errors.append({"row": n, "field": "LookupCode", "message": "Duplicate proposed code and reference context in this input."})
        seen.add(identity)
        output.append({"source_row": n, "operation": "create", "lookup_type": LOOKUP, "values": values,
                       "unresolved_references": [k for k in ("ViewApplicationId", "SetCode") if not values.get(k)],
                       "reference_status": "Target-environment resolution required; supplied reference text is not a verified identifier."})
    return {"schema_version": "sic-business-input-v1", "task_code": TASK, "lookup_type": LOOKUP,
            "environment": target, "release_policy": "capability-based; no fixed release requirement",
            "source_sha256": hashlib.sha256(Path(source).read_bytes()).hexdigest(),
            "retarget_confirmed": bool(differs and retarget_confirmed),
            "input_status": "invalid" if errors else "normalized", "rows": output, "errors": errors,
            "submission_ready": False, "next_stage": "task-contract-and-environment-validation",
            "boundary": "Business input only, not an FSM package or approval. Resolve current references and existing codes, validate the task contract, then use core.data-loader with the active Run Book."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--environment", required=True)
    p.add_argument("--base-url", required=True)
    p.add_argument("--action", choices=["create"])
    p.add_argument("--retarget-confirmed", action="store_true")
    p.add_argument("--repo-root", type=Path)
    p.add_argument("--project-root", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--dry-run", action="store_true", help="Validate and summarize without writing.")
    a = p.parse_args()
    stage = "input_validation"
    try:
        root = repository_root(a.repo_root)
        result = prepare(a.source, a.environment, a.base_url, root, a.action, a.retarget_confirmed)
        if a.output and not a.dry_run:
            if not a.project_root:
                raise InputError("--output requires --project-root.")
            provider = root / "core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py"
            destination = a.output
            if provider.exists() or provider.is_symlink():
                paths = load_module("sic_artifact_paths", provider, root)
                destination = paths.validate_artifact_path(a.output, a.project_root)
            stage = "artifact_persistence"
            write_project_intake(root, a.project_root, destination, result)
        print(json.dumps({k: result[k] for k in ("input_status", "submission_ready", "next_stage", "errors")} | {"row_count": len(result["rows"])}))
        return 2 if result["errors"] else 0
    except (Exception, KeyboardInterrupt) as exc:
        # Core and parser exceptions may contain source values or local credentials.
        if isinstance(exc, KeyboardInterrupt) and stage != "artifact_persistence":
            raise
        failure_class = "artifact_persistence" if stage == "artifact_persistence" and isinstance(exc, (OSError, KeyboardInterrupt)) else "input_validation"
        message = (str(exc) if isinstance(exc, InputError) else
                   "SIC output could not be safely persisted. Check destination permissions and available disk space before retrying." if failure_class == "artifact_persistence" else
                   "Input or artifact could not be read/validated. Check format, paths and FSCR core availability.")
        print(json.dumps({"input_status": "invalid", "submission_ready": False, "failure_class": failure_class, "message": message}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
