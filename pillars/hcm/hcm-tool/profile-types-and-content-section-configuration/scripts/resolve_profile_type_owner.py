#!/usr/bin/env python3
"""Resolve an existing Profile Types owner row from local GET evidence and approvals.

An empty native template supplies columns, not saved configuration. This helper
does not call Fusion, write files, authorize an import, or claim that defaulted
or user-supplied values preserve unknown saved settings. CLI output can contain
owner configuration and belongs only in the authorized temporary evidence area.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
from typing import Any


PROFILE_TYPES = {1: "PERSON", 2: "JOB", 3: "POSITION", 4: "ORGANIZATION", 5: "TEMPLATE",
                 10: "REQUISITION", 11: "PREREQUISITE", 12: "GUIDE"}
# User-configured English preparation defaults, not observed Fusion values.
# Keep this allowlist explicit; never title-case an unknown/custom profile code.
DESCRIPTION_DEFAULTS = {"PERSON": "Person", "JOB": "Job", "POSITION": "Position",
                        "ORGANIZATION": "Organization", "TEMPLATE": "Template",
                        "REQUISITION": "Requisition", "PREREQUISITE": "Prerequisite",
                        "GUIDE": "Guide"}
ALIASES = {"ProfileStatusCode": "Status", "AutoCreateFlag": "AutoCreatePersonProfileFlag"}
STRUCTURAL_FIELDS = {"ProfileTypeId", "ProfileTypeCode", "ViewInstanceName", "GroupingKey"}
APPROVABLE_FIELDS = {"Description", "Summary", "ProfileStatusCode", "ProfileUsageCode",
                     "DateFrom", "DateTo", "PidApprovalFlag", "ModuleId", "AutoCreateFlag",
                     "ShowCriticalityFlag", "ShowDescriptionFlag", "ShowQualificationFlag", "ShowResponsibilityFlag"}
REQUIRED_COLUMNS = {"ProfileTypeCode", "ViewInstanceName", "GroupingKey", "Description", "ProfileStatusCode",
                    "ProfileUsageCode", "DateFrom", "PidApprovalFlag"}


class OwnerResolutionError(ValueError):
    """Local evidence is malformed, inconsistent, or unsupported."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise OwnerResolutionError(message)


def _scalar(value: Any, field: str) -> str:
    _require(value is None or isinstance(value, (str, int, float, bool)),
             f"{field} must be a scalar value, not a nested object or array.")
    if value is None:
        return ""
    _require(not isinstance(value, float), f"{field} must not be a floating-point value.")
    if field.endswith("Flag"):
        if isinstance(value, bool):
            return "Y" if value else "N"
        result = str(value).strip().upper()
        _require(result in {"", "Y", "N"}, f"{field} must be Y, N, true, false, or blank.")
        return result
    _require(not isinstance(value, bool), f"{field} must not be a boolean value.")
    result = str(value)
    if field == "ProfileStatusCode":
        # These are the codes supported by this local preparation workflow;
        # this is not an assertion about Oracle's exhaustive status domain.
        _require(result in {"", "A", "I"},
                 "ProfileStatusCode must use a locally supported code: A (Active) or I (Inactive); other codes and status labels require additional mapping support.")
    if field in {"DateFrom", "DateTo"} and result.strip():
        result = result.strip()
        _require(re.fullmatch(r"\d{4}[-/]\d{2}[-/]\d{2}", result) is not None
                 and ("-" not in result or "/" not in result),
                 f"{field} must be a real calendar date in YYYY-MM-DD or YYYY/MM/DD format.")
        try:
            parsed = date.fromisoformat(result.replace("/", "-"))
        except ValueError as exc:
            raise OwnerResolutionError(f"{field} is not a real calendar date.") from exc
        return f"{parsed.year:04d}/{parsed.month:02d}/{parsed.day:02d}"
    return result


def _id(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value > 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[1-9]\d*", value):
        return int(value)
    return None


def _owner_item(payload: Any, profile_type_id: int, profile_type_code: str) -> dict[str, Any]:
    _require(isinstance(payload, dict), "ProfileTypes GET evidence must be an exact item or a complete collection object.")
    if "items" in payload:
        _require(payload.get("hasMore") is False, "ProfileTypes collection must prove complete pagination with hasMore=false.")
        _require(type(payload.get("offset", 0)) is int and payload.get("offset", 0) == 0,
                 "ProfileTypes collection must start at offset zero; a trailing page is not complete evidence.")
        rows = payload["items"]
        _require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
                 "ProfileTypes collection items must be an array of objects.")
        if "count" in payload:
            _require(type(payload["count"]) is int and payload["count"] == len(rows),
                     "ProfileTypes collection count does not match its items.")
        if "totalResults" in payload:
            _require(type(payload["totalResults"]) is int and payload["totalResults"] == len(rows),
                     "ProfileTypes totalResults shows incomplete or inconsistent collection evidence.")
    else:
        rows = [payload]
    matches = [row for row in rows if _id(row.get("ProfileTypeId")) == profile_type_id
               or row.get("ProfileTypeCode") == profile_type_code]
    _require(len(matches) == 1, "ProfileTypes GET must contain exactly one matching owner, without duplicate or conflicting identities.")
    owner = matches[0]
    _require(_id(owner.get("ProfileTypeId")) == profile_type_id
             and owner.get("ProfileTypeCode") == profile_type_code,
             "ProfileTypes GET owner ID and code must both match the requested exact identity.")
    return owner


