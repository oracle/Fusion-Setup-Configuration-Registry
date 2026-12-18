#!/usr/bin/env python3
"""Build an offline Manage Tax Statuses FSM candidate from its exact template.

The output is a structurally checked candidate. Fusion acceptance and owner
resolution require the governed Data Loader preview/import workflow.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from zipfile import BadZipFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from xml.etree import ElementTree

TRANSACTION_TAX_ROOT = Path(__file__).resolve().parents[2]
if str(TRANSACTION_TAX_ROOT) not in sys.path:
    sys.path.insert(0, str(TRANSACTION_TAX_ROOT))
from path_containment import ensure_output_absent, read_bytes, validate_input_file, validate_output_path, write_bytes_no_replace, validate_setup_archive, require_single_workspace
from scripts.tax_setup_policy import owner_fields, validate_fsm_owner_encoding

TASK_MEMBER = "ZX_TAX_STATUS.csv"
TRANSLATION_MEMBER = "ZX_TAX_STATUS_TRANSLATION.csv"
TASK_CODE = "ZX_MANAGE_TAX_STATUSES"
TRANSLATION_PARENT_HEADERS = (
    "ZX_TAX_STATUS.TaxStatusCode",
    "ZX_TAX_STATUS.Tax",
    "ZX_TAX_STATUS.TaxRegimeCode",
    "ZX_TAX_STATUS.PartyNumber",
    "ZX_TAX_STATUS.ContentOwnerPartyTypeCode",
)
TRANSLATION_VALUE_HEADERS = (
    "CreatedBy", "CreationDate", "Language", "LastUpdateDate",
    "LastUpdateLogin", "LastUpdatedBy", "SourceLang", "TaxStatusName",
)
REQUIRED_CREATE = ("tax_regime_code", "tax", "tax_status_code", "effective_from", "owner_type", "target_environment", "target_origin")
REQUIRED_IDENTITY = ("tax_regime_code", "tax", "tax_status_code", "owner_type", "target_environment", "target_origin")
FLAG_FIELDS = {
    "default_status_flag": "DefaultStatusFlag",
    "allow_rate_override_flag": "AllowRateOverrideFlag",
    "allow_exemptions_flag": "AllowExemptionsFlag",
    "allow_exceptions_flag": "AllowExceptionsFlag",
    "rule_based_rate_flag": "RuleBasedRateFlag",
}


def _date(value: str) -> str:
    if not re.fullmatch(r"(\d{4})([-/])(\d{2})\2(\d{2})", value):
        raise ValueError(f"date must use YYYY-MM-DD or YYYY/MM/DD: {value!r}")
    try:
        parsed = date.fromisoformat(value.replace("/", "-"))
    except ValueError as exc:
        raise ValueError(f"invalid calendar date: {value!r}") from exc
    return parsed.strftime("%Y/%m/%d")


def _read_template(path: Path | bytes) -> tuple[list[tuple[str, bytes]], list[str]]:
    content = path if isinstance(path, bytes) else read_bytes(path, "manage-tax-statuses", label="Template")
    validate_setup_archive(content)
    source = io.BytesIO(content)
    with ZipFile(source) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or TASK_MEMBER not in names or "ASM_SETUP_CSV_METADATA.xml" not in names:
            raise ValueError("CATALOG_MISMATCH: template members are missing or duplicated")
        if any(name.startswith("/") or ".." in Path(name).parts or "\\" in name for name in names):
            raise ValueError("CATALOG_MISMATCH: unsafe template member path")
        members = [(name, archive.read(name)) for name in names]
    if len(members) != 32 or sum(name.endswith(".csv") for name, _ in members) != 31:
        raise ValueError("CATALOG_MISMATCH: expected the 32-member Manage Tax Statuses template")
    for name, payload in members:
        if not name.endswith(".csv"):
            continue
        rows = list(csv.reader(io.StringIO(payload.decode("utf-8-sig"), newline="")))
        if len(rows) != 1 or not rows[0]:
            raise ValueError(f"CATALOG_MISMATCH: {name} is not an empty CSV template")
    headers = next(csv.reader(io.StringIO(dict(members)[TASK_MEMBER].decode("utf-8-sig"), newline="")))
    required_headers = {"TaxRegimeCode", "Tax", "TaxStatusCode", "TaxStatusName", "EffectiveFrom", "ContentOwnerPartyTypeCode"}
    if len(headers) != 44 or not required_headers.issubset(headers):
        raise ValueError("CATALOG_MISMATCH: ZX_TAX_STATUS.csv does not match the reviewed 44-column template")
    metadata = ElementTree.fromstring(dict(members)["ASM_SETUP_CSV_METADATA.xml"])
    if metadata.findtext(".//ObjectShortName") != TASK_CODE:
        raise ValueError("CATALOG_MISMATCH: template metadata is not for Manage Tax Statuses")
    status_object = next(
        (item for item in metadata.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
         if item.findtext("BusinessObjectShortName") == "ZX_TAX_STATUS"), None
    )
    metadata_fields = (status_object.findtext("XmlAttributeList") or "").split(",") if status_object is not None else []
    if len(metadata_fields) != len(headers) or set(metadata_fields) != set(headers):
        raise ValueError("CATALOG_MISMATCH: status CSV headers do not match same-task metadata")
    translation_headers = next(csv.reader(io.StringIO(dict(members)[TRANSLATION_MEMBER].decode("utf-8-sig"), newline="")))
    if len(translation_headers) != 13 or tuple(translation_headers[:5]) != TRANSLATION_PARENT_HEADERS:
        raise ValueError("CATALOG_MISMATCH: status translation CSV parent-key headers differ from the same-task template")
    if set(translation_headers[5:]) != set(TRANSLATION_VALUE_HEADERS):
        raise ValueError("CATALOG_MISMATCH: status translation CSV fields differ from the same-task template")
    translation_object = next(
        (item for item in metadata.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
         if item.findtext("BusinessObjectShortName") == "ZX_TAX_STATUS_TRANSLATION"), None
    )
    translation_metadata_fields = (translation_object.findtext("XmlAttributeList") or "").split(",") if translation_object is not None else []
    if set(translation_metadata_fields) != set(TRANSLATION_VALUE_HEADERS):
        raise ValueError("CATALOG_MISMATCH: status translation fields do not match same-task metadata")
    return members, headers


def _build_one(template: Path | bytes, request: dict, output: Path | None, preflight: dict | None = None, existing_row: dict[str, str] | None = None) -> dict:
    request = dict(request) if isinstance(request, dict) else request
    if output is not None:
        ensure_output_absent(output, "manage-tax-statuses", label="candidate output")
    operation = str(request.get("operation", "create")).strip().lower()
    if operation not in {"create", "update"}:
        raise ValueError("operation must be create or update")
    request["operation"] = operation
    required = REQUIRED_CREATE if operation == "create" else REQUIRED_IDENTITY
    missing = [key for key in required if not str(request.get(key, "")).strip()]
    if missing:
        raise ValueError("missing required input: " + ", ".join(missing))
    status_code = str(request["tax_status_code"]).strip()
    supplied_name = str(request.get("tax_status_name", "")).strip()
    request["tax_status_code"] = status_code
    if operation == "create":
        request["tax_status_name"] = supplied_name or status_code
    allowed = set(REQUIRED_CREATE) | set(REQUIRED_IDENTITY) | {"operation", "tax_status_name", "record_type_code", "language", "source_lang"} | set(FLAG_FIELDS) | {"effective_to", "default_flag_effective_from", "default_flag_effective_to", "bu_name", "enterprise_id", "legal_entity_identifier", "def_rec_settlement_option_code"}
    extra = sorted(set(request) - allowed)
    if extra:
        raise ValueError("unsupported input key(s): " + ", ".join(extra))
    update_fields = {"effective_to", "default_status_flag", "default_flag_effective_from", "default_flag_effective_to"}
    if operation == "update":
        unsupported = sorted(set(request) & (set(FLAG_FIELDS) - {"default_status_flag"} | {"tax_status_name", "record_type_code", "effective_from", "def_rec_settlement_option_code", "language", "source_lang"}))
        if unsupported:
            raise ValueError("update permits only EffectiveTo, DefaultStatusFlag, DefaultFlgEffectiveFrom, and DefaultFlgEffectiveTo; unsupported field(s): " + ", ".join(unsupported))
        if not (set(request) & update_fields):
            raise ValueError("update requires at least one permitted field value")
    request["owner_type"] = str(request["owner_type"]).strip().upper()
    owner = request["owner_type"].upper()
    if owner not in {"GCO", "OU", "LE"}:
        raise ValueError("owner_type must be GCO, OU, or LE")
    if owner == "OU" and not all(str(request.get(k, "")).strip() for k in ("bu_name", "enterprise_id")):
        raise ValueError("OU owner requires bu_name and EnterpriseId")
    if owner == "LE" and not str(request.get("legal_entity_identifier", "")).strip():
        raise ValueError("LE owner requires legal_entity_identifier")
    serialized_owner = owner_fields({
        "type": owner, "bu_name": str(request.get("bu_name", "")).strip(),
        "enterprise_id": str(request.get("enterprise_id", "")).strip(),
        "legal_entity_identifier": str(request.get("legal_entity_identifier", "")).strip(),
    }, task_code=TASK_CODE)
    for key in FLAG_FIELDS:
        if key in request and str(request[key]) not in {"Y", "N"}:
            raise ValueError(f"{key} must be Y or N")
    validate_preflight(request, preflight)
    if operation == "create":
        start = _date(str(request["effective_from"]))
        end = _date(str(request["effective_to"])) if request.get("effective_to") else ""
    else:
        status_evidence = preflight["tax_status_search"]
        existing_name = str(status_evidence.get("existing_tax_status_name", "")).strip()
        if not existing_name:
            raise ValueError("FUSION_API_STATUS_NAME_UNVERIFIED: exact existing TaxStatusName is required to preserve the update row")
        start = _date(str(status_evidence["existing_effective_from"]))
        current_end = _date(str(status_evidence["existing_effective_to"])) if status_evidence.get("existing_effective_to") else ""
        end = _date(str(request["effective_to"])) if request.get("effective_to") else current_end
    if end and end < start:
        raise ValueError("effective_to precedes effective_from")
    default_start = _date(str(request["default_flag_effective_from"])) if request.get("default_flag_effective_from") else ""
    default_end = _date(str(request["default_flag_effective_to"])) if request.get("default_flag_effective_to") else ""
    if str(request.get("default_status_flag", "")).upper() == "Y":
        default_start = default_start or start
        default_end = default_end or end
    if default_end and default_start and default_end < default_start:
        raise ValueError("default_flag_effective_to precedes default_flag_effective_from")
    members, headers = _read_template(template)
    if operation == "update":
        if not isinstance(existing_row, dict) or set(existing_row) != set(headers) or any(not isinstance(v, str) for v in existing_row.values()):
            raise ValueError("FUSION_API_STATUS_EXPORT_REQUIRED: update requires the exact exported status row with all task columns")
        row = dict(existing_row)
        expected_identity = {
            "TaxRegimeCode": str(request["tax_regime_code"]).strip(),
            "Tax": str(request["tax"]).strip(),
            "TaxStatusCode": status_code,
            "ContentOwnerPartyTypeCode": serialized_owner["ContentOwnerPartyTypeCode"],
        }
        if any(row.get(k, "").strip() != v for k, v in expected_identity.items()):
            raise ValueError("FUSION_API_STATUS_EXPORT_MISMATCH: exported row does not match the exact requested status identity")
        if row.get("TaxStatusName", "").strip() != existing_name:
            raise ValueError("FUSION_API_STATUS_EXPORT_MISMATCH: exported TaxStatusName differs from the fresh BOSS match")
        if _date(row.get("EffectiveFrom", "")).replace("/", "-") != str(status_evidence["existing_effective_from"]).replace("/", "-"):
            raise ValueError("FUSION_API_STATUS_EXPORT_MISMATCH: exported EffectiveFrom differs from the fresh BOSS match")
        exported_end = _date(row["EffectiveTo"]).replace("/", "-") if row.get("EffectiveTo") else ""
        boss_end = str(status_evidence.get("existing_effective_to") or "").replace("/", "-")
        if exported_end != boss_end:
            raise ValueError("FUSION_API_STATUS_EXPORT_MISMATCH: exported EffectiveTo differs from the fresh BOSS match")
    else:
        row = {header: "" for header in headers}
    row.update({
        "TaxRegimeCode": str(request["tax_regime_code"]).strip(),
        "Tax": str(request["tax"]).strip(),
        "TaxStatusCode": str(request["tax_status_code"]).strip(),
        "ContentOwnerPartyTypeCode": serialized_owner["ContentOwnerPartyTypeCode"],
    })
    if operation == "create":
        row.update({
            "TaxStatusName": str(request.get("tax_status_name", request["tax_status_code"])).strip(),
            "EffectiveFrom": start,
            "EffectiveTo": end,
            "DefaultStatusFlag": str(request.get("default_status_flag", "N")),
            "RecordTypeCode": "USER_DEFINED",
        })
    elif "effective_to" in request:
        row["EffectiveTo"] = _date(str(request["effective_to"]))
    if operation == "update":
        status_evidence = preflight["tax_status_search"]
        row["TaxStatusName"] = str(status_evidence["existing_tax_status_name"]).strip()
        # Start from the exact export row and change only fields explicitly
        # included in this update request.
        if "effective_to" in request:
            row["EffectiveTo"] = _date(str(request["effective_to"]))
        if "default_status_flag" in request:
            row["DefaultStatusFlag"] = str(request["default_status_flag"])
        if "default_flag_effective_from" in request:
            row["DefaultFlgEffectiveFrom"] = _date(str(request["default_flag_effective_from"])) if request["default_flag_effective_from"] else ""
        if "default_flag_effective_to" in request:
            row["DefaultFlgEffectiveTo"] = _date(str(request["default_flag_effective_to"])) if request["default_flag_effective_to"] else ""
    if operation == "create":
        row["DefaultFlgEffectiveFrom"] = default_start
        row["DefaultFlgEffectiveTo"] = default_end
    # This field is task-controlled on every serialized row. Ignore both
    # source input and an existing export value, including on updates.
    row["RecordTypeCode"] = "USER_DEFINED"
    for key, field in FLAG_FIELDS.items():
        if key in request:
            row[field] = str(request[key])
    for key, field in (("bu_name", "BuName"), ("enterprise_id", "EnterpriseId"), ("legal_entity_identifier", "LegalEntityIdentifier"), ("def_rec_settlement_option_code", "DefRecSettlementOptionCode")):
        if key in request:
            row[field] = str(request[key]).strip()
    translation_row = None
    translation_requested = operation == "create" and ("language" in request or "source_lang" in request)
    if translation_requested:
        if owner != "GCO":
            raise ValueError("CATALOG_MISMATCH: translation rows are currently mapped only for GCO ownership")
        translation_values = {
            "ZX_TAX_STATUS.TaxStatusCode": row["TaxStatusCode"],
            "ZX_TAX_STATUS.Tax": row["Tax"],
            "ZX_TAX_STATUS.TaxRegimeCode": row["TaxRegimeCode"],
            "ZX_TAX_STATUS.PartyNumber": "",
            "ZX_TAX_STATUS.ContentOwnerPartyTypeCode": "GCO",
            "CreatedBy": "",
            "CreationDate": "",
            "Language": str(request.get("language") or "US").strip(),
            "LastUpdateDate": "",
            "LastUpdateLogin": "",
            "LastUpdatedBy": "",
            "SourceLang": str(request.get("source_lang") or "US").strip(),
            "TaxStatusName": row["TaxStatusName"],
        }
        if not translation_values["Language"] or not translation_values["SourceLang"]:
            raise ValueError("INPUT_VALIDATION: translation Language and SourceLang must be nonblank")
        translation_row = translation_values
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    writer.writerow([row[header] for header in headers])
    replacement = stream.getvalue().encode("utf-8")
    translation_replacement = None
    if translation_row is not None:
        translation_stream = io.StringIO(newline="")
        translation_writer = csv.writer(translation_stream, lineterminator="\n")
        translation_headers = next(csv.reader(io.StringIO(dict(members)[TRANSLATION_MEMBER].decode("utf-8-sig"), newline="")))
        translation_writer.writerow(translation_headers)
        translation_writer.writerow([translation_row[header] for header in translation_headers])
        translation_replacement = translation_stream.getvalue().encode("utf-8")
    candidate_buffer = io.BytesIO()
    with ZipFile(candidate_buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name, payload in members:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            member_payload = replacement if name == TASK_MEMBER else translation_replacement if name == TRANSLATION_MEMBER and translation_replacement is not None else payload
            archive.writestr(info, member_payload)
    candidate_bytes = candidate_buffer.getvalue()
    validate_candidate(template, candidate_bytes, headers, expected_status_rows=1, expected_translation_rows=1 if translation_row else 0)
    if output is not None:
        write_bytes_no_replace(output, candidate_bytes, "manage-tax-statuses", label="candidate output")
    return {
        "taskCode": TASK_CODE,
        "operation": operation,
        "sourceTemplateSha256": hashlib.sha256(template if isinstance(template, bytes) else template.read_bytes()).hexdigest(),
        "candidateSha256": hashlib.sha256(candidate_bytes).hexdigest(),
        "candidate": str(output) if output is not None else "<memory>",
        "_candidate_bytes": candidate_bytes,
        "statusRowCount": 1,
        "translationRowCount": 1 if translation_row else 0,
        "_translation_row": translation_row,
        "target_environment": request.get("target_environment"),
        "environment_origin": preflight["environment"]["origin"],
        "importReadiness": "requires_governed_Fusion_validation",
        "unresolved": ["Optional control and translation import behavior require controlled validation", "FSM create/update acceptance remains unverified until the governed Data Loader workflow completes"],
    }


def _batch_identity(row: dict[str, str]) -> tuple[str, ...]:
    owner = row.get("ContentOwnerPartyTypeCode", "").strip().upper()
    owner_key = {
        "GCO": "GCO",
        "OU": row.get("EnterpriseId", "").strip(),
        "LE": row.get("LegalEntityIdentifier", "").strip(),
        "FIRST_PARTY": row.get("LegalEntityIdentifier", "").strip(),
    }.get(owner, "")
    return (
        row.get("TaxRegimeCode", "").strip(),
        row.get("Tax", "").strip(),
        row.get("TaxStatusCode", "").strip(),
        owner,
        owner_key,
    )


def _date_value(value: str, fallback: str = "") -> date | None:
    candidate = value.strip() or fallback.strip()
    if not candidate:
        return None
    return date.fromisoformat(_date(candidate).replace("/", "-"))


def _validate_batch_rows(rows: list[dict[str, str]]) -> None:
    seen: set[tuple[str, ...]] = set()
    defaults: dict[tuple[str, ...], list[tuple[date, date | None, int]]] = {}
    for index, row in enumerate(rows, start=1):
        identity = _batch_identity(row)
        if not all(identity):
            raise ValueError(f"INPUT_VALIDATION: record {index} is missing a composite identity field")
        if identity in seen:
            raise ValueError(f"INPUT_VALIDATION: duplicate status composite identity in package at record {index}")
        seen.add(identity)

        if row.get("DefaultStatusFlag", "").strip().upper() != "Y":
            continue
        default_identity = (identity[0], identity[1], identity[3], identity[4])
        start = _date_value(row.get("DefaultFlgEffectiveFrom", ""), row.get("EffectiveFrom", ""))
        end = _date_value(row.get("DefaultFlgEffectiveTo", ""), row.get("EffectiveTo", ""))
        if start is None:
            raise ValueError(f"INPUT_VALIDATION: default status record {index} has no effective start date")
        for existing_start, existing_end, existing_index in defaults.get(default_identity, []):
            if (end is None or existing_start <= end) and (existing_end is None or start <= existing_end):
                raise ValueError(
                    f"INPUT_VALIDATION: default status effective periods overlap between records {existing_index} and {index}"
                )
        defaults.setdefault(default_identity, []).append((start, end, index))


def build(template: Path, request: dict, output: Path, preflight: dict | None = None, existing_row: dict[str, str] | None = None) -> dict:
    """Build one status candidate or a multi-record candidate from paired receipts."""
    require_single_workspace((template, output), "manage-tax-statuses")
    template = read_bytes(validate_input_file(template, "manage-tax-statuses", label="Template"), "manage-tax-statuses", label="Template")
    validate_output_path(output, "manage-tax-statuses", label="candidate output")
    ensure_output_absent(output, "manage-tax-statuses", label="candidate output")
    if not isinstance(request, dict):
        raise ValueError("input JSON must be an object")
    if "records" not in request:
        result = _build_one(template, request, output, preflight, existing_row)
        result.pop("_candidate_bytes", None)
        result.pop("_translation_row", None)
        return result
    if set(request) != {"records"} or not isinstance(request["records"], list) or not request["records"]:
        raise ValueError("INPUT_VALIDATION: batch input must contain a nonempty records array and no other fields")
    if not isinstance(preflight, dict) or set(preflight) != {"records"} or not isinstance(preflight["records"], list):
        raise ValueError("INPUT_VALIDATION: batch preflight must contain a records array")
    requests = request["records"]
    receipts = preflight["records"]
    if len(requests) != len(receipts):
        raise ValueError("INPUT_VALIDATION: batch input and preflight record counts must match")
    if any(not isinstance(item, dict) for item in requests) or any(not isinstance(item, dict) for item in receipts):
        raise ValueError("INPUT_VALIDATION: every batch request and preflight receipt must be an object")
    if any(str(item.get("operation", "create")).strip().lower() != "create" for item in requests):
        raise ValueError("INPUT_VALIDATION: multi-record packages currently support creates only; submit updates as separate single-record candidates")
    row_values: list[dict[str, str]] = []
    translation_values: list[dict[str, str]] = []
    operations: list[str] = []
    environments: list[tuple[str, str]] = []
    boss_workflow_runs: set[str] = set()
    for index, (item, receipt) in enumerate(zip(requests, receipts), start=1):
        try:
            built = _build_one(template, item, None, receipt)
        except Exception as exc:
            message = str(exc)
            prefix, separator, detail = message.partition(":")
            if separator and prefix.isupper():
                raise ValueError(f"{prefix}: record {index}: {detail.strip()}") from exc
            raise ValueError(f"INPUT_VALIDATION: record {index}: {message}") from exc
        operations.append(built["operation"])
        environments.append((str(item.get("target_environment", "")), str(receipt["environment"]["origin"])))
        workflow_run_id = str(receipt["regime_subscription"]["workflow_run_id"])
        status_receipt = receipt["tax_status_search"]
        if (
            status_receipt.get("same_run_boss_reads") is not True
            or status_receipt.get("workflow_run_id") != workflow_run_id
        ):
            raise ValueError(f"FUSION_API_READ_RECEIPT_SCOPE: record {index} status search must belong to the same workflow run as its subscription read")
        boss_workflow_runs.add(workflow_run_id)
        with ZipFile(io.BytesIO(built["_candidate_bytes"])) as archive:
            csv_rows = list(csv.reader(io.StringIO(archive.read(TASK_MEMBER).decode("utf-8-sig"), newline="")))
        if len(csv_rows) != 2:
            raise ValueError(f"ARTIFACT_PERSISTENCE: record {index} did not produce exactly one status row")
        headers = csv_rows[0]
        row_values.append(dict(zip(headers, csv_rows[1])))
        if built.get("_translation_row") is not None:
            translation_values.append(built["_translation_row"])

    if len(set(environments)) != 1:
        raise ValueError("AUTH_ENVIRONMENT_IDENTITY: all records in one ZIP must target the same environment origin")
    if len(boss_workflow_runs) != 1:
        raise ValueError("FUSION_API_READ_RECEIPT_SCOPE: all record receipts must come from the same BOSS read workflow run")
    _validate_batch_rows(row_values)
    members, headers = _read_template(template)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    for row in row_values:
        writer.writerow([row[header] for header in headers])
    replacement = stream.getvalue().encode("utf-8")
    translation_replacement = None
    if translation_values:
        translation_headers = next(csv.reader(io.StringIO(dict(members)[TRANSLATION_MEMBER].decode("utf-8-sig"), newline="")))
        translation_stream = io.StringIO(newline="")
        translation_writer = csv.writer(translation_stream, lineterminator="\n")
        translation_writer.writerow(translation_headers)
        for row in translation_values:
            translation_writer.writerow([row[header] for header in translation_headers])
        translation_replacement = translation_stream.getvalue().encode("utf-8")
    candidate_buffer = io.BytesIO()
    with ZipFile(candidate_buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name, payload in members:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            member_payload = replacement if name == TASK_MEMBER else translation_replacement if name == TRANSLATION_MEMBER and translation_replacement is not None else payload
            archive.writestr(info, member_payload)
    candidate_bytes = candidate_buffer.getvalue()
    validate_candidate(template, candidate_bytes, headers, expected_status_rows=len(row_values), expected_translation_rows=len(translation_values))
    write_bytes_no_replace(output, candidate_bytes, "manage-tax-statuses", label="candidate output")
    environment_code, environment_origin = environments[0]
    distinct_operations = sorted(set(operations))
    return {
        "taskCode": TASK_CODE,
        "operation": distinct_operations[0] if len(distinct_operations) == 1 else "mixed",
        "sourceTemplateSha256": hashlib.sha256(template if isinstance(template, bytes) else template.read_bytes()).hexdigest(),
        "candidateSha256": hashlib.sha256(candidate_bytes).hexdigest(),
        "candidate": str(output),
        "statusRowCount": len(row_values),
        "translationRowCount": len(translation_values),
        "target_environment": environment_code,
        "environment_origin": environment_origin,
        "importReadiness": "requires_governed_Fusion_validation",
        "unresolved": ["FSM row-level processing and partial-success behavior require controlled task-specific import evidence"],
    }


def validate_candidate(template: Path | bytes, candidate: Path | bytes, headers: list[str], expected_status_rows: int | None = None, expected_translation_rows: int | None = None) -> None:
    """Independently verify package integrity and exact template preservation."""
    template_data = template if isinstance(template, bytes) else read_bytes(template, "manage-tax-statuses", label="Template")
    candidate_data = candidate if isinstance(candidate, bytes) else read_bytes(candidate, "manage-tax-statuses", label="Candidate")
    validate_setup_archive(template_data)
    validate_setup_archive(candidate_data)
    template_source = io.BytesIO(template_data)
    candidate_source = io.BytesIO(candidate_data)
    with ZipFile(template_source) as source, ZipFile(candidate_source) as output:
        if output.testzip() is not None:
            raise ValueError("ARTIFACT_PERSISTENCE: candidate ZIP CRC validation failed")
        if output.namelist() != source.namelist():
            raise ValueError("CATALOG_MISMATCH: candidate members or member order differ from the exact template")
        for name in source.namelist():
            if name not in {TASK_MEMBER, TRANSLATION_MEMBER} and output.read(name) != source.read(name):
                raise ValueError(f"ARTIFACT_PERSISTENCE: template member changed unexpectedly: {name}")
        rows = list(csv.reader(io.StringIO(output.read(TASK_MEMBER).decode("utf-8-sig"), newline="")))
        count_valid = len(rows) >= 2 if expected_status_rows is None else len(rows) == expected_status_rows + 1
        if not count_valid or rows[0] != headers or any(len(row) != len(headers) for row in rows):
            raise ValueError("ARTIFACT_PERSISTENCE: status CSV header order or row width differs from the template")
        translation_headers = next(csv.reader(io.StringIO(source.read(TRANSLATION_MEMBER).decode("utf-8-sig"), newline="")))
        translation_rows = list(csv.reader(io.StringIO(output.read(TRANSLATION_MEMBER).decode("utf-8-sig"), newline="")))
        translation_count_valid = len(translation_rows) >= 1 if expected_translation_rows is None else len(translation_rows) == expected_translation_rows + 1
        if not translation_count_valid or translation_rows[0] != translation_headers or any(len(row) != len(translation_headers) for row in translation_rows):
            raise ValueError("ARTIFACT_PERSISTENCE: status translation CSV header order or row width differs from the template")
        validate_fsm_owner_encoding([dict(zip(headers, row)) for row in rows[1:]])
        validate_fsm_owner_encoding([dict(zip(translation_headers, row)) for row in translation_rows[1:]])
        status_identities = {tuple(row[headers.index(field)] for field in ("TaxStatusCode", "Tax", "TaxRegimeCode", "PartyNumber", "ContentOwnerPartyTypeCode")) for row in rows[1:]}
        translation_key_indexes = [translation_headers.index(field) for field in TRANSLATION_PARENT_HEADERS]
        translation_identities = [tuple(row[index] for index in translation_key_indexes) for row in translation_rows[1:]]
        if any(identity not in status_identities for identity in translation_identities) or len(translation_identities) != len(set(translation_identities)):
            raise ValueError("ARTIFACT_PERSISTENCE: status translation row does not link uniquely to a status in the candidate")
        if output.read("ASM_SETUP_CSV_METADATA.xml") != source.read("ASM_SETUP_CSV_METADATA.xml"):
            raise ValueError("ARTIFACT_PERSISTENCE: FSM metadata must remain byte-identical to the template")


def validate_preflight(request: dict, evidence: dict) -> None:
    """Require sanitized target checks before producing a candidate ZIP.

    This receipt contains identity and outcome only; never place credentials,
    bearer tokens, or raw authorization headers in it.
    """
    if not isinstance(evidence, dict):
        raise ValueError("preflight evidence must be a JSON object")
    env = evidence.get("environment")
    if not isinstance(env, dict) or env.get("classification") not in ("production", "nonproduction") or not env.get("origin") or not env.get("code"):
        raise ValueError("AUTH_ENVIRONMENT_IDENTITY: target environment identity with production or nonproduction classification is required")
    parsed_origin = urlparse(str(env["origin"]))
    if (not parsed_origin.hostname or parsed_origin.username is not None
            or parsed_origin.password is not None or parsed_origin.query or parsed_origin.fragment
            or parsed_origin.port == 0 or '\\' in str(env['origin'])
            or any(char.isspace() for char in str(env['origin']))):
        raise ValueError("AUTH_ENVIRONMENT_IDENTITY: expected a credential-free HTTPS origin")
    if env["code"] != request.get("target_environment") or env["origin"].rstrip("/") != str(request.get("target_origin", "")).rstrip("/") or parsed_origin.scheme != "https" or not parsed_origin.netloc or parsed_origin.path not in ("", "/"):
        raise ValueError("AUTH_ENVIRONMENT_IDENTITY: preflight environment does not match the requested target")
    if evidence.get("task_code") != TASK_CODE:
        raise ValueError("CATALOG_TASK_MISMATCH: preflight must bind to ZX_MANAGE_TAX_STATUSES")
    regime = evidence.get("regime")
    if not isinstance(regime, dict) or regime.get("http_status") != 200 or regime.get("match_count") != 1 or regime.get("code") != request.get("tax_regime_code"):
        raise ValueError("FUSION_API_REGIME_MISMATCH: exact TaxRegimeCode must resolve once in the target pod")
    regime_run_id = regime.get("workflow_run_id")
    if not isinstance(regime_run_id, str) or not regime_run_id:
        raise ValueError("FUSION_API_READ_RECEIPT_SCOPE: regime receipt must identify the current workflow run")
    if "effective_from" not in regime or "effective_to" not in regime or not regime.get("effective_from"):
        raise ValueError("FUSION_API_REGIME_EFFECTIVITY_UNVERIFIED: regime effective dates are required in the preflight receipt")
    status = evidence.get("tax_status_search")
    if request.get("operation") == "update":
        if not isinstance(status, dict) or not status.get("existing_effective_from") or "existing_effective_to" not in status:
            raise ValueError("FUSION_API_STATUS_EFFECTIVITY_UNVERIFIED: update requires the exact existing status effective interval")
        candidate_start_value = status["existing_effective_from"]
        candidate_end_value = request.get("effective_to", status["existing_effective_to"])
    else:
        candidate_start_value = request["effective_from"]
        candidate_end_value = request.get("effective_to")
    candidate_start = date.fromisoformat(_date(str(candidate_start_value)).replace("/", "-"))
    candidate_end = date.fromisoformat(_date(str(candidate_end_value)).replace("/", "-")) if candidate_end_value else None
    regime_start = date.fromisoformat(_date(str(regime["effective_from"])).replace("/", "-"))
    regime_end = date.fromisoformat(_date(str(regime["effective_to"])).replace("/", "-")) if regime["effective_to"] else None
    if candidate_start < regime_start or (regime_end and (candidate_end is None or candidate_end > regime_end)) or (candidate_end and regime_end and candidate_end > regime_end):
        requested = f"{candidate_start.isoformat()} through {candidate_end.isoformat() if candidate_end else 'open-ended'}"
        allowed = f"{regime_start.isoformat()} through {regime_end.isoformat() if regime_end else 'open-ended'}"
        raise ValueError(f"INPUT_VALIDATION_REGIME_EFFECTIVITY: requested status period {requested} is outside regime effective period {allowed}; adjust the status dates or select an effective regime")
    subscription = evidence.get("regime_subscription")
    if not isinstance(subscription, dict):
        raise ValueError("FUSION_API_SUBSCRIPTION_UNVERIFIED: regime subscription evidence is required")
    subscription_fields = ("verified", "environment_code", "workflow_run_id", "source_id", "regime_code", "match_count", "owner_type", "owner_reference", "owner_allowed", "requested_date", "effective_from", "effective_to", "same_run_boss_reads")
    if any(key not in subscription for key in subscription_fields) or any(not subscription.get(key) for key in ("environment_code", "workflow_run_id", "source_id", "regime_code", "owner_type", "owner_reference", "requested_date", "effective_from")):
        raise ValueError("FUSION_API_SUBSCRIPTION_UNVERIFIED: regime subscription receipt is incomplete")
    if subscription["verified"] is not True or not isinstance(subscription["match_count"], int) or isinstance(subscription["match_count"], bool) or subscription["match_count"] != 1:
        raise ValueError("FUSION_API_SUBSCRIPTION_UNVERIFIED: exactly one effective regime subscription must be verified")
    if subscription["same_run_boss_reads"] is not True or subscription["workflow_run_id"] != regime_run_id:
        raise ValueError("FUSION_API_READ_RECEIPT_SCOPE: regime and subscription reads must belong to the same current workflow run")
    if subscription["environment_code"] != request.get("target_environment") or subscription["regime_code"] != request.get("tax_regime_code"):
        raise ValueError("AUTH_ENVIRONMENT_IDENTITY: regime subscription must match the requested target and regime")
    if subscription["owner_type"].upper() != request["owner_type"].upper():
        raise ValueError("INPUT_VALIDATION_SUBSCRIPTION_OWNER: subscription receipt owner type does not match the request")
    if subscription["owner_allowed"] is not True:
        raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: requested owner is not allowed by the regime subscription")
    configuration_type = str(subscription.get("configuration_type", "")).upper()
    owner_type = request["owner_type"].upper()
    if owner_type == "GCO" and subscription["owner_reference"] != "GCO":
        raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: global owner mapping does not match GCO")
    if not configuration_type:
        # The target's verified subscription view may not expose configuration
        # type. For GCO, the exact active -99/-99 root row is direct evidence
        # that the regime has a global subscription; this matches the live
        # Manage Tax Statuses workflow and readback evidence.
        if owner_type != "GCO" or subscription.get("first_party_org_id") != "-99" or subscription.get("parent_first_party_org_id") != "-99":
            raise ValueError("FUSION_API_SUBSCRIPTION_UNVERIFIED: configuration type is required unless an exact GCO -99/-99 subscription row is verified")
    elif configuration_type == "COMMON" and owner_type != "GCO":
        raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: Common Configuration permits GCO only")
    elif configuration_type == "COMMON_WITH_PARTY_OVERRIDES" and owner_type not in {"GCO", "OU", "LE"}:
        raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: Common Configuration with Party Overrides requires GCO or Party ownership")
    elif configuration_type == "PARTY_SPECIFIC" and owner_type not in {"OU", "LE"}:
        raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: Party-Specific Configuration requires Party ownership")
    elif configuration_type not in {"COMMON", "COMMON_WITH_PARTY_OVERRIDES", "PARTY_SPECIFIC"}:
        raise ValueError("FUSION_API_SUBSCRIPTION_UNVERIFIED: configuration type is not mapped")
    if owner_type in {"OU", "LE"}:
        party_profile_id = subscription.get("party_tax_profile_id")
        subscribed_profile_id = subscription.get("first_party_org_id")
        if not party_profile_id or not subscribed_profile_id or str(party_profile_id) != str(subscribed_profile_id) or str(subscription["owner_reference"]) != str(party_profile_id):
            raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: first-party profile ID does not match the regime subscriber")
    requested_date = _date(str(candidate_start_value))
    sub_start = date.fromisoformat(_date(str(subscription["effective_from"])).replace("/", "-"))
    sub_end = date.fromisoformat(_date(str(subscription["effective_to"])).replace("/", "-")) if subscription["effective_to"] else None
    if _date(str(subscription["requested_date"])) != requested_date or candidate_start < sub_start or (sub_end and (candidate_end is None or candidate_end > sub_end)):
        requested = f"{candidate_start.isoformat()} through {candidate_end.isoformat() if candidate_end else 'open-ended'}"
        allowed = f"{sub_start.isoformat()} through {sub_end.isoformat() if sub_end else 'open-ended'}"
        raise ValueError(f"INPUT_VALIDATION_SUBSCRIPTION_EFFECTIVITY: requested status period {requested} is outside regime subscription effective period {allowed}; adjust the status dates or select an effective subscription")
    tax = evidence.get("tax_identity")
    required_tax_fields = ("http_status", "match_count", "query_code", "regime_code", "owner_type", "owner_matches_request", "identity_fields_verified", "workflow_run_id", "same_run_boss_reads")
    if not isinstance(tax, dict) or any(key not in tax for key in required_tax_fields):
        raise ValueError("FUSION_API_TAX_UNVERIFIED: exact parent-Tax identity receipt is required")
    if tax["http_status"] != 200 or tax["query_code"] != request.get("tax") or tax["regime_code"] != request.get("tax_regime_code"):
        raise ValueError("FUSION_API_TAX_MISMATCH: parent Tax must match the requested Tax and regime")
    if tax["match_count"] == 0:
        raise ValueError("FUSION_API_TAX_MISMATCH: exact parent Tax was not found for the requested Tax and regime")
    if tax["match_count"] != 1:
        raise ValueError("FUSION_API_TAX_MISMATCH: exactly one parent Tax must match the requested Tax and regime")
    if tax["owner_matches_request"] is not True or (isinstance(tax.get("owner_type"), str) and tax["owner_type"].upper() != request["owner_type"].upper()):
        actual_owner = str(tax.get("owner_type") or "unverified")
        requested_owner = request["owner_type"].upper()
        if requested_owner == "OU":
            requested_owner = f"BU '{request.get('bu_name', '')}' (OU)"
        elif requested_owner == "LE":
            requested_owner = f"legal entity '{request.get('legal_entity_identifier', '')}' (LE)"
        raise ValueError(
            "FUSION_API_TAX_CONTENT_OWNER_MISMATCH: "
            f"Tax '{request['tax']}' has content owner {actual_owner}, but the requested Tax Status owner is {requested_owner}. "
            "Use a Tax with the intended content owner, or select the Tax's content owner."
        )
    if not isinstance(tax["match_count"], int) or isinstance(tax["match_count"], bool) or tax["match_count"] != 1 or tax["identity_fields_verified"] is not True or tax["owner_matches_request"] is not True or not isinstance(tax["owner_type"], str) or tax["owner_type"].upper() != request["owner_type"].upper():
        raise ValueError("FUSION_API_TAX_MISMATCH: exactly one parent Tax must match the requested regime and content owner")
    if tax["same_run_boss_reads"] is not True or tax["workflow_run_id"] != regime_run_id:
        raise ValueError("FUSION_API_READ_RECEIPT_SCOPE: parent-Tax read must belong to the same current workflow run")
    required_status = ("query_code", "page_count", "pagination_complete", "response_fields_verified", "identity_fields_present", "ambiguity_free", "exact_composite_match_count", "workflow_run_id", "same_run_boss_reads")
    if not isinstance(status, dict) or any(key not in status for key in required_status):
        raise ValueError("INPUT_VALIDATION_STATUS_SEARCH: status search receipt is incomplete")
    if status["query_code"] != request.get("tax_status_code"):
        raise ValueError("INPUT_VALIDATION_STATUS_SEARCH: status search must use the exact requested code")
    if status["same_run_boss_reads"] is not True or status["workflow_run_id"] != regime_run_id:
        raise ValueError("FUSION_API_READ_RECEIPT_SCOPE: status read must belong to the same current workflow run")
    if not isinstance(status["page_count"], int) or status["page_count"] < 1 or status["pagination_complete"] is not True:
        raise ValueError("TRANSPORT_PAGINATION_INCOMPLETE: taxStatuses pages must be read to completion")
    if status["response_fields_verified"] is not True or status["identity_fields_present"] is not True:
        raise ValueError("FUSION_API_RESPONSE_INCOMPLETE: regime, tax, and content-owner fields are required")
    if status["ambiguity_free"] is not True:
        raise ValueError("FUSION_API_AMBIGUOUS: status result identity is ambiguous")
    matches = status["exact_composite_match_count"]
    if not isinstance(matches, int) or matches < 0:
        raise ValueError("INPUT_VALIDATION_STATUS_SEARCH: exact composite match count must be a nonnegative integer")
    if matches > 1:
        raise ValueError("FUSION_API_AMBIGUOUS: multiple records match regime, tax, status code, and owner")
    if request.get("operation") == "update" and matches != 1:
        raise ValueError("FUSION_API_STATUS_UPDATE_MISSING: update requires exactly one existing status matching regime, tax, status code, and owner")
    if request.get("operation") != "update" and matches == 1:
        raise ValueError("FUSION_API_DUPLICATE: exact status composite already exists; use the restricted update path")
    if request["owner_type"].upper() == "OU":
        bu = evidence.get("business_unit")
        if not isinstance(bu, dict) or bu.get("match_count") != 1 or bu.get("environment_code") != request.get("target_environment") or bu.get("name") != request.get("bu_name") or not bu.get("enterprise_id"):
            raise ValueError("FUSION_API_OWNER_UNVERIFIED: exact BU name must resolve once with EnterpriseId")
        if bu.get("enterprise_id") != request.get("enterprise_id"):
            raise ValueError("INPUT_VALIDATION_OWNER_MISMATCH: use the resolved EnterpriseId; BusinessUnitId is not a substitute")
        if str(bu.get("party_tax_profile_id", "")) != str(evidence["regime_subscription"].get("first_party_org_id", "")):
            raise ValueError("FUSION_API_SUBSCRIPTION_OWNER: BU first-party profile ID does not match the regime subscriber")
        if "business_unit_id_as_enterprise_id" in bu:
            raise ValueError("INPUT_VALIDATION_OWNER_MISMATCH: BusinessUnitId cannot populate EnterpriseId")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, required=True, help="Same-task template under the active project or this task's noship test runs")
    parser.add_argument("--input", type=Path, required=True, help="Single status JSON object or {\"records\":[create objects...]}; use the active project or this task's noship test runs")
    parser.add_argument("--preflight", type=Path, required=True, help="Sanitized receipt(s) under the active project or this task's noship test runs; no credentials or tokens")
    parser.add_argument("--existing-row", type=Path, help="Exact 44-column export under the active project or this task's noship test runs")
    parser.add_argument("--output", type=Path, required=True, help="New candidate ZIP under project artifacts/exports/baselines/decisions/blueprints or this task's noship test runs")
    parser.add_argument("--diagnostic-output", type=Path, required=True, help="New sanitized diagnostic under an approved project artifact or this task's noship test runs")
    args = parser.parse_args()
    diagnostic_is_safe = False
    try:
        args.template = validate_input_file(args.template, "manage-tax-statuses", label="Template")
        args.input = validate_input_file(args.input, "manage-tax-statuses", label="Input")
        args.preflight = validate_input_file(args.preflight, "manage-tax-statuses", label="Preflight evidence")
        if args.existing_row:
            args.existing_row = validate_input_file(args.existing_row, "manage-tax-statuses", label="Existing row")
        ensure_output_absent(args.diagnostic_output, "manage-tax-statuses", label="diagnostic output")
        require_single_workspace((args.template, args.input, args.preflight, args.existing_row,
                                  args.output, args.diagnostic_output), "manage-tax-statuses")
        diagnostic_is_safe = True
        ensure_output_absent(args.output, "manage-tax-statuses", label="candidate output")
        request = json.loads(read_bytes(args.input, "manage-tax-statuses", label="Input").decode("utf-8"))
        evidence = json.loads(read_bytes(args.preflight, "manage-tax-statuses", label="Preflight evidence").decode("utf-8"))
        existing_row = json.loads(read_bytes(args.existing_row, "manage-tax-statuses", label="Existing row").decode("utf-8")) if args.existing_row else None
        result = build(args.template, request, args.output, preflight=evidence, existing_row=existing_row)
        record = {"status": "candidate_built", "status_code": "SUCCESS", "task_code": TASK_CODE, "operation": result["operation"], "status_row_count": result["statusRowCount"], "translation_row_count": result["translationRowCount"], "target_environment": result["target_environment"], "environment_origin": result["environment_origin"], "artifact_refs": [str(args.template), str(args.input), str(args.preflight), str(args.output)], "candidateSha256": result["candidateSha256"], "message": "Offline ZIP integrity checks passed; Data Loader validation and import remain governed external steps."}
        write_bytes_no_replace(args.diagnostic_output, (json.dumps(record, indent=2) + "\n").encode("utf-8"), "manage-tax-statuses", label="diagnostic output")
        print(json.dumps(result, indent=2))
        return 0
    except Exception as exc:
        message = str(exc)
        prefix = message.partition(":")[0]
        code_map = {
            "INPUT_VALIDATION": "INPUT_VALIDATION",
            "CATALOG_MISMATCH": "CATALOG_MISMATCH",
            "AUTHENTICATION": "AUTHENTICATION",
            "TRANSPORT": "TRANSPORT_ENVIRONMENT",
            "FUSION_API": "FUSION_API_ERROR",
            "FUSION_API_READ_RECEIPT_SCOPE": "FUSION_API_ERROR",
            "PROCESS_TIMEOUT": "PROCESS_TIMEOUT",
            "PROCESS_FAILED": "PROCESS_FAILED",
            "ARTIFACT_PERSISTENCE": "ARTIFACT_PERSISTENCE",
            "APPROVAL_BLOCKER": "APPROVAL_BLOCKER",
        }
        code = code_map.get(prefix, "CATALOG_MISMATCH" if isinstance(exc, BadZipFile) else "ARTIFACT_PERSISTENCE" if isinstance(exc, (OSError, FileExistsError)) else "INPUT_VALIDATION")
        record = {"status": "blocked", "status_code": code, "task_code": TASK_CODE, "stage": "offline_candidate_build", "failure_class": code.lower(), "message": message[:1000], "recommended_action": "Correct the identified input or resolve the governed workflow blocker, then prepare a new run-specific diagnostic and candidate path.", "artifact_refs": [str(args.template), str(args.input), str(args.preflight), str(args.output)]}
        try:
            if not diagnostic_is_safe:
                raise ValueError("Diagnostic path did not pass approved-root validation.")
            write_bytes_no_replace(args.diagnostic_output, (json.dumps(record, indent=2) + "\n").encode("utf-8"), "manage-tax-statuses", label="diagnostic output")
        except (OSError, ValueError) as diagnostic_error:
            print(json.dumps({"status_code": "ARTIFACT_PERSISTENCE", "message": "Could not persist the required diagnostic record; stop and repair the project artifact path."}), file=sys.stderr)
            return 2
        print(json.dumps(record, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
