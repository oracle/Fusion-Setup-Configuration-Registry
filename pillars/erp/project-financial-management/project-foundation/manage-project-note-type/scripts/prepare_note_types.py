#!/usr/bin/env python3
"""Inspect a Projects FSM export, prepare a ZIP, or validate a final load ZIP."""

import argparse
import csv
import errno
import hashlib
import io
import json
import os
import re
import stat
import sys
import zipfile
from collections import Counter
from contextlib import ExitStack, contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit
from xml.etree import ElementTree

TASK = "PJF_MANAGE_PROJECT_NOTE_TYPE"
OFFERING = "PJF_PROJ_MNG"
AREA = "ORA_PJF_PROJECT_FOUNDATION_FA"
LOOKUP = "ZMM_NOTE_TYPE"
PARENT = "FND_APP_STANDARD_LOOKUP.csv"
CHILD = "ORA_FND_APP_STANDARD_LOOKUP_CODE.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
PARENT_FIELDS = (
    "LookupType Meaning Description CreatedBy CreationDate LastUpdatedBy LastUpdateDate "
    "LastUpdateLogin ModuleId CustomizationLevel RestAccessSecured BossAppPackageName "
    "BossAppPackageVersion BossModuleName BossIdentifier"
).split()
CHILD_FIELDS = (
    "FND_APP_STANDARD_LOOKUP.LookupType LookupCode Meaning Description EnabledFlag "
    "StartDateActive EndDateActive DisplaySequence CreatedBy CreationDate LastUpdatedBy "
    "LastUpdateDate LastUpdateLogin Tag"
).split()
BUSINESS_FIELDS = (
    "Meaning", "Description", "EnabledFlag", "StartDateActive", "EndDateActive", "DisplaySequence", "Tag",
)
JOIN = CHILD_FIELDS[0]
DATES = ("StartDateActive", "EndDateActive")
AUDIT_FIELDS = ("CreatedBy", "LastUpdatedBy")
DELIVERED = "SEED_DATA_FROM_APPLICATION"
MAX_ARCHIVE = 4_000_000
BOSS_FIELDS = PARENT_FIELDS[-4:]
STANDARD_LOOKUP_PATH = "/fscmRestApi/resources/11.13.18.05/standardLookups"