def _today(value: Any) -> str:
    if value is None:
        return date.today().strftime("%Y/%m/%d")
    if isinstance(value, datetime):
        value = value.date()
    if isinstance(value, date):
        return f"{value.year:04d}/{value.month:02d}/{value.day:02d}"
    return _scalar(value, "DateFrom")


def resolve_owner(
    header: list[str], profile_type_id: int, profile_type_code: str,
    profile_types_payload: Any, owner_values: dict[str, Any] | None = None,
    today: Any = None,
) -> dict[str, Any]:
    """Return a native row plus provenance/questions; never mutate the inputs.

    ``owner_values`` must contain explicitly approved native-column values. The
    function cannot establish that the caller actually obtained that approval.
    Missing preparation-required choices produce ``needs_input`` rather than a
    guessed value. Required choices here are builder safeguards, not a claim
    that every template column is required by Oracle.
    """
    _require(type(profile_type_id) is int and PROFILE_TYPES.get(profile_type_id) == profile_type_code,
             "Requested profile type ID and code are not an exact supported seeded pair.")
    _require(isinstance(header, list) and all(isinstance(field, str) and field and field == field.strip() for field in header)
             and len(set(header)) == len(header), "Native owner header must contain unique, nonblank column names.")
    required = REQUIRED_COLUMNS | ({"AutoCreateFlag"} if profile_type_code == "PERSON" else set())
    _require(required <= set(header), "Native owner header lacks supported owner-preparation columns: " + ", ".join(sorted(required - set(header))))
    approved = {} if owner_values is None else owner_values
    _require(isinstance(approved, dict) and all(isinstance(key, str) for key in approved),
             "Approved owner values must be a flat JSON object using native attribute names.")
    _require(not (set(approved) & STRUCTURAL_FIELDS), "Owner identity and structural fields cannot be overridden by approved values.")
    unknown = set(approved) - APPROVABLE_FIELDS
    _require(not unknown, "Unsupported approved owner fields: " + ", ".join(sorted(unknown)))
    _require(set(approved) <= set(header), "Approved owner fields must occur in this native template header.")
    owner = _owner_item(profile_types_payload, profile_type_id, profile_type_code)
    expected_usage = "P" if profile_type_code == "PERSON" else "M"
    row: dict[str, str] = {}
    provenance: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    questions: list[dict[str, str]] = []
    observed_changed = False
    used_nonobserved = False

    for field in header:
        if field in STRUCTURAL_FIELDS:
            value = {"ProfileTypeId": str(profile_type_id), "ProfileTypeCode": profile_type_code,
                     "ViewInstanceName": "ProfileType", "GroupingKey": profile_type_code}[field]
            if field in owner and owner[field] is not None and owner[field] != "":
                _require(_scalar(owner[field], field) == value, f"Observed {field} conflicts with the requested owner's native structure.")
            row[field] = value
            provenance[field] = {"source": "observed_get" if field in {"ProfileTypeId", "ProfileTypeCode"} else "native_structure",
                                 "source_attribute": field}
            continue
        observed_values: list[tuple[str, str]] = []
        for source_field in (field, ALIASES.get(field)):
            if source_field is not None and source_field in owner and owner[source_field] is not None:
                observed_values.append((source_field, _scalar(owner[source_field], field)))
        nonblank_observed = [(key, value) for key, value in observed_values if value.strip()]
        _require(len({value for _, value in nonblank_observed}) <= 1,
                 f"ProfileTypes GET contains conflicting native and aliased values for {field}.")
        observed = nonblank_observed[0] if nonblank_observed else (observed_values[0] if observed_values else None)
        if field == "ProfileUsageCode":
            for _source, value in observed_values:
                _require(not value.strip() or value == expected_usage, "Observed ProfileUsageCode conflicts with the Person/model owner classification.")
        if field in approved:
            value = _scalar(approved[field], field)
            if field == "ProfileUsageCode":
                _require(value == expected_usage, "Approved ProfileUsageCode conflicts with the Person/model owner classification.")
            row[field] = value
            provenance[field] = {"source": "approved_user_value", "source_attribute": field}
            if observed is not None:
                provenance[field]["observed_value"] = observed[1]
                provenance[field]["overrides_observed"] = value != observed[1]
                if value != observed[1]:
                    observed_changed = True
                    warnings.append(f"Approved {field} overrides the observed existing-owner value; disclose this owner-setting change before import approval.")
            else:
                used_nonobserved = True
                warnings.append(f"Approved {field} has no observed saved value; preservation of that existing-owner setting is unknown.")
        elif observed is not None and (observed[1].strip() or field in {"DateTo", "ModuleId", "Summary"}):
            row[field] = observed[1]
            provenance[field] = {"source": "observed_get", "source_attribute": observed[0]}
        elif field == "Description":
            row[field] = DESCRIPTION_DEFAULTS[profile_type_code]
            provenance[field] = {"source": "configured_skill_default", "source_attribute": "ProfileTypeCode",
                                 "default_is_observed_state": False}
            used_nonobserved = True
            if observed is not None:
                provenance[field]["observed_value"] = observed[1]
                provenance[field]["overrides_observed"] = True
                observed_changed = True
            warnings.append("Description uses the configured seeded profile-type name default, not a nonblank observed saved value; disclose the default in the owner preview.")
        elif field == "PidApprovalFlag":
            row[field] = "Y"
            provenance[field] = {"source": "configured_skill_default", "source_attribute": field,
                                 "default_is_observed_state": False}
            used_nonobserved = True
            warnings.append("PidApprovalFlag uses the user-configured skill default Y, not an observed saved value; existing approval-setting preservation is unknown.")
        elif field == "ProfileUsageCode":
            row[field] = expected_usage
            provenance[field] = {"source": "supported_owner_classification", "source_attribute": "ProfileTypeCode"}
            used_nonobserved = True
        else:
            row[field] = ""
            provenance[field] = {"source": "unresolved" if field in {"DateFrom", "ProfileStatusCode", "AutoCreateFlag"} else "optional_unset",
                                 "source_attribute": field}
            used_nonobserved = True
            if field not in {"DateFrom", "ProfileStatusCode", "AutoCreateFlag"}:
                warnings.append(f"{field} is unavailable and left blank; a native header alone does not establish that it is mandatory or a safe default.")

    if not row["Description"].strip():
        questions.append({"field": "Description", "label": "Owning profile type display name",
                          "prompt": "What display name should the owning profile type use? The approved Description is blank; provide a nonblank name for the profile type, not the new section.",
                          "suggestion": DESCRIPTION_DEFAULTS[profile_type_code]})
    if not row["DateFrom"].strip():
        questions.append({"field": "DateFrom", "label": "Owning profile type start date",
                          "prompt": "What start date should the existing profile type use? May I use today's date, or would you prefer another date? This can change the profile type's effective period, not just the new section.",
                          "suggestion": _today(today)})
    if not row["ProfileStatusCode"].strip():
        questions.append({"field": "ProfileStatusCode", "label": "Owning profile type status",
                          "prompt": "Should the existing profile type be Active (A) or Inactive (I)? This is a preparation choice for the owner, not the section's active flag.",
                          "suggestion": "Active (A), only if that is your intended owner status"})
    if profile_type_code == "PERSON" and not row["AutoCreateFlag"].strip():
        questions.append({"field": "AutoCreateFlag", "label": "Automatically create Person profiles",
                          "prompt": "Should Person profiles be created automatically? Choose Yes (Y) or No (N). The GET response did not establish this existing profile-type setting.",
                          "suggestion": "Choose the intended existing Person profile behavior; no default assumed"})
    # An explicit blank must not silently defeat the configured flag default.
    _require(bool(row["PidApprovalFlag"]), "Approved PidApprovalFlag cannot be blank; choose Y or N.")
    if row.get("DateFrom") and row.get("DateTo"):
        _require(row["DateTo"] >= row["DateFrom"], "DateTo must not be earlier than DateFrom.")
    if profile_type_code != "PERSON" and provenance.get("AutoCreateFlag", {}).get("source") == "unresolved":
        provenance["AutoCreateFlag"]["source"] = "optional_unset"
        warnings.append("AutoCreateFlag is unavailable for this model owner and left blank; no Person-only default is applied.")
    return {"status": "needs_input" if questions else "resolved", "owner_row": row,
            "field_provenance": provenance, "questions": questions, "warnings": warnings,
            "owner_values_preserved": not used_nonobserved and not observed_changed,
            "observed_owner_values_preserved": not observed_changed,
            "saved_state_completeness": "unknown", "execution_authorized": False,
            "live_acceptance_verified": False,
            "profile_types_payload_sha256": hashlib.sha256(json.dumps(profile_types_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-template-zip", type=Path, required=True)
    parser.add_argument("--profile-types-response", type=Path, required=True)
    parser.add_argument("--profile-type-id", type=int, required=True)
    parser.add_argument("--profile-type-code", choices=sorted(PROFILE_TYPES.values()), required=True)
    parser.add_argument("--owner-values-json", type=Path)
    args = parser.parse_args(argv)
    try:
        # Lazy import avoids an import cycle when the package validator calls us.
        from validate_fsm_owner_parent import OWNER_MEMBER, read_archive, read_csv
        members = read_archive(args.source_template_zip)
        header, _rows = read_csv(members[OWNER_MEMBER], OWNER_MEMBER)
        _require(not any(read_csv(content, name)[1] for name, content in members.items() if name.lower().endswith(".csv")),
                 "The source template must have empty native CSV data rows.")
        payload = json.loads(args.profile_types_response.read_text(encoding="utf-8"))
        approved = json.loads(args.owner_values_json.read_text(encoding="utf-8")) if args.owner_values_json else None
        result = resolve_owner(header, args.profile_type_id, args.profile_type_code, payload, approved)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] == "resolved" else 2
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation", "message": str(exc)}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
