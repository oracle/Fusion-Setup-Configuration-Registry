#!/usr/bin/env python3
"""Read-only Courses preapproval checks. No network, writes or authorization."""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone, timedelta
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import course_fields as expanded

ROOT = "learningCourses"
PLAIN = "learningItemDescription"
LONG = "learningItemLongDescription"
SHORT = "learningItemShortDescription"
DESCRIPTION_FIELDS = {PLAIN, LONG, SHORT}
ALIASES = {SHORT: ("short_description", "summary", SHORT),
           LONG: ("description", "long_description", LONG)}
MAX_ARTIFACT_BYTES = 32 * 1024 * 1024

ELIGIBLE = "ELIGIBLE_FOR_FURTHER_VALIDATION"
CURRENT_DATE_LABEL = "Effective on Fusion's current date when processed"
COMBINED = "create_with_activities"
IMPORT_KEY = "CourseImportKey"


def nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def description_values(intent: object) -> dict:
    """Normalize retained business intent without changing any supplied text."""
    if not isinstance(intent, dict):
        raise ValueError("DESCRIPTION_INTENT_REQUIRED")
    if PLAIN in intent:
        raise ValueError("CLARIFY_PLAIN_DESCRIPTION_INTENT")
    if set(intent) - {alias for aliases in ALIASES.values() for alias in aliases}:
        raise ValueError("UNKNOWN_DESCRIPTION_INTENT")
    result = {}
    for field, aliases in ALIASES.items():
        values = [intent[a] for a in aliases if a in intent]
        if any(not nonblank(v) for v in values):
            raise ValueError("NONBLANK_DESCRIPTION_REQUIRED")
        if values and any(v != values[0] for v in values):
            raise ValueError("CONFLICTING_DESCRIPTION_ALIASES")
        if values:
            result[field] = values[0]
    return result


def _description_issues(row, contract):
    payload = row["payload"]
    issues = []
    if PLAIN in payload:
        issues.append("DERIVED_DESCRIPTION_NOT_WRITABLE")
    try:
        expected = description_values(row.get("descriptionIntent", {}))
    except ValueError as exc:
        return issues + [str(exc)]
    if {k: v for k, v in payload.items() if k in DESCRIPTION_FIELDS} != expected:
        issues.append("DESCRIPTION_INTENT_MISMATCH")
    for field, text in expected.items():
        if any(c in text for c in ("|", "\r", "\n", "\x00")):
            issues.append("DESCRIPTION_SERIALIZATION_UNSUPPORTED")
        metadata = contract.get("restAttributes", {})
        attr = metadata.get(field, {}) if isinstance(metadata, dict) else {}
        if not isinstance(attr, dict):
            attr = {}
        create = payload.get("RestAction") == "POST"
        flag = attr.get("creatable", attr.get("updatable")) if create else attr.get("updatable")
        if (attr.get("type") != "string" or flag is not True
                or attr.get("allowChanges") not in (("always", "inCreate") if create else ("always",))):
            issues.append("DESCRIPTION_WRITABILITY_UNVERIFIED")
        for key in ("maxLength", "precision", "loaderLength"):
            if key not in attr:
                continue
            limit = attr[key]
            if isinstance(limit, bool) or not str(limit).isdecimal() or int(limit) <= 0:
                issues.append("DESCRIPTION_LENGTH_UNVERIFIED")
            elif len(text) > int(limit):
                issues.append("DESCRIPTION_TOO_LONG")
    return issues


