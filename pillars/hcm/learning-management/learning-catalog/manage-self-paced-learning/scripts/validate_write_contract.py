#!/usr/bin/env python3
"""Read-only Self-Paced parent write checks; never approves or submits a load."""
import argparse
import csv
from datetime import date, datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
import sys

CATALOG_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
if str(CATALOG_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CATALOG_SCRIPTS))
import self_paced_create_linkage as linkage

ROOT = "learningSelfPacedItems"
LONG = "learningItemLongDescription"
SHORT = "learningItemShortDescription"
PLAIN = "learningItemDescription"
DESCRIPTIONS = {LONG, SHORT, PLAIN}
ELIGIBLE = "ELIGIBLE_FOR_FURTHER_VALIDATION"
CURRENT = "Effective on Fusion's current date when processed"
CREATE_REQUIRED = {"learningItemNumber", "learningItemTitle", "learningItemType", "learningItemVisibility", "learningItemStatus"}


def create_business_required(generated_number=False):
    return CREATE_REQUIRED - ({"learningItemNumber"} if generated_number else set())


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def calendar_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use current or an unambiguous YYYY-MM-DD calendar date")
    date.fromisoformat(value)
    return value


def effective_instruction(intent=None):
    if intent is None or intent == "current":
        return "RangeMode=UPDATE", CURRENT
    return "RangeMode=UPDATE;RangeStartDate=" + calendar_date(intent), "Effective on " + intent


def parse_effective_of(value):
    if not nonblank(value):
        raise ValueError("Parent PATCH requires effectiveOf")
    parts = {}
    for clause in value.split(";"):
        pair = clause.split("=")
        if len(pair) != 2 or not all(x.strip() for x in pair):
            raise ValueError("Malformed effectiveOf")
        key, val = (x.strip() for x in pair)
        if key in parts:
            raise ValueError("Duplicate effectiveOf parameter")
        parts[key] = val
    if set(parts) - {"RangeMode", "RangeStartDate"} or parts.get("RangeMode") != "UPDATE":
        raise ValueError("Only UPDATE and optional RangeStartDate are supported")
    if "RangeStartDate" in parts:
        calendar_date(parts["RangeStartDate"])
    return parts


def description_values(intent, remap=None):
    """Preserve exact text; explicit plain-field remapping needs attributed consent."""
    if not isinstance(intent, dict) or set(intent) - {"description", LONG, SHORT, PLAIN}:
        raise ValueError("Unknown description intent field")
    if any(not nonblank(v) for v in intent.values()):
        raise ValueError("Description clearing and non-string values are not supported")
    candidates = [intent[k] for k in ("description", LONG) if k in intent]
    if PLAIN in intent:
        if (not isinstance(remap, dict) or remap.get("value") != intent[PLAIN]
                or not nonblank(remap.get("evidenceRef"))):
            raise ValueError("Explain derived plain description and obtain exact-text remapping agreement")
        candidates.append(intent[PLAIN])
    elif remap is not None:
        raise ValueError("Remapping agreement has no explicit plain-description input")
    if candidates and any(v != candidates[0] for v in candidates):
        raise ValueError("Conflicting generic, plain or long-description inputs")
    result = {LONG: candidates[0]} if candidates else {}
    if SHORT in intent:
        result[SHORT] = intent[SHORT]
    return result


def artifact_rows(content):
    """Inspect bytes without extracting files. Shared loader owns full child validation."""
    streams = [content]
    if zipfile.is_zipfile(io.BytesIO(content)):
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            if (not members or any(not x.filename.lower().endswith(".dat") for x in members)
                    or len({x.filename.casefold() for x in members}) != len(members)):
                raise ValueError("Require unique DAT-only ZIP members")
            streams = [archive.read(x) for x in members]
    roots = []
    previous_limit = csv.field_size_limit()
    try:
        csv.field_size_limit(max(previous_limit, max(map(len, streams))))
        for stream in streams:
            headers = {}
            for row in csv.reader(io.StringIO(stream.decode("utf-8-sig")), delimiter="|", strict=True):
                if not row or not any(row):
                    continue
                if len(row) < 3:
                    raise ValueError("Malformed DAT row")
                directive, section = row[:2]
                if directive == "METADATA":
                    columns = row[2:]
                    if section in headers or any(not nonblank(c) for c in columns) or len(set(columns)) != len(columns):
                        raise ValueError("Duplicate/empty section or column")
                    if PLAIN in columns or (section != ROOT and set(columns) & {LONG, SHORT}):
                        raise ValueError("Plain description is derived; item descriptions belong only on the parent")
                    headers[section] = columns
                elif directive == "MERGE":
                    if section not in headers or len(row[2:]) != len(headers[section]):
                        raise ValueError("DAT row does not match metadata")
                    if section == ROOT:
                        roots.append(dict(zip(headers[section], row[2:])))
                else:
                    raise ValueError("This checker covers MERGE POST/PATCH, not DELETE or SET directives")
    finally:
        csv.field_size_limit(previous_limit)
    if not roots:
        raise ValueError("No parent rows found")
    return roots


