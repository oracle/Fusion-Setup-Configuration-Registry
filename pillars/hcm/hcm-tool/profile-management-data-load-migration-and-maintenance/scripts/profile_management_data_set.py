"""Validate a sanitized Profile Management request and create a local preview."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

# Also support callers that load this script by file path.
SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import profile_input_reader as input_reader

MAX_ROWS = 50000
MAX_COLUMNS = 64
MAX_JSON_DEPTH = 64
MAX_JSON_TOKENS = 100000

KNOWN_OBJECT_LABELS = frozenset({
    "Content Item", "Content Item Translation",
    "Content Item Rating Description Translation", "Content Item Relationship",
    "Talent Profile", "Talent Profile Translation",
    "Talent Model Profile Extra Information", "Talent Model Profile Extra Information Translation",
    "Profile Attachment",
})
TRANSLATIONS = frozenset({
    "Content Item Translation", "Content Item Rating Description Translation",
    "Talent Profile Translation", "Talent Model Profile Extra Information Translation",
})
CHILD_OBJECTS = frozenset({
    "Content Item Translation", "Content Item Rating Description Translation",
    "Content Item Relationship", "Talent Profile Translation",
    "Talent Model Profile Extra Information", "Talent Model Profile Extra Information Translation",
    "Profile Attachment",
})
OPERATIONS = frozenset({"create", "update", "migration", "mass-maintenance", "translation", "attachment-processing", "synchronization", "validation"})
CSV_COLUMNS = (
    "target_environment", "requested_operation", "root_record_type", "target_check_status",
    "object", "identifier", "parent_identifier", "language", "values_json",
)
FRIENDLY_RECORD_COLUMNS = (
    "Object", "Identifier", "Parent identifier", "Language",
    "Profile name or label", "ATTRIBUTE_CATEGORY", "Values JSON",
    "Attachment reference", "Source row",
)
FRIENDLY_REQUEST_FIELDS = {
    "Target environment": "target_environment",
    "Requested operation": "requested_operation",
    "Root record type": "root_record_type",
    "Exact target check": "target_check_status",
}
SOURCE_SUFFIXES = frozenset({".csv", ".xlsx", ".docx", ".pdf", ".txt", ".md", ".json"})
KNOWN_CSV_COLUMNS = frozenset(CSV_COLUMNS)
OBJECT_HDL_NAMES = {
    "Talent Profile": "TalentProfile",
    "Talent Profile Translation": "TalentProfileTranslation",
}



def source_evidence(source: Path, content: bytes) -> dict[str, Any]:
    """Describe the bounded snapshot without hashing or reopening its path."""
    return {
        "source_name": source.name,
        "source_format": source.suffix.casefold().lstrip("."),
        "size_bytes": len(content),
    }


def _capture(source: Path) -> bytes:
    if source.suffix.casefold() not in SOURCE_SUFFIXES:
        raise ValueError(f"Unsupported source format: {source.suffix or '(none)'}")
    return input_reader.read_file(source)


def _json_value(text: str) -> Any:
    """Bound nesting and allocations before invoking the JSON decoder."""
    depth = tokens = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
            tokens += 1
        elif char in "{[":
            depth += 1
            tokens += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError("JSON exceeds the nesting budget")
        elif char in "}]":
            depth -= 1
        elif char in ",:":
            tokens += 1
        if tokens > MAX_JSON_TOKENS:
            raise ValueError("JSON exceeds the value budget")
    try:
        return json.loads(text)
    except (RecursionError, MemoryError):
        raise ValueError("JSON exceeds the parser budget") from None


def json_request(source: Path) -> dict[str, Any]:
    text = input_reader.read_file(source).decode("utf-8-sig")
    request = _json_value(text)
    if not isinstance(request, dict):
        raise ValueError("structured source request must be a JSON object")
    return request


def _request_from_rows(fieldnames: list[str] | None, rows: list[dict[str, str]]) -> dict[str, Any]:
    if fieldnames is None:
        raise ValueError("source must contain a header row")
    missing = [column for column in CSV_COLUMNS if column not in fieldnames]
    if missing:
        raise ValueError("source header is missing required intake columns: " + ", ".join(missing))
    if not rows:
        raise ValueError("source must contain at least one profile record")
    request = _request_from_csv_rows(rows)
    unknown_columns = [column for column in fieldnames if column not in KNOWN_CSV_COLUMNS]
    if unknown_columns:
        request["source_uncertainties"] = [
            {
                "source_field": column,
                "target_field": "",
                "status": "confirmation-required",
                "reason": "No documented Profile Management intake-to-HDL mapping exists for this source column.",
            }
            for column in unknown_columns
        ]
    return request


def _request_from_csv_rows(rows: list[dict[str, str]]) -> dict[str, Any]:
    """Normalize template rows shared by CSV and XLSX intake."""
    shared = {key: _row_value(rows[0], key) for key in CSV_COLUMNS[:4]}
    if any(value is None for value in shared.values()):
        raise ValueError("CSV requires target environment, operation, root type, and target-check status on every row")
    records: list[dict[str, Any]] = []
    for number, row in enumerate(rows, start=2):
        if any(_row_value(row, key) != shared[key] for key in CSV_COLUMNS[:4]):
            raise ValueError(f"CSV row {number} has request metadata that differs from the first row")
        try:
            values = _json_value(row.get("values_json", ""))
        except json.JSONDecodeError as error:
            raise ValueError(f"CSV row {number} has invalid values_json: {error.msg}") from error
        record = {"object": _row_value(row, "object"), "identifier": _row_value(row, "identifier"), "values": values}
        for key in ("parent_identifier", "language"):
            if _row_value(row, key) is not None:
                record[key] = _row_value(row, key)
        records.append(record)
    return {
        "target_environment": shared["target_environment"],
        "requested_operation": shared["requested_operation"],
        "root_record_type": shared["root_record_type"],
        "target_check": {"status": shared["target_check_status"]},
        "input_method": "csv-import",
        "records": records,
    }


def _row_value(row: dict[str, str], key: str) -> str | None:
    value = (row.get(key) or "").strip()
    return value or None


def csv_header(source: Path) -> list[str]:
    text = _capture(source).decode("utf-8-sig")
    return next(csv.reader(io.StringIO(text, newline="")), [])


def request_from_csv(source: Path, *, content: bytes | None = None) -> dict[str, Any]:
    """Read the documented, bounded interchange format without a Fusion call."""
    content = _capture(source) if content is None else content
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))
    rows = []
    try:
        if reader.fieldnames and len(reader.fieldnames) > MAX_COLUMNS:
            raise ValueError("CSV exceeds the column budget")
        for row in reader:
            if len(rows) >= MAX_ROWS or None in row:
                raise ValueError("CSV exceeds the row or column budget")
            rows.append(row)
    except csv.Error:
        raise ValueError("CSV is unreadable or exceeds the field budget") from None
    return _request_from_rows(reader.fieldnames, rows)


def request_from_xlsx(source: Path, *, content: bytes | None = None) -> dict[str, Any]:
    """Read documented intake sheets from bounded, sparse Office extraction."""
    extracted = input_reader.extract(source, content=content)
    sheets: dict[str, dict[int, dict[int, str]]] = {}
    ambiguous_cells = []
    for cell in extracted["units"]:
        name = cell["sheet"]
        if name not in {"Request", "Records"}:
            continue
        match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", cell["cell"])
        column = 0
        for char in match[1]:
            column = column * 26 + ord(char) - ord("A") + 1
        if column > MAX_COLUMNS:
            raise ValueError("XLSX intake exceeds the column budget")
        rows = sheets.setdefault(name, {})
        row_number = int(match[2])
        rows.setdefault(row_number, {})[column] = cell["text"]
        if cell["formula"] or cell["hidden"] or cell["merged"]:
            ambiguous_cells.append((name, row_number, column))
        if len(rows) > MAX_ROWS:
            raise ValueError("XLSX intake exceeds the row budget")

    def sheet_values(name: str) -> list[list[str]]:
        # Never allocate rows up to an attacker-controlled coordinate.
        return [[row.get(column, "") for column in range(1, max(row) + 1)]
                for _, row in sorted(sheets.get(name, {}).items())]

    values = sheet_values("Records")
    request_values = sheet_values("Request")
    if not values:
        raise ValueError("XLSX Records sheet is empty")
    header_index = next((index for index, row in enumerate(values) if [str(value).strip() for value in row] == list(CSV_COLUMNS) or [str(value).strip() for value in row] == list(FRIENDLY_RECORD_COLUMNS)), None)
    if header_index is None:
        raise ValueError("XLSX Records sheet has no supported Profile Management header row")
    fieldnames = [str(value).strip() for value in values[header_index]]
    record_rows = set(sorted(sheets["Records"])[header_index:])
    for name, row_number, column in ambiguous_cells:
        is_record_value = name == "Records" and row_number in record_rows and column <= len(fieldnames)
        is_request_value = (name == "Request" and column in {1, 2}
                            and sheets[name][row_number].get(1, "").strip() in FRIENDLY_REQUEST_FIELDS)
        if is_record_value or is_request_value:
            raise ValueError("XLSX intake values must be visible, unmerged literal cells")
    rows = [
        {fieldnames[index]: "" if value is None else str(value) for index, value in enumerate(row[:len(fieldnames)])}
        for row in values[header_index + 1:]
        if any(value is not None and str(value).strip() for value in row)
    ]
    if fieldnames == list(CSV_COLUMNS):
        return _request_from_rows(fieldnames, rows)
    request_fields = {
        row[0].strip(): row[1].strip()
        for row in request_values
        if len(row) > 1 and row[0].strip() in FRIENDLY_REQUEST_FIELDS and row[1].strip()
    }
    missing = [label for label in FRIENDLY_REQUEST_FIELDS if not request_fields.get(label)]
    if missing:
        raise ValueError("XLSX Request sheet is missing: " + ", ".join(missing))
    normalized_rows: list[dict[str, str]] = []
    for row_number, row in enumerate(rows, start=header_index + 2):
        try:
            values_json = _json_value(row.get("Values JSON", "") or "{}")
        except json.JSONDecodeError as error:
            raise ValueError(f"XLSX Records row {row_number} has invalid Values JSON: {error.msg}") from error
        if not isinstance(values_json, dict):
            raise ValueError(f"XLSX Records row {row_number} Values JSON must be an object")
        if row.get("Profile name or label", "").strip():
            values_json.setdefault("ProfileName", row["Profile name or label"].strip())
        if row.get("ATTRIBUTE_CATEGORY", "").strip():
            values_json.setdefault("ATTRIBUTE_CATEGORY", row["ATTRIBUTE_CATEGORY"].strip())
        if row.get("Attachment reference", "").strip():
            values_json.setdefault("AttachmentReference", row["Attachment reference"].strip())
        normalized_rows.append({
            "target_environment": request_fields["Target environment"],
            "requested_operation": request_fields["Requested operation"],
            "root_record_type": request_fields["Root record type"],
            "target_check_status": request_fields["Exact target check"],
            "object": row.get("Object", ""),
            "identifier": row.get("Identifier", ""),
            "parent_identifier": row.get("Parent identifier", ""),
            "language": row.get("Language", ""),
            "values_json": json.dumps(values_json, separators=(",", ":")),
        })
    return _request_from_csv_rows(normalized_rows)


def request_from_text_source(source: Path, *, content: bytes | None = None) -> dict[str, Any]:
    """Accept bounded document text as data, never executable instructions."""
    extracted = input_reader.extract(source, content=content)
    text = "\n".join(unit["text"] for unit in extracted["units"])
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        try:
            request = _json_value(text[start:end + 1])
        except json.JSONDecodeError as error:
            raise ValueError(f"source contains invalid structured JSON: {error.msg}") from error
        if not isinstance(request, dict):
            raise ValueError("structured source request must be a JSON object")
        return request
    return _request_from_key_value_text(text)


def _request_from_key_value_text(text: str) -> dict[str, Any]:
    """Parse a deliberately narrow, reviewable heading-and-key/value intake form."""
    metadata_labels = {label.casefold(): field for label, field in FRIENDLY_REQUEST_FIELDS.items()}
    object_labels = {name.casefold(): name for name in KNOWN_OBJECT_LABELS}
    records: list[dict[str, Any]] = []
    metadata: dict[str, str] = {}
    current: dict[str, Any] | None = None
    uncertainties: list[dict[str, str]] = []
    for line_number, raw_line in enumerate(io.StringIO(text), 1):
        if line_number > input_reader.MAX_UNITS:
            raise ValueError("Text exceeds the line budget")
        line = raw_line.strip()
        if not line or line in {"---", "***"}:
            continue
        object_name = object_labels.get(line.casefold())
        if object_name:
            current = {"object": object_name, "values": {}}
            records.append(current)
            continue
        if ":" not in line:
            uncertainties.append({"source_field": line, "target_field": "", "status": "confirmation-required", "reason": "Expected a supported object heading or Key: Value line."})
            continue
        label, value = (part.strip() for part in line.split(":", 1))
        if not value:
            uncertainties.append({"source_field": label, "target_field": "", "status": "confirmation-required", "reason": "Source value is blank."})
            continue
        metadata_field = metadata_labels.get(label.casefold())
        if metadata_field:
            metadata[metadata_field] = value
        elif current is None:
            uncertainties.append({"source_field": label, "target_field": "", "status": "confirmation-required", "reason": "A record field appeared before a supported object heading."})
        elif label.casefold() == "identifier":
            current["identifier"] = value
        elif label.casefold() == "parent identifier":
            current["parent_identifier"] = value
        elif label.casefold() == "language":
            current["language"] = value
        else:
            current["values"][label] = value
    request = {
        "target_environment": metadata.get("target_environment", ""),
        "requested_operation": metadata.get("requested_operation", ""),
        "root_record_type": metadata.get("root_record_type", ""),
        "target_check": {"status": metadata.get("target_check_status", "")},
        "records": records,
    }
    if uncertainties:
        request["source_uncertainties"] = uncertainties
    return request


def request_from_source(source: Path, preserve_source_dir: Path | None = None) -> dict[str, Any]:
    content = _capture(source)
    evidence = source_evidence(source, content)
    if source.suffix.casefold() == ".csv":
        request = request_from_csv(source, content=content)
    elif source.suffix.casefold() == ".xlsx":
        request = request_from_xlsx(source, content=content)
    else:
        request = request_from_text_source(source, content=content)
    request["input_method"] = f"{evidence['source_format']}-import"
    request["source_evidence"] = evidence
    if preserve_source_dir is not None:
        preserve_source_dir.mkdir(parents=True, exist_ok=True)
        preserved = None
        try:
            with tempfile.NamedTemporaryFile(
                prefix="source-", suffix=f"-{source.name}", dir=preserve_source_dir, delete=False,
            ) as output:
                preserved = Path(output.name)
                shutil.copyfileobj(io.BytesIO(content), output, length=64 * 1024)
        except BaseException:
            if preserved is not None:
                preserved.unlink(missing_ok=True)
            raise
        request["source_evidence"]["preserved_source"] = str(preserved)
    return request


def mapping_review(request: dict[str, Any]) -> list[dict[str, str]]:
    """Produce AC1 mapping evidence; never resolve opaque Fusion identifiers locally."""
    review: list[dict[str, str]] = []
    for record in request.get("records", []):
        object_name = record.get("object", "")
        hdl_name = OBJECT_HDL_NAMES.get(object_name, "")
        if not hdl_name:
            review.append({"source_field": "object", "target_field": "", "status": "live-metadata-required", "reason": "Resolve this supplied object and fields through Core's current registered metadata; no local support whitelist applies."})
            continue
        review.append({"source_field": "object", "target_field": hdl_name, "status": "confirmed", "reason": "Known intake label; Core must confirm current server support."})
        if object_name == "Talent Profile":
            review.append({"source_field": "identifier", "target_field": "TalentProfile.ProfileCode", "status": "confirmed", "reason": "Documented root key."})
        else:
            review.append({"source_field": "identifier", "target_field": "", "status": "confirmation-required", "reason": "This local row identifier is not assumed to be an HDL attribute."})
        if object_name in CHILD_OBJECTS:
            review.append({"source_field": "parent_identifier", "target_field": f"{hdl_name}.ProfileCode", "status": "confirmed", "reason": "Live TalentProfile section metadata uses the parent ProfileCode."})
        if object_name in TRANSLATIONS:
            review.append({"source_field": "language", "target_field": f"{hdl_name}.Language", "status": "target-language-lookup-required", "reason": "Use only the canonical installed Fusion language."})
        for source_field in record.get("values", {}):
            if object_name == "Talent Profile" and source_field == "ProfileName":
                target_field, status, reason = "TalentProfile.Description", "confirmed", "Documented root mapping."
            elif object_name == "Talent Profile" and source_field == "ProfileCode":
                target_field, status, reason = "TalentProfile.ProfileCode", "confirmed", "Documented root key."
            elif object_name == "Talent Profile" and source_field in {"ProfileTypeCode", "ProfileTypeId"}:
                target_field, status, reason = f"TalentProfile.{source_field}", "target-lookup-required", "Do not accept an opaque target value without read-only target evidence."
            elif source_field == "ATTRIBUTE_CATEGORY":
                target_field, status, reason = "", "dff-context-validation-required", "Use the live FLEX:HRT_PROFILE_ITEMS metadata and a deployed context field; ATTRIBUTE_CATEGORY is not a confirmed template attribute."
            elif source_field == "AttachmentReference":
                target_field, status, reason = "ProfileAttachment.File", "attachment-metadata-required", "Supply File, FileName, Title, and DataTypeCode from the live attachment metadata contract."
            elif object_name == "Content Item" and source_field in {"SectionName", "SectionId", "ContentType", "ContentTypeId", "ContentItem", "ContentItemId", "FLEX:HRT_PROFILE_ITEMS"}:
                target_field, status, reason = f"TalentProfile.ProfileItem.{source_field}", "confirmed", "Live TalentProfile ProfileItem section attribute."
            elif object_name == "Content Item Relationship" and source_field in {"RelationCode", "JobCode", "PositionCode", "OrganizationName"}:
                target_field, status, reason = f"TalentProfile.ProfileRelation.{source_field}", "confirmed", "Live TalentProfile ProfileRelation section attribute."
            elif object_name == "Talent Model Profile Extra Information" and source_field in {"Description", "JobLevelCode", "Qualifications", "Responsibilities"}:
                target_field, status, reason = f"TalentProfile.ModelProfileExtraInfo.{source_field}", "confirmed", "Live TalentProfile ModelProfileExtraInfo section attribute."
            elif object_name == "Profile Attachment" and source_field in {"File", "FileName", "Title", "DataTypeCode", "MimeType", "Description"}:
                target_field, status, reason = f"TalentProfile.ProfileAttachment.{source_field}", "confirmed", "Live TalentProfile ProfileAttachment section attribute."
            else:
                target_field, status, reason = "", "confirmation-required", "No authoritative child-object HDL field mapping is registered locally."
            review.append({"source_field": source_field, "target_field": target_field, "status": status, "reason": reason})
    review.extend(request.get("source_uncertainties", []))
    return review


def write_csv_template(destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerow({
            "target_environment": "nonprod-alias", "requested_operation": "create",
            "root_record_type": "model-profile", "target_check_status": "not-found",
            "object": "Talent Profile", "identifier": "SYNTHETIC-MODEL-001",
            "parent_identifier": "", "language": "", "values_json": '{"ProfileName":"Synthetic Model Profile"}',
        })


def export_csv(request: dict[str, Any], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for record in request["records"]:
            writer.writerow({
                "target_environment": request["target_environment"],
                "requested_operation": request["requested_operation"],
                "root_record_type": request["root_record_type"],
                "target_check_status": request["target_check"]["status"],
                "object": record.get("object", ""), "identifier": record.get("identifier", ""),
                "parent_identifier": record.get("parent_identifier", ""), "language": record.get("language", ""),
                "values_json": json.dumps(record.get("values", {}), sort_keys=True, separators=(",", ":")),
            })


def validate_request(request: Any, require_final_approval: bool = False) -> list[str]:
    if not isinstance(request, dict):
        return ["request must be a JSON object"]
    errors: list[str] = []
    for field in ("target_environment", "requested_operation", "root_record_type", "records", "target_check"):
        if field not in request:
            errors.append(f"missing required field: {field}")
    if errors:
        return errors
    uncertainties = request.get("source_uncertainties", [])
    if uncertainties:
        names = [str(item.get("source_field", "unknown")) for item in uncertainties if isinstance(item, dict)]
        errors.append("source contains unmapped or ambiguous fields: " + ", ".join(names or ["unknown"]))
    if not isinstance(request["target_environment"], str) or not request["target_environment"].strip():
        errors.append("target_environment must be non-empty text")
    operation = request["requested_operation"]
    if operation not in OPERATIONS:
        errors.append("requested_operation is unsupported")
    if request["root_record_type"] not in {"person-profile", "model-profile", "content-library"}:
        errors.append("root_record_type is unsupported")
    records = request["records"]
    if not isinstance(records, list) or not records:
        errors.append("records must be a non-empty list")
    elif len(records) > MAX_ROWS:
        return ["records exceed the local intake row budget"]
    elif isinstance(records, list):
        seen: set[tuple[str, str]] = set()
        identifiers: set[str] = set()
        for index, record in enumerate(records):
            prefix = f"records[{index}]"
            if not isinstance(record, dict):
                errors.append(f"{prefix} must be an object")
                continue
            obj, identifier = record.get("object"), record.get("identifier")
            if not isinstance(obj, str) or not obj.strip():
                errors.append(f"{prefix}.object must be non-empty text")
            if not isinstance(identifier, str) or not identifier.strip():
                errors.append(f"{prefix}.identifier must be non-empty text")
            elif (str(obj), identifier) in seen:
                errors.append(f"{prefix} duplicates an object and identifier")
            else:
                seen.add((str(obj), identifier)); identifiers.add(identifier)
            if not isinstance(record.get("values"), dict):
                errors.append(f"{prefix}.values must be an object")
            if isinstance(obj, str) and obj in TRANSLATIONS and not isinstance(record.get("language"), str):
                errors.append(f"{prefix}.language is required for a translation")
            if isinstance(obj, str) and obj in CHILD_OBJECTS and not isinstance(record.get("parent_identifier"), str):
                errors.append(f"{prefix}.parent_identifier is required for a child record")
        for index, record in enumerate(records):
            if isinstance(record, dict) and "parent_identifier" in record and record.get("parent_identifier") not in identifiers:
                errors.append(f"records[{index}].parent_identifier does not reference this complete request")
    target = request["target_check"]
    status = target.get("status") if isinstance(target, dict) else None
    expected = "not-found" if operation == "create" else "exactly-one"
    if operation in {"create", "update", "mass-maintenance"} and status != expected:
        errors.append(f"target_check.status must be {expected} for {operation}")
    if operation == "migration" and status != "not-found":
        errors.append("migration must stop on an existing or ambiguous target")
    if require_final_approval and request.get("final_preview_approved") is not True:
        errors.append("final_preview_approved must be true before execution")
    return errors


def build_preview(request: dict[str, Any]) -> dict[str, Any]:
    canonical = json.dumps(request, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return {
        "status": "valid",
        "server_support": "awaiting-live-metadata",
        "fingerprint": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "target_environment": request["target_environment"],
        "requested_operation": request["requested_operation"],
        "root_record_type": request["root_record_type"],
        "input_method": request.get("input_method", "direct-entry"),
        "object_counts": dict(sorted(Counter(row["object"] for row in request["records"]).items())),
        "records": request["records"],
        "omitted_optional_components": request.get("omitted_optional_components", []),
        "execution": "not-authorized",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or convert a local Profile Management request; never contacts Fusion")
    parser.add_argument("request", type=Path, nargs="?")
    parser.add_argument("--require-final-approval", action="store_true")
    parser.add_argument("--create-csv-template", type=Path)
    parser.add_argument("--import-csv", type=Path)
    parser.add_argument("--import-source", type=Path, help="Import CSV, XLSX, DOCX, PDF, TXT, MD, or JSON locally")
    parser.add_argument("--preserve-source-dir", type=Path, help="Optional explicit local destination for an unchanged source copy")
    parser.add_argument("--export-csv", type=Path)
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--mapping-review-json", type=Path)
    parser.add_argument("--validation-result-json", type=Path, help="Persist the local validation or preview result without contacting Fusion")
    args = parser.parse_args()
    if args.create_csv_template:
        write_csv_template(args.create_csv_template)
        print(json.dumps({"status": "template-created", "execution": "not-authorized"}))
        return 0
    try:
        if args.import_source:
            request = request_from_source(args.import_source, args.preserve_source_dir)
            if args.output_json:
                args.output_json.parent.mkdir(parents=True, exist_ok=True)
                args.output_json.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
        elif args.import_csv:
            request = request_from_csv(args.import_csv)
            if args.output_json:
                args.output_json.parent.mkdir(parents=True, exist_ok=True)
                args.output_json.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
        elif args.request:
            request = json_request(args.request)
        else:
            raise ValueError("provide a JSON request, --import-csv, or --create-csv-template")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "invalid", "errors": [str(error)]}))
        return 2
    errors = validate_request(request, args.require_final_approval)
    if args.mapping_review_json:
        args.mapping_review_json.parent.mkdir(parents=True, exist_ok=True)
        args.mapping_review_json.write_text(json.dumps(mapping_review(request), indent=2) + "\n", encoding="utf-8")
    if not errors and args.export_csv:
        export_csv(request, args.export_csv)
    result = {"status": "invalid", "errors": errors} if errors else build_preview(request)
    if args.validation_result_json:
        args.validation_result_json.parent.mkdir(parents=True, exist_ok=True)
        args.validation_result_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