def _fresh_contract(contract, now):
    try:
        start = datetime.fromisoformat(contract["checkedAt"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(contract["expiresAt"].replace("Z", "+00:00"))
        return (start.tzinfo is not None and end.tzinfo is not None
                and start <= now < end and timedelta(0) < end - start <= timedelta(minutes=15))
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def validate_artifact(value, content, *, now=None):
    """Validate exact final DAT/ZIP bytes; never extract, write, or authorize."""
    result = validate_contract(value)
    issues = result["issues"]
    if result["status"] != ELIGIBLE:
        return result
    result["status"] = "BLOCKED"
    if not isinstance(content, bytes) or len(content) > MAX_ARTIFACT_BYTES:
        issues.append("INVALID_ARTIFACT_SIZE")
        return result
    digest = hashlib.sha256(content).hexdigest()
    result["artifactSha256"] = digest
    if value.get("artifactRef") != digest:
        issues.append("ARTIFACT_DIGEST_MISMATCH")
    if not _fresh_contract(value["loaderContract"], now or datetime.now(timezone.utc)):
        issues.append("CURRENT_LOADER_EVIDENCE_REQUIRED")
    roots, activities, record_order = [], [], []
    try:
        streams = [content]
        if zipfile.is_zipfile(io.BytesIO(content)):
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                members = archive.infolist()
                if (not members or any(not m.filename.lower().endswith(".dat") for m in members)
                        or len({m.filename.casefold() for m in members}) != len(members)
                        or sum(m.file_size for m in members) > MAX_ARTIFACT_BYTES):
                    raise ValueError()
                streams = [archive.read(m) for m in members]
        if value.get("mode") == COMBINED and len(streams) != 1:
            issues.append("ONE_COMBINED_DAT_REQUIRED")
        for stream in streams:
            headers = {}
            # Fusion DAT has no CSV quoting contract. Quoted delimiters must not
            # hide an unsupported pipe/newline from this validator.
            for line in stream.decode("utf-8-sig").splitlines():
                if not line.strip():
                    continue
                row = line.split("|")
                if "\x00" in line or len(row) < 3:
                    raise ValueError()
                kind, section, *cells = row
                if kind == "METADATA":
                    if section in headers or any(not x for x in cells) or len(set(cells)) != len(cells):
                        raise ValueError()
                    headers[section] = cells
                    if value.get("mode") == COMBINED and section not in (ROOT, "activities"):
                        issues.append("UNSUPPORTED_CHILD_ROWS")
                    if PLAIN in cells:
                        issues.append("DERIVED_DESCRIPTION_NOT_WRITABLE")
                    if section != ROOT and DESCRIPTION_FIELDS.intersection(cells):
                        issues.append("CHILD_DESCRIPTION_NOT_SUPPORTED")
                elif kind == "MERGE":
                    if section not in headers or len(cells) != len(headers[section]):
                        raise ValueError()
                    record_order.append(section)
                    if section == ROOT:
                        roots.append(dict(zip(headers[section], cells)))
                    elif section == "activities" and value.get("mode") in ("association", COMBINED):
                        activities.append(dict(zip(headers[section], cells)))
                    else:
                        issues.append("UNSUPPORTED_CHILD_ROWS")
                else:
                    raise ValueError()
        expected = [r["payload"] for r in value["rows"]]
        if any(not isinstance(v, str) for row in expected for v in row.values()):
            issues.append("EXACT_STRING_PAYLOAD_REQUIRED")
        if roots != expected:
            issues.append("ARTIFACT_ROWS_MISMATCH")
        expected_activities = [r["payload"] for r in value.get("activityRows", [])]
        if value.get("mode") == COMBINED and record_order != [ROOT] + ["activities"] * len(expected_activities):
            issues.append("COMBINED_PARENT_CHILD_ORDER")
        if activities != expected_activities:
            issues.append("ARTIFACT_ACTIVITY_ROWS_MISMATCH")
        activity_keys = [(r.get("learningItemNumber"), r.get("activityNumber")) for r in activities]
        if len(activity_keys) != len(set(activity_keys)):
            issues.append("DUPLICATE_ACTIVITY_IDENTITY")
        identities = [(k, row[k]) for row in roots for k in ("learningItemNumber", "learningItemId") if row.get(k)]
        if len(identities) != len(set(identities)):
            issues.append("DUPLICATE_PARENT_IDENTITY")
    except (ValueError, UnicodeError, zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError):
        issues.append("INVALID_DAT_OR_ZIP")
    if not issues:
        result["status"] = ELIGIBLE
    return result


def iso_date(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def effective_instruction(intent: object = None) -> tuple[str, str]:
    """Resolve policy, never consult a clock or mutate a supplied row."""
    if intent is None or intent == "current":
        return "RangeMode=UPDATE", CURRENT_DATE_LABEL
    if not iso_date(intent):
        raise ValueError("Use current or an unambiguous YYYY-MM-DD calendar date.")
    return f"RangeMode=UPDATE;RangeStartDate={intent}", f"Effective on {intent}"


def parse_effective_of(value: object) -> dict[str, str]:
    if not nonblank(value):
        raise ValueError("A date-effective PATCH requires effectiveOf.")
    parts = {}
    for clause in value.split(";"):
        pair = clause.split("=")
        if len(pair) != 2 or not all(part.strip() for part in pair):
            raise ValueError("Invalid effectiveOf syntax.")
        key, val = (part.strip() for part in pair)
        if key in parts:
            raise ValueError("Duplicate effectiveOf parameter.")
        parts[key] = val
    if set(parts) - {"RangeMode", "RangeStartDate"} or parts.get("RangeMode") != "UPDATE":
        raise ValueError("Only UPDATE with an optional RangeStartDate is covered by this checker.")
    if "RangeStartDate" in parts and not iso_date(parts["RangeStartDate"]):
        raise ValueError("RangeStartDate must be a valid YYYY-MM-DD date.")
    return parts


def check_offering_defaults(values: object) -> list[str]:
    """Business proposal values, NOT invented Fusion payload attribute names."""
    if not isinstance(values, dict):
        return ["INVALID_DEFAULTS"]
    issues = []
    for key in ("minimumCapacity", "maximumCapacity", "waitlistCapacity", "price"):
        if key in values:
            val = values[key]
            if type(val) not in (int, float) or not (0 <= val < float("inf")):
                issues.append("INVALID_" + key.upper())
            elif key != "price" and int(val) != val:
                issues.append("INVALID_" + key.upper())
    if not issues:
        if ("minimumCapacity" in values and "maximumCapacity" in values
                and values["minimumCapacity"] > values["maximumCapacity"]):
            issues.append("CAPACITY_ORDER")
    if "waitlistCapacity" in values and values.get("waitlistEnabled") is not True:
        issues.append("WAITLIST_ENABLEMENT")
    if "price" in values and (not nonblank(values.get("currency"))
                              or values.get("currencyResolved") is not True):
        issues.append("CURRENCY_UNRESOLVED")
    return issues


# Wire names, not optional proposal aliases. Omission preserves existing values.
EFFORT = ("learningItemMinimumEffortInSeconds", "learningItemMaximumEffortInSeconds")
CAPACITY = ("courseDefaultCapacityEnabled", "courseDefaultCapacityMinimum", "courseDefaultCapacityMaximum")
WAITLIST = ("courseDefaultWaitlistEnabled", "courseDefaultWaitlistMaximumEnabled",
            "courseDefaultWaitlistMaximum", "courseDefaultWaitlistRule")
NUMERIC_FIELDS = frozenset((*EFFORT, *CAPACITY[1:], WAITLIST[2]))
FIELD_GROUPS = (EFFORT, CAPACITY, WAITLIST)


def integer_value(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]*", value):
        return int(value)
    raise ValueError("NONNEGATIVE_CANONICAL_INTEGER_REQUIRED")


def check_submitted_fields(row, contract):
    """Validate affected resulting groups; never default missing PATCH values."""
    payload, issues = row["payload"], []
    baseline = row.get("baseline", {})
    if not isinstance(baseline, dict):
        return ["INVALID_FIELD_BASELINE"]
    for group in FIELD_GROUPS:
        if not set(group).intersection(payload):
            continue
        supplied = {k: payload[k] for k in group if k in payload}
        if any(v is None or isinstance(v, str) and not v.strip() for v in supplied.values()):
            issues.append("EXPLICIT_FIELD_CLEAR_UNSUPPORTED")
            continue
        if payload.get("RestAction") == "PATCH" and any(k not in payload and k not in baseline for k in group):
            issues.append("FIELD_GROUP_BASELINE_REQUIRED")
            continue
        merged = {k: payload[k] if k in payload else baseline.get(k) for k in group}
        try:
            for k, v in merged.items():
                if k in NUMERIC_FIELDS and v is not None:
                    integer_value(v)
            if group == EFFORT:
                if any(merged[k] is None for k in group):
                    raise ValueError("EFFORT_COUNTERPART_REQUIRED")
                if integer_value(merged[group[0]]) > integer_value(merged[group[1]]):
                    raise ValueError("EFFORT_ORDER")
            elif group == CAPACITY:
                flag, low, high = (merged[k] for k in group)
                if flag not in ("Y", "N"):
                    raise ValueError("CAPACITY_FLAG_REQUIRED")
                if flag == "N" and (low is not None or high is not None):
                    raise ValueError("CAPACITY_DISABLE_REQUIRES_UNSUPPORTED_CLEAR")
                if flag == "Y":
                    if low is None or high is None:
                        raise ValueError("CAPACITY_COUNTERPART_REQUIRED")
                    if integer_value(low) > integer_value(high):
                        raise ValueError("CAPACITY_ORDER")
            else:
                enabled, maximum_enabled, maximum, rule = (merged[k] for k in group)
                if enabled not in ("Y", "N") or maximum_enabled not in ("Y", "N"):
                    raise ValueError("WAITLIST_FLAGS_REQUIRED")
                if enabled == "N" and (maximum_enabled != "N" or maximum is not None or rule is not None):
                    raise ValueError("WAITLIST_DISABLE_REQUIRES_UNSUPPORTED_CLEAR")
                if maximum_enabled == "N" and maximum is not None:
                    raise ValueError("WAITLIST_MAXIMUM_DISABLE_REQUIRES_UNSUPPORTED_CLEAR")
                if maximum_enabled == "Y" and maximum is None:
                    raise ValueError("WAITLIST_MAXIMUM_REQUIRED")
                if enabled == "Y" and not nonblank(rule):
                    raise ValueError("WAITLIST_RULE_REQUIRED")
        except ValueError as exc:
            issues.append(str(exc))
        for k, v in supplied.items():
            attr = contract.get("restAttributes", {}).get(k, {})
            for key in ("maxLength", "precision", "loaderLength", "maximum", "minimum"):
                if key not in attr:
                    continue
                try:
                    limit = integer_value(attr[key])
                    if key in ("maximum", "minimum"):
                        if k in NUMERIC_FIELDS and (integer_value(v) > limit if key == "maximum" else integer_value(v) < limit):
                            issues.append("FIELD_TARGET_LIMIT:" + k)
                    elif len(str(v)) > limit:
                        issues.append("FIELD_TARGET_LIMIT:" + k)
                except ValueError:
                    issues.append("FIELD_TARGET_LIMIT_UNVERIFIED:" + k)
    aliases = {"minimumCapacity": CAPACITY[1], "maximumCapacity": CAPACITY[2],
               "waitlistCapacity": WAITLIST[2], "waitlistEnabled": WAITLIST[0],
               "capacityEnabled": CAPACITY[0], "waitlistMaximumEnabled": WAITLIST[1],
               "waitlistRule": WAITLIST[3]}
    normalized = row.get("offeringDefaults", {})
    if isinstance(normalized, dict):
        for alias, wire in aliases.items():
            if alias not in normalized:
                continue
            actual = payload.get(wire, baseline.get(wire))
            expected = normalized[alias]
            try:
                if wire in NUMERIC_FIELDS:
                    same = integer_value(actual) == integer_value(expected)
                elif wire.endswith("Enabled"):
                    same = type(expected) is bool and actual == ("Y" if expected else "N")
                else:
                    same = actual == expected
            except ValueError:
                same = False
            if not same:
                issues.append("NORMALIZED_PAYLOAD_CONFLICT:" + wire)
    return issues


def check_copy_proposal(value: object) -> list[str]:
    """Check proposal evidence only; never invoke or authorize the copy action."""
    if not isinstance(value, dict):
        return ["INVALID_COPY_PROPOSAL"]
    issues = []
    if not nonblank(value.get("newTitle")):
        issues.append("COPY_TITLE_REQUIRED")
    if not nonblank(value.get("sourceIdentity")):
        issues.append("COPY_SOURCE_REQUIRED")
    if not nonblank(value.get("sourceTitle")):
        issues.append("COPY_SOURCE_TITLE_REQUIRED")
    elif str(value.get("newTitle", "")).strip().casefold() == value["sourceTitle"].strip().casefold():
        issues.append("COPY_DISTINCT_TITLE_REQUIRED")
    scope = value.get("copyScope")
    if not isinstance(scope, dict) or not all(
        nonblank(scope.get(key)) for key in ("definition", "defaults", "access", "relationships")
    ):
        issues.append("COPY_SCOPE_REQUIRED")
    if value.get("noAssignmentsContractVerified") is not True:
        issues.append("COPY_ASSIGNMENTS_CONTRACT_UNVERIFIED")
    return issues


def validate_contract(value: object, *, captured=False) -> dict:
    """Validate rows extracted from an immutable artifact plus attributed evidence.

    Capability evidence is supplied by the calling agent from core preapproval;
    this function cannot prove its authenticity or replace live task validation.
    """
    result = {"status": "BLOCKED", "issues": [], "rows": [], "authorizesExecution": False}
    association = isinstance(value, dict) and value.get("mode") == "association"
    if not isinstance(value, dict) or not isinstance(value.get("rows"), list) or (not value["rows"] and not association):
        result["issues"].append("NONEMPTY_ROWS_REQUIRED")
        return result
    if not nonblank(value.get("environment")) or (not captured and not nonblank(value.get("artifactRef"))):
        result["issues"].append("ARTIFACT_AND_ENVIRONMENT_REQUIRED")
    if captured and value.get("artifactRef") is not None:
        result["issues"].append("CAPTURE_MUST_NOT_USE_ARTIFACT_REFERENCE")
    contract = value.get("loaderContract")
    if not isinstance(contract, dict):
        contract = {}
    fields = contract.get("attributes")
    operations = contract.get("operations")
    identity = contract.get("identityAttribute")
    contract_valid = (
        contract.get("businessObject") == "learningCourses"
        and contract.get("environment") == value.get("environment")
        and nonblank(contract.get("evidenceRef"))
        and isinstance(fields, list) and bool(fields) and all(nonblank(x) for x in fields)
        and len(set(fields)) == len(fields)
        and isinstance(operations, list) and bool(operations) and all(nonblank(x) for x in operations)
        and identity in ("learningItemNumber", "learningItemId")
        and identity in fields
    )
    if not contract_valid:
        result["issues"].append("LOADER_CONTRACT_REQUIRED")
        fields, operations = [], []
        identity = "learningItemNumber"
    if association:
        if not contract_valid:
            return result
        return _validate_activities(value, result)
    combined = value.get("mode") == COMBINED
    if value.get("activityRows") and not combined:
        result["issues"].append("UNSUPPORTED_CHILD_ROWS")
    if combined and len(value["rows"]) != 1:
        result["issues"].append("ONE_COMBINED_PARENT_REQUIRED")
    seen = set()
    for index, row in enumerate(value["rows"]):
        report = {"index": index, "status": "BLOCKED", "issues": [], "warnings": []}
        result["rows"].append(report)
        if not isinstance(row, dict) or not nonblank(row.get("rowId")) or not isinstance(row.get("payload"), dict):
            report["issues"].append("ROW_ID_AND_PAYLOAD_REQUIRED")
            continue
        row_id, payload = row["rowId"], row["payload"]
        report["rowId"] = row_id
        if row_id in seen:
            result["issues"].append("DUPLICATE_ROW_ID")
        seen.add(row_id)
        action = payload.get("RestAction")
        report["issues"].extend(_description_issues(row, contract))
        report["issues"].extend(check_submitted_fields(row, contract))
        try:
            expanded.validate_groups(payload, row.get('baseline'))
            for key in (expanded.FIELDS - {'learningItemTitle', SHORT, LONG}) & payload.keys():
                text = expanded.scalar(key, payload[key])
                expanded.metadata(key, text, contract.get('restAttributes', {}).get(key, {}), payload.get('RestAction'))
        except (ValueError, TypeError, KeyError) as exc:
            report['issues'].append(str(exc))
        if action not in ("POST", "PATCH") or action not in operations:
            report["issues"].append("UNSUPPORTED_OPERATION")
        if set(payload) - set(fields):
            report["issues"].append("UNMAPPED_ATTRIBUTES")
        if action == "PATCH":
            if "learningItemTitle" in payload and not nonblank(payload["learningItemTitle"]):
                report["issues"].append("PATCH_TITLE_REQUIRED")
            if not nonblank(payload.get(identity)):
                report["issues"].append("PATCH_IDENTITY_REQUIRED")
            if not set(payload) - {identity, "RestAction", "effectiveOf"}:
                report["issues"].append("PATCH_CHANGE_REQUIRED")
            if "EffectiveStartDate" in payload or "EffectiveEndDate" in payload:
                report["issues"].append("BODY_EFFECTIVE_DATES_NOT_SUPPORTED")
            try:
                expected, label = effective_instruction(row.get("effectiveDateIntent"))
                actual = parse_effective_of(payload.get("effectiveOf"))
                if actual != parse_effective_of(expected):
                    report["issues"].append("DATE_INTENT_MISMATCH")
                report["effectiveDatePreview"] = label
            except ValueError:
                report["issues"].append("INVALID_EFFECTIVE_DATE_CONTRACT")
        elif action == "POST":
            if not nonblank(payload.get("learningItemTitle")):
                report["issues"].append("CREATE_TITLE_REQUIRED")
            if payload.get("learningItemStatus") != "ORA_DRAFT":
                report["issues"].append("EXPLICIT_DRAFT_REQUIRED")
            if "effectiveOf" in payload or row.get("effectiveDateIntent") is not None:
                report["issues"].append("CREATE_DATE_INTENT_NOT_COVERED")
            if "learningItemNumber" in payload and not nonblank(payload["learningItemNumber"]):
                report["issues"].append("OMIT_GENERATED_NUMBER")
            if payload.get("learningItemType", "ORA_COURSE") != "ORA_COURSE":
                report["issues"].append("COURSE_TYPE_REQUIRED")
            report["warnings"].append("REVIEW_RECOMMENDED_DISCOVERY_INFORMATION")
        if combined:
            if action != "POST" or {"learningItemNumber", "learningItemId", "effectiveOf"} & payload.keys():
                report["issues"].append("GENERATED_COURSE_CREATE_REQUIRED")
            if payload.get(IMPORT_KEY) != value.get("importKey") or IMPORT_KEY not in fields:
                report["issues"].append("COURSE_IMPORT_KEY_MISMATCH")
            for field, text in payload.items():
                if not isinstance(text, str) or any(c in text for c in "|\r\n\x00"):
                    report["issues"].append("EXACT_STRING_PAYLOAD_REQUIRED")
                if field in (IMPORT_KEY, "RestAction"):
                    continue
                attribute = contract.get("restAttributes", {}).get(field, {})
                if (attribute.get("creatable", attribute.get("updatable")) is not True
                        or attribute.get("allowChanges") not in ("always", "inCreate")):
                    report["issues"].append("PARENT_CREATE_MAPPING_REQUIRED")
        if "offeringDefaults" in row:
            report["issues"].extend(check_offering_defaults(row["offeringDefaults"]))
            report["warnings"].append("DISCLOSE_NEW_OFFERING_INHERITANCE_AND_EXISTING_OVERRIDES")
        if not report["issues"] and not result["issues"]:
            report["status"] = ELIGIBLE
    if not result["issues"] and all(row["status"] == ELIGIBLE for row in result["rows"]):
        result["status"] = ELIGIBLE
    return _validate_activities(value, result) if combined else result


def _validate_activities(value, result):
    """Explicit child-only or combined mode; root-only callers still reject children."""
    result["status"] = "BLOCKED"
    issues = result["issues"]
    combined = value.get("mode") == COMBINED
    if value["rows"] and not combined:
        issues.append("COMBINED_PARENT_CHILD_UNSUPPORTED")
    contract = value.get("loaderContract", {}).get("activityContract", {})
    expected = {"parentDiscriminator": ROOT, "discriminator": "activities",
                "parentKey": "learningItemNumber", "localKey": "activityNumber",
                "parentKeyRole": "PARENT", "localKeyRole": "LOCAL", "operations": ["POST"],
                "payloadFields": ["activityNumber"], "routingFields": ["learningItemNumber"]}
    parent_field = IMPORT_KEY if combined else "learningItemNumber"
    if combined:
        expected.update(routingFields=[IMPORT_KEY], importKey=IMPORT_KEY,
                        userKeyMappings={ROOT: IMPORT_KEY, "activities": IMPORT_KEY})
    fields = contract.get("attributes", []) if isinstance(contract, dict) else []
    if (not isinstance(contract, dict) or any(contract.get(k) != v for k, v in expected.items())
            or not isinstance(fields, list) or any(not nonblank(v) for v in fields)
            or len(fields) != len(set(fields))
            or not {parent_field, "activityNumber", "RestAction"} <= set(fields)):
        issues.append("ACTIVITY_MAPPING_REQUIRED")
    target = value.get("importKey" if combined else "courseNumber")
    rows = value.get("activityRows")
    if not nonblank(target) or not isinstance(rows, list) or not rows:
        issues.append("COURSE_AND_ACTIVITY_ROWS_REQUIRED")
        return result
    seen, ids = set(), {r.get("rowId") for r in value["rows"] if isinstance(r, dict)}
    for index, row in enumerate(rows):
        report = {"index": index, "status": "BLOCKED", "issues": [], "warnings": [], "component": "activities"}
        result["rows"].append(report)
        if not isinstance(row, dict) or not nonblank(row.get("rowId")) or not isinstance(row.get("payload"), dict):
            report["issues"].append("ROW_ID_AND_PAYLOAD_REQUIRED")
            continue
        report["rowId"] = row["rowId"]
        if row["rowId"] in ids:
            issues.append("DUPLICATE_ROW_ID")
        ids.add(row["rowId"])
        payload = row["payload"]
        if set(payload) != {parent_field, "activityNumber", "RestAction"}:
            report["issues"].append("UNSUPPORTED_ACTIVITY_FIELDS")
        if any(not nonblank(v) or v != v.strip() or any(ord(c) < 32 or c in "|;,=" for c in v)
               for v in payload.values()):
            report["issues"].append("EXACT_ACTIVITY_STRINGS_REQUIRED")
        if payload.get(parent_field) != target:
            report["issues"].append("ACTIVITY_PARENT_MISMATCH")
        if payload.get("RestAction") != "POST":
            report["issues"].append("UNSUPPORTED_ACTIVITY_OPERATION")
        number = payload.get("activityNumber")
        if isinstance(number, str):
            if number in seen:
                report["issues"].append("DUPLICATE_ACTIVITY_IDENTITY")
            seen.add(number)
        if not report["issues"]:
            report["status"] = ELIGIBLE
    if not issues and all(r["status"] == ELIGIBLE for r in result["rows"]):
        result["status"] = ELIGIBLE
    return result


def approval_matches(approved: object, proposed: object) -> bool:
    """Compare caller-supplied exact envelopes, not server freshness or authorization."""
    required = ("environment", "artifactDigest", "rows")
    return (isinstance(approved, dict) and isinstance(proposed, dict)
            and all(key in approved and key in proposed for key in required)
            and nonblank(approved["environment"]) and nonblank(approved["artifactDigest"])
            and isinstance(approved["rows"], list) and bool(approved["rows"])
            and approved == proposed)


def verification_summary(load_status: str, status_matches: bool = False,
                         date_boundaries_verified: bool = False,
                         copy_assignments_verified_absent: bool | None = None) -> dict:
    """Label supplied readback facts; does not fetch, poll, retry or infer dates."""
    success = load_status == "Succeeded" and status_matches is True
    if copy_assignments_verified_absent is not None:
        success = success and copy_assignments_verified_absent is True
    return {"outcome": "VERIFIED" if success else (
                "IN_PROGRESS" if load_status in ("Accepted", "In Progress") else "ISSUES"),
            "statusVerified": load_status == "Succeeded" and status_matches is True,
            "effectiveDateBoundariesVerified": load_status == "Succeeded" and date_boundaries_verified is True,
            "automaticRetry": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON rows and preapproval loader evidence")
    parser.add_argument("--artifact", type=Path, help="Exact final DAT/ZIP; required for preapproval validation")
    args = parser.parse_args()
    try:
        value = json.loads(args.input.read_text(encoding="utf-8-sig"))
        result = validate_artifact(value, args.artifact.read_bytes()) if args.artifact else validate_contract(value)
        if not args.artifact:
            result["status"] = "BLOCKED"
            result["issues"].append("FINAL_ARTIFACT_REQUIRED")
    except (OSError, ValueError):
        result = {"status": "BLOCKED", "issues": ["INVALID_INPUT_FILE"], "rows": [],
                  "authorizesExecution": False}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == ELIGIBLE else 1


if __name__ == "__main__":
    raise SystemExit(main())
