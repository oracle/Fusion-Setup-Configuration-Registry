#!/usr/bin/env python3
"""Extract one immutable owning-profile reference from a current FSM export.

The input archive is evidence only: this utility never changes, repackages, or
submits it. It is an optional inspection utility, not a preparation prerequisite.
Normal preparation uses an empty template, the actual Profile Types GET and
approved answers through resolve_profile_type_owner.py. This utility's JSON
does not replace the original archive in optional native-reference mode.
Unavailable DateTo and ModuleId values are optional and are never defaulted.
The configured PidApprovalFlag=Y preparation default is reported separately
from observed owner values; this helper never applies it to Fusion.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_input_limits as input_limits


TASK_MARKER = "HRT_MANAGE_PROFILE_TYPES"
METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
PROFILE_MEMBER = "HRT_PROFILE_TYPES_B.csv"
PROFILE_TYPES = {1: "PERSON", 2: "JOB", 3: "POSITION", 4: "ORGANIZATION", 5: "TEMPLATE",
                 10: "REQUISITION", 11: "PREREQUISITE", 12: "GUIDE"}
REQUIRED_OWNER_FIELDS = {"Description", "Summary", "ProfileStatusCode", "DateFrom"}
PREPARATION_DEFAULTS = {"PidApprovalFlag": "Y"}


class ReferenceError(ValueError):
    def __init__(self, message: str, **diagnostics: object) -> None:
        super().__init__(message)
        self.diagnostics = diagnostics


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReferenceError(message)


def _safe_archive(path: Path) -> zipfile.ZipFile:
    require(path.is_file() and zipfile.is_zipfile(path), "Reference export must be a readable ZIP file.")
    archive = input_limits.open_archive(path, ReferenceError)
    names = archive.namelist()
    require(len(names) == len(set(names)), "Reference export contains duplicate member names.")
    for name in names:
        member = Path(name)
        require(not member.is_absolute() and ".." not in member.parts, f"Unsafe ZIP member: {name}")
    require(archive.testzip() is None, "Reference export failed its CRC check.")
    require(names.count(METADATA_MEMBER) == 1, "Reference export must contain exactly one metadata marker.")
    require(names.count(PROFILE_MEMBER) == 1, "Reference export must contain exactly one HRT_PROFILE_TYPES_B.csv member.")
    require(TASK_MARKER.encode("utf-8") in archive.read(METADATA_MEMBER),
            "Reference export metadata marker is not for HRT_MANAGE_PROFILE_TYPES.")
    return archive


def extract(archive_path: Path, profile_type_id: int, profile_type_code: str) -> dict:
    require(PROFILE_TYPES.get(profile_type_id) == profile_type_code,
            "Profile type ID and code are not an exact seeded pair.")
    with _safe_archive(archive_path) as archive:
        try:
            text = archive.read(PROFILE_MEMBER).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ReferenceError("HRT_PROFILE_TYPES_B.csv is not UTF-8 CSV.") from exc
        reader = csv.DictReader(io.StringIO(text))
        require(reader.fieldnames is not None and len(reader.fieldnames) == len(set(reader.fieldnames)),
                "HRT_PROFILE_TYPES_B.csv has an invalid header.")
        require("ProfileTypeCode" in reader.fieldnames,
                "HRT_PROFILE_TYPES_B.csv lacks the ProfileTypeCode header.")
        rows = list(reader)
        require(all(None not in row and all(value is not None for value in row.values()) for row in rows),
                "HRT_PROFILE_TYPES_B.csv contains a row with the wrong number of columns.")
        matches = [row for row in rows if (row.get("ProfileTypeCode") or "").strip().upper() == profile_type_code]
        if not matches:
            raise ReferenceError(
                f"The valid reference archive contains no {profile_type_code} owning profile row. "
                "An empty or seed-filtered export does not establish that the owner is absent from Fusion.",
                reason_code="owner_not_exported",
                archive_validation="passed",
                owner_reference_status="unavailable",
                exported_owner_count=len(rows),
                retry_export=False,
                recommended_action=(
                    "Retain the archive and independently verify the existing owner through the declared GET. "
                    "Do not repeat the same export, fabricate owner fields, or modify the owner to make it exportable. "
                    "The native reference is optional: continue normal preparation from the empty template, "
                    "actual Profile Types GET, already approved answers, and labeled skill defaults through "
                    "resolve_profile_type_owner.py; unavailable DateTo and ModuleId remain optional."
                ),
            )
        require(len(matches) == 1,
                f"Reference export must contain exactly one {profile_type_code} owning profile row; found {len(matches)}.")
        row = {key: value.strip() if isinstance(value, str) else value for key, value in matches[0].items()}
        supplied_id = (row.get("ProfileTypeId") or "").strip()
        require(not supplied_id or supplied_id == str(profile_type_id),
                "Reference export profile type ID conflicts with the requested seeded profile type.")
        required = set(REQUIRED_OWNER_FIELDS)
        if profile_type_id == 1:
            required.add("AutoCreateFlag")
        missing = sorted(field for field in required if not (row.get(field) or "").strip())
        require(not missing, "Reference export owning profile row is incomplete: " + ", ".join(missing))
        row["ProfileTypeId"] = profile_type_id
        row["ProfileTypeCode"] = profile_type_code
        return {
            "count": 1,
            "hasMore": False,
            "items": [row],
            # A configured default is not evidence of the existing owner's
            # saved value. Keep observations unchanged, including explicit N.
            "preparation_defaults": dict(PREPARATION_DEFAULTS),
            "provenance": {
                "kind": "approved_unchanged_fsm_current_data_export_reference",
                "source_archive_sha256": hashlib.sha256(archive_path.read_bytes()).hexdigest(),
                "source_member": PROFILE_MEMBER,
                "source_profile_type_code": profile_type_code,
                "preparation_defaults_source": "skill_configuration_default_not_observed_state",
            },
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-export", required=True, type=Path)
    parser.add_argument("--profile-type-id", required=True, type=int)
    parser.add_argument("--profile-type-code", required=True, choices=sorted(set(PROFILE_TYPES.values())))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        result = extract(args.reference_export, args.profile_type_id, args.profile_type_code)
        result["status"] = "planned" if args.dry_run else "prepared"
        result["reference_export"] = str(args.reference_export)
        result["output"] = str(args.output)
        if not args.dry_run:
            require(not args.output.exists(), f"Output already exists: {args.output}")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, ReferenceError) as exc:
        diagnostics = exc.diagnostics if isinstance(exc, ReferenceError) else {}
        print(json.dumps({"status": "blocked", "stage": "owner_reference_extraction",
                          "failure_class": "catalog_or_metadata_mismatch", "message": str(exc),
                          **diagnostics}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
