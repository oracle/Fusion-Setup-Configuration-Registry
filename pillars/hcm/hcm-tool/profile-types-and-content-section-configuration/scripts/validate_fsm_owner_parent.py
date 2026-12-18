#!/usr/bin/env python3
"""Check resolved existing-owner serialization without making Fusion calls.

This is a local package gate, not import authorization or proof of persistence.
The primary route compares against ProfileTypes GET attributes, approved answers,
and explicit skill defaults using the unchanged empty native template contract.
An already available native reference archive remains an optional alternate input.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
import stat
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_input_limits as input_limits

_RESOLVER_SPEC = importlib.util.spec_from_file_location(
    "ptcs_owner_resolver", Path(__file__).with_name("resolve_profile_type_owner.py")
)
assert _RESOLVER_SPEC and _RESOLVER_SPEC.loader
owner_resolver = importlib.util.module_from_spec(_RESOLVER_SPEC)
_RESOLVER_SPEC.loader.exec_module(owner_resolver)

TASK = "HRT_MANAGE_PROFILE_TYPES"
METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
OWNER_MEMBER = "HRT_PROFILE_TYPES_B.csv"
SECTION_MEMBER = "ORA_HRT_PROFILE_TYPE_SECTIONS.csv"
OWNER_KEY = "HRT_PROFILE_TYPES_B.ProfileTypeCode"
SECTION_PREFIX = "ORA_HRT_PROFILE_TYPE_SECTIONS."
SECTION_CHILD_MEMBERS = {
    "ORA_HRT_PROFILE_TYPE_SECTIONS_TRANSLATION.csv",
    "ORA_HRT_PROFILE_TYPE_SECTION_PROPS.csv",
    "ORA_HRT_PROFILE_TYPE_SECTION_PROPS_TRANSLATION.csv",
    "ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv",
    "ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP.csv",
    "ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP_TRANSLATION.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET_TRANSLATION.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_TRANSLATION.csv",
}
PROFILE_TYPES = {1: "PERSON", 2: "JOB", 3: "POSITION", 4: "ORGANIZATION", 5: "TEMPLATE", 10: "REQUISITION", 11: "PREREQUISITE", 12: "GUIDE"}
# At least one observed native configuration value is required; this is NOT a
# list of individually mandatory fields. Never fill blank optional source cells.
OWNER_CONFIGURATION_FIELDS = {
    "Description", "Summary", "ProfileStatusCode", "ProfileUsageCode", "DateFrom",
    "DateTo", "PidApprovalFlag", "ModuleId", "AutoCreateFlag",
}


class OwnerParentError(ValueError):
    """Invalid or unsupported local owner/package evidence."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise OwnerParentError(message)


def _identity(profile_type_id: int, profile_type_code: str) -> None:
    require(not isinstance(profile_type_id, bool) and PROFILE_TYPES.get(profile_type_id) == profile_type_code,
            "The independently resolved seeded owner ID/code pair is invalid.")


def read_archive(path: Path) -> dict[str, bytes]:
    try:
        with input_limits.open_archive(path, OwnerParentError) as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            require(len(names) == len(set(names)), "Archive has duplicate member names.")
            for info in infos:
                name = info.filename
                require(name and not name.startswith("/") and "\\" not in name
                        and not re.match(r"^[A-Za-z]:", name)
                        and all(part not in {"", ".", ".."} for part in name.split("/"))
                        and not PurePosixPath(name).is_absolute(), "Archive has an unsafe member path.")
                require(not stat.S_ISLNK(info.external_attr >> 16), "Archive has a symbolic-link member.")
                require(not info.flag_bits & 1, "Encrypted ZIP members are unsupported.")
            require(archive.testzip() is None, "Archive failed its CRC check.")
            members = {name: archive.read(name) for name in names}
    except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise OwnerParentError(f"Cannot read native archive: {type(exc).__name__}.") from exc
    require({METADATA_MEMBER, OWNER_MEMBER, SECTION_MEMBER} <= members.keys(),
            "Archive is missing the native metadata, owner, or section member.")
    metadata_environment(members[METADATA_MEMBER])
    for name, content in members.items():
        if name.lower().endswith(".csv"):
            read_csv(content, name)
    return members