class Blocked(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def digest(data):
    return hashlib.sha256(data).hexdigest()


def csv_rows(data, fields):
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != fields:
        raise Blocked("SCHEMA_MISMATCH", "Native CSV headers differ from the reviewed task.")
    rows = []
    for record in reader:
        if len(record) != len(fields):
            raise Blocked("SCHEMA_MISMATCH", "Native CSV row does not match its header.")
        rows.append(dict(zip(fields, record)))
    return rows


def read_baseline(raw, *, expected_process_env, lookup_snapshot=None):
    if len(raw) > MAX_ARCHIVE:
        raise Blocked("INVALID_EXPORT", "The native archive exceeds the inspection size limit.")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        files = archive.infolist()
        names = [file.filename for file in files]
        if len(names) != 3 or set(names) != {PARENT, CHILD, METADATA}:
            raise Blocked("SCHEMA_MISMATCH", "Expected exactly the two native CSV members and ASM metadata.")
        if sum(file.file_size for file in files) > MAX_ARCHIVE:
            raise Blocked("INVALID_EXPORT", "The native archive exceeds the expanded size limit.")
        for file in files:
            if stat.S_IFMT(file.external_attr >> 16) not in (0, stat.S_IFREG) or file.flag_bits & 1:
                raise Blocked("INVALID_EXPORT", "An archive member is encrypted or is not a regular file.")
        parts = {name: archive.read(name) for name in names}

    metadata = parts[METADATA].decode("utf-8-sig")
    if re.search(r"<!\s*(DOCTYPE|ENTITY)", metadata, flags=re.IGNORECASE):
        raise Blocked("INVALID_EXPORT", "Native metadata contains an unsupported XML declaration.")
    root = ElementTree.fromstring(metadata)

    def values(tag):
        return [node.text for node in root.iter() if node.tag.rsplit("}", 1)[-1] == tag]

    for tag, expected in (
        ("ObjectType", "TASK"), ("ObjectShortName", TASK), ("ProcessStatus", "COMPLETED"),
    ):
        if values(tag) != [expected]:
            raise Blocked("TASK_MISMATCH", f"Native export must contain one {tag} with value {expected}.")
    environments = values("ProcessEnv")
    if len(environments) != 1 or not (environments[0] or "").strip():
        raise Blocked("BASELINE_UNVERIFIED", "Native export must contain one nonblank ProcessEnv.")
    if environments[0].casefold() != expected_process_env.casefold():
        raise Blocked("BASELINE_UNVERIFIED", "Native export environment differs from the selected pod.")
    scope_values = {}
    for row in root.iter():
        if row.tag.rsplit("}", 1)[-1] != "MigrationProcessScopeValueCSVMetadataVORow":
            continue
        fields = {"ScopeValueBoAttributeId": [], "ScopeValueBoAttributeValue": []}
        for node in row:
            field = node.tag.rsplit("}", 1)[-1]
            if field in fields:
                fields[field].append(node.text or "")
        for field, entries in fields.items():
            if len(entries) != 1 or not entries[0].strip():
                raise Blocked("TASK_MISMATCH", f"Each native scope row must contain one nonblank {field}.")
        attribute = fields["ScopeValueBoAttributeId"][0]
        value = fields["ScopeValueBoAttributeValue"][0]
        scope_values.setdefault(attribute, set()).add(value)
    if scope_values.get("lookupType") != {LOOKUP} or scope_values.get("mode") != {"edit"}:
        raise Blocked("TASK_MISMATCH", "Native export scope differs from the Projects note lookup.")
    parents = csv_rows(parts[PARENT], PARENT_FIELDS)
    if not parents:
        if lookup_snapshot is None:
            raise Blocked("PARENT_MISSING", "The export contains no ZMM_NOTE_TYPE parent row.")
        if (csv_rows(parts[CHILD], CHILD_FIELDS) or values("ProcessType") != ["EXPORT"]
                or len(values("ProcessRelease")) != 1 or not values("ProcessRelease")[0]):
            raise Blocked("BASELINE_UNVERIFIED", "Use a completed header-only data export with a declared release.")
        parent, rows = read_lookup_snapshot(lookup_snapshot, expected_process_env, values("ProcessRelease")[0])
        parts[PARENT] = csv_content(PARENT_FIELDS, [parent], parts[PARENT])
        return parts, rows
    if lookup_snapshot is not None:
        raise Blocked("BASELINE_UNVERIFIED", "Use the populated native export without a lookup snapshot.")
    if len(parents) != 1:
        raise Blocked("PARENT_AMBIGUOUS", "The native export contains more than one lookup parent.")
    parent = parents[0]
    if parent["LookupType"] != LOOKUP or parent["CustomizationLevel"] != "E":
        raise Blocked("PARENT_INELIGIBLE", "The export must contain the Extension-level Notes parent.")

    rows = {}
    for row in csv_rows(parts[CHILD], CHILD_FIELDS):
        code = row["LookupCode"]
        if row[JOIN] != LOOKUP or not code.strip():
            raise Blocked("IDENTITY_INVALID", "The export contains an out-of-scope or unidentified code.")
        if code in rows:
            raise Blocked("IDENTITY_AMBIGUOUS", f"The export contains multiple rows for {code}.")
        rows[code] = row
    return parts, rows


def text_value(value, minimum, maximum):
    return isinstance(value, str) and minimum <= len(value) <= maximum and (
        minimum == 0 or bool(value.strip())
    )


def sequence_value(value):
    return type(value) in (str, int) and re.fullmatch(r"[+-]?[0-9]+", str(value)) is not None


def native_sequence(value):
    text = str(value)
    digits = text.lstrip("+-").lstrip("0") or "0"
    return "-" + digits if text.startswith("-") and digits != "0" else digits


def date_value(value):
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def response_links(document):
    context = document.get("@context", {})
    links = document.get("links", context.get("links", []) if isinstance(context, dict) else [])
    return links if isinstance(links, list) else []


def has_lookup_link(document, relation, origin, path):
    matches = []
    for link in response_links(document):
        if isinstance(link, dict) and link.get("rel") == relation and isinstance(link.get("href"), str):
            uri = urlsplit(link["href"])
            if uri.path == path:
                same_origin = f"{uri.scheme}://{uri.netloc}".lower().removesuffix(":443") == origin
                unfiltered = all(key in ("limit", "offset") for key, _ in parse_qsl(uri.query, keep_blank_values=True))
                matches.append(same_origin and unfiltered and not uri.fragment)
    return matches == [True]


def read_lookup_snapshot(snapshot, environment, release):
    invalid = "LOOKUP_SNAPSHOT_UNVERIFIED"
    if (not isinstance(snapshot, dict) or snapshot.get("environment") != environment
            or snapshot.get("release") != release
            or not text_value(snapshot.get("capture_ref"), 1, 2048)
            or not isinstance(snapshot.get("origin"), str)
            or not re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::443)?", snapshot["origin"])):
        raise Blocked(invalid, "Bind the Apps Common snapshot to this pod, release, origin and acquisition.")
    origin = snapshot["origin"].lower().removesuffix(":443")
    parent_path = f"{STANDARD_LOOKUP_PATH}/{LOOKUP}"
    child_path = f"{parent_path}/child/lookupCodes"
    response = snapshot.get("parent")
    items = response.get("items") if isinstance(response, dict) else None
    if (not isinstance(items, list) or len(items) != 1 or not isinstance(items[0], dict)
            or response.get("offset") != 0 or response.get("count") != 1 or response.get("hasMore") is not False):
        raise Blocked(invalid, "Resolve exactly one delivered Notes parent from a complete lookup response.")
    record = items[0]
    standard_fields = PARENT_FIELDS[:-len(BOSS_FIELDS)]
    if (not set(standard_fields) <= record.keys() or record.get("LookupType") != LOOKUP
            or record.get("CustomizationLevel") != "E" or record.get("RestAccessSecured") != "SECURE"
            or not text_value(record.get("Meaning"), 1, 240) or not text_value(record.get("ModuleId"), 1, 240)
            or any(record.get(field) not in (None, "") for field in BOSS_FIELDS)
            or not has_lookup_link(record, "self", origin, parent_path)
            or not has_lookup_link(record, "child", origin, child_path)):
        raise Blocked(invalid, "The snapshot does not establish the exact secured Extension-level Notes parent.")
    parent = lookup_cells(record, PARENT_FIELDS)
    for field in ("CreationDate", "LastUpdateDate"):
        if parent[field]:
            try:
                timestamp = datetime.fromisoformat(parent[field].replace("Z", "+00:00"))
                if timestamp.tzinfo is None:
                    raise ValueError("Missing timezone")
                parent[field] = timestamp.astimezone(timezone.utc).strftime("%Y/%m/%d %H:%M:%S.%f")[:-3]
            except ValueError as error:
                raise Blocked(invalid, f"The Notes parent {field} cannot be represented in the native ZIP.") from error

    pages = snapshot.get("pages")
    if not isinstance(pages, list) or not pages:
        raise Blocked(invalid, "Supply every page of the unfiltered lookup code collection.")
    rows = {}
    offset = 0
    for index, page in enumerate(pages):
        items = page.get("items") if isinstance(page, dict) else None
        more = index < len(pages) - 1
        if (not isinstance(items, list) or page.get("hasMore") is not more
                or page.get("count") != len(items) or page.get("offset") != offset or (more and not items)
                or not has_lookup_link(page, "self", origin, child_path)):
            raise Blocked(invalid, "Lookup code pages must be complete, in order and from this parent and origin.")
        for record in items:
            if not isinstance(record, dict) or not set(CHILD_FIELDS[1:]) <= record.keys():
                raise Blocked(invalid, "A saved note type is missing fields needed for comparison.")
            row = lookup_cells(record, CHILD_FIELDS)
            code = row["LookupCode"]
            if (not code.strip() or code in rows or not row["Meaning"].strip()
                    or row["EnabledFlag"] not in ("Y", "N")
                    or any(row[field] and not date_value(row[field]) for field in DATES)
                    or (row["DisplaySequence"] and not sequence_value(row["DisplaySequence"]))):
                raise Blocked(invalid, "A saved note type has a duplicate code or invalid business values.")
            for field in DATES:
                row[field] = row[field].replace("-", "/")
            row[JOIN] = LOOKUP
            rows[code] = row
        offset += len(items)
    return parent, rows


def lookup_cells(record, fields):
    values = {field: record.get(field) for field in fields}
    if any(value is not None and type(value) not in (str, int) for value in values.values()):
        raise Blocked("LOOKUP_SNAPSHOT_UNVERIFIED", "A lookup field has an unsupported value type.")
    return {field: "" if value is None else str(value) for field, value in values.items()}


def matches(field, saved, requested):
    if requested is None:
        requested = ""
    if field == "DisplaySequence" and sequence_value(saved) and sequence_value(requested):
        return native_sequence(saved) == native_sequence(requested)
    if field in DATES and isinstance(requested, str):
        return saved.replace("/", "-") == requested.replace("/", "-")
    return saved == requested


def validate(request):
    issues = []
    if not isinstance(request, dict):
        raise Blocked("INVALID_INPUT", "Provide a JSON request object.")
    allowed = {"environment", "operation", "LookupType", "records"}
    if request.keys() - allowed:
        issues.append(("request", "UNSUPPORTED", "Use only the declared request fields."))
    operation = request.get("operation")
    if not text_value(request.get("environment"), 1, 2048):
        issues.append(("environment", "REQUIRED", "Supply the selected target environment."))
    if operation not in ("review", "create", "update"):
        issues.append(("operation", "UNSUPPORTED", "Choose review, create or update."))
    if request.get("LookupType", LOOKUP) != LOOKUP:
        issues.append(("LookupType", "SCOPE_MISMATCH", f"Use the fixed lookup type {LOOKUP}."))
    records = request.get("records", [])
    if not isinstance(records, list) or (not records and operation != "review"):
        return issues + [("records", "REQUIRED", "Supply one or more code records.")]
    seen = set()
    for index, record in enumerate(records, 1):
        label = f"records[{index}]"
        if not isinstance(record, dict):
            issues.append((label, "INVALID_INPUT", "Supply a code record."))
            continue
        code = record.get("LookupCode")
        if not text_value(code, 1, 30):
            issues.append((label, "CODE_INVALID", "Enter an exact Lookup Code of 1–30 characters."))
        else:
            if code in seen:
                issues.append((label, "DUPLICATE_CODE", f"Use one operation for {code}."))
            if operation == "create" and code.upper().startswith("ORA_"):
                issues.append((label, "CODE_RESERVED", "Use a customer code outside the ORA_ prefix."))
            seen.add(code)
        accepted = {"LookupCode"}
        if operation in ("create", "update"):
            accepted.update(BUSINESS_FIELDS)
        if operation == "update":
            accepted.add("expected_current")
        for field in sorted(record.keys() - accepted):
            message = "This field is outside the supported request."
            if field == "Lookup_DFF":
                message = "The Lookup DFF column is not supported."
            issues.append((f"{label}.{field}", "UNSUPPORTED", message))
        if (operation == "create" or "Meaning" in record) and not text_value(record.get("Meaning"), 1, 80):
            issues.append((label, "MEANING_INVALID", "Enter a Meaning of 1–80 characters."))
        if "EnabledFlag" in record and record["EnabledFlag"] not in ("Y", "N"):
            issues.append((label, "ENABLED_INVALID", "Use Y or N for Enabled."))
        if "Description" in record and not text_value(record["Description"], 0, 240):
            issues.append((label, "DESCRIPTION_INVALID", "Use up to 240 characters or an explicit empty string to clear."))
        if "Tag" in record and (not isinstance(record["Tag"], str) or not record["Tag"].strip()):
            issues.append((f"{label}.Tag", "TAG_INVALID", "Enter a nonblank Tag or omit it to retain the default or saved value."))
        sequence = record.get("DisplaySequence")
        if "DisplaySequence" in record and not sequence_value(sequence) and not (
            operation == "create" and sequence in ("", None)
        ):
            issues.append((label, "SEQUENCE_INVALID", "Supply Display Sequence as a whole number."))
        supplied = {field: record[field] for field in DATES if field in record}
        for field, value in supplied.items():
            if value is None and operation == "update":
                issues.append((f"{label}.{field}", "DATE_INVALID", "Use an explicit empty string to clear a date."))
            elif value not in ("", None) and not date_value(value):
                issues.append((f"{label}.{field}", "DATE_INVALID", "Enter a valid ISO calendar date."))
        if len(supplied) == 2 and all(date_value(value) for value in supplied.values()):
            if date_value(supplied[DATES[0]]) > date_value(supplied[DATES[1]]):
                issues.append((label, "INTERVAL_INVALID", "Set End Date on or after Start Date."))
        if operation == "update":
            if not record.keys() & BUSINESS_FIELDS:
                issues.append((label, "CHANGE_REQUIRED", "Supply a supported update field."))
            expected = record.get("expected_current", {})
            if not isinstance(expected, dict) or expected.keys() - BUSINESS_FIELDS or any(
                value is not None and type(value) not in (str, int) for value in expected.values()
            ):
                issues.append((label, "EXPECTED_INVALID", "Use a mapping of saved business fields and expected values."))
    return issues


def check_binding(request, evidence, raw):
    wanted = {
        "environment": request["environment"],
        "offering_code": OFFERING,
        "functional_area_code": AREA,
        "task_code": TASK,
        "export_sha256": digest(raw),
        "complete": True,
    }
    if not isinstance(evidence, dict) or evidence.get("complete") is not True or any(
        evidence.get(key) != value for key, value in wanted.items()
    ):
        raise Blocked("BASELINE_UNVERIFIED", "Use a fresh complete Projects task export bound to this target.")
    owned = evidence.get("customer_ownership", {})
    if not isinstance(owned, dict) or any(not text_value(ref, 1, 2048) for ref in owned.values()):
        raise Blocked("OWNERSHIP_UNVERIFIED", "Use exact codes with references to corroborated customer ownership.")
    return owned


def ownership(row, owned):
    markers = [row[field].strip() for field in AUDIT_FIELDS]
    code = row["LookupCode"]
    if code.upper().startswith("ORA_") or any(marker.upper() == DELIVERED for marker in markers):
        return "protected"
    if all(markers) and code in owned:
        return "customer"
    return "unverified"


def native_value(field, value):
    if value in ("", None):
        return ""
    if field in DATES:
        return value.replace("-", "/")
    if field == "DisplaySequence":
        return native_sequence(value)
    return value


def changes_for(request, rows, owned):
    operation = request["operation"]
    selected = []
    matching = []
    issues = []
    existing_creates = []
    claimed_meanings = {}
    for row in rows.values():
        claimed_meanings.setdefault(row["Meaning"], set()).add(row["LookupCode"])
    for record in request["records"]:
        code = record["LookupCode"]
        current = rows.get(code)
        explicit = {field: native_value(field, record[field]) for field in BUSINESS_FIELDS if field in record}
        if operation == "create":
            if current is not None:
                differences = {
                    field: {"saved": current[field], "requested": record[field]}
                    for field, value in explicit.items() if not matches(field, current[field], value)
                }
                eligibility = ownership(current, owned)
                comparison = {
                    "LookupCode": code,
                    "saved_values": {field: current[field] for field in BUSINESS_FIELDS},
                    "differences": differences,
                    "eligibility": eligibility,
                }
                if not differences:
                    matching.append(code)
                    comparison["status"] = "ALREADY_MATCHES"
                else:
                    comparison["status"] = "CREATE_CONFLICT"
                    if eligibility == "customer":
                        comparison["confirmation_question"] = (
                            f"{code} already exists with different values. "
                            "Would you like to request an explicit update for this code?"
                        )
                        message = "The code exists with different values. Ask whether to request an explicit update."
                    else:
                        message = "The code exists with different values. Its ownership does not permit an update proposal."
                    issues.append((code, "CREATE_CONFLICT", message))
                existing_creates.append(comparison)
                continue
            conflicts = claimed_meanings.setdefault(record["Meaning"], set())
            if conflicts:
                issues.append((code, "DUPLICATE_MEANING", "Enter a unique Meaning within this lookup and batch."))
            conflicts.add(code)
            row = dict.fromkeys(CHILD_FIELDS, "")
            row.update({JOIN: LOOKUP, "LookupCode": code, "EnabledFlag": "Y"})
            row.update(explicit)
            selected.append(row)
            continue
        if current is None:
            issues.append((code, "CODE_MISSING", "The code is absent from the complete lookup export."))
            continue
        owner = ownership(current, owned)
        if owner != "customer":
            code_type = "CODE_PROTECTED" if owner == "protected" else "OWNERSHIP_UNVERIFIED"
            issues.append((code, code_type, "The code is protected or lacks corroborated customer ownership."))
            continue
        expected = record.get("expected_current", {})
        if any(not matches(field, current[field], value) for field, value in expected.items()):
            issues.append((code, "BASELINE_STALE", "Saved values differ from the asserted baseline. Refresh and review the change."))
            continue
        updated = {**current, **explicit}
        if any(field in explicit for field in DATES):
            start, end = (date_value(updated[field].replace("/", "-")) for field in DATES)
            if any(updated[field] and value is None for field, value in zip(DATES, (start, end))):
                issues.append((code, "SAVED_DATE_UNVERIFIED", "A saved effective date format could not be verified."))
                continue
            if start is not None and end is not None and start > end:
                issues.append((code, "INTERVAL_INVALID", "Set End Date on or after Start Date."))
                continue
        if all(matches(field, current[field], value) for field, value in explicit.items()):
            matching.append(code)
        else:
            selected.append(updated)
    if operation == "update":
        meanings = {row["LookupCode"]: row["Meaning"] for row in selected
                    if row["Meaning"] != rows[row["LookupCode"]]["Meaning"]}
        totals = Counter(meanings.get(code, row["Meaning"]) for code, row in rows.items())
        issues.extend((code, "DUPLICATE_MEANING", "Enter a unique Meaning within this lookup and batch.")
                      for code, meaning in meanings.items() if totals[meaning] > 1)
    return selected, matching, issues, existing_creates


def csv_content(fields, rows, original):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fields)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8")