def current_contract(contract, environment, now):
    """Structural/freshness checks, not authentication of caller-supplied metadata."""
    if not isinstance(contract, dict):
        return False
    try:
        checked = datetime.fromisoformat(contract["checkedAt"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(contract["expiresAt"].replace("Z", "+00:00"))
        attrs, operations = contract["attributes"], contract["operations"]
        rest = contract["restAttributes"]
        return (contract["environment"] == environment and contract["businessObject"] == ROOT
                and nonblank(contract["evidenceRef"]) and checked <= now < expires
                and isinstance(attrs, list) and bool(attrs) and all(nonblank(a) for a in attrs)
                and len(set(attrs)) == len(attrs) and isinstance(operations, list)
                and bool(operations) and all(a in ("POST", "PATCH") for a in operations)
                and isinstance(rest, dict) and all(isinstance(v, dict) for v in rest.values()))
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def writable_text(metadata, action, text):
    flag = metadata.get("creatable", metadata.get("updatable")) if action == "POST" else metadata.get("updatable")
    allowed = ("always", "inCreate") if action == "POST" else ("always",)
    if metadata.get("type") != "string" or flag is not True or metadata.get("allowChanges") not in allowed:
        return False
    # Apply declared REST/loader limits; do not invent a CLOB limit if absent.
    for key in ("maxLength", "precision", "loaderLength"):
        if key in metadata:
            limit = metadata[key]
            if type(limit) is not int or limit <= 0 or len(text) > limit:
                return False
    return True


def generated_contract(contract):
    registered = contract.get('registration_contract', {})
    return (linkage.generated_contract(registered)
            and registered.get('create_linkage', {}).get('mode') == linkage.GENERATED_MODE)


def create_required_fields(contract):
    """Consume complete root loader details; ORA_Y is not a user-input rule."""
    details = contract.get("loaderAttributeDetails")
    if not isinstance(details, list) or not details:
        raise ValueError("CREATE_LOADER_ATTRIBUTE_DETAILS_REQUIRED")
    names, required = set(), set(CREATE_REQUIRED)
    if generated_contract(contract):
        required.remove('learningItemNumber')
    for detail in details:
        if not isinstance(detail, dict) or not nonblank(detail.get("AttributeName")):
            raise ValueError("INVALID_CREATE_LOADER_ATTRIBUTE_DETAILS")
        name = detail["AttributeName"]
        if name in names:
            raise ValueError("DUPLICATE_CREATE_LOADER_ATTRIBUTE:" + name)
        names.add(name)
        code, label = detail.get("MandatoryStatusCode"), detail.get("MandatoryStatus")
        if (code is not None and not nonblank(code)) or (label is not None and not nonblank(label)):
            raise ValueError("INVALID_CREATE_REQUIRED_STATUS:" + name)
        if code is None and label is None:
            raise ValueError("CREATE_REQUIRED_STATUS_MISSING:" + name)
        by_code = code is not None and code.strip() == "ORA_W"
        by_label = label is not None and label.strip().casefold() == "for new records"
        if code is not None and label is not None and by_code != by_label:
            raise ValueError("CONFLICTING_CREATE_REQUIRED_STATUS:" + name)
        if by_code or by_label:
            required.add(name)
    if set(contract["attributes"]) - names:
        raise ValueError("INCOMPLETE_CREATE_LOADER_ATTRIBUTE_DETAILS")
    if required - set(contract["attributes"]):
        raise ValueError("CREATE_REQUIRED_ATTRIBUTES_UNMAPPED:" + ",".join(sorted(required - set(contract["attributes"]))))
    return required


def validate_type_resolution(row, contract, environment, now):
    """Validate attributed lookup observations, not their authenticity or access."""
    resolution = row.get("learningItemTypeResolution")
    intent = row.get("learningItemTypeIntent")
    if not nonblank(intent) or not isinstance(resolution, dict):
        return ["PARENT_TYPE_RESOLUTION_REQUIRED:learningItemType"]
    try:
        checked = datetime.fromisoformat(resolution["checkedAt"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(resolution["expiresAt"].replace("Z", "+00:00"))
        if not (checked <= now < expires and (expires - checked).total_seconds() <= 900):
            raise ValueError("stale lookup")
        if (resolution["environment"] != environment or resolution["businessObject"] != ROOT
                or resolution["rowId"] != row["rowId"]
                or resolution["learningItemNumber"] != row["payload"].get("learningItemNumber")
                or not nonblank(resolution["evidenceRef"])):
            raise ValueError("wrong binding")
        lookup_type = contract["restAttributes"]["learningItemType"]["lookupType"]
        if not nonblank(lookup_type) or resolution["lookupType"] != lookup_type:
            raise ValueError("wrong parent lookup")
        matches = resolution["matches"]
        if not isinstance(matches, list) or len(matches) != 1 or not isinstance(matches[0], dict):
            raise ValueError("unresolved lookup")
        match = matches[0]
        if (not nonblank(resolution["code"]) or resolution["code"] != match["LookupCode"]
                or not nonblank(match["Meaning"]) or match["EnabledFlag"] != "Y"
                or not isinstance(intent, str)
                or ' '.join(intent.split()).casefold() not in
                   (' '.join(match["LookupCode"].split()).casefold(), ' '.join(match["Meaning"].split()).casefold())):
            raise ValueError("invalid lookup match")
        if resolution.get('source') == 'self_paced_references.v1' and resolution.get('context') != "(learningItemCategory=='ORA_SELF_PACED')":
            raise ValueError('wrong learning category')
        valid_on = calendar_date(resolution["validOn"])
        if abs((date.fromisoformat(valid_on) - checked.date()).days) > 1:
            raise ValueError("lookup effective date is not current for its observation")
        start, end = match["StartDateActive"], match["EndDateActive"]
        if ((start is not None and calendar_date(start) > valid_on)
                or (end is not None and calendar_date(end) < valid_on)):
            raise ValueError("lookup not effective")
    except (KeyError, TypeError, ValueError, AttributeError):
        return ["PARENT_TYPE_EVIDENCE_UNVERIFIED:learningItemType"]
    if row["payload"].get("learningItemType") != resolution["code"]:
        return ["PARENT_TYPE_RESOLUTION_MISMATCH:learningItemType"]
    return []


def validate_contract(value, content, now=None):
    result = {"status": "BLOCKED", "issues": [], "rows": [], "authorizesExecution": False,
              "artifactSha256": hashlib.sha256(content).hexdigest()}
    now = now or datetime.now(timezone.utc)
    if not isinstance(value, dict) or not isinstance(value.get("rows"), list) or not value["rows"]:
        result["issues"].append("NONEMPTY_ROWS_REQUIRED")
        return result
    if not nonblank(value.get("environment")) or value.get("artifactSha256") != result["artifactSha256"]:
        result["issues"].append("ENVIRONMENT_OR_ARTIFACT_DIGEST_MISMATCH")
    contract = value.get("loaderContract")
    if not current_contract(contract, value.get("environment"), now):
        result["issues"].append("CURRENT_ATTRIBUTED_LOADER_AND_REST_CONTRACT_REQUIRED")
        contract = {"attributes": [], "operations": [], "restAttributes": {}}
    try:
        actual = artifact_rows(content)
    except (ValueError, UnicodeError, csv.Error, zipfile.BadZipFile, RuntimeError, OSError):
        actual = []
        result["issues"].append("INVALID_ARTIFACT")
    unmatched = list(actual)
    required, create_metadata_issue = set(CREATE_REQUIRED), None
    if any(r.get("RestAction") == "POST" for r in actual) or any(
            isinstance(r, dict) and isinstance(r.get("payload"), dict)
            and r["payload"].get("RestAction") == "POST" for r in value["rows"]):
        try:
            required = create_required_fields(contract)
        except ValueError as exc:
            create_metadata_issue = str(exc)
        for index, actual_row in enumerate(actual):
            if actual_row.get("RestAction") == "POST":
                for field in sorted(required):
                    if not nonblank(actual_row.get(field)):
                        result["issues"].append(f"ARTIFACT_CREATE_REQUIRED:{index}:{field}")
    row_ids, identities = set(), set()
    for index, row in enumerate(value["rows"]):
        report = {"index": index, "status": "BLOCKED", "issues": [], "warnings": []}
        result["rows"].append(report)
        if not isinstance(row, dict) or not nonblank(row.get("rowId")) or not isinstance(row.get("payload"), dict):
            report["issues"].append("ROW_ID_AND_PAYLOAD_REQUIRED")
            continue
        report["rowId"] = row["rowId"]
        if row["rowId"] in row_ids:
            report["issues"].append("DUPLICATE_ROW_ID")
        row_ids.add(row["rowId"])
        payload = row["payload"]
        identity = row.get("identity")
        if (not isinstance(identity, dict) or len(identity) != 1
                or not set(identity) <= ({'SelfPacedImportKey'} if generated_contract(contract) and payload.get('RestAction') == 'POST'
                                         else {"learningItemNumber", "learningItemId"})
                or any(not nonblank(v) for v in identity.values())):
            report["issues"].append("EXACT_IDENTITY_REQUIRED")
        else:
            key = tuple(identity.items())
            if key in identities:
                report["issues"].append("DUPLICATE_IDENTITY")
            identities.add(key)
            if any(payload.get(k) != v for k, v in identity.items()):
                report["issues"].append("IDENTITY_MISMATCH")
        if any(not isinstance(v, str) for v in payload.values()):
            report["issues"].append("PAYLOAD_VALUES_MUST_BE_STRINGS")
        action = payload.get("RestAction")
        if action not in ("POST", "PATCH") or action not in contract["operations"]:
            report["issues"].append("UNSUPPORTED_OPERATION")
        if set(payload) - set(contract["attributes"]):
            report["issues"].append("UNMAPPED_ATTRIBUTES")
        try:
            expected = description_values(row.get("descriptionIntent", {}), row.get("plainDescriptionRemap"))
            supplied = {k: payload[k] for k in DESCRIPTIONS if k in payload}
            if supplied != expected:
                report["issues"].append("DESCRIPTION_MAPPING_MISMATCH")
            for field, text in expected.items():
                if not writable_text(contract["restAttributes"].get(field, {}), action, text):
                    report["issues"].append("DESCRIPTION_CAPABILITY_OR_LENGTH_UNVERIFIED:" + field)
        except ValueError as exc:
            report["issues"].append(str(exc))
        if action == "PATCH":
            try:
                expected, label = effective_instruction(row.get("effectiveDateIntent"))
                if parse_effective_of(payload.get("effectiveOf")) != parse_effective_of(expected):
                    report["issues"].append("DATE_INTENT_MISMATCH")
                report["effectiveDatePreview"] = label
                if row.get("effectiveDateIntent") not in (None, "current"):
                    report["warnings"].append("EXPLICIT_DATE_NOT_LIVE_CERTIFIED_FOR_SELF_PACED")
            except ValueError:
                report["issues"].append("INVALID_EFFECTIVE_DATE_CONTRACT")
            if set(payload) & {"EffectiveStartDate", "EffectiveEndDate", "effectiveStartDate", "effectiveEndDate"}:
                report["issues"].append("BODY_EFFECTIVE_DATES_NOT_SUPPORTED")
            if not set(payload) - {"learningItemNumber", "learningItemId", "effectiveOf", "RestAction"}:
                report["issues"].append("PATCH_CHANGE_REQUIRED")
        elif action == "POST":
            if payload.get("learningItemStatus") not in ("ORA_DRAFT", "ORA_ACTIVE"):
                report["issues"].append("EXPLICIT_CREATE_STATUS_REQUIRED")
            if create_metadata_issue:
                report["issues"].append(create_metadata_issue)
            for field in sorted(required):
                if not nonblank(payload.get(field)):
                    report["issues"].append("CREATE_REQUIRED:" + field)
            report["issues"].extend(validate_type_resolution(row, contract, value.get("environment"), now))
            if isinstance(identity, dict) and len(identity) == 1:
                candidates = [r for r in actual if all(r.get(k) == v for k, v in identity.items())]
                if len(candidates) == 1:
                    for field in sorted(required):
                        if candidates[0].get(field) != payload.get(field):
                            report["issues"].append("ARTIFACT_CREATE_FIELD_MISMATCH:" + field)
            if "effectiveOf" in payload or row.get("effectiveDateIntent") is not None:
                report["issues"].append("POST_DATE_INSTRUCTION_NOT_SUPPORTED")
            if generated_contract(contract) and 'learningItemNumber' in payload:
                report['issues'].append('GENERATED_NUMBER_MUST_BE_ABSENT')
            elif not generated_contract(contract) and not nonblank(payload.get("learningItemNumber")):
                report["issues"].append("CREATE_NUMBER_REQUIRED")
            if DESCRIPTIONS & set(payload):
                report["warnings"].append("DESCRIPTION_CREATE_NOT_LIVE_CERTIFIED")
        if payload in unmatched:
            unmatched.remove(payload)
        else:
            report["issues"].append("EXACT_ARTIFACT_ROW_MISMATCH")
    if unmatched or len(actual) != len(value["rows"]):
        result["issues"].append("UNEXPECTED_OR_MISSING_PARENT_ROWS")
    for report in result["rows"]:
        if not report["issues"] and not result["issues"]:
            report["status"] = ELIGIBLE
    if all(r["status"] == ELIGIBLE for r in result["rows"]):
        result["status"] = ELIGIBLE
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--artifact", required=True, type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.input.read_text(encoding="utf-8-sig"))
        result = validate_contract(value, args.artifact.read_bytes())
    except (OSError, ValueError):
        result = {"status": "BLOCKED", "issues": ["INVALID_INPUT_OR_ARTIFACT"], "rows": [],
                  "authorizesExecution": False}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == ELIGIBLE else 1


if __name__ == "__main__":
    raise SystemExit(main())
