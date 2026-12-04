"""Resolve lookup DFF business labels from captured Fusion evidence, offline.

Like the Expenditure Categories resolver, this validates metadata before values.
This task uses deployed lookup REST metadata, not category FSM Attribute columns.
No authentication, transport, submission, deployment or approval is implemented.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

PARENT = "PJF_COST_BASE_TYPE"
BASE = "/fscmRestApi/resources/11.13.18.05"
DESCRIBE = BASE + "/standardLookups/describe"
COLLECTION = BASE + "/standardLookups/" + PARENT + "/child/lookupCodes/"
CHAR_BOUNDS = "https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/validation-type-options-for-value-sets.html"
SECURITY = "https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/overview-of-value-sets.html"
CONSTRAINTS = ("ValueSubtype", "UppercaseOnlyFlag", "ZeroFillFlag", "SecurityEnabledFlag",
               "Precision", "Scale", "MinimumValue", "MaximumValue", "MinimumValueNumber",
               "MaximumValueNumber", "MinimumValueDate", "MaximumValueDate",
               "MinimumValueTimestamp", "MaximumValueTimestamp")


class DffError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def stop(code, message):
    raise DffError(code, message)


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                stop("invalid_evidence", "Duplicate JSON property")
            result[key] = value
        return result

    def nonfinite(_):
        stop("invalid_evidence", "Non-finite JSON value")

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=nonfinite)


def instant(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError()
        return parsed
    except (ValueError, AttributeError, TypeError):
        stop("invalid_evidence", "Evidence requires an aware ISO datetime")


def origin(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.path not in ("", "/") or parsed.query or parsed.fragment):
        stop("wrong_target", "Require the configured HTTPS Fusion origin")
    return parsed.hostname.lower(), parsed.port or 443


def item_path(href, target, prefix):
    parsed = urlsplit(href)
    if parsed.scheme and origin(parsed.scheme + "://" + parsed.netloc) != origin(target):
        stop("wrong_target", "Returned item link belongs to another target")
    if parsed.netloc and not parsed.scheme or parsed.query or parsed.fragment:
        stop("invalid_identity", "Require an exact item link without query or fragment")
    suffix = parsed.path.removeprefix(prefix)
    if (not parsed.path.startswith(prefix) or not suffix or "/" in unquote(suffix)
            or unquote(suffix) in (".", "..") or "\\" in unquote(suffix)
            or any(ord(c) < 32 for c in unquote(suffix))):
        stop("invalid_identity", "Returned link must identify one exact child item")
    return parsed.path


def bound(evidence, request, expected_endpoint=None):
    """Check captured response bytes and receipt; does not certify external truth."""
    if not isinstance(evidence, dict):
        stop("missing_evidence", "Require captured response text and its owning read receipt")
    receipt, raw = evidence.get("receipt", {}), evidence.get("response")
    if not isinstance(receipt, dict):
        stop("invalid_evidence", "Read receipt must be an object")
    if (receipt.get("environment") != request["environment"]
            or receipt.get("target") != request["target"] or receipt.get("http_status") != 200
            or receipt.get("method") != "GET" or not receipt.get("source_ref")):
        stop("invalid_evidence", "Require same-target successful GET evidence with a safe source reference")
    when = instant(receipt.get("captured_at"))
    if not instant(request["not_before"]) <= when <= datetime.now(timezone.utc):
        stop("stale_evidence", "Evidence is stale or future-dated; refresh through the owning capability")
    if expected_endpoint is not None and receipt.get("endpoint") != expected_endpoint:
        stop("invalid_evidence", "Evidence endpoint does not match this lookup contract")
    if not isinstance(raw, str) or hashlib.sha256(raw.encode()).hexdigest() != receipt.get("sha256"):
        stop("hash_mismatch", "Response text differs from the read receipt")
    try:
        value = strict_json(raw)
    except ValueError:
        stop("invalid_evidence", "Unreadable captured JSON")
    if not isinstance(value, dict):
        stop("invalid_evidence", "Captured response must be a JSON object")
    return value, receipt["source_ref"]


def one(response):
    items = response.get("items")
    if (response.get("hasMore") is not False or not isinstance(items, list) or len(items) != 1
            or not isinstance(items[0], dict) or type(response.get("offset")) is not int
            or response["offset"] != 0 or type(response.get("count")) is not int
            or response["count"] != len(items)):
        stop("ambiguous_reference", "Require exactly one item and complete collection evidence")
    return items[0]


def validate_text(value, definition, segment, source):
    """Conservative released profile: FORMAT/VARCHAR2/TEXT; unknown rules block."""
    missing = [key for key in CONSTRAINTS if key not in definition]
    if missing:
        stop("constraints_unknown", "Missing value-set rule metadata: " + ", ".join(missing))
    if (definition.get("ValidationType") != "FORMAT" or definition.get("ValueDataType") != "VARCHAR2"
            or definition["ValueSubtype"] != "TEXT"):
        stop("unsupported_value_set", "Only verified FORMAT character TEXT values are released")
    maximum = definition.get("MaximumLength")
    metadata_max = segment.get("properties", {}).get("FND_ACFF_MaximumLength")
    try:
        native_max = int(segment["maxLength"])
        segment_max = int(metadata_max)
    except (ValueError, TypeError, KeyError):
        stop("constraints_unknown", "Require native and deployed segment length metadata")
    if type(maximum) is not int or maximum < 1 or segment_max != maximum or native_max < maximum:
        stop("metadata_mismatch", "Value-set and deployed segment lengths disagree")
    if not isinstance(value, str) or not value:
        stop("invalid_value", "Require nonempty text; explicit clear needs a separate verified contract")
    if len(value) > maximum:
        stop("invalid_value", "Value exceeds the verified maximum length; do not truncate")
    if definition["UppercaseOnlyFlag"] not in ("Y", "N"):
        stop("constraints_unknown", "Uppercase rule is unknown")
    if definition["UppercaseOnlyFlag"] == "Y" and value != value.upper():
        stop("invalid_value", "Value violates the verified uppercase rule")
    if definition["ZeroFillFlag"] != "N" or definition["SecurityEnabledFlag"] not in (None, "", "N"):
        stop("constraints_unknown", "Configured zero-fill or security rule needs a separate validation contract")
    bounds = ("Precision", "Scale", "MinimumValueNumber", "MaximumValueNumber", "MinimumValueDate",
              "MaximumValueDate", "MinimumValueTimestamp", "MaximumValueTimestamp")
    if any(definition[key] not in (None, "") for key in bounds):
        stop("constraints_unknown", "Configured typed bound requires a separate validation contract")
    if definition["ValueSetCode"].endswith("_VALIDATE_CHAR_MINMAX") and any(
            definition[key] not in (None, "") for key in ("MinimumValue", "MaximumValue")):
        stop("constraints_unknown", "Opted-in character bound requires authoritative comparison semantics")
    return {"maximum_length": maximum, "value_set_authority": source,
            "character_bound_applicability_authority": CHAR_BOUNDS,
            "format_security_applicability_authority": SECURITY}


def prepare_values(request, evidence):
    if not isinstance(request, dict) or not isinstance(evidence, dict):
        stop("invalid_input", "Request and evidence must be objects")
    fields = request.get("fields", {})
    if not isinstance(fields, dict):
        stop("invalid_input", "DFF fields must map business labels to values")
    if not fields:
        return {"status": "not_applicable", "payload": {}, "mappings": [], "submitted": False}
    if set(request) - {"environment", "target", "not_before", "code", "fields"}:
        stop("unsupported_input", "Context changes, defaults and other DFF options are not released")
    if not all(isinstance(request.get(k), str) and request[k] for k in ("environment", "target", "not_before", "code")):
        stop("invalid_input", "Require explicit target, freshness boundary and exact existing code")
    origin(request["target"])
    if request["code"] in ("OTHER", "INDIRECT COST"):
        stop("protected_code", "Protected seeded lookup codes cannot be changed")
    prefix = COLLECTION + quote(request["code"], safe="") + "/child/lookupsDFF"
    raw, schema_ref = bound(evidence.get("metadata"), request, DESCRIBE)
    try:
        schema = raw["Resources"]["standardLookups"]["children"]["lookupCodes"]["children"]["lookupsDFF"]
        attributes = schema["attributes"]
    except (KeyError, TypeError):
        stop("metadata_unknown", "Require deployed standard lookup DFF metadata")
    if not isinstance(attributes, list) or any(not isinstance(a, dict) or not isinstance(a.get("properties", {}), dict) for a in attributes):
        stop("metadata_unknown", "Require a complete deployed attribute list")
    if not any(a.get("method") == "PATCH" and a.get("name") == "update" for a in schema.get("item", {}).get("actions", [])):
        stop("unsupported_operation", "Deployed DFF metadata does not expose item PATCH")
    current, current_ref = bound(evidence.get("current"), request, prefix)
    row = one(current)
    if row.get("LookupType") != PARENT or row.get("LookupCode") != request["code"]:
        stop("invalid_identity", "DFF child identity differs from the selected parent/code")
    links = {item_path(link.get("href", ""), request["target"], prefix + "/")
             for link in row.get("links", []) if link.get("rel") in ("self", "canonical")}
    if len(links) != 1:
        stop("ambiguous_reference", "Require one returned canonical DFF item identity")
    payload, mappings, resolved_segments = {}, [], set()
    bindings = {"metadata": evidence["metadata"]["receipt"], "current": evidence["current"]["receipt"], "value_sets": {}}
    for label, value in fields.items():
        matches = [a for a in attributes if label in (a.get("title"), a.get("properties", {}).get("FND_ACFF_SegmentName"))]
        if not isinstance(label, str) or not label.strip() or len(matches) != 1:
            stop("unresolved_reference", "Business label must match exactly one deployed DFF segment")
        segment = matches[0]
        props, native = segment.get("properties", {}), segment.get("name")
        if (props.get("FND_ACFF_IsGlobal") != "true" or segment.get("updatable") is not True
                or props.get("FND_ACFF_IsReadOnly") == "true" or segment.get("type") != "string"
                or segment.get("allowChanges") == "never"
                or not props.get("FND_ACFF_ColumnName") or native not in row):
            stop("unsupported_segment", "Require a writable global text segment represented in current state")
        if native in resolved_segments:
            stop("duplicate_segment", "Different business labels resolve to the same native segment")
        resolved_segments.add(native)
        info = props.get("FND_ACFF_ValueSetInfo", "").rsplit("#", 1)
        if len(info) != 2 or not info[0] or info[1] != "FORMAT_ONLY":
            stop("unsupported_value_set", "Resolve the exact deployed FORMAT_ONLY value set")
        value_capture = evidence.get("value_sets", {}).get(info[0])
        value_set, value_ref = bound(value_capture, request, BASE + "/valueSets")
        if value_capture["receipt"].get("query") != {"q": "ValueSetCode='" + info[0] + "'"}:
            stop("invalid_evidence", "Value-set receipt must bind the exact deployed ValueSetCode query")
        definition = one(value_set)
        if definition.get("ValueSetCode") != info[0]:
            stop("unresolved_reference", "Value-set definition does not match the deployed segment")
        checks = validate_text(value, definition, segment, value_ref)
        bindings["value_sets"][info[0]] = evidence["value_sets"][info[0]]["receipt"]
        if row[native] != value:
            payload[native] = value
        mappings.append({"business_field": label, "requested_input": value, "native_property": native,
                         "storage_column": props["FND_ACFF_ColumnName"], "native_value": value,
                         "current_native_value": row[native], "changed": row[native] != value,
                         "matched_reference": info[0], "metadata_authority": schema_ref,
                         "constraints": checks, "default_provenance": "explicit business input; no default"})
    return {"status": "prepared_local_only" if payload else "no_change_local_only", "environment": request["environment"],
            "target": request["target"], "code": request["code"], "evidence_bindings": bindings,
            "method": "PATCH" if payload else None, "endpoint": links.pop() if payload else None,
            "payload": payload, "mappings": mappings, "current_authority": current_ref,
            "preserved_omitted_values": {k: v for k, v in row.items() if k not in resolved_segments and k != "links"},
            "execution_authorized": False,
            "submitted": False, "pending": ["fresh exact-code read and drift check", "owning capability preview and approval",
                                              "single mutation", "independent DFF GET and omitted-value verification"] if payload else []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON object with request and captured evidence")
    args = parser.parse_args()
    try:
        data = strict_json(args.input.read_text())
        print(json.dumps(prepare_values(data["request"], data.get("evidence", {})), indent=2))
        return 0
    except (DffError, KeyError, ValueError, OSError) as error:
        print(json.dumps({"status": "blocked", "code": getattr(error, "code", "invalid_input"), "message": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
