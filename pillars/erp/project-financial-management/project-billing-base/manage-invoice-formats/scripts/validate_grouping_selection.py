"""Validate Invoice Formats references from product seed data or scoped Fusion evidence."""

import json
import sys
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit


TASK_CODE = "PJB_MANAGE_INVOICE_FORMATS"
FORMAT_TYPES = {"EVENTS", "INVOICES", "LABOR", "NON LABOR"}
RECEIVER_COLUMNS = {"IC RECEIVER PROJECT NUMBER", "IC RECEIVER PROJECT NAME"}
MAX_EVIDENCE_AGE = timedelta(hours=24)
SEED_CATALOG = Path(__file__).resolve().parents[1] / "references" / "invoice-format-seed-catalog.json"


class ReferenceError(ValueError):
    def __init__(self, message, code="REFERENCE_UNAVAILABLE"):
        super().__init__(message)
        self.code = code


def exact_match(rows, name, field, source):
    if not isinstance(name, str) or not name.strip():
        raise ReferenceError(f"{field} requires an exact name.", "INPUT_INVALID")
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip()
        for row in rows
    ):
        raise ReferenceError(f"{field} evidence is malformed.")
    matches = [row for row in rows if row["name"] == name]
    if len(matches) > 1:
        raise ReferenceError(f"{field} has multiple exact matches.", "REFERENCE_AMBIGUOUS")
    if not matches:
        raise ReferenceError(f"{field} has no exact match in the {source}.")
    return matches[0]


def observation(evidence, expected, source, now):
    if any(evidence.get(key) != value for key, value in expected.items()):
        raise ReferenceError(f"{source} evidence does not match the requested project, target, or exact lookup scope.")
    refs = evidence.get("observation_refs")
    observed_at = evidence.get("observed_at")
    try:
        observed = datetime.fromisoformat(observed_at)
    except (TypeError, ValueError) as error:
        raise ReferenceError(f"{source} evidence requires an offset-aware observation time.") from error
    if (observed.utcoffset() is None or not isinstance(refs, list) or not refs
            or any(not isinstance(ref, str) or not ref.strip() for ref in refs)):
        raise ReferenceError(f"{source} evidence requires an offset-aware time and observation references.")
    if not now - MAX_EVIDENCE_AGE <= observed <= now:
        raise ReferenceError(f"{source} observation must be within the past 24 hours and cannot be in the future.")
    return {"observed_at": observed_at, "observation_refs": refs}


def current_reference(evidence, expected, source, now):
    provenance = observation(evidence, expected, source, now)
    if any(evidence.get(key) is not True for key in ("groups_complete", "columns_complete")):
        raise ReferenceError(f"Both scoped lists from the {source} must be complete.")
    group = exact_match(evidence["groups"], expected["selected_group"], "Grouping Option", source)
    return group, evidence["columns"], provenance


def selector_reference(selector, expected, now):
    group, columns, provenance = current_reference(selector, expected, "captured selector", now)
    if selector.get("draft_discarded") is not True:
        raise ReferenceError("The temporary selector draft must be discarded.")
    language = selector["ui_language"]
    if not isinstance(language, str) or not language.strip():
        raise ReferenceError("The selector language is missing.")
    english = language.lower().split("-")[0] == "en"
    return group, columns, english, {"source": "assisted_grouping_selector", **provenance}


def seed_reference(expected):
    try:
        raw = SEED_CATALOG.read_bytes()
        catalog = json.loads(raw)
    except (OSError, ValueError) as error:
        raise ReferenceError("The local invoice format seed catalog could not be read.") from error
    if catalog["schemaVersion"] != 1 or catalog["taskCode"] != TASK_CODE:
        raise ReferenceError("The local seed catalog schema or task does not match.")
    format_rows = [
        {"name": row["lookupCode"], **row}
        for row in catalog["formatTypes"] if row["enabledFlag"] == "Y"
    ]
    format_row = exact_match(format_rows, expected["format_type"], "Format Type", "local seed catalog")
    row = exact_match(format_row["groupingOptions"], expected["selected_group"], "Grouping Option",
                      "local seed catalog")
    group = {"name": row["name"], "group_type": row["groupTypeCode"], "seed_row_key": row["seedRowKey"]}
    columns = [
        {"name": column["name"], "code": column["columnCode"]} for column in row["groupingColumns"]
    ]
    return group, columns, False, {
        "source": "product_seed_catalog",
        "catalog": {
            "file": f"references/{SEED_CATALOG.name}",
            "release": catalog["release"],
            "ade_label": catalog["adeLabel"],
            "sha256": sha256(raw).hexdigest(),
        },
    }