def build_candidate(parts, selected):
    child = csv_content(CHILD_FIELDS, selected, parts[CHILD])
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in parts.items():
            member = zipfile.ZipInfo(name)
            member.create_system = 3  # Keep ZIP creator metadata independent of the host.
            archive.writestr(member, child if name == CHILD else content,
                             compress_type=zipfile.ZIP_DEFLATED)
    return output.getvalue()


def prepare(request, evidence, raw):
    result = {"task_code": TASK, "lookup_type": LOOKUP}
    issues = validate(request)
    if issues:
        return {**result, "status": "VALIDATION_FAILED", "issues": issues,
                "reference_checks": "not_assessed"}, None
    result.update(environment=request["environment"], operation=request["operation"])
    owned = check_binding(request, evidence, raw)
    snapshot = evidence.get("lookup_snapshot") if request["operation"] in ("create", "review") else None
    parts, rows = read_baseline(raw, expected_process_env=request["environment"], lookup_snapshot=snapshot)
    result["baseline_sha256"] = digest(raw)
    if request["operation"] == "review":
        codes = [record["LookupCode"] for record in request.get("records", [])] or list(rows)
        if snapshot is not None:
            result["parent"] = csv_rows(parts[PARENT], PARENT_FIELDS)[0]
        return {
            **result, "status": "REVIEWED",
            "records": [
                {"LookupCode": code, **{field: rows[code][field] for field in BUSINESS_FIELDS},
                 "eligibility": ownership(rows[code], owned)} for code in codes if code in rows
            ],
            "missing_codes": [code for code in codes if code not in rows],
        }, None
    selected, matching, issues, existing_creates = changes_for(request, rows, owned)
    if existing_creates:
        result["existing_create_records"] = existing_creates
    if issues:
        return {**result, "status": "BLOCKED", "issues": issues, "already_matches": matching}, None
    if not selected:
        return {**result, "status": "ALREADY_MATCHES", "already_matches": matching}, None
    data = build_candidate(parts, selected)
    codes = {row["LookupCode"] for row in selected}
    return {
        **result,
        "status": "CANDIDATE",
        "archive_sha256": digest(data),
        "already_matches": matching,
        "preserved_count": len(rows.keys() - codes),
        "changes": [
            {
                "LookupCode": row["LookupCode"],
                "before": {field: rows[row["LookupCode"]][field] for field in BUSINESS_FIELDS}
                if row["LookupCode"] in rows else None,
                "after": {field: row[field] for field in BUSINESS_FIELDS},
            }
            for row in selected
        ],
    }, data


