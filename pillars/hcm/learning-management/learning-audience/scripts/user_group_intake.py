#!/usr/bin/env python3
"""Prepare PM input for user groups; CSV/XLSX intake is not a Fusion load artifact."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from person_resolution import normalize_reference
from user_group_validation import VISIBILITY

ROOT = Path(__file__).resolve().parents[5]
HEADERS = ("Title", "Description", "Administrator Visibility")
FILENAME = "user-groups-intake.csv"
MEMBERS_HEADERS = ("Group Row", "Role", "Identifier Type", "Person")
MEMBERS_FILENAME = "user-group-members.csv"
ROLES = {"manager": "managerCriteria", "participant": "participantCriteria"}
IDENTIFIER_TYPES = {"name (full or partial)": "partial_name",
                    "person id": "person_id", "person number": "person_number",
                    "work email": "email", "username": "username"}
# Compatibility aliases preserve the original exact versus candidate-search
# semantics of previously filled CSV files and spreadsheets.
IDENTIFIER_TYPES.update({"name": "partial_name", "full name": "full_name", "partial name": "partial_name"})


def private_path(value):
    path = Path(value).expanduser().resolve()
    if path == ROOT or path.is_relative_to(ROOT):
        raise ValueError("Keep user-group intake files in private runtime storage outside the repository.")
    return path


def _write_template(output_dir, filename, headers, *, dry_run=False):
    """Publish a private header-only source without replacing existing files."""
    directory = private_path(output_dir)
    destination = directory / filename
    if directory.exists() and not directory.is_dir():
        raise ValueError("Choose a directory for the intake template.")
    if destination.exists() or destination.is_symlink():
        raise ValueError("Intake template already exists; choose a new directory instead of overwriting it.")
    result = {"status": "dry_run" if dry_run else "created", "file": str(destination),
              "columns": list(headers), "artifact_type": "pm_intake_source",
              "direct_load_supported": False}
    if dry_run:
        return result
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Publish a complete header-only file without replacing an existing source.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                     dir=directory, delete=False) as stream:
        staging = Path(stream.name)
        try:
            csv.writer(stream).writerow(headers)
        except BaseException:
            staging.unlink(missing_ok=True)
            raise
    try:
        os.link(staging, destination)
    finally:
        staging.unlink(missing_ok=True)
    return result


def write_template(output_dir, *, dry_run=False):
    """Create a new group source template without changing loader metadata."""
    return _write_template(output_dir, FILENAME, HEADERS, dry_run=dry_run)


def write_members_template(output_dir, *, dry_run=False):
    """Create the optional people source; each row identifies one person's role."""
    return _write_template(output_dir, MEMBERS_FILENAME, MEMBERS_HEADERS, dry_run=dry_run)


def _parse_members(text, group_digest, roots_by_record):
    if not isinstance(text, str):
        raise ValueError("Members intake must be CSV text.")
    text = text.lstrip("\ufeff")
    source_digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    combined_digest = hashlib.sha256((group_digest + ":" + source_digest).encode("ascii")).hexdigest()
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    header = next(reader, None)
    if header is None or len(header) != len(MEMBERS_HEADERS) or set(header) != set(MEMBERS_HEADERS):
        raise ValueError("Use exactly Group Row, Role, Identifier Type, and Person columns for members. "
                         "Technical loader fields are not PM intake fields.")
    members = []
    for record_number, cells in enumerate(reader, 2):
        if not cells or all(not cell.strip() for cell in cells):
            continue
        if len(cells) != len(header):
            raise ValueError(f"Members CSV record {record_number} has the wrong number of cells.")
        row = dict(zip(header, cells))
        group_record = row["Group Row"].strip()
        if not re.fullmatch(r"[1-9][0-9]*", group_record) or group_record not in roots_by_record:
            raise ValueError(f"Members CSV record {record_number}: Group Row must identify one populated "
                             "logical group CSV record (first data record is 2).")
        role = ROLES.get(row["Role"].strip().casefold())
        if role is None:
            raise ValueError(f"Members CSV record {record_number}: Role must be Manager or Participant.")
        kind = IDENTIFIER_TYPES.get(row["Identifier Type"].strip().casefold())
        if kind is None:
            raise ValueError(f"Members CSV record {record_number}: Identifier Type must be Name (full or partial), "
                             "Person ID, Person Number, Work Email, or Username.")
        person = normalize_reference({"kind": kind, "value": row["Person"]})
        members.append({"row_ref": f"intake-members-{combined_digest}-row-{record_number:04d}",
                        "parent_ref": roots_by_record[group_record], "role": role, "person": person})
    return {"members_source_sha256": source_digest, "members": members}