def validate(payload):
    now = datetime.now(timezone.utc)
    header, details = payload["header"], payload["details"]
    project_id, origin = payload["project_id"], payload["target_origin"]
    parsed_origin = urlsplit(origin)
    if (not isinstance(project_id, str) or not project_id.strip()
            or parsed_origin.scheme != "https" or not parsed_origin.hostname
            or parsed_origin.username is not None or parsed_origin.password is not None
            or parsed_origin.path or parsed_origin.query or parsed_origin.fragment):
        raise ReferenceError("An initialized project and exact HTTPS origin are required.", "INPUT_INVALID")
    expected = {
        "project_id": project_id,
        "target_origin": origin,
        "task_code": TASK_CODE,
        "format_type": header["InvoiceFormatType"],
        "customer_invoice_flag": header["CustomerInvoiceFlag"],
        "internal_invoice_flag": header["InternalInvoiceFlag"],
        "selected_group": header["InvoiceGroupName"],
    }
    format_type = expected["format_type"]
    customer, internal = expected["customer_invoice_flag"], expected["internal_invoice_flag"]
    if format_type not in FORMAT_TYPES or customer not in {"Y", "N"} or internal not in {"Y", "N"} or customer == internal == "N":
        raise ReferenceError("The format type and invoice flags are invalid.", "INPUT_INVALID")
    if not isinstance(details, list) or not details:
        raise ReferenceError("At least one format detail is required.", "INPUT_INVALID")
    current = []
    if "approved_read" in payload:
        group, columns, provenance = current_reference(
            payload["approved_read"], expected, "approved export/read", now
        )
        current.append(("approved export/read", (group, columns, False, {
            "source": "approved_export_read", **provenance,
        })))
    if "selector" in payload:
        current.append(("captured selector", selector_reference(payload["selector"], expected, now)))
    outcome = payload.get("reference_read_outcome")
    if isinstance(outcome, dict) and outcome.get("status") == "conflict":
        raise ReferenceError("The current reference read reported conflicting evidence.", "REFERENCE_CONFLICT")
    if not current:
        if not isinstance(outcome, dict) or outcome.get("status") != "unavailable":
            raise ReferenceError("Seed fallback requires an explicit unavailable read outcome.")
        reason = outcome.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ReferenceError("The unavailable read outcome requires a reason.")
        provenance = observation(outcome, expected, "unavailable read", now)
        group, columns, english, evidence = seed_reference(expected)
        evidence["reference_read_outcome"] = {"status": "unavailable", "reason": reason, **provenance}
        return resolve(expected, header, details, "local seed catalog", group, columns, english, evidence)

    resolved = [resolve(expected, header, details, name, *reference) for name, reference in current]
    if len(resolved) == 2:
        approved, selector = resolved
        comparisons = [(approved["group"].get("group_type"), selector["group"].get("group_type"))]
        comparisons.extend((a.get("code"), b.get("code")) for a, b in zip(approved["columns"], selector["columns"]))
        if any(a and b and a.upper() != b.upper() for a, b in comparisons):
            raise ReferenceError("The approved read and captured selector disagree.", "REFERENCE_CONFLICT")
        approved["selector_observation"] = {
            "observed_at": selector["observed_at"],
            "observation_refs": selector["observation_refs"],
        }
    return resolved[0]


def resolve(expected, header, details, reference_name, group, available_columns, english, evidence):
    format_type = expected["format_type"]
    customer, internal = expected["customer_invoice_flag"], expected["internal_invoice_flag"]
    group_type = group.get("group_type")
    if group_type is not None and (not isinstance(group_type, str) or not group_type.strip()):
        raise ReferenceError("The observed grouping option type is malformed.")
    columns = []
    semantic_codes = []
    for detail in details:
        if detail["PJB_INVOICE_FORMAT.Name"] != header["Name"]:
            raise ReferenceError("The detail does not belong to the selected format.", "INPUT_INVALID")
        column = exact_match(available_columns, detail["InvoiceGroupColumnName"], "Grouping Column",
                             reference_name)
        code = column.get("code")
        if code is not None and (not isinstance(code, str) or not code.strip()):
            raise ReferenceError("The observed grouping column code is malformed.")
        if not english and not code:
            raise ReferenceError(f"The {reference_name} must provide the grouping column code.")
        semantic = column["name"].upper()
        if code:
            semantic_codes.append(code.upper())
        if english:
            semantic_codes.append(semantic)
        if RECEIVER_COLUMNS.intersection({semantic if english else "", (code or "").upper()}) and (customer, internal) != ("N", "Y"):
            raise ReferenceError("Receiver project details require internal-only billing.", "INPUT_INVALID")
        columns.append(column)

    if internal == "Y" and format_type != "INVOICES":
        if group_type != "CONTRACT LINE":
            raise ReferenceError("The reference must confirm the selected group's CONTRACT LINE type.")
        if "CONTRACT LINE" not in semantic_codes:
            raise ReferenceError("Internal non-Invoices formats require a Contract Line detail.", "INPUT_INVALID")
    return {"status": "resolved", "scope": expected, "group": group, "columns": columns, **evidence}


def main():
    try:
        result = validate(json.load(sys.stdin.buffer))
    except ReferenceError as error:
        result = {"status": "issues", "code": error.code, "message": str(error)}
    except (KeyError, TypeError, ValueError, AttributeError):
        result = {"status": "issues", "code": "REFERENCE_UNAVAILABLE",
                  "message": "The requested scope or reference evidence is missing or malformed."}
    print(json.dumps(result))
    return 0 if result["status"] == "resolved" else 1


if __name__ == "__main__":
    raise SystemExit(main())