def read_csv(content: bytes, member: str) -> tuple[list[str], list[dict[str, str]]]:
    try:
        rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise OwnerParentError(f"{member} is not valid UTF-8 CSV.") from exc
    require(bool(rows) and bool(rows[0]), f"{member} has no header.")
    header = rows[0]
    require(all(field and field == field.strip() for field in header) and len(set(header)) == len(header),
            f"{member} has blank, duplicate, or whitespace-padded headers.")
    result = []
    for line, values in enumerate(rows[1:], 2):
        require(len(values) == len(header), f"{member} row {line} does not match its header width.")
        require(any(values), f"{member} contains an empty data row.")
        result.append(dict(zip(header, values)))
    return header, result


def metadata_environment(content: bytes) -> str:
    require(b"<!DOCTYPE" not in content.upper() and b"<!ENTITY" not in content.upper(),
            "Native metadata contains unsupported XML declarations.")
    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        raise OwnerParentError("Native metadata is not valid XML.") from exc
    values: dict[str, list[str]] = {}
    for element in root.iter():
        values.setdefault(element.tag.rsplit("}", 1)[-1], []).append((element.text or "").strip())
    require(values.get("ObjectShortName") == [TASK], "Native metadata must identify exactly HRT_MANAGE_PROFILE_TYPES.")
    environments = values.get("ProcessEnv", [])
    require(len(environments) <= 1, "Native metadata has ambiguous source environment identity.")
    return environments[0] if environments else ""


def select_owner_row(
    members: dict[str, bytes], profile_type_id: int, profile_type_code: str,
    *, expected_header: list[str] | None = None,
) -> tuple[list[str], dict[str, str]]:
    _identity(profile_type_id, profile_type_code)
    header, rows = read_csv(members[OWNER_MEMBER], OWNER_MEMBER)
    require("ProfileTypeCode" in header, "Native owner header is missing ProfileTypeCode.")
    if expected_header is not None:
        require(header == expected_header, "Owner reference and candidate/template native headers differ.")
    matches = [row for row in rows if row.get("ProfileTypeCode") == profile_type_code
               or row.get("ProfileTypeId") == str(profile_type_id)]
    require(len(matches) == 1, "Native reference must contain exactly one matching existing-owner row.")
    row = matches[0]
    require(row["ProfileTypeCode"] == profile_type_code, "Native owner code conflicts with the independently resolved identity.")
    require(row.get("ProfileTypeId", "") in {"", str(profile_type_id)},
            "Native owner ID conflicts with the independently resolved identity.")
    require(any(row.get(field, "").strip() and row.get(field) != "#null" for field in OWNER_CONFIGURATION_FIELDS),
            "A key-only or blank-filled owner row is not native saved-owner evidence.")
    for field, value in row.items():
        if field.endswith(".ProfileTypeCode"):
            require(value == profile_type_code, "Native owner row contains a conflicting owner reference.")
        if field.endswith(".ProfileTypeId") and value:
            require(value == str(profile_type_id), "Native owner row contains a conflicting owner ID reference.")
    return header, dict(row)


def load_owner_reference(
    path: Path, profile_type_id: int, profile_type_code: str,
    *, expected_header: list[str], template_metadata: bytes,
) -> tuple[dict[str, str], dict[str, bytes]]:
    members = read_archive(path)
    source_environment = metadata_environment(members[METADATA_MEMBER])
    target_environment = metadata_environment(template_metadata)
    require(bool(source_environment) and bool(target_environment) and source_environment == target_environment,
            "Owner reference and native template/candidate must identify the same nonblank ProcessEnv.")
    _header, row = select_owner_row(members, profile_type_id, profile_type_code, expected_header=expected_header)
    return row, members


