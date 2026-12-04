#!/usr/bin/env python3
"""Prepare this task's original create package locally; never authenticate or submit."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from decimal import Decimal
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

_spec = importlib.util.spec_from_file_location("pjf_create_numbers", Path(__file__).with_name("business_values.py"))
_numbers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_numbers)
_spec = importlib.util.spec_from_file_location("pjf_create_sequence_qualification", Path(__file__).with_name("sequence_qualification.py"))
_sequence = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sequence)

TASK = "PJF_MANAGE_BURDEN_COST_BASE_TYPES"
PARENT = "PJF_COST_BASE_TYPE"
META = "ASM_SETUP_CSV_METADATA.xml"
PARENT_CSV = "FND_APP_STANDARD_LOOKUP.csv"
CHILD_CSV = "ORA_FND_APP_STANDARD_LOOKUP_CODE.csv"
FIELDS = ("FND_APP_STANDARD_LOOKUP.LookupType", "LookupCode", "Meaning",
          "Description", "EnabledFlag", "StartDateActive", "EndDateActive",
          "DisplaySequence", "CreatedBy", "CreationDate", "LastUpdatedBy",
          "LastUpdateDate", "LastUpdateLogin", "Tag")
BUSINESS = {"code": "LookupCode", "name": "Meaning", "description": "Description",
            "enabled": "EnabledFlag", "start_date": "StartDateActive",
            "end_date": "EndDateActive", "display_sequence": "DisplaySequence",
            "tag": "Tag"}


class PreparationError(ValueError):
    """Input or native source is outside the released preparation contract."""


def digest(value):
    return hashlib.sha256(value).hexdigest()


def read_csv(raw):
    try:
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise PreparationError("Invalid UTF-8 native CSV") from exc
    if not rows or not all(rows[0]) or len(set(rows[0])) != len(rows[0]):
        raise PreparationError("Missing or duplicate native CSV headers")
    if any(len(row) != len(rows[0]) for row in rows[1:]):
        raise PreparationError("Native CSV row width mismatch")
    return rows[0], [dict(zip(rows[0], row)) for row in rows[1:]]


def normalized(record):
    if isinstance(record, dict) and "dff" in record:
        raise PreparationError("DFF values have no native columns in this task ZIP; use the documented metadata-bound Apps Common DFF workflow")
    if not isinstance(record, dict) or set(record) - BUSINESS.keys():
        raise PreparationError("Use only the documented business fields")
    code, name = record.get("code"), record.get("name")
    if (not isinstance(code, str)
            or not 1 <= len(code) <= 30
            or not re.fullmatch(r"[A-Z0-9_-]+(?:\.[A-Z0-9_-]+)?", code)):
        raise PreparationError(
            "code requires 1–30 uppercase letters, digits, underscores or hyphens, "
            "with at most one embedded period"
        )
    if code in {"OTHER", "INDIRECT COST"}:
        raise PreparationError("Protected seeded code")
    if not isinstance(name, str) or not name.strip() or len(name) > 80:
        raise PreparationError("name requires 1–80 characters and cannot be blank")
    row = dict.fromkeys(FIELDS, "")
    row.update({FIELDS[0]: PARENT, "LookupCode": code, "Meaning": name})
    description = record.get("description", "")
    if not isinstance(description, str) or len(description) > 240:
        raise PreparationError("description must be text of at most 240 characters")
    row["Description"] = description
    tag = record.get("tag", "")
    if not isinstance(tag, str) or len(tag) > 150:
        raise PreparationError("tag must be text of at most 150 characters; null is not omission")
    row["Tag"] = tag
    enabled = record.get("enabled", "yes")
    if type(enabled) is bool:
        enabled = "yes" if enabled else "no"
    if enabled not in ("yes", "no"):
        raise PreparationError("enabled must be yes/no or a boolean; blank/null is not omission")
    row["EnabledFlag"] = "Y" if enabled == "yes" else "N"
    for business, native in (("start_date", "StartDateActive"), ("end_date", "EndDateActive")):
        value = record.get(business, "")
        if not isinstance(value, str):
            raise PreparationError(business + " must be an ISO date or blank")
        if value:
            try:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                    raise ValueError()
                row[native] = date.fromisoformat(value).isoformat().replace("-", "/")
            except ValueError as exc:
                raise PreparationError(business + " must be a real YYYY-MM-DD date") from exc
    if row["StartDateActive"] and row["EndDateActive"] and row["EndDateActive"] < row["StartDateActive"]:
        raise PreparationError("end_date cannot precede start_date")
    sequence = record.get("display_sequence", "")
    if sequence != "":
        try:
            row["DisplaySequence"] = str(_numbers.normalize_sequence(sequence))
        except ValueError as exc:
            raise PreparationError(str(exc)) from exc
    return row


def prepare(baseline: bytes, records: list, *, environment: str, sequence_context=None, project_root=None, updates=None):
    """Return candidate bytes and provenance. Caller owns current live lookup gates.

    Baseline is a fresh populated native export from the selected target, never
    the manually created counterpart's comparison export. No captured Data Loader
    material may be supplied. This partial local check grants no FSM readiness.
    """
    if not isinstance(environment, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", environment):
        raise PreparationError("An explicit environment name is required")
    if not isinstance(records, list) or not records:
        raise PreparationError("At least one business record is required")
    if updates is None:
        updates = []
    if not isinstance(updates, list):
        raise PreparationError("Business updates must be an array")
    update_by_code = {}
    for update in updates:
        if not isinstance(update, dict) or set(update) != {"code", "fields"}:
            raise PreparationError("Each update requires only code and fields")
        code, fields = update["code"], update["fields"]
        if not isinstance(code, str) or not code or len(code) > 30 or any(ord(c) < 32 for c in code):
            raise PreparationError("Update requires an exact existing code")
        if code in {"OTHER", "INDIRECT COST"}:
            raise PreparationError("Protected seeded code cannot be updated")
        if code in update_by_code:
            raise PreparationError("Duplicate update target")
        if not isinstance(fields, dict) or set(fields) != {"description"}:
            raise PreparationError("Only description is supported for a mixed-package update")
        description = fields["description"]
        if not isinstance(description, str) or not description.strip() or len(description) > 240:
            raise PreparationError("Update description requires nonblank text of at most 240 characters")
        update_by_code[code] = description
    additions = [normalized(record) for record in records]
    fractional = any(isinstance(record.get("display_sequence"), Decimal)
                     and record["display_sequence"] != int(row["DisplaySequence"])
                     for record, row in zip(records, additions))
    qualification = None
    if fractional:
        if not isinstance(sequence_context, dict) or not isinstance(sequence_context.get("request"), dict):
            raise PreparationError("Fractional business sequence requires fresh deployed numeric metadata; use --sequence-evidence")
        request = sequence_context["request"]
        if request.get("environment") != environment:
            raise PreparationError("Numeric qualification environment differs from the selected export environment")
        qualification = _sequence.resolve_business_profile(request, sequence_context.get("evidence", {}))
    codes = [r["LookupCode"] for r in additions]
    if len(set(codes)) != len(codes):
        raise PreparationError("Duplicate code in business batch")
    names = [r["Meaning"] for r in additions]
    if len(set(names)) != len(names):
        raise PreparationError("Duplicate exact Meaning in business batch")
    try:
        with zipfile.ZipFile(io.BytesIO(baseline)) as archive:
            members = archive.infolist()
            if len(members) != 3 or {m.filename for m in members} != {META, PARENT_CSV, CHILD_CSV}:
                raise PreparationError("Expected exactly the three native root ZIP members")
            if any(m.flag_bits & 1 or m.file_size > 32 * 1024 * 1024 or
                   (m.external_attr >> 16) & 0o170000 == 0o120000 for m in members):
                raise PreparationError("Unsafe or oversized native ZIP member")
            contents = {m.filename: archive.read(m) for m in members}
    except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
        raise PreparationError("Unreadable native ZIP") from exc
    metadata = contents[META]
    if b"<!DOCTYPE" in metadata.upper() or b"<!ENTITY" in metadata.upper():
        raise PreparationError("Unsupported metadata declaration")
    try:
        root = ET.fromstring(metadata)
    except ET.ParseError as exc:
        raise PreparationError("Malformed native metadata") from exc
    def values(tag):
        return [(e.text or "") for e in root.iter() if e.tag.rsplit("}", 1)[-1] == tag]
    for tag, expected in (("ObjectShortName", TASK), ("ObjectType", "TASK"),
                          ("ProcessType", "EXPORT"), ("ProcessStatus", "COMPLETED")):
        if values(tag) != [expected]:
            raise PreparationError("Native metadata mismatch: " + tag)
    if [x.casefold() for x in values("ProcessEnv")] != [environment.casefold()]:
        raise PreparationError("Baseline environment mismatch")
    if len(values("ProcessRelease")) != 1 or not values("ProcessRelease")[0]:
        raise PreparationError("Baseline release is missing")
    scopes = [e for e in root.iter() if e.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadataVORow"]
    lookup_scopes = []
    for scope in scopes:
        fields = {e.tag.rsplit("}", 1)[-1]: e.text for e in scope}
        if fields.get("ScopeValueBoAttributeId") == "lookupType":
            lookup_scopes.append((fields.get("ScopeValueBoAttributeValue"), fields.get("ScopeValueBoAttributeValueCode")))
    if lookup_scopes != [(PARENT, PARENT)]:
        raise PreparationError("Native lookup scope mismatch")
    parent_header, parents = read_csv(contents[PARENT_CSV])
    header, existing = read_csv(contents[CHILD_CSV])
    if tuple(header) != FIELDS or len(parents) != 1 or parents[0].get("LookupType") != PARENT:
        raise PreparationError("Native schema or parent mismatch")
    attributes = values("XmlAttributeList")
    if attributes != [",".join(parent_header), ",".join(FIELDS[1:])]:
        raise PreparationError("CSV headers disagree with native metadata")
    existing_codes = [r["LookupCode"] for r in existing]
    if any(r[FIELDS[0]] != PARENT or not r["LookupCode"] for r in existing) or len(set(existing_codes)) != len(existing_codes):
        raise PreparationError("Invalid or duplicate baseline child identity")
    if set(codes) & set(existing_codes):
        raise PreparationError("Create code already exists; explicit Update requires its own workflow")
    if set(codes) & set(update_by_code):
        raise PreparationError("Create and update targets overlap")
    if set(update_by_code) - set(existing_codes):
        raise PreparationError("Update code does not exist in native baseline")
    if set(names) & {row["Meaning"] for row in existing}:
        raise PreparationError("Create Meaning already exists in native baseline")
    updated_existing = []
    update_mappings = []
    for row in existing:
        revised = dict(row)
        code = row["LookupCode"]
        if code in update_by_code:
            revised["Description"] = update_by_code[code]
            update_mappings.append({"code": code, "business_field": "description", "presence": "supplied",
                                    "requested_input": update_by_code[code], "native_column": "Description",
                                    "baseline_value": row["Description"], "native_value": revised["Description"],
                                    "changed": revised["Description"] != row["Description"],
                                    "source": "explicit_business_update"})
        updated_existing.append(revised)
    modified_count = sum(entry["changed"] for entry in update_mappings)
    output_csv = io.StringIO(newline="")
    writer = csv.DictWriter(output_csv, fieldnames=header, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    writer.writeheader()
    writer.writerows(updated_existing + additions)
    contents[CHILD_CSV] = output_csv.getvalue().encode("utf-8")
    candidate = io.BytesIO()
    with zipfile.ZipFile(candidate, "w") as archive:
        for member in members:
            archive.writestr(member, contents[member.filename])
    mappings = []
    for record, row in zip(records, additions):
        fields = []
        for business, native in BUSINESS.items():
            origin = "business_input" if business in record else "create_default"
            fields.append({"business_field": business, "presence": "supplied" if business in record else "omitted",
                           "requested_input": record.get(business), "native_column": native,
                           "native_value": row[native], "source": origin,
                           "authority": "ora_defaulting_rules.md#standard-defaults" if origin == "create_default" else "business request",
                           "matched_reference": None})
            if business == "display_sequence" and business in record and record[business] != "":
                fields[-1].update(_numbers.sequence_mapping(record[business]))
        fields.append({"native_column": FIELDS[0], "native_value": PARENT,
                       "source": "fixed_task_scope", "authority": "SKILL.md#executable-task-boundary"})
        mappings.append({"code": row["LookupCode"], "fields": fields})
    result = candidate.getvalue()
    return result, {"status": "prepared_local_only", "task_code": TASK, "environment": environment,
                    "release": values("ProcessRelease")[0], "baseline_sha256": digest(baseline),
                    "candidate_sha256": digest(result), "baseline_rows_preserved": len(existing) - modified_count,
                    "baseline_rows_unchanged": len(existing) - modified_count, "baseline_rows_modified": modified_count,
                    "create_rows": len(additions), "total_child_rows": len(existing) + len(additions),
                    "business_input": records, "mappings": mappings, "business_updates": updates,
                    "update_mappings": update_mappings,
                    "sequence_normalization_verification": qualification,
                    "execution_authorized": False,
                    "pending": ["fresh exact parent/code lookup evidence", "complete package inspection",
                                "Data Loader preview and approval", "import and independent readback"]}


def output_destination(output_dir, business_input, explicit_project):
    """Constrain local writes; owning workflows still establish project readiness."""
    projects = Path(__file__).resolve().parents[6] / "project"
    projects = projects.resolve(strict=True)
    lexical_input = business_input.absolute()
    actual_input = business_input.resolve(strict=True)
    inferred = None
    for path in (lexical_input, actual_input):
        if path.is_relative_to(projects):
            parts = path.relative_to(projects).parts
            if len(parts) < 2:
                raise PreparationError("Business input must be inside one selected project")
            candidate = projects / parts[0]
            if candidate.resolve(strict=True) != candidate or not actual_input.is_relative_to(candidate):
                raise PreparationError("Business input escapes its selected project")
            if inferred is not None and inferred != candidate:
                raise PreparationError("Business input project identities disagree")
            inferred = candidate
    root = explicit_project.resolve(strict=True) if explicit_project is not None else inferred
    if root is None:
        raise PreparationError("Select --project-root or use a project-contained business input before writing output")
    if root.parent != projects or root.name == "_template" or not root.is_dir():
        raise PreparationError("Require an existing selected project/<project_id> workspace")
    if inferred is not None and inferred != root:
        raise PreparationError("Explicit project differs from the business input project")
    if output_dir is None:
        raise PreparationError("--output-dir is required unless --dry-run")
    if ".." in output_dir.parts:
        raise PreparationError("Output path must not contain parent traversal")
    destination = output_dir.resolve()
    if not destination.is_relative_to(root / "artifacts") or destination == root / "artifacts":
        raise PreparationError("Output must be a new bundle directory inside the selected project's artifacts")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--business-input", type=Path, required=True, help="JSON array of create records")
    parser.add_argument("--business-updates", type=Path, help="Optional JSON array of existing-code description updates")
    parser.add_argument("--environment", required=True)
    parser.add_argument("--output-dir", type=Path, help="New original-source bundle directory")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--sequence-evidence", type=Path, help="Fresh request and deployed numeric metadata for fractional business values")
    parser.add_argument("--project-root", type=Path, help="Selected project workspace for the owning workflow")
    args = parser.parse_args()
    try:
        root = args.project_root
        if root is None:
            projects = Path(__file__).resolve().parents[6] / "project"
            input_path = args.business_input.resolve(strict=True)
            if input_path.is_relative_to(projects):
                root = projects / input_path.relative_to(projects).parts[0]
        context = _numbers.strict_business_json(args.sequence_evidence.read_text()) if args.sequence_evidence else None
        raw_input = args.business_input.read_text()
        raw_updates = args.business_updates.read_text() if args.business_updates else None
        package, evidence = prepare(args.baseline.read_bytes(), _numbers.strict_business_json(raw_input), environment=args.environment,
                                    sequence_context=context, project_root=root,
                                    updates=_numbers.strict_business_json(raw_updates) if raw_updates is not None else None)
        evidence["business_input_file"] = {"path": str(args.business_input), "sha256": digest(raw_input.encode()),
                                           "numeric_parsing": "Decimal with retained original JSON lexeme"}
        if raw_updates is not None:
            evidence["business_updates_file"] = {"path": str(args.business_updates), "sha256": digest(raw_updates.encode())}
        if not args.dry_run:
            destination = output_destination(args.output_dir, args.business_input, args.project_root)
            destination.mkdir(parents=True, exist_ok=False)
            (destination / "candidate.zip").write_bytes(package)
            (destination / "mapping.json").write_text(json.dumps(evidence, indent=2, default=_numbers.json_default) + "\n")
        print(json.dumps(evidence, indent=2, default=_numbers.json_default))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "blocked", "stage": "local_preparation", "message": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