def parse_intake(text, members_text=None):
    """Map group roots and optional unresolved people references to private JSON.

    Empty Administrator Visibility stays absent so final preparation applies
    and records the Open default. No ESS value or signed-in manager identity is
    inferred from CSV. Member roles use only logical group record numbers,
    never titles; every person still needs the declared identity lookup.
    """
    if not isinstance(text, str):
        raise ValueError("Intake must be CSV text.")
    text = text.lstrip("\ufeff")
    source_digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    header = next(reader, None)
    if header is None or len(header) != len(HEADERS) or set(header) != set(HEADERS):
        raise ValueError("Use exactly Title, Description, and Administrator Visibility columns. "
                         "Technical loader and self-service fields are not PM intake fields.")
    roots, roots_by_record = [], {}
    for record_number, cells in enumerate(reader, 2):
        if not cells or all(not cell.strip() for cell in cells):
            continue
        if len(cells) != len(header):
            raise ValueError(f"CSV record {record_number} has the wrong number of cells.")
        row = dict(zip(header, cells))
        if not row["Title"].strip():
            raise ValueError(f"CSV record {record_number} requires a Title.")
        values = {"RestAction": "POST", "title": row["Title"]}
        if row["Description"]:
            values["description"] = row["Description"]
        visibility = row["Administrator Visibility"].strip()
        if visibility:
            code = VISIBILITY.get(visibility.casefold())
            if code is None:
                raise ValueError(f"CSV record {record_number}: Administrator Visibility must be Open or Private.")
            values["visibilityAdministrator"] = code
        root_ref = f"intake-{source_digest}-row-{record_number:04d}"
        roots.append({"row_ref": root_ref, "values": values})
        roots_by_record[str(record_number)] = root_ref
    if not roots:
        raise ValueError("Add at least one user group to the intake template.")
    result = {"status": "intake_parsed", "artifact_type": "pm_intake_source",
              "direct_load_supported": False, "submission_approved": False,
              "source_sha256": source_digest, "roots": roots}
    if members_text is not None:
        result.update(_parse_members(members_text, source_digest, roots_by_record))
    from user_group_followup import intake_participant_choices
    result["participant_choices"] = intake_participant_choices(result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("write-template", help="Write an empty PM intake CSV.")
    template.add_argument("--output-dir", required=True, type=Path)
    template.add_argument("--dry-run", action="store_true")
    members_template = commands.add_parser("write-members-template", help="Write an empty optional people CSV.")
    members_template.add_argument("--output-dir", required=True, type=Path)
    members_template.add_argument("--dry-run", action="store_true")
    spreadsheet = commands.add_parser("write-spreadsheet", help="Write the blank PM intake workbook with Groups and Members sheets.")
    spreadsheet.add_argument("--output-dir", required=True, type=Path)
    spreadsheet.add_argument("--dry-run", action="store_true")
    read = commands.add_parser("read", help="Map groups and optional unresolved members to JSON on private stdout.")
    read.add_argument("--input", required=True, type=Path)
    read.add_argument("--members-input", type=Path, help="Optional people CSV linked by logical Group Row (first data record 2).")
    read.add_argument("--attachment", type=Path, action="append", default=[],
                      help="Register a private chat attachment for an XLSX file:<filename> list reference; repeat for multiple files.")
    args = parser.parse_args(argv)
    try:
        if args.command == "write-template":
            result = write_template(args.output_dir, dry_run=args.dry_run)
        elif args.command == "write-members-template":
            result = write_members_template(args.output_dir, dry_run=args.dry_run)
        elif args.command == "write-spreadsheet":
            from user_group_spreadsheet import write_spreadsheet
            result = write_spreadsheet(args.output_dir, dry_run=args.dry_run)
        elif args.input.suffix.casefold() == ".xlsx":
            if args.members_input is not None:
                raise ValueError("XLSX intake includes its Members sheet; do not supply --members-input.")
            from user_group_spreadsheet import parse_spreadsheet
            result = parse_spreadsheet(args.input, attachments=args.attachment)
        else:
            if args.attachment:
                raise ValueError("--attachment is supported only with XLSX intake and its participant list methods.")
            members_text = (private_path(args.members_input).read_text(encoding="utf-8-sig")
                            if args.members_input is not None else None)
            result = parse_intake(private_path(args.input).read_text(encoding="utf-8-sig"), members_text)
        print(json.dumps(result))
        return 0
    except (OSError, ValueError, csv.Error) as error:
        category = "artifact_persistence" if isinstance(error, OSError) else "input_validation"
        message = "Unable to read or write the private intake artifact." if isinstance(error, OSError) else str(error)
        print(json.dumps({"status": "blocked", "failure_class": category, "message": message}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