def validate_members(
    members: dict[str, bytes], reference_members: dict[str, bytes] | None,
    profile_type_id: int, profile_type_code: str,
    *, expected_owner: dict[str, str] | None = None,
    template_members: dict[str, bytes] | None = None,
) -> dict[str, Any]:
    """Validate all owner references; other package/approval gates remain separate."""
    _identity(profile_type_id, profile_type_code)
    owner_header, owners = read_csv(members[OWNER_MEMBER], OWNER_MEMBER)
    require(len(owners) == 1, "Candidate must contain exactly one existing-owner row; missing or unrelated owners block import.")
    _, candidate_owner = select_owner_row(members, profile_type_id, profile_type_code)
    require(bool(candidate_owner.get("Description", "").strip()),
            "Owning profile type display name (Description) must be nonblank before import readiness.")
    require(not (reference_members is not None and expected_owner is not None), "Choose GET-resolved owner values or a native owner reference, not both.")
    if reference_members is not None:
        _, reference_owner = select_owner_row(reference_members, profile_type_id, profile_type_code, expected_header=owner_header)
        require(candidate_owner == reference_owner, "Candidate owner differs from the native reference; existing-owner values must remain unchanged.")
        source_env = metadata_environment(reference_members[METADATA_MEMBER])
        candidate_env = metadata_environment(members[METADATA_MEMBER])
        require(bool(source_env) and source_env == candidate_env, "Owner reference and candidate must identify the same nonblank ProcessEnv.")
        source_mode = "native_reference"
    else:
        require(expected_owner is not None, "Resolved ProfileTypes GET attributes and approved owner answers are required.")
        require(set(expected_owner) == set(owner_header), "Resolved owner values do not match the native owner header.")
        require(candidate_owner == expected_owner, "Candidate owner differs from the resolved GET attributes, approved answers, or skill defaults.")
        require(template_members is not None, "The original empty native template is required for GET-based owner validation.")
        source_mode = "profile_types_get"
    if template_members is not None:
        require(set(members) == set(template_members), "Candidate members differ from the original empty native template.")
        require(members[METADATA_MEMBER] == template_members[METADATA_MEMBER], "Candidate metadata differs from the original empty native template.")
        for member, content in template_members.items():
            if member.lower().endswith(".csv"):
                template_header, template_rows = read_csv(content, member)
                require(not template_rows, "Source template must contain header-only CSV members.")
                candidate_header, _ = read_csv(members[member], member)
                require(candidate_header == template_header, f"{member} header differs from the original empty native template.")
            elif member != METADATA_MEMBER:
                require(members[member] == content, "Candidate changed an unsupported native template member.")
    section_header, sections = read_csv(members[SECTION_MEMBER], SECTION_MEMBER)
    require(bool(sections), "Candidate has no requested section rows.")
    section_keys = ("ProfileTypeCode", "ContentTypeContextName", "SectionContext")
    require({OWNER_KEY, *section_keys} <= set(section_header), "Section header is missing owning-profile business keys.")
    section_tuples = [tuple(row[field] for field in section_keys) for row in sections]
    require(all(all(key) for key in section_tuples), "Section contains a blank business key.")
    require(len(section_tuples) == len(set(section_tuples)), "Candidate contains duplicate section business keys.")
    checked_rows = 0
    for member, content in members.items():
        if not member.lower().endswith(".csv") or member == OWNER_MEMBER:
            continue
        header, rows = read_csv(content, member)
        if not rows:
            continue
        require(OWNER_KEY in header, f"{member} has populated rows without its prefixed owner key.")
        has_section_parent = member in SECTION_CHILD_MEMBERS or any(field.startswith(SECTION_PREFIX) for field in header)
        section_parent_fields = [SECTION_PREFIX + field for field in section_keys]
        if has_section_parent:
            require(all(field in header for field in section_parent_fields), f"{member} has incomplete section-parent keys.")
        signatures = [tuple(row[field] for field in header) for row in rows]
        require(len(signatures) == len(set(signatures)), f"{member} contains duplicate rows.")
        seen_keys: set[tuple[str, ...]] = set()
        for row in rows:
            checked_rows += 1
            for field, value in row.items():
                if field == "ProfileTypeCode" or field.endswith(".ProfileTypeCode"):
                    require(value == profile_type_code, f"{member} has an orphan or conflicting owner business key.")
                if (field == "ProfileTypeId" or field.endswith(".ProfileTypeId")) and value:
                    require(value == str(profile_type_id), f"{member} has a conflicting owner ID.")
            if has_section_parent:
                require(tuple(row[field] for field in section_parent_fields) in section_tuples, f"{member} has an orphan section reference.")
                for local_field, parent_field in (("SectionContext", "SectionContext"), ("ContextName", "ContentTypeContextName"), ("ContentTypeContextName", "ContentTypeContextName")):
                    if local_field in row:
                        require(row[local_field] == row[SECTION_PREFIX + parent_field],
                                f"{member} has a conflicting local section business key.")
            # Native GroupingKey plus language is the logical row discriminator
            # in members with no dedicated owner/section key handled above.
            if member != SECTION_MEMBER and row.get("GroupingKey"):
                key = (row["GroupingKey"], row.get("Language", ""), row.get("SourceCode", ""))
                require(key not in seen_keys, f"{member} contains duplicate native row keys.")
                seen_keys.add(key)
    return {"status": "passed", "import_ready": True, "gate": "resolved_existing_owner_package",
            "owner_source_mode": source_mode,
            "owner_rows_written": 1, "section_count": len(sections), "child_rows_checked": checked_rows,
            "execution_authorized": False, "live_acceptance_verified": False}


