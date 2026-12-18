#!/usr/bin/env python3
"""Compare a single-section candidate with a separately exported FSM snapshot.

Local only: never authenticates, calls Fusion, extracts archives, or writes files.
Verified results are conditional on trusted workflow evidence supplied by the
caller. Schema/hash/chronology checks cannot authenticate an invented record.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import stat
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree


SPEC = importlib.util.spec_from_file_location(
    "readback_builder", Path(__file__).with_name("build_fsm_profile_type_section_zip.py")
)
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)
TASK = "HRT_MANAGE_PROFILE_TYPES"
MARKER = BUILDER.METADATA_MEMBER
OWNER = BUILDER.PROFILE_MEMBER
SECTION = BUILDER.SECTION_MEMBER
PROPERTIES = BUILDER.PROPERTY_MEMBER
SECTION_TL = BUILDER.SECTION_TRANSLATION_MEMBER
PROPERTY_TL = BUILDER.PROPERTY_TRANSLATION_MEMBER
ASSIGNMENTS = BUILDER.CONTENT_SOURCE_MEMBER
PREFIX = BUILDER.SECTION_PARENT_PREFIX
PROP_PREFIX = BUILDER.PROPERTY_PARENT_PREFIX
OWNER_KEY = BUILDER.PROFILE_KEY
MEMBERS = (OWNER, SECTION, PROPERTIES, SECTION_TL, PROPERTY_TL, ASSIGNMENTS)
SCOPE_COLUMNS = (PREFIX + "ProfileTypeCode", PREFIX + "ContentTypeContextName", PREFIX + "SectionContext")
KEYS = {
    OWNER: ("ProfileTypeCode",),
    SECTION: ("ProfileTypeCode", "ContentTypeContextName", "SectionContext"),
    PROPERTIES: ("FieldName", "ColumnName", "PropertySource", "SourceCode"),
    SECTION_TL: ("Language",),
    PROPERTY_TL: (PROP_PREFIX + "FieldName", PROP_PREFIX + "ColumnName", "SourceCode", "Language"),
    ASSIGNMENTS: ("SourceCode",),
}
ESSENTIAL_COLUMNS = {
    SECTION: {"ActiveFlag"},
    PROPERTIES: {"DisplayFlag"},
    ASSIGNMENTS: {"SyncSectionPropFlag"},
}
# Explicitly technical/native transport fields, never a suffix-based exclusion.
COMMON_TECHNICAL = {"ViewInstanceName", "GroupingKey"}
IGNORED = {
    OWNER: COMMON_TECHNICAL | {"ProfileTypeId"},
    SECTION: COMMON_TECHNICAL | {"SectionId", "ProfileTypeId", "ContentTypeId", "ParentSectionId", "ParentSectionContentTypeId", "ContentTypeRelationId"},
    PROPERTIES: COMMON_TECHNICAL | {"SGUID", "SectionPropId", "SectionId", "ProfileTypeId", "ContentTypeId"},
    SECTION_TL: COMMON_TECHNICAL | {"SectionId"},
    PROPERTY_TL: COMMON_TECHNICAL | {"SectionPropId", "SectionId", "ProfileTypeId", "ContentTypeId"},
    ASSIGNMENTS: COMMON_TECHNICAL | {"SourceId", "ContentTypeId", "ContentSourceRlatId"},
}
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_MEMBER = 16 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_MEMBERS = 128
MAX_ROWS = 100000
MAX_DIFFERENCES = 100


class ReadbackError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise ReadbackError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _read_archive(path):
    """Bound bytes before parsing; return parsed values, never extract content."""
    require(path.is_file() and path.stat().st_size <= MAX_ARCHIVE, "Archive is missing or exceeds the size limit.")
    raw = path.read_bytes()
    require(len(raw) <= MAX_ARCHIVE, "Archive exceeds the size limit.")
    tables = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        require(0 < len(infos) <= MAX_MEMBERS, "Archive member count is invalid.")
        names = [info.filename for info in infos]
        require(len(names) == len(set(names)), "Archive contains duplicate member names.")
        require(sum(info.file_size for info in infos) <= MAX_TOTAL, "Expanded archive exceeds the size limit.")
        for info in infos:
            name = info.filename
            # Native builder outputs root-level members. Do not silently flatten.
            require(bool(name) and PurePosixPath(name).name == name and "\\" not in name
                    and ":" not in name and name not in {".", ".."}, "Unsafe or nested archive member.")
            require(not info.is_dir() and not stat.S_ISLNK(info.external_attr >> 16)
                    and not info.flag_bits & 1, "Unsupported archive member type.")
            require(info.file_size <= MAX_MEMBER, "Archive member exceeds the size limit.")
            require(name == MARKER or name.endswith(".csv"), "Unsupported archive member format.")
        require(MARKER in names, "Native task metadata marker is missing.")
        marker = archive.read(MARKER)
        require(b"\x00" not in marker, "Unsupported XML metadata encoding.")
        require(b"<!DOCTYPE" not in marker.upper() and b"<!ENTITY" not in marker.upper(), "Unsafe XML metadata.")
        root = ElementTree.fromstring(marker.decode("utf-8-sig"))
        tasks = [node.text for node in root.iter() if node.tag.split("}")[-1] == "ObjectShortName"]
        require(tasks == [TASK], "Metadata must identify exactly the Profile Types task.")
        for info in infos:
            if info.filename == MARKER:
                continue
            reader = csv.reader(io.StringIO(archive.read(info).decode("utf-8-sig"), newline=""), strict=True)
            header = next(reader, None)
            require(header and len(header) == len(set(header)) and all(header), "CSV has missing or duplicate header columns.")
            rows = []
            for row in reader:
                if not row:
                    continue
                require(len(row) == len(header), "CSV row width differs from its header.")
                if any(row):
                    rows.append(dict(zip(header, row)))
                require(len(rows) <= MAX_ROWS, "CSV row count exceeds the limit.")
            tables[info.filename] = (header, rows)
    return digest(raw), tables


def _columns(member, header, required):
    require(set(required) <= set(header), "Required columns are missing in " + member + ".")


def _scope(row, member):
    diagnostic_member = member if member in MEMBERS else "unsupported child member"
    if member == SECTION:
        result = tuple(row[key] for key in KEYS[SECTION])
    else:
        result = tuple(row[key] for key in SCOPE_COLUMNS)
    require(all(result), "Incomplete section business key in " + diagnostic_member + ".")
    # Do not let one representation of an owner hide a conflicting second one.
    aliases = {OWNER_KEY: result[0], "ProfileTypeCode": result[0], "ContextName": result[1],
               "SectionContext": result[2], PROP_PREFIX + "ProfileTypeCode": result[0],
               PROP_PREFIX + "ContextName": result[1], PROP_PREFIX + "SectionContext": result[2]}
    for key, expected in aliases.items():
        if key in row:
            require(row[key] == expected, "Conflicting owner or section business keys in " + diagnostic_member + ".")
    return result


def _seeded_owner_identity(target, sections, owners):
    """Resolve only identity; an omitted owner row supplies no owner settings."""
    matches = [profile_id for profile_id, code in BUILDER.PROFILE_TYPES.items() if code == target[0]]
    require(len(matches) == 1, "Section owner must resolve to exactly one supported seeded profile type.")
    profile_id = matches[0]
    for row in [*sections, *owners]:
        supplied_id = row.get("ProfileTypeId", "")
        require(not supplied_id or supplied_id == str(profile_id),
                "ProfileTypeId conflicts with the section's seeded owner identity.")
    return profile_id


def _scoped_tables(tables, target, candidate, *, section_only=False):
    result = {}
    for member in MEMBERS:
        if member not in tables:
            require(member == ASSIGNMENTS, "Required native CSV member is missing: " + member + ".")
            result[member] = ([], [])
            continue
        header, rows = tables[member]
        required = [*KEYS[member], *ESSENTIAL_COLUMNS.get(member, set())]
        if member != OWNER:
            required += [OWNER_KEY] + ([] if member == SECTION else list(SCOPE_COLUMNS))
        _columns(member, header, required)
        selected = []
        for row in rows:
            scope = (row["ProfileTypeCode"],) if member == OWNER else _scope(row, member)
            match = scope == ((target[0],) if member == OWNER else target)
            require(not candidate or match, "Candidate contains rows outside its single-section scope.")
            if match:
                selected.append(row)
        result[member] = (header, selected)
    if candidate and target[0] != "PERSON":
        require(not result[ASSIGNMENTS][1],
                "Model profile sections do not support subscriber assignments.")
    if section_only:
        require(len(result[OWNER][1]) <= 1, "Multiple rows identify the section's owning profile.")
        _seeded_owner_identity(target, result[SECTION][1], result[OWNER][1])
    else:
        require(len(result[OWNER][1]) == 1, "Expected exactly one owning profile row.")
    # Unknown populated candidate graphs are not covered by this comparator.
    for member, (header, rows) in tables.items():
        if member in MEMBERS or not rows:
            continue
        require(not candidate, "Candidate has a populated unsupported member; readback coverage is unavailable.")
        for row in rows:
            if set(SCOPE_COLUMNS) <= set(header):
                scope = _scope(row, member)
            elif {"ProfileTypeCode", "ContextName", "SectionContext"} <= set(header):
                scope = tuple(row[key] for key in ("ProfileTypeCode", "ContextName", "SectionContext"))
            elif member == "HRT_PROFILE_TYPES_B_TRANSLATION.csv":
                # Owner translations are not emitted/changed by this builder.
                continue
            else:
                raise ReadbackError("Populated unsupported readback member cannot be scoped safely.")
            require(scope != target, "Saved section has unsupported child rows; full coverage is unavailable.")
    return result


def _index(member, rows):
    indexed = {}
    for row in rows:
        key = tuple(row[field] for field in KEYS[member])
        required_key = [value for field, value in zip(KEYS[member], key) if field != "SourceCode"]
        require(all(required_key) and (member != ASSIGNMENTS or key[0]), "Incomplete row business identity in " + member + ".")
        require(key not in indexed, "Duplicate scoped row business identity in " + member + ".")
        indexed[key] = row
    return indexed


def _timestamp(value):
    require(isinstance(value, str), "Evidence timestamp is missing.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ReadbackError("Evidence timestamp is invalid.") from None
    require(parsed.tzinfo is not None and parsed.utcoffset() is not None, "Evidence timestamp needs a timezone.")
    return parsed


def _provenance(evidence, environment, candidate_hash, readback_hash):
    require(candidate_hash != readback_hash, "Candidate self-comparison is not saved-state evidence.")
    require(isinstance(evidence, dict), "Fresh trusted import/export workflow evidence is required.")
    require(type(evidence.get("schema_version")) is int and evidence["schema_version"] == 1,
            "Unsupported evidence schema version.")
    require(evidence.get("environment") == environment and evidence.get("task_code") == TASK,
            "Evidence environment or task does not match the request.")
    require(evidence.get("candidate_sha256") == candidate_hash and evidence.get("readback_sha256") == readback_hash,
            "Evidence archive hashes do not match the supplied files.")
    for kind, sha in (("import", candidate_hash), ("export", readback_hash)):
        record = evidence.get(kind)
        require(isinstance(record, dict), "Import/export evidence is missing.")
        require(record.get("environment") == environment and record.get("task_code") == TASK,
                "Import/export evidence has a different environment or task.")
        require(record.get("status") == "SUCCEEDED", "Explicit successful import/export evidence is required.")
        require(record.get("artifact_sha256") == sha, "Import/export evidence artifact binding differs.")
        require(isinstance(record.get("operation_id"), str) and bool(record["operation_id"].strip()),
                "Import/export operation identity is missing.")
        require(record.get("id_type") in ({"RequestId", "ProcessId"} if kind == "import" else {"ProcessId"}),
                "Import/export operation identity type is invalid.")
        require(isinstance(record.get("evidence_ref"), str) and bool(record["evidence_ref"].strip()),
                "Trusted workflow record reference is missing.")
    imported, exported = evidence["import"], evidence["export"]
    require(exported.get("template_only") is False, "Readback must be a current-data export, not an empty template.")
    finished = _timestamp(imported.get("completed_at"))
    started = _timestamp(exported.get("initiated_at"))
    ended = _timestamp(exported.get("completed_at"))
    require(finished < started <= ended, "Export must start after successful import and finish afterward.")
    require(ended <= datetime.now(timezone.utc), "Future-dated workflow evidence cannot prove completed operations.")


def compare_archives(candidate_zip, readback_zip, environment, evidence=None):
    result = {"operation": "compare_fsm_section_readback", "status": "blocked", "comparison_status": "blocked",
              "saved_state_verified": False, "verification_basis": "caller_supplied_trusted_workflow_evidence",
              "local_only": True, "fusion_calls": 0, "writes_performed": False, "differences": [],
              "difference_count": 0, "diagnostics": [], "components": {}}
    try:
        require(isinstance(environment, str) and bool(environment.strip()), "Exact environment alias is required.")
        candidate_hash, candidate = _read_archive(Path(candidate_zip))
        readback_hash, readback = _read_archive(Path(readback_zip))
        require(SECTION in candidate and len(candidate[SECTION][1]) == 1, "Candidate must contain exactly one section.")
        _columns(SECTION, candidate[SECTION][0], [OWNER_KEY, *KEYS[SECTION]])
        target = _scope(candidate[SECTION][1][0], SECTION)
        section_only = OWNER in candidate and not candidate[OWNER][1]
        expected = _scoped_tables(candidate, target, True, section_only=section_only)
        actual = _scoped_tables(readback, target, False, section_only=section_only)
        require(actual[SECTION][1], "Readback has no exact section; a header-only template is not saved-state evidence.")
        result.update(candidate_sha256=candidate_hash, readback_sha256=readback_hash)
        if section_only:
            result.update(owner_mode="existing_seeded_owner_reference", owner_metadata_compared=False,
                          target_profile_type_id=_seeded_owner_identity(target, expected[SECTION][1], []),
                          target_profile_type_code=target[0])
        else:
            result.update(owner_mode="populated_owner", owner_metadata_compared=True)
        for member in MEMBERS:
            header, rows = expected[member]
            saved_header, saved_rows = actual[member]
            if member == OWNER and section_only:
                result["components"][member] = {"expected_rows": 0, "saved_rows": len(saved_rows),
                                                 "status": "not_requested", "fields_compared": False}
                continue
            expected_index, actual_index = _index(member, rows), _index(member, saved_rows)
            # Missing candidate columns are not unrequested settings. A changed
            # native configuration schema must be reviewed before comparison.
            columns = set(header) - IGNORED[member]
            saved_columns = set(saved_header) - IGNORED[member]
            if (rows or saved_rows) and header and saved_header:
                require(columns == saved_columns, "Candidate/readback configuration column sets differ in " + member + ".")
            count_before = result["difference_count"]
            for key in sorted(set(expected_index) | set(actual_index)):
                left, right = expected_index.get(key), actual_index.get(key)
                fields = [] if left is None or right is None else sorted(field for field in columns if left[field] != right[field])
                if left is not None and right is not None and not fields:
                    continue
                result["difference_count"] += 1
                if len(result["differences"]) < MAX_DIFFERENCES:
                    result["differences"].append({"member": member, "key_sha256": digest(json.dumps(key).encode()),
                                                  "kind": "unexpected_row" if left is None else "missing_row" if right is None else "field_mismatch",
                                                  "fields": fields})
            result["components"][member] = {"expected_rows": len(rows), "saved_rows": len(saved_rows),
                                            "status": "matches" if count_before == result["difference_count"] else "differs"}
        result["comparison_status"] = "differs" if result["difference_count"] else "matches"
        try:
            _provenance(evidence, environment, candidate_hash, readback_hash)
            result["provenance_status"] = "validated_bindings"
        except ReadbackError as error:
            result["provenance_status"] = "unverified"
            result["diagnostics"].append(str(error))
        result["saved_state_verified"] = result["comparison_status"] == "matches" and result["provenance_status"] == "validated_bindings"
        result["status"] = "verified" if result["saved_state_verified"] else "differs" if result["difference_count"] else "unverified"
    except (ReadbackError, OSError, UnicodeError, csv.Error, zipfile.BadZipFile,
            ElementTree.ParseError, RuntimeError, NotImplementedError) as error:
        result["diagnostics"].append(str(error) if isinstance(error, ReadbackError) else "Invalid or unreadable archive data.")
        result["failure_class"] = "input_validation"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-zip", type=Path, required=True)
    parser.add_argument("--readback-zip", type=Path, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--evidence", type=Path, help="Trusted workflow evidence JSON; references are never dereferenced.")
    args = parser.parse_args(argv)
    evidence = None
    if args.evidence:
        try:
            require(args.evidence.stat().st_size <= 65536, "Evidence JSON exceeds the limit.")
            evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        except (ReadbackError, OSError, UnicodeError, ValueError):
            print(json.dumps({"status": "blocked", "saved_state_verified": False, "diagnostics": ["Invalid or unreadable evidence JSON."]}))
            return 2
    result = compare_archives(args.candidate_zip, args.readback_zip, args.environment, evidence)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "verified" else 2 if result["status"] == "blocked" else 1


if __name__ == "__main__":
    sys.exit(main())