@contextmanager
def open_directory(start, components):
    directory = os.dup(start)
    try:
        for component in components:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        yield directory
    except OSError as error:
        if error.errno in (errno.ELOOP, errno.ENOTDIR):
            raise Blocked("ARTIFACT_PATH", "Use real directories inside the selected workspace.") from error
        raise
    finally:
        os.close(directory)


@contextmanager
def open_project(root):
    if sys.platform == "win32":
        from note_type_windows_artifact_io import WindowsArtifactIO

        if ".." in root.parts or (root.anchor and not root.is_absolute()):
            raise Blocked("ARTIFACT_PATH", "Use a project path without traversal or a partial drive path.")
        root = root.absolute()
        with ExitStack() as handles:
            try:
                access = WindowsArtifactIO(root)
                for parent in reversed(root.parents):
                    handles.enter_context(access.open(parent, directory=True, project_owned=False))
                handles.enter_context(access.open(root, directory=True))
            except ValueError as error:
                raise Blocked("ARTIFACT_PATH", str(error)) from error
            yield root, access
        return

    if not (hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW") and os.open in os.supports_dir_fd):
        raise Blocked("ARTIFACT_PATH", "This platform does not support secure workspace file access.")
    root = root.resolve(strict=True)
    anchor = os.open(root.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with open_directory(anchor, root.parts[1:]) as directory:
            yield root, directory
    finally:
        os.close(anchor)


@contextmanager
def open_project_file(path, selected_root, workspace, folder, *, create=False):
    root, access = workspace
    if path.is_absolute():
        for base in (root, selected_root.absolute()):
            if path.is_relative_to(base):
                path = path.relative_to(base)
                break
    parts = path.parts
    if path.is_absolute() or len(parts) < 2 or parts[0] != folder or ".." in parts:
        raise Blocked("ARTIFACT_PATH", f"Use a file in the selected project's {folder} directory.")
    if sys.platform == "win32":
        with ExitStack() as handles:
            parent = root
            try:
                for component in parts[:-1]:
                    parent /= component
                    handles.enter_context(access.open(parent, directory=True))
                target = parent / parts[-1]
                stream = handles.enter_context(access.open(target, create=create))
            except ValueError as error:
                raise Blocked("ARTIFACT_PATH", str(error)) from error
            yield target, stream
        return

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_RDONLY | os.O_NONBLOCK
    with open_directory(access, parts[:-1]) as parent:
        try:
            descriptor = os.open(parts[-1], flags | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        except OSError as error:
            if error.errno == errno.ELOOP:
                raise Blocked("ARTIFACT_PATH", "Workspace file paths must not use symbolic links.") from error
            raise
        with os.fdopen(descriptor, "wb" if create else "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise Blocked("ARTIFACT_PATH", "Use a regular workspace file with one link.")
            yield root.joinpath(*parts), stream


def validate_current_baseline(request, evidence, raw, current_evidence, current_raw):
    original_owned = check_binding(request, evidence, raw)
    current_owned = check_binding(request, current_evidence, current_raw)
    snapshot = evidence.get("lookup_snapshot") if request["operation"] == "create" else None
    current_snapshot = current_evidence.get("lookup_snapshot") if request["operation"] == "create" else None
    if snapshot is None and current_snapshot is None and current_raw == raw:
        raise Blocked("BASELINE_UNVERIFIED", "Supply a separate fresh populated export for preview.")
    original_parts, original_rows = read_baseline(
        raw, expected_process_env=request["environment"], lookup_snapshot=snapshot,
    )
    current_parts, current_rows = read_baseline(
        current_raw, expected_process_env=request["environment"], lookup_snapshot=current_snapshot,
    )
    if snapshot is not None or current_snapshot is not None:
        if (snapshot is None or current_snapshot is None or current_raw != raw
                or snapshot["origin"].lower().removesuffix(":443")
                != current_snapshot["origin"].lower().removesuffix(":443")
                or snapshot["capture_ref"] == current_snapshot["capture_ref"]):
            raise Blocked("LOOKUP_SNAPSHOT_UNVERIFIED",
                          "Use a separately acquired lookup snapshot from the same origin with the original schema ZIP.")
    if (csv_rows(original_parts[PARENT], PARENT_FIELDS) != csv_rows(current_parts[PARENT], PARENT_FIELDS)
            or original_rows != current_rows):
        raise Blocked("BASELINE_STALE", "Saved lookup values changed. Prepare a new candidate.")
    if request["operation"] == "update" and any(
        ownership(row, original_owned) != ownership(row, current_owned) for row in original_rows.values()
    ):
        raise Blocked("BASELINE_STALE", "Saved lookup ownership changed. Prepare a new candidate.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path)
    mode.add_argument("--final-archive", type=Path, help="Verify the immutable final ZIP before Task Hook preview.")
    parser.add_argument("--current-baseline", type=Path, help="Fresh populated export for final archive validation.")
    parser.add_argument("--current-evidence", type=Path,
                        help="Target evidence for the fresh export, with ownership for updates.")
    args = parser.parse_args()
    if args.final_archive and not (args.current_baseline and args.current_evidence):
        parser.error("--final-archive requires --current-baseline and --current-evidence.")
    if not args.final_archive and (args.current_baseline or args.current_evidence):
        parser.error("--final-archive requires --current-baseline and --current-evidence. Use these options together.")
    try:
        with open_project(args.project_root) as workspace:
            with open_project_file(args.request, args.project_root, workspace, "artifacts") as (_, request_file):
                request = json.load(request_file)
            if validate(request):
                result, data = prepare(request, None, None)
            else:
                with open_project_file(args.evidence, args.project_root, workspace, "artifacts") as (_, evidence_file):
                    evidence = json.load(evidence_file)
                with open_project_file(args.baseline, args.project_root, workspace, "exports") as (_, baseline):
                    raw = baseline.read(MAX_ARCHIVE + 1)
                result, data = prepare(request, evidence, raw)
            if args.final_archive and result["status"] not in ("BLOCKED", "VALIDATION_FAILED"):
                if result["status"] != "CANDIDATE":
                    raise Blocked(result["status"], "No eligible Note Type candidate is available for preview.")
                with open_project_file(args.current_evidence, args.project_root, workspace, "artifacts") as (_, evidence_file):
                    current_evidence = json.load(evidence_file)
                with open_project_file(args.current_baseline, args.project_root, workspace, "exports") as (_, baseline):
                    current_raw = baseline.read(MAX_ARCHIVE + 1)
                validate_current_baseline(request, evidence, raw, current_evidence, current_raw)
                with open_project_file(args.final_archive, args.project_root, workspace, "artifacts") as (_, final_file):
                    final_archive = final_file.read(len(data) + 1)
                if final_archive != data:
                    raise Blocked("FINAL_ARCHIVE_MISMATCH", "The final ZIP differs from the prepared Note Type candidate.")
                result.update(status="HANDOFF_READY", archive_sha256=digest(final_archive),
                              current_baseline_sha256=digest(current_raw))
            if args.output is not None and data is not None:
                with open_project_file(args.output, args.project_root, workspace, "artifacts", create=True) as (output, candidate):
                    candidate.write(data)
                result["archive"] = str(output)
    except Blocked as error:
        result = {"task_code": TASK, "status": "BLOCKED", "issues": [
            ("baseline_or_request", error.code, str(error))], "dependent_checks": "not_assessed"}
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        result = {"task_code": TASK, "status": "BLOCKED", "issues": [
            ("artifact", "ARTIFACT_FAILURE", str(error))], "dependent_checks": "not_assessed"}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["status"] in ("VALIDATION_FAILED", "BLOCKED") else 0


if __name__ == "__main__":
    sys.exit(main())