@input_limits.scoped
def validate_archive(candidate: Path, owner_reference_zip: Path | None, profile_type_id: int, profile_type_code: str,
                     *, profile_types_payload: Any | None = None, owner_values: dict[str, Any] | None = None,
                     source_template_zip: Path | None = None) -> dict[str, Any]:
    members = read_archive(candidate)
    _header, owners = read_csv(members[OWNER_MEMBER], OWNER_MEMBER)
    require(len(owners) == 1, "Candidate must contain exactly one existing-owner row in HRT_PROFILE_TYPES_B.csv; missing or unrelated owners block import.")
    candidate_hash = hashlib.sha256(candidate.read_bytes()).hexdigest()
    if owner_reference_zip is not None:
        require(profile_types_payload is None and owner_values is None, "Choose a native reference or GET-based validation, not both.")
        require(candidate.resolve() != owner_reference_zip.resolve(), "The candidate cannot be its own owner reference.")
        reference_hash = hashlib.sha256(owner_reference_zip.read_bytes()).hexdigest()
        require(candidate_hash != reference_hash, "A byte-identical copy of the candidate cannot be its own owner reference.")
        reference = read_archive(owner_reference_zip)
        result = validate_members(members, reference, profile_type_id, profile_type_code,
                                  template_members=read_archive(source_template_zip) if source_template_zip else None)
        result["owner_reference_sha256"] = reference_hash
    else:
        require(source_template_zip is not None, "Supply --source-template-zip and --profile-types-response for GET-based owner validation.")
        template = read_archive(source_template_zip)
        template_header, _ = read_csv(template[OWNER_MEMBER], OWNER_MEMBER)
        try:
            resolution = owner_resolver.resolve_owner(template_header, profile_type_id, profile_type_code,
                                                      profile_types_payload, owner_values)
        except owner_resolver.OwnerResolutionError as exc:
            raise OwnerParentError(str(exc)) from exc
        if resolution["status"] != "resolved":
            error = OwnerParentError("Owner values need user input before import readiness can pass.")
            error.questions = resolution["questions"]
            raise error
        result = validate_members(members, None, profile_type_id, profile_type_code,
                                  expected_owner=resolution["owner_row"], template_members=template)
        result.update({"owner_field_provenance": resolution["field_provenance"],
                       "owner_values_preserved": resolution["owner_values_preserved"],
                       "observed_owner_values_preserved": resolution["observed_owner_values_preserved"],
                       "profile_types_payload_sha256": resolution["profile_types_payload_sha256"],
                       "warnings": resolution["warnings"],
                       "source_template_sha256": hashlib.sha256(source_template_zip.read_bytes()).hexdigest()})
    result["candidate_sha256"] = candidate_hash
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--owner-reference-zip", type=Path)
    parser.add_argument("--profile-types-response", type=Path, help="Exact owner GET item or complete ProfileTypes GET collection.")
    parser.add_argument("--owner-values-json", type=Path, help="Separately recorded approved owner-field answers.")
    parser.add_argument("--source-template-zip", type=Path, help="Original empty native FSM template.")
    parser.add_argument("--profile-type-id", type=int, required=True)
    parser.add_argument("--profile-type-code", required=True)
    args = parser.parse_args(argv)
    try:
        profile_types = json.loads(args.profile_types_response.read_text()) if args.profile_types_response else None
        owner_values = json.loads(args.owner_values_json.read_text()) if args.owner_values_json else None
        result = validate_archive(args.candidate, args.owner_reference_zip, args.profile_type_id, args.profile_type_code,
                                  profile_types_payload=profile_types, owner_values=owner_values,
                                  source_template_zip=args.source_template_zip)
    except (OwnerParentError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "blocked", "import_ready": False, "execution_authorized": False,
                          "live_acceptance_verified": False, "failure_class": "input_validation",
                          "message": str(exc), "questions": getattr(exc, "questions", [])}, indent=2), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
