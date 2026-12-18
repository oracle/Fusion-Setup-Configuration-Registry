#!/usr/bin/env python3
"""Build a Manage Expense Report Templates FSM import ZIP from a fresh export."""

from __future__ import annotations
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from artifact_publication import publish_files, publish_json

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from copy import deepcopy
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
import reference_values


TASK_CODE = "EXM_MANAGE_EXPENSE_REPORT_TEMPLATES"
TEMPLATE_MEMBER = "EXM_EXPENSE_TEMPLATE.csv"
TYPE_MEMBER = "EXM_EXPENSE_TYPE.csv"
ITEMIZATION_MEMBER = "EXM_EXPENSE_TYPE_ITEMIZATION.csv"
PROJECT_MEMBER = "EXM_PROJECT_EXP_TYPE_MAP.csv"
CARD_MAPPING_MEMBER = "EXM_CARD_EXP_TYPE_MAP.csv"
POLICY_ASSIGNMENT_MEMBER = "ORA_EXM_POL_EXP_TYPE_MAP.csv"
POLICY_TASK_CODE = "ORA_EXM_MANAGE_POLICIES_BY_EXPENSE_CATEGORY"
POLICY_FAMILIES = {
    "ACCOMMODATIONS": ("ORA_EXM_ACCOM_POLICY.csv", "/AccomVO/AccomVORow"),
    "AIRFARE": ("ORA_EXM_AIRFARE_POLICY.csv", "/AirfareVO/AirfareVORow"),
    "CAR_RENTAL": ("ORA_EXM_CARRENTAL_POLICY.csv", "/CarRentalVO/CarRentalVORow"),
    "ENTERTAINMENT": ("ORA_EXM_ENTERTAINMENT_POLICY.csv", "/EntertainmentVO/EntertainmentVORow"),
    "MEALS": ("ORA_EXM_MEALS_POLICY.csv", "/MealsVO/MealsVORow"),
    "MILEAGE": ("ORA_EXM_MILEAGE_POLICY.csv", "/MileageVO/MileageVORow"),
    "MISC": ("ORA_EXM_MISCELLANEOUS_POLICY.csv", "/MiscVO/MiscVORow"),
    "PER_DIEM": ("ORA_EXM_PERDIEM_POLICY.csv", "/PerDiemVO/PerDiemVORow"),
}
ORG_SETTINGS_MEMBER = "EXM_ORG_SETTING.csv"
DEFAULT_TEMPLATE_SETTING = "DFLT_CC_EXP_TEMPLATE_ID"
TEMPLATE_CARD_CONTROLS = {"enable_card_mapping", "fallback_card_expense_type"}
PROJECT_TYPE_CONTROLS = {"project_use", "expenditure_type_name"}
PROJECT_TYPE_COLUMNS = {"EnableProjectsFlag", "ExpenditureTypeName", "RcptRequiredProjFlag"}
PROJECT_REFERENCE_COLUMNS = ("ClassificationCode", "EffectiveStartDate", "EffectiveEndDate", "SysEffectiveDate")
METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
REQUIRED_MEMBERS = {TEMPLATE_MEMBER, TYPE_MEMBER, METADATA_MEMBER}
WHO_COLUMNS = {
    "CreatedBy",
    "CreationDate",
    "LastUpdatedBy",
    "LastUpdateDate",
    "LastUpdateLogin",
}
TEMPLATE_FIELDS = {
    "description": "Description",
    "start_date": "StartDate",
    "inactive_date": "InactiveDate",
}
TYPE_FIELDS = {
    "description": "Description",
    "start_date": "StartDate",
    "end_date": "EndDate",
    "tax_classification_code": "TaxClassificationCode",
    "category_code": "CategoryCode",
    "ledger_name": "LedgerName",
    "expenditure_type_name": "ExpenditureTypeName",
    "tax_product_category_code": "TaxProductCategoryCode",
}
TEMPLATE_RECEIPT_FIELDS = {
    "cash_receipt_required": "CashReceiptReqFlag",
    "cash_receipt_threshold": "CashReceiptReqLimit",
    "allow_missing_receipt": "AllowRcptMissingFlag",
    "negative_line_receipt_required": "NegativeRcptReqFlag",
    "receipt_warning": "DispRcptViolationFlag",
}
TYPE_RECEIPT_FIELDS = {
    "cash_receipt_required": "ReceiptRequiredFlag",
    "cash_receipt_threshold": "ReceiptThreshold",
    "negative_line_receipt_required": "NegativeRcptReqCode",
    "project_receipt_required": "RcptRequiredProjFlag",
    "receipt_warning": "DispRcptViolationFlag",
}
TEMPLATE_CARD_RECEIPTS = {
    "card_receipt_required": "CcReceiptReqFlag",
    "card_receipt_threshold": "CcReceiptReqLimit",
}
TYPE_CARD_RECEIPTS = {
    "card_receipt_required": "CcReceiptRequiredFlag",
    "card_receipt_threshold": "CcReceiptThreshold",
}
TEMPLATE_BEHAVIOR_FIELDS = {
    "description": "DescriptionBehaviourCode",
    "expense_location": "LocationBehaviourCode",
    "merchant_name": "MerchantBehaviourCode",
    "number_of_days": "NumOfDaysBehaviourCode",
}
TYPE_BEHAVIOR_FIELDS = TEMPLATE_BEHAVIOR_FIELDS
BEHAVIOR_CODES = {
    "required": "REQUIRED",
    "optional": "ENABLED",
    "enabled": "ENABLED",
    "hidden": "DISABLED",
    "disabled": "DISABLED",
    "no override": "",
    "none": "",
    "blank": "",
}
ITEMIZATION_CODES = {
    "required": "REQUIRED",
    "optional": "ENABLED",
    "enabled": "ENABLED",
    "not required": "DISABLED",
    "disabled": "DISABLED",
}
DATE_KEYS = {"start_date", "inactive_date", "end_date"}
NUMBER_KEYS = {"cash_receipt_threshold", "card_receipt_threshold"}
SIMPLE_FIELD_LIMITS = {
    "description": 240,
    "tax_classification_code": 30,
    "category_code": 30,
    "tax_product_category_code": 240,
    "expenditure_type_name": 240,
}


class CandidateBuildError(ValueError):
    """The baseline or normalized design cannot produce a safe candidate."""


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return sha256_bytes(encoded)


def require_text(value: Any, label: str, *, maximum: int | None = None) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CandidateBuildError(f"{label} must be a nonblank string.")
    result = value.strip()
    if maximum is not None and len(result) > maximum:
        raise CandidateBuildError(f"{label} exceeds the {maximum}-character limit.")
    return result


def optional_text(value: Any, label: str, *, maximum: int | None = None) -> str:
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        raise CandidateBuildError(f"{label} must be a string or null.")
    result = value.strip()
    if maximum is not None and len(result) > maximum:
        raise CandidateBuildError(f"{label} exceeds the {maximum}-character limit.")
    return result


def require_keys(value: dict[str, Any], required: set[str], label: str) -> None:
    missing = sorted(required - set(value))
    if missing:
        raise CandidateBuildError(f"{label} is missing normalized fields: {', '.join(missing)}")


def reject_unknown(value: dict[str, Any], allowed: set[str], label: str) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise CandidateBuildError(f"{label} contains unsupported fields: {', '.join(unknown)}")


def validate_resulting_row(row: dict[str, str], *, template: bool, label: str) -> None:
    """Validate final values, including values retained from an edit baseline."""
    start = row.get("StartDate", "")
    if not start:
        raise CandidateBuildError(f"{label}.start_date is required; select an explicit date.")
    start = date_value(start, f"{label}.start_date")
    end = row.get("InactiveDate" if template else "EndDate", "")
    if end and date_value(end, f"{label}.end_date") < start:
        raise CandidateBuildError(f"{label} end date cannot precede start date.")
    required = row.get("CashReceiptReqFlag" if template else "ReceiptRequiredFlag")
    threshold = row.get("CashReceiptReqLimit" if template else "ReceiptThreshold")
    if required == "Y" and not threshold:
        raise CandidateBuildError(f"{label}.cash_receipt_threshold is required when the resulting receipt flag is Yes.")
    if threshold:
        number(threshold, f"{label}.cash_receipt_threshold")
    if not template and row.get("EnableProjectsFlag") == "Y" and not row.get("ExpenditureTypeName"):
        raise CandidateBuildError(f"{label} requires a resolved default project expenditure type when Projects is Enabled.")


def flag(value: Any, label: str) -> str:
    if isinstance(value, bool):
        return "Y" if value else "N"
    if isinstance(value, str):
        normalized = value.strip().casefold()
        if normalized in {"yes", "y", "true"}:
            return "Y"
        if normalized in {"no", "n", "false"}:
            return "N"
    raise CandidateBuildError(f"{label} must be Yes/No or a Boolean.")


def number(value: Any, label: str) -> str:
    if value is None or value == "":
        return ""
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise CandidateBuildError(f"{label} must be a valid number or null.") from error
    if not parsed.is_finite():
        raise CandidateBuildError(f"{label} must be a finite number.")
    return format(parsed, "f")


def date_value(value: Any, label: str) -> str:
    if value is None or value == "":
        return ""
    text = require_text(value, label)
    match = re.fullmatch(r"(\d{4})[-/](\d{2})[-/](\d{2})", text)
    if not match:
        raise CandidateBuildError(f"{label} must use YYYY-MM-DD.")
    year, month, day = (int(part) for part in match.groups())
    try:
        date(year, month, day)
    except ValueError as error:
        raise CandidateBuildError(f"{label} is not a valid calendar date.") from error
    return f"{year:04d}/{month:02d}/{day:02d}"


def expense_type_start_date(row, label):
    start = date_value(row["StartDate"], f"{label}.start_date")
    if not start:
        raise CandidateBuildError(f"{label}.start_date is required to validate the expense type.")
    return date.fromisoformat(start.replace("/", "-"))


def expense_type_effective_on(row, label):
    return max(datetime.now(timezone.utc).date(), expense_type_start_date(row, label))


def behavior(value: Any, label: str) -> str:
    text = require_text(value, label).casefold()
    if text not in BEHAVIOR_CODES:
        raise CandidateBuildError(f"{label} must be Required, Optional, Hidden, No override, or Blank.")
    return BEHAVIOR_CODES[text]


def omit_blank_behavior_values(values: dict[str, Any]) -> dict[str, Any]:
    """Normalize the workbook's Blank dropdown choice to an omitted input."""
    return {
        key: value
        for key, value in values.items()
        if not (isinstance(value, str) and value.strip().casefold() == "blank")
    }


def itemization(value: Any, label: str) -> str:
    text = require_text(value, label).casefold()
    if text not in ITEMIZATION_CODES:
        raise CandidateBuildError(f"{label} must be Disabled, Enabled, or Required.")
    return ITEMIZATION_CODES[text]


def read_json_object(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CandidateBuildError(f"{label} is unreadable JSON: {path}") from error
    if not isinstance(value, dict):
        raise CandidateBuildError(f"{label} must contain a JSON object.")
    return value


def validate_member_name(name: str) -> None:
    member = PurePosixPath(name)
    if member.is_absolute() or ".." in member.parts or name.endswith("/"):
        raise CandidateBuildError(f"Unsafe or unsupported ZIP member path: {name}")
    if len(member.parts) != 1:
        raise CandidateBuildError(f"FSM ZIP members must be at the archive root: {name}")


def read_baseline(source: Path | bytes) -> tuple[list[zipfile.ZipInfo], dict[str, bytes]]:
    if isinstance(source, Path) and not source.is_file():
        raise CandidateBuildError(f"Baseline ZIP does not exist: {source}")
    try:
        with zipfile.ZipFile(io.BytesIO(source) if isinstance(source, bytes) else source) as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            if len(names) != len(set(names)):
                raise CandidateBuildError("Baseline ZIP contains duplicate member names.")
            for name in names:
                validate_member_name(name)
            missing = sorted(REQUIRED_MEMBERS - set(names))
            if missing:
                raise CandidateBuildError(f"Baseline ZIP is missing required members: {', '.join(missing)}")
            bad = archive.testzip()
            if bad:
                raise CandidateBuildError(f"Baseline ZIP integrity failed for member: {bad}")
            return infos, {name: archive.read(name) for name in names}
    except zipfile.BadZipFile as error:
        raise CandidateBuildError("Baseline is not a valid ZIP archive.") from error


def read_csv_member(content: bytes, name: str) -> tuple[list[str], list[dict[str, str]]]:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise CandidateBuildError(f"{name} must use UTF-8 encoding.") from error
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise CandidateBuildError(f"{name} has a missing or duplicate CSV header.")
    rows: list[dict[str, str]] = []
    for row_number, row in enumerate(reader, start=2):
        if None in row:
            raise CandidateBuildError(f"{name} row {row_number} has more values than the header.")
        rows.append({field: row.get(field, "") or "" for field in reader.fieldnames})
    return list(reader.fieldnames), rows


def write_csv_member(fields: list[str], rows: list[dict[str, str]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="raise", lineterminator="\r\n", quoting=csv.QUOTE_ALL)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def require_columns(fields: list[str], required: set[str], member: str) -> None:
    missing = sorted(required - set(fields))
    if missing:
        raise CandidateBuildError(f"{member} is missing required columns: {', '.join(missing)}")


def blank_row(fields: list[str]) -> dict[str, str]:
    return {field: "" for field in fields}


def matching_indexes(rows: list[dict[str, str]], **criteria: str) -> list[int]:
    return [
        index
        for index, row in enumerate(rows)
        if all((row.get(field) or "").strip().casefold() == value.strip().casefold() for field, value in criteria.items())
    ]


def apply_simple_fields(row: dict[str, str], source: dict[str, Any], mapping: dict[str, str], prefix: str) -> None:
    for key, column in mapping.items():
        if key not in source:
            continue
        value = source[key]
        if key in DATE_KEYS:
            row[column] = date_value(value, f"{prefix}.{key}")
        else:
            row[column] = optional_text(
                value,
                f"{prefix}.{key}",
                maximum=SIMPLE_FIELD_LIMITS.get(key),
            )


def apply_receipt_fields(
    row: dict[str, str], source: dict[str, Any], mapping: dict[str, str], prefix: str
) -> None:
    for key, column in mapping.items():
        if key not in source:
            continue
        row[column] = (
            number(source[key], f"{prefix}.{key}")
            if key in NUMBER_KEYS
            else ("" if source[key] is None else flag(source[key], f"{prefix}.{key}"))
        )
    # Validate the resulting row below: an Edit may retain an existing threshold.


def apply_behavior_fields(
    row: dict[str, str], source: dict[str, Any], mapping: dict[str, str], prefix: str
) -> None:
    for key, column in mapping.items():
        if key in source:
            row[column] = "" if source[key] is None else behavior(source[key], f"{prefix}.{key}")


def require_cash_only(row: dict[str, str], label: str) -> None:
    """Do not silently convert selected card-enabled records into cash-only ones."""
    flags = ("EnableCcMappingFlag", "CcReceiptReqFlag", "CcReceiptRequiredFlag")
    refs = ("CcReceiptReqLimit", "CcReceiptThreshold", "ExpenseTypeName", "VirtualCardProgramId", "VirtualCardProgramName")
    if any(row.get(k, "").upper() not in {"", "N"} for k in flags) or any(row.get(k, "") for k in refs):
        raise CandidateBuildError(f"{label} has corporate-card configuration and is outside this cash-only edit workflow.")


def apply_card_receipts(row, receipt_rules, columns, label):
    supplied = {key: receipt_rules[key] for key in columns if key in receipt_rules}
    if not supplied:
        return
    require_columns(list(row), set(columns.values()), label)
    if "card_receipt_required" in supplied and supplied["card_receipt_required"] is None:
        raise CandidateBuildError(f"{label}.card_receipt_required cannot be cleared.")
    apply_receipt_fields(row, supplied, columns, label)
    if row[columns["card_receipt_required"]] == "Y" and not row[columns["card_receipt_threshold"]]:
        raise CandidateBuildError(f"{label}.card_receipt_threshold is required when the resulting card receipt flag is Yes.")
    if row[columns["card_receipt_threshold"]]:
        number(row[columns["card_receipt_threshold"]], f"{label}.card_receipt_threshold")


def has_card_receipts(record):
    if not isinstance(record, dict):
        return False
    receipt_rules = record.get("receipt_rules")
    return isinstance(receipt_rules, dict) and not TYPE_CARD_RECEIPTS.keys().isdisjoint(receipt_rules)


def has_project_controls(item):
    receipt_rules = item.get("receipt_rules")
    return (not PROJECT_TYPE_CONTROLS.isdisjoint(item)
            or isinstance(receipt_rules, dict) and "project_receipt_required" in receipt_rules)


def seed_category_map(seed_reference_path: Path) -> dict[str, str]:
    """Read category-code hints from the task-local Markdown seed table."""
    try:
        source = seed_reference_path.read_text(encoding="utf-8")
    except OSError as error:
        raise CandidateBuildError(
            f"Unable to read expense template seed reference {seed_reference_path}: {error}"
        ) from error

    section_match = re.search(
        r"^### Category Type Seed Data\s*$([\s\S]*?)(?=^## |\Z)",
        source,
        flags=re.MULTILINE,
    )
    if section_match is None:
        raise CandidateBuildError(
            "Expense template seed reference lacks the Category Type Seed Data section."
        )

    expected_columns = ["Seed ID", "Display Name", "Category Value", "Category Code"]
    header_found = False
    result: dict[str, str] = {}
    for line in section_match.group(1).splitlines():
        if not line.startswith("|"):
            continue
        columns = [column.strip() for column in line.strip().strip("|").split("|")]
        if columns[:4] == expected_columns:
            header_found = True
            continue
        if not header_found or not columns or all(re.fullmatch(r":?-{3,}:?", column) for column in columns):
            continue
        if len(columns) < 4:
            raise CandidateBuildError(
                "Expense template seed reference has an incomplete Category Type Seed Data row."
            )
        display_name, category_value, category_code = columns[1:4]
        category_code = category_code.strip("`").strip().upper()
        if not display_name or not category_value or not category_code:
            raise CandidateBuildError(
                "Expense template seed reference has a Category Type Seed Data row with a missing display name, category value, or category code."
            )
        for key in (display_name, category_value):
            result[key.casefold()] = category_code

    if not header_found:
        raise CandidateBuildError(
            "Expense template seed reference lacks the Category Type Seed Data table header."
        )
    if not result:
        raise CandidateBuildError(
            "Expense template seed reference has no Category Type Seed Data rows."
        )
    return result


def resolve_category_code(
    value: dict[str, Any], available: set[str], seed_map: dict[str, str], label: str,
    *, require_explicit: bool = False,
) -> str:
    explicit = value.get("category_code")
    category_value = value.get("category_value")
    if explicit is None and (category_value is None or category_value == ""):
        return ""
    if explicit is not None:
        code = require_text(explicit, f"{label}.category_code", maximum=30)
    else:
        if require_explicit:
            raise CandidateBuildError(f"{label} requires an explicitly resolved category_code; a category label is not an import code.")
        submitted = require_text(category_value, f"{label}.category_value", maximum=80)
        normalized = re.sub(r"[^A-Z0-9]+", "_", submitted.upper()).strip("_")
        if normalized in available:
            code = normalized
        else:
            code = seed_map.get(submitted.casefold(), "")
    if not code or code not in available:
        choices = ", ".join(sorted(available)) or "(none)"
        raise CandidateBuildError(
            f"{label} category does not resolve to an active destination lookup code. Available codes: {choices}."
        )
    return code


def changed_fields(before: dict[str, str] | None, after: dict[str, str]) -> dict[str, dict[str, str]]:
    if before is None:
        return {key: {"before": "", "after": value} for key, value in after.items() if value}
    return {
        key: {"before": before.get(key, ""), "after": value}
        for key, value in after.items()
        if before.get(key, "") != value
    }


def row_hash(row: dict[str, str], fields: list[str]) -> str:
    return canonical_json_sha256([row.get(field, "") for field in fields])


def build_template_row(
    fields: list[str], rows: list[dict[str, str]], business_unit: str, template: dict[str, Any],
    operation: str, label: str, *, cash_only: bool = False, allow_card: bool = False,
) -> tuple[dict[str, str], dict[str, str] | None, int | None]:
    reject_unknown(template, {
        "operation", "business_unit", "name", "match_name", "expense_types",
        "default_template_intent", "receipt_rules", "field_behaviors", *TEMPLATE_FIELDS,
    } | (TEMPLATE_CARD_CONTROLS if allow_card else set()), label)
    name = require_text(template.get("name"), f"{label}.name", maximum=80)
    match_name = require_text(template.get("match_name", name), f"{label}.match_name", maximum=80)
    matches = matching_indexes(rows, BuName=business_unit, Name=match_name)
    if operation == "create":
        if matches:
            raise CandidateBuildError(f"Template {name!r} already exists for business unit {business_unit!r}.")
        row = blank_row(fields)
        before = None
        index = None
        require_keys(
            template,
            {
                "description",
                "start_date",
                "inactive_date",
                "default_template_intent",
                "receipt_rules",
                "field_behaviors",
            },
            f"Create {label}",
        )
    else:
        if len(matches) != 1:
            raise CandidateBuildError(
                f"Edit requires exactly one template match for {match_name!r} in {business_unit!r}; found {len(matches)}."
            )
        if name.casefold() != match_name.casefold():
            raise CandidateBuildError("Template rename is unsupported because related mapping identities must remain preserved.")
        index = matches[0]
        before = deepcopy(rows[index])
        row = deepcopy(before)
        if cash_only and not allow_card:
            require_cash_only(before, label)
    if before is None:
        row["BuName"] = business_unit
        row["Name"] = name
    apply_simple_fields(row, template, TEMPLATE_FIELDS, label)
    receipt_rules = template.get("receipt_rules", {})
    field_behaviors = template.get("field_behaviors", {})
    if not isinstance(receipt_rules, dict) or not isinstance(field_behaviors, dict):
        raise CandidateBuildError(f"{label} receipt_rules and field_behaviors must be JSON objects.")
    permitted_receipts = TEMPLATE_RECEIPT_FIELDS | (TEMPLATE_CARD_RECEIPTS if allow_card else {})
    reject_unknown(receipt_rules, set(permitted_receipts), f"{label}.receipt_rules")
    reject_unknown(field_behaviors, set(TEMPLATE_BEHAVIOR_FIELDS), f"{label}.field_behaviors")
    field_behaviors = omit_blank_behavior_values(field_behaviors)
    if cash_only and operation == "edit":
        if any(v is None for k, v in receipt_rules.items() if k not in NUMBER_KEYS) or any(v is None for v in field_behaviors.values()):
            raise CandidateBuildError("Edit controls are not nullable; omit unchanged controls instead of clearing them.")
    if operation == "create":
        require_keys(receipt_rules, set(TEMPLATE_RECEIPT_FIELDS), f"Create {label} receipt_rules")
        require_keys(field_behaviors, set(TEMPLATE_BEHAVIOR_FIELDS), f"Create {label} field_behaviors")
    apply_receipt_fields(row, receipt_rules, TEMPLATE_RECEIPT_FIELDS, f"{label}.receipt_rules")
    apply_behavior_fields(row, field_behaviors, TEMPLATE_BEHAVIOR_FIELDS, f"{label}.field_behaviors")
    if cash_only and any(isinstance(v, str) and v.strip().casefold() in {"no override", "none"} for v in field_behaviors.values()):
        raise CandidateBuildError("Template field behaviors do not accept No override.")
    default_intent = template.get("default_template_intent")
    if default_intent not in (None, "", False, "No", "no", "N", "n"):
        raise CandidateBuildError("Setting the default template requires a verified default-setting import route.")
    if operation == "create":
        row.update(
            {
                **{column: value for column, value in {
                    "CcReceiptReqLimit": "", "CcReceiptReqFlag": "N",
                    "EnableCcMappingFlag": "N", "ExpenseTypeName": "",
                }.items() if column in row},
                **{column: "" for column in WHO_COLUMNS if column in row},
            }
        )
    if allow_card:
        apply_card_receipts(row, receipt_rules, TEMPLATE_CARD_RECEIPTS, label)
    validate_resulting_row(row, template=True, label=label)
    return row, before, index


def apply_template_card_controls(template, row, before, template_rows, baseline_types, members, schema, label):
    if before is None:
        raise CandidateBuildError(f"{label}: card mapping controls require an existing template.")
    template_schema = schema.get(TEMPLATE_MEMBER, {})
    if (template_schema.get("node_path") != "/ExpenseTemplateVO/ExpenseTemplateVORow"
            or not {"EnableCcMappingFlag", "ExpenseTypeName"} <= set(template_schema.get("attributes", []))):
        raise CandidateBuildError(f"{label}: the fresh export does not verify the template card controls.")
    requested_flag = flag(template["enable_card_mapping"], f"{label}.enable_card_mapping") if "enable_card_mapping" in template else None
    disabling = requested_flag == "N"
    if disabling and "fallback_card_expense_type" in template:
        raise CandidateBuildError(f"{label}: leave the fallback blank when disabling card mapping.")
    if disabling and before["EnableCcMappingFlag"] == "N":
        return
    bu, name = before["BuName"], before["Name"]
    if requested_flag is not None and before["EnableCcMappingFlag"] != requested_flag:
        if before["EnableCcMappingFlag"] not in {"Y", "N"}:
            raise CandidateBuildError(f"{label}: the existing card mapping flag must be Yes or No.")
        org_schema = schema.get(ORG_SETTINGS_MEMBER, {})
        if org_schema.get("node_path") != "/OrgSettingVO/OrgSettingVORow":
            raise CandidateBuildError(f"{label}: the fresh export must verify the BU default-template setting.")
        fields, settings = read_csv_member(members[ORG_SETTINGS_MEMBER], ORG_SETTINGS_MEMBER)
        require_columns(fields, {"BuName", "SettingCode", "SettingValue", "SettingValueDecoded"}, ORG_SETTINGS_MEMBER)
        defaults = [setting for setting in settings if setting["BuName"] == bu
                    and setting["SettingCode"] == DEFAULT_TEMPLATE_SETTING]
        valid_default = (len(defaults) == 1 and defaults[0]["SettingValueDecoded"].strip()
                         and re.fullmatch(r"[1-9][0-9]*", defaults[0]["SettingValue"]))
        if disabling:
            default_name = defaults[0]["SettingValueDecoded"].strip() if valid_default else ""
            if (not default_name or default_name.casefold() == name.casefold()
                    or len(matching_indexes(template_rows, BuName=bu, Name=default_name)) != 1):
                raise CandidateBuildError(f"{label}: disabling requires a verified nondefault template.")
            _, mappings = read_card_mapping_rows(members, schema.get(CARD_MAPPING_MEMBER))
            if matching_indexes(mappings, **{"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": name}):
                raise CandidateBuildError(f"{label}: disabling card mapping with existing mapping rows is outside the qualified scope.")
        elif not valid_default or defaults[0]["SettingValueDecoded"] != name:
            raise CandidateBuildError(f"{label}: activation requires the template to already be the unique BU default.")
        if not disabling and any(other["BuName"] == bu and other["Name"] != name and other["EnableCcMappingFlag"] == "Y"
                                 for other in template_rows):
            raise CandidateBuildError(f"{label}: another template already has card mappings enabled for this BU.")
        if not disabling:
            row["EnableCcMappingFlag"] = "Y"
    if row["EnableCcMappingFlag"] != "Y":
        raise CandidateBuildError(f"{label}: a fallback requires card mapping enabled on the template.")
    fallback = require_text(template.get("fallback_card_expense_type", row["ExpenseTypeName"]),
                            f"{label}.fallback_card_expense_type", maximum=80)
    matches = matching_indexes(baseline_types, **{
        "EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": name,
        "BuName": bu, "TemplateName": name, "Name": fallback,
    })
    if len(matches) != 1:
        raise CandidateBuildError(f"{label}: the fallback must match one existing expense type in this template.")
    if disabling:
        row["EnableCcMappingFlag"] = "N"
    else:
        row["ExpenseTypeName"] = baseline_types[matches[0]]["Name"]


def build_default_template_changes(selected, template_rows, members, schema, design, references):
    """Switch an existing BU default to another existing card-enabled template."""
    org_schema = schema["members"].get(ORG_SETTINGS_MEMBER, {})
    setting_fields = {"BuName", "SettingCode", "SettingValue", "SettingValueDecoded"}
    if (org_schema.get("node_path") != "/OrgSettingVO/OrgSettingVORow"
            or not setting_fields <= set(org_schema.get("attributes", []))):
        raise CandidateBuildError("The fresh export does not verify the business-unit default-template setting schema.")
    fields, settings = read_csv_member(members[ORG_SETTINGS_MEMBER], ORG_SETTINGS_MEMBER)
    _, persisted = read_csv_member(members[TEMPLATE_MEMBER], TEMPLATE_MEMBER)
    changes = []
    seen_bu = set()
    for request in selected:
        bu, name = request["business_unit"], request["name"]
        if bu.casefold() in seen_bu:
            raise CandidateBuildError("Select one default expense template per business unit.")
        seen_bu.add(bu.casefold())
        key = {"BuName": bu, "SettingCode": DEFAULT_TEMPLATE_SETTING}
        setting_matches = matching_indexes(settings, **key)
        if len(setting_matches) != 1:
            raise CandidateBuildError("Changing a default template requires one existing business-unit default setting.")
        idx = setting_matches[0]
        before = settings[idx]
        current = before["SettingValueDecoded"]
        before_rows = matching_indexes(persisted, BuName=bu, Name=name)
        after_rows = matching_indexes(template_rows, BuName=bu, Name=name)
        current_rows = matching_indexes(persisted, BuName=bu, Name=current)
        if any(len(matches) != 1 for matches in (before_rows, after_rows, current_rows)):
            raise CandidateBuildError("The current and proposed defaults must identify existing templates in the business unit.")
        old_target = persisted[before_rows[0]]
        target = template_rows[after_rows[0]]
        if old_target["EnableCcMappingFlag"] != "Y" or target["EnableCcMappingFlag"] != "Y":
            raise CandidateBuildError("The proposed default must already have corporate-card mapping enabled.")
        start = date_value(target["StartDate"], "default template start date")
        end = date_value(target["InactiveDate"], "default template end date")
        today = datetime.now(timezone.utc).date().isoformat().replace("-", "/")
        if not start or start > today or (end and end < today):
            raise CandidateBuildError("The proposed default expense template must be currently effective.")
        try:
            resolved_bu = reference_values.business_unit(references, design["environment"], design["baseline_sha256"], bu)
            live_rows = reference_values.expense_templates(references, design["environment"], design["baseline_sha256"], resolved_bu)
            live_current = reference_values.unique(live_rows, "Name", persisted[current_rows[0]]["Name"], "current default template")
            live_target = reference_values.unique(live_rows, "Name", target["Name"], "proposed default template")
        except ValueError as error:
            raise CandidateBuildError(str(error)) from error
        current_id = str(live_current.get("ExpenseTemplateId"))
        target_id = str(live_target.get("ExpenseTemplateId"))
        if any(not re.fullmatch(r"[1-9][0-9]*", value) for value in (current_id, target_id)):
            raise CandidateBuildError("The destination expense template identifiers are invalid.")
        if current_id != before["SettingValue"] or live_target.get("EnableCcMappingFlag") is not True:
            raise CandidateBuildError("The default setting or proposed template differs from destination identity evidence.")
        if target_id == current_id and live_target["Name"] != live_current["Name"]:
            raise CandidateBuildError("Different default template names resolved to the same destination ID.")
        after = {**before, "SettingValue": target_id, "SettingValueDecoded": live_target["Name"]}
        delta = changed_fields(before, after)
        if delta:
            settings[idx] = after
            changes.append({"member": ORG_SETTINGS_MEMBER, "operation": "edit", "key": key,
                            "row_before_sha256": row_hash(before, fields), "row_after_sha256": row_hash(after, fields),
                            "fields": delta})
    return ({ORG_SETTINGS_MEMBER: write_csv_member(fields, settings)} if changes else {}), changes


def build_type_row(
    fields: list[str], rows: list[dict[str, str]], business_unit: str, template: dict[str, Any],
    template_operation: str, item: dict[str, Any], seed_map: dict[str, str],
    available_categories: set[str], label: str, *, require_explicit_category: bool = False,
    cash_only_no_account_or_projects: bool = False,
    allow_card_receipts: bool = False,
    allow_project_controls: bool = False,
    allow_tax_classification: bool = False,
    preserve_existing_tax_projects: bool = False,
    tax_fields_empty: bool = False,
) -> tuple[str, dict[str, str], dict[str, str] | None, int | None]:
    allowed = {
        "operation", "name", "match_name", "category_value", "account_number", "itemization", "project_use",
        "prepaid", "itemization_only", "flexfield_segments", "receipt_rules", "field_behaviors", *TYPE_FIELDS,
    }
    reject_unknown(item, allowed, f"{label}.expense_type")
    restricted_inputs = {"ledger_name", "flexfield_segments"}
    if not allow_project_controls:
        restricted_inputs |= PROJECT_TYPE_CONTROLS
    if tax_fields_empty:
        restricted_inputs |= {"tax_classification_code", "tax_product_category_code"}
    supplied_restricted = sorted(restricted_inputs & set(item))
    if (cash_only_no_account_or_projects or tax_fields_empty) and supplied_restricted:
        if preserve_existing_tax_projects:
            raise CandidateBuildError(
                f"{label}.expense_type cannot supply {', '.join(supplied_restricted)} in the current workbook format."
            )
        fixed_values = "account_number with a derived ledger and null tax values" if tax_fields_empty else "account_number with a derived ledger"
        raise CandidateBuildError(
            f"{label}.expense_type cannot supply {', '.join(supplied_restricted)}; "
            f"this workbook format imports {fixed_values} with Projects disabled."
        )
    template_name = require_text(template.get("name"), f"{label}.name", maximum=80)
    operation = str(item.get("operation", "create" if template_operation == "create" else "edit")).strip().casefold()
    if operation not in {"create", "edit", "preserve"}:
        raise CandidateBuildError("Expense type operation must be create, edit, or preserve.")
    name = require_text(item.get("name"), f"{label}.expense_types[].name", maximum=80)
    match_name = require_text(item.get("match_name", name), f"{label}.expense_types[].match_name", maximum=80)
    matches = matching_indexes(
        rows,
        **{
            "EXM_EXPENSE_TEMPLATE.BuName": business_unit,
            "EXM_EXPENSE_TEMPLATE.Name": template_name,
            "Name": match_name,
        },
    )
    if operation == "create":
        if matches:
            raise CandidateBuildError(f"Expense type {name!r} already exists under template {template_name!r}.")
        row = blank_row(fields)
        before = None
        index = None
        required_create = {
            "description",
            "start_date",
            "end_date",
            "tax_classification_code",
            "itemization",
            "project_use",
            "ledger_name",
            "expenditure_type_name",
            "prepaid",
            "tax_product_category_code",
            "flexfield_segments",
            "receipt_rules",
            "field_behaviors",
        }
        if cash_only_no_account_or_projects:
            required_create -= {"project_use", "ledger_name", "expenditure_type_name", "flexfield_segments"}
        if tax_fields_empty:
            required_create -= {"tax_classification_code", "tax_product_category_code"}
        if "category_code" not in item:
            required_create.add("category_value")
        require_keys(item, required_create, f"Create expense type {name!r}")
    else:
        if len(matches) != 1:
            raise CandidateBuildError(
                f"{operation.title()} requires exactly one expense type match for {match_name!r}; found {len(matches)}."
            )
        if name.casefold() != match_name.casefold():
            raise CandidateBuildError("Expense type rename is unsupported because related mapping identities must remain preserved.")
        index = matches[0]
        before = deepcopy(rows[index])
        row = deepcopy(before)
        if require_explicit_category and not (allow_card_receipts or allow_project_controls or allow_tax_classification):
            require_cash_only(before, label)
        if operation == "preserve":
            if set(item) - {"operation", "name", "match_name"}:
                raise CandidateBuildError("A preserved expense type cannot also contain requested changes.")
            return operation, row, before, index
    if before is None:
        row.update({
            "EXM_EXPENSE_TEMPLATE.BuName": business_unit,
            "EXM_EXPENSE_TEMPLATE.Name": template_name,
            "BuName": business_unit,
            "TemplateName": template_name,
            "Name": name,
        })
    type_label = f"{label}.expense_types[{name}]"
    if require_explicit_category and operation == "edit" and any(k in item and item[k] is None for k in ("itemization", "project_use", "prepaid", "itemization_only")):
        raise CandidateBuildError("Edit controls are not nullable; omit unchanged controls instead of clearing them.")
    apply_simple_fields(row, item, TYPE_FIELDS, type_label)
    if "category_code" in item or "category_value" in item:
        row["CategoryCode"] = resolve_category_code(item, available_categories, seed_map, type_label,
                                                   require_explicit=require_explicit_category)
    if "itemization" in item:
        row["ItemizationBehaviourCode"] = "" if item["itemization"] is None else itemization(item["itemization"], f"{type_label}.itemization")
    if "project_use" in item:
        row["EnableProjectsFlag"] = "" if item["project_use"] is None else flag(item["project_use"], f"{type_label}.project_use")
    if "prepaid" in item:
        row["PrepaidFlag"] = "" if item["prepaid"] is None else flag(item["prepaid"], f"{type_label}.prepaid")
    receipt_rules = item.get("receipt_rules", {})
    field_behaviors = item.get("field_behaviors", {})
    if not isinstance(receipt_rules, dict) or not isinstance(field_behaviors, dict):
        raise CandidateBuildError(f"{type_label} receipt_rules and field_behaviors must be JSON objects.")
    permitted_receipts = TYPE_RECEIPT_FIELDS | (TYPE_CARD_RECEIPTS if allow_card_receipts else {})
    reject_unknown(receipt_rules, set(permitted_receipts), f"{type_label}.receipt_rules")
    if cash_only_no_account_or_projects and not allow_project_controls and "project_receipt_required" in receipt_rules:
        raise CandidateBuildError(
            f"{type_label}.receipt_rules.project_receipt_required is not collected; "
            "Projects is disabled for this workbook format."
        )
    if require_explicit_category and operation == "edit" and any(v is None for k, v in receipt_rules.items() if k not in NUMBER_KEYS):
        raise CandidateBuildError("Edit receipt flags are not nullable; omit unchanged flags instead of clearing them.")
    reject_unknown(field_behaviors, set(TYPE_BEHAVIOR_FIELDS), f"{type_label}.field_behaviors")
    field_behaviors = omit_blank_behavior_values(field_behaviors)
    if operation == "create":
        required_receipt_rules = set(TYPE_RECEIPT_FIELDS)
        if cash_only_no_account_or_projects:
            required_receipt_rules.discard("project_receipt_required")
        require_keys(receipt_rules, required_receipt_rules, f"Create expense type {name!r} receipt_rules")
        require_keys(field_behaviors, set(TYPE_BEHAVIOR_FIELDS), f"Create expense type {name!r} field_behaviors")
    apply_receipt_fields(row, receipt_rules, TYPE_RECEIPT_FIELDS, f"{type_label}.receipt_rules")
    apply_behavior_fields(row, field_behaviors, TYPE_BEHAVIOR_FIELDS, f"{type_label}.field_behaviors")
    segments = item.get("flexfield_segments", {})
    if not isinstance(segments, dict):
        raise CandidateBuildError(f"{type_label}.flexfield_segments must be a JSON object.")
    for key, value in segments.items():
        match = re.fullmatch(r"segment(\d+)", key, re.IGNORECASE)
        if not match:
            raise CandidateBuildError(f"Unsupported flexfield segment key: {key}")
        column = f"Segment{int(match.group(1))}"
        if column not in fields:
            raise CandidateBuildError(f"Fresh task CSV schema does not support {column}.")
        row[column] = optional_text(value, f"{type_label}.{key}", maximum=25)
    if operation == "create":
        row.update(
            {
                **{column: value for column, value in {
                    "CcReceiptRequiredFlag": "N", "CcReceiptThreshold": "",
                }.items() if column in row},
                "ItemizationOnlyFlag": "N",
                **{column: "" for column in WHO_COLUMNS if column in row},
            }
        )
    if "itemization_only" in item:
        row["ItemizationOnlyFlag"] = "" if item["itemization_only"] is None else flag(item["itemization_only"], f"{type_label}.itemization_only")
    preserve_optional_settings = operation == "edit" and preserve_existing_tax_projects
    if allow_project_controls and row["EnableProjectsFlag"] == "N" and "project_use" in item:
        if operation != "edit" or before["EnableProjectsFlag"] not in {"Y", "N"}:
            raise CandidateBuildError(f"{type_label}: disabling Projects requires an existing type with a verified Projects flag.")
        if "expenditure_type_name" in item or "project_receipt_required" in receipt_rules:
            raise CandidateBuildError(f"{type_label}: disabling Projects cannot change the default expenditure type or project receipts.")
        if before["EnableProjectsFlag"] == "Y" and (
            before["RcptRequiredProjFlag"] != "N" or not before["ExpenditureTypeName"].strip()
        ):
            raise CandidateBuildError(f"{type_label}: disabling Projects requires project receipts set to No and a retained default expenditure type.")
    elif allow_project_controls:
        if row["EnableProjectsFlag"] != "Y":
            raise CandidateBuildError(f"{type_label}: project expenditure and receipt settings require Projects enabled.")
        if "expenditure_type_name" in item and not row["ExpenditureTypeName"]:
            raise CandidateBuildError(f"{type_label}: the default project expenditure type cannot be cleared.")
        if "project_receipt_required" not in receipt_rules and (operation == "create" or before["EnableProjectsFlag"] != "Y"):
            row["RcptRequiredProjFlag"] = "N"
        if "project_receipt_required" in receipt_rules and receipt_rules["project_receipt_required"] is None:
            raise CandidateBuildError(f"{type_label}: the project receipt flag cannot be cleared.")
    elif cash_only_no_account_or_projects and not preserve_optional_settings:
        # Account fields preserve the baseline on edits. New accounts are
        # resolved by the caller from the BU's primary ledger, never user input.
        for column in fields:
            if column == "ExpenditureTypeName":
                row[column] = ""
        row["EnableProjectsFlag"] = "N"
        if "RcptRequiredProjFlag" in row:
            row["RcptRequiredProjFlag"] = "N"
    if tax_fields_empty and not preserve_optional_settings:
        # Current workbook intake deliberately has no tax inputs.
        for column in ("TaxClassificationCode", "TaxProductCategoryCode"):
            if column in row:
                row[column] = ""
    if allow_card_receipts:
        apply_card_receipts(row, receipt_rules, TYPE_CARD_RECEIPTS, type_label)
    validate_resulting_row(row, template=False, label=type_label)
    return operation, row, before, index


def normalized_templates(design: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the multi-template shape, accepting legacy v1.0 and v1.1 designs."""
    schema_version = design.get("schema_version")
    if schema_version == "1.0":
        legacy_template = design.get("template")
        legacy_types = design.get("expense_types", [])
        legacy_operation = str(design.get("operation", "")).strip().casefold()
        if not isinstance(legacy_template, dict) or not isinstance(legacy_types, list):
            raise CandidateBuildError("v1.0 designs require template and expense_types values.")
        if legacy_operation not in {"create", "edit"}:
            raise CandidateBuildError("v1.0 design.operation must be create or edit.")
        template = deepcopy(legacy_template)
        template["operation"] = legacy_operation
        template["expense_types"] = legacy_types
        return [template]
    if schema_version not in {"1.1", "1.2", "1.3", "1.4", "1.5"}:
        raise CandidateBuildError("design.schema_version must be 1.0, 1.1, 1.2, 1.3, 1.4, or 1.5.")
    templates = design.get("templates")
    if not isinstance(templates, list) or not templates:
        raise CandidateBuildError(f"v{schema_version} designs require a nonempty templates array.")
    if "template" in design or "expense_types" in design or "operation" in design:
        raise CandidateBuildError(f"v{schema_version} designs store operation and expense_types inside each templates item.")
    result: list[dict[str, Any]] = []
    seen_template_keys: set[tuple[str, str]] = set()
    batch_operation: str | None = None
    for index, value in enumerate(templates, start=1):
        if not isinstance(value, dict):
            raise CandidateBuildError(f"templates[{index}] must be a JSON object.")
        template = deepcopy(value)
        if schema_version == "1.5":
            if "operation" in template:
                raise CandidateBuildError("v1.5 operation-free designs must not include a template operation.")
        else:
            operation = str(template.get("operation", "")).strip().casefold()
            if operation not in {"create", "edit"}:
                raise CandidateBuildError(f"templates[{index}].operation must be create or edit.")
            if batch_operation is not None and operation != batch_operation:
                raise CandidateBuildError(f"v{schema_version} batches cannot mix create and edit template operations.")
            batch_operation = operation
            template["operation"] = operation
        name = require_text(template.get("name"), f"templates[{index}].name", maximum=80)
        if schema_version in {"1.2", "1.3", "1.4", "1.5"}:
            business_unit = require_text(
                template.get("business_unit"), f"templates[{index}].business_unit", maximum=240
            )
        else:
            business_unit = require_text(design.get("business_unit"), "business_unit", maximum=240)
        identity = (business_unit.casefold(), name.casefold())
        if identity in seen_template_keys:
            raise CandidateBuildError(
                f"Duplicate template in normalized design for business unit {business_unit!r}: {name}"
            )
        seen_template_keys.add(identity)
        expense_types = template.get("expense_types", [])
        if not isinstance(expense_types, list):
            raise CandidateBuildError(f"templates[{index}].expense_types must be a JSON array.")
        result.append(template)
    return result


def validate_design(design: dict[str, Any], baseline_sha256: str) -> list[dict[str, Any]]:
    if design.get("task_code") != TASK_CODE:
        raise CandidateBuildError(f"design.task_code must be {TASK_CODE}.")
    expected = require_text(design.get("baseline_sha256"), "baseline_sha256")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise CandidateBuildError("baseline_sha256 must be a SHA-256 hexadecimal value.")
    if expected.casefold() != baseline_sha256.casefold():
        raise CandidateBuildError("The baseline ZIP checksum does not match the normalized design.")
    process_id = require_text(design.get("baseline_process_id"), "baseline_process_id")
    if not process_id.isdigit() or int(process_id) <= 0:
        raise CandidateBuildError("baseline_process_id must be a positive integer string.")
    require_text(design.get("environment"), "environment")
    schema_version = design.get("schema_version")
    if schema_version in {"1.0", "1.1"}:
        require_text(design.get("business_unit"), "business_unit", maximum=240)
    elif schema_version in {"1.2", "1.3", "1.4", "1.5"} and "business_unit" in design:
        raise CandidateBuildError(f"v{schema_version} designs store business_unit inside every templates item.")
    if schema_version in {"1.2", "1.3", "1.4", "1.5"}:
        current_fields = {
            "card_mappings", "policy_assignments", "policy_export_sha256", "tax_product_export_sha256",
            "tax_options_export_sha256",
        } if schema_version == "1.5" else set()
        reject_unknown(design, {"schema_version", "environment", "task_code", "baseline_process_id",
                               "baseline_sha256", "templates", "itemizations", "project_mappings", *current_fields}, "design")
        for key in ("card_mappings", "policy_assignments"):
            if key in design and not isinstance(design[key], list):
                raise CandidateBuildError(f"{key} must be an array.")
        if bool(design.get("policy_assignments")) != ("policy_export_sha256" in design):
            raise CandidateBuildError("Policy assignments and the policy export checksum are required together.")
        if schema_version in {"1.3", "1.4"} and "project_mappings" in design:
            raise CandidateBuildError(
                f"project_mappings is not supported by v{schema_version}: Projects is disabled for every import."
            )
    for key in ("itemizations", "project_mappings"):
        if key in design and (schema_version not in {"1.2", "1.3", "1.4", "1.5"} or not isinstance(design[key], list)):
            raise CandidateBuildError(f"{key} requires a v1.2, v1.3, v1.4, or v1.5 array.")
    return normalized_templates(design)


def infer_target_operation(matches: list[int], label: str) -> str:
    """Classify one source identity from the fresh target-export matches."""
    if not matches:
        return "create"
    if len(matches) == 1:
        return "edit"
    raise CandidateBuildError(f"{label} matched {len(matches)} target records; resolve the duplicate identity before packaging.")


def resolve_operation_free_design(
    design: dict[str, Any], templates: list[dict[str, Any]], template_rows: list[dict[str, str]],
    type_rows: list[dict[str, str]], members: dict[str, bytes],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Resolve V3 intake operations only from the fresh target baseline."""
    if design.get("schema_version") != "1.5":
        return design, templates

    resolved_design = deepcopy(design)
    resolved_templates = deepcopy(templates)
    template_operations: set[str] = set()
    for index, template in enumerate(resolved_templates, start=1):
        label = f"templates[{index}]"
        business_unit = require_text(template.get("business_unit"), f"{label}.business_unit", maximum=240)
        name = require_text(template.get("name"), f"{label}.name", maximum=80)
        template["operation"] = infer_target_operation(
            matching_indexes(template_rows, BuName=business_unit, Name=name), label
        )
        template_operations.add(template["operation"])
        expense_types = template.get("expense_types", [])
        if not isinstance(expense_types, list):
            raise CandidateBuildError(f"{label}.expense_types must be a JSON array.")
        for type_index, item in enumerate(expense_types, start=1):
            if not isinstance(item, dict):
                raise CandidateBuildError(f"{label}.expense_types[{type_index}] must be a JSON object.")
            if "operation" in item:
                raise CandidateBuildError("v1.5 operation-free designs must not include an expense type operation.")
            type_name = require_text(item.get("name"), f"{label}.expense_types[{type_index}].name", maximum=80)
            item["operation"] = infer_target_operation(
                matching_indexes(
                    type_rows,
                    **{
                        "EXM_EXPENSE_TEMPLATE.BuName": business_unit,
                        "EXM_EXPENSE_TEMPLATE.Name": name,
                        "Name": type_name,
                    },
                ),
                f"{label}.expense_types[{type_index}]",
            )
    if len(template_operations) > 1:
        raise CandidateBuildError(
            "The operation-free worksheet contains both new and existing templates; split the target-resolved create and edit templates into separate candidates."
        )

    itemizations = resolved_design.get("itemizations", [])
    if not isinstance(itemizations, list):
        return resolved_design, resolved_templates
    if ITEMIZATION_MEMBER not in members:
        return resolved_design, resolved_templates
    _, mapping_rows = read_csv_member(members[ITEMIZATION_MEMBER], ITEMIZATION_MEMBER)
    for index, item in enumerate(itemizations, start=1):
        label = f"itemizations[{index}]"
        if not isinstance(item, dict):
            raise CandidateBuildError(f"{label} must be an object.")
        if "operation" in item:
            raise CandidateBuildError("v1.5 operation-free designs must not include an itemization operation.")
        business_unit = require_text(item.get("business_unit"), f"{label}.business_unit", maximum=240)
        template_name = require_text(item.get("template_name"), f"{label}.template_name", maximum=80)
        parent_type = require_text(item.get("parent_type_name"), f"{label}.parent_type_name", maximum=80)
        child_type = require_text(item.get("child_type_name"), f"{label}.child_type_name", maximum=80)
        criteria = {
            **mapping_parent(business_unit, template_name, parent_type),
            "BuName": business_unit,
            "ExpTemplateName": template_name,
            "Name": child_type,
        }
        item["operation"] = infer_target_operation(matching_indexes(mapping_rows, **criteria), label)
    return resolved_design, resolved_templates


def mapping_parent(bu: str, template: str, owner: str) -> dict[str, str]:
    return {"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": template,
            "EXM_EXPENSE_TYPE.BuName": bu, "EXM_EXPENSE_TYPE.TemplateName": template,
            "EXM_EXPENSE_TYPE.Name": owner}


def project_exception_effective_on(reference, owner_row, label):
    require_text(reference["ClassificationCode"], f"{label}.reference classification")
    effective_on = expense_type_effective_on(owner_row, label)
    dates = [date.fromisoformat(date_value(reference[key], f"{label}.{key}").replace("/", "-"))
             for key in PROJECT_REFERENCE_COLUMNS[1:] if reference[key]]
    if len(dates) != 3 or not dates[0] <= effective_on <= dates[1]:
        raise CandidateBuildError(f"{label}: the exported reference must have complete dates and be effective for the owning type.")
    return effective_on


def build_mapping_changes(design, templates, type_rows, members, baseline_bytes, enabled_types, references):
    """Apply explicit child changes using final type rows and fresh-export references."""
    requested = {"itemizations": design.get("itemizations", []),
                 "project_mappings": design.get("project_mappings", [])}
    if not any(requested.values()) and not enabled_types:
        return {}, []
    if ITEMIZATION_MEMBER not in members or (requested["project_mappings"] and PROJECT_MEMBER not in members):
        raise CandidateBuildError("Requested child mappings require their child CSVs in the fresh task export.")
    from inspect_fsm_schema import inspect_schema
    try:
        schema = inspect_schema(baseline_bytes)["members"]
    except (ValueError, KeyError, OSError, ET.ParseError, zipfile.BadZipFile) as error:
        raise CandidateBuildError(f"Child mapping schema verification failed: {error}") from error
    selected = {(t.get("business_unit", design.get("business_unit", "")).strip().casefold(),
                 t["name"].strip().casefold()) for t in templates}
    changed, deltas = {}, []
    item_rows_after = []
    current_project = design.get("schema_version") == "1.5" and bool(requested["project_mappings"])
    if current_project:
        require_columns(schema[PROJECT_MEMBER]["attributes"],
                        set(PROJECT_REFERENCE_COLUMNS) | {"ProjectUnitName", "ExpenditureTypeName"}, PROJECT_MEMBER)
        _, baseline_types = read_csv_member(members[TYPE_MEMBER], TYPE_MEMBER)
    for section, member in (("itemizations", ITEMIZATION_MEMBER), ("project_mappings", PROJECT_MEMBER)):
        fields, original = read_csv_member(members[member], member)
        rows = deepcopy(original)
        is_item = section == "itemizations"
        current_exception = current_project and not is_item
        required = {*mapping_parent("", "", ""), "BuName", "ExpTemplateName", "Name"}
        if not is_item:
            required |= {"ProjectUnitName", "ExpenditureTypeName", "ClassificationCode",
                         "EffectiveStartDate", "EffectiveEndDate", "SysEffectiveDate"}
        require_columns(fields, required, member)
        if set(fields) - required - WHO_COLUMNS:
            raise CandidateBuildError(f"Unmapped child CSV columns in {member}; review the current schema before writing rows.")
        seen = set()
        for number_, item in enumerate(requested[section], 1):
            label = f"{section}[{number_}]"
            if not isinstance(item, dict):
                raise CandidateBuildError(f"{label} must be an object.")
            allowed = {"operation", "business_unit", "template_name"}
            if is_item:
                allowed |= {"parent_type_name", "child_type_name", "include", "end_date"}
            else:
                allowed |= {"type_name", "project_unit", "expenditure_type_name"}
                if current_exception:
                    allowed.remove("operation")
                else:
                    allowed |= {"match_row_sha256", "reference_row_sha256"}
            reject_unknown(item, allowed, label)
            if not current_exception:
                op = require_text(item.get("operation"), f"{label}.operation").casefold()
                if op not in {"create", "edit"}:
                    raise CandidateBuildError(f"{label}.operation must be create or edit.")
            bu = require_text(item.get("business_unit"), f"{label}.business_unit", maximum=240)
            template = require_text(item.get("template_name"), f"{label}.template_name", maximum=80)
            owner = require_text(item.get("parent_type_name" if is_item else "type_name"), f"{label}.owner", maximum=80)
            if (bu.casefold(), template.casefold()) not in selected:
                raise CandidateBuildError(f"{label} parent must be included in templates (identity-only edit is sufficient).")
            owner_key = {"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": template,
                         "BuName": bu, "TemplateName": template, "Name": owner}
            owner_matches = matching_indexes(type_rows, **owner_key)
            if len(owner_matches) != 1:
                raise CandidateBuildError(f"{label} requires exactly one owning expense type.")
            owner_row = type_rows[owner_matches[0]]
            if not current_exception:
                require_cash_only(owner_row, label)
            bu, template, owner = owner_row['BuName'], owner_row['TemplateName'], owner_row['Name']
            control = owner_row.get("ItemizationBehaviourCode" if is_item else "EnableProjectsFlag")
            if control not in ({"ENABLED", "REQUIRED"} if is_item else {"Y"}):
                raise CandidateBuildError(f"{label} conflicts with the owning type's disabled control.")
            parent = mapping_parent(bu, template, owner)
            if is_item:
                child = require_text(item.get("child_type_name"), f"{label}.child_type_name", maximum=80)
                if child.casefold() == owner.casefold():
                    raise CandidateBuildError(f"{label} cannot itemize itself.")
                child_matches = matching_indexes(type_rows, **{"EXM_EXPENSE_TEMPLATE.BuName": bu,
                    "EXM_EXPENSE_TEMPLATE.Name": template, "BuName": bu, "TemplateName": template, "Name": child})
                if len(child_matches) != 1:
                    raise CandidateBuildError(f"{label} requires exactly one child expense type in the same template and Business Unit.")
                require_cash_only(type_rows[child_matches[0]], label)
                child = type_rows[child_matches[0]]['Name']
                criteria = {**parent, "BuName": bu, "ExpTemplateName": template, "Name": child}
                if "end_date" in item and (item["end_date"] is not None or op == "edit"):
                    raise CandidateBuildError(f"{label}.end_date has no itemization mapping CSV column; end-dating/Clear is unsupported.")
                if op == "create" and "include" not in item:
                    raise CandidateBuildError(f"{label}.include is required for Create.")
                if "include" in item and flag(item["include"], f"{label}.include") != "Y":
                    raise CandidateBuildError(f"{label}: Include No/removal has no verified FSM deletion contract.")
            else:
                unit = require_text(item.get("project_unit"), f"{label}.project_unit", maximum=240)
                expenditure = require_text(item.get("expenditure_type_name"), f"{label}.expenditure_type_name", maximum=240)
                unit_key = {**parent, "BuName": bu, "ExpTemplateName": template, "Name": owner, "ProjectUnitName": unit}
                criteria = {**unit_key, "ExpenditureTypeName": expenditure}
            identity_fields = unit_key if current_exception else criteria
            identity = tuple(v.casefold() for v in identity_fields.values())
            if identity in seen:
                raise CandidateBuildError(f"Duplicate requested mapping identity in {section}.")
            seen.add(identity)
            matches = matching_indexes(original, **criteria)
            if current_exception:
                # A different expenditure type for this unit would replace an existing exception.
                if matching_indexes(original, **unit_key) != matches:
                    raise CandidateBuildError(f"{label}: replacing an existing project-unit exception is unsupported.")
                op = infer_target_operation(matches, label)
                persisted = matching_indexes(baseline_types, **owner_key)
                if (len(persisted) != 1 or baseline_types[persisted[0]]["EnableProjectsFlag"] != "Y"
                        or not baseline_types[persisted[0]]["ExpenditureTypeName"].strip()):
                    raise CandidateBuildError(f"{label}: the owning type must already be project-enabled in the baseline.")
            if not is_item and "match_row_sha256" in item:
                if op != "edit":
                    raise CandidateBuildError(f"{label}.match_row_sha256 is only valid for Edit.")
                matches = [i for i in matches if row_hash(original[i], fields) == item["match_row_sha256"]]
            if (op == "create" and matches) or (op == "edit" and len(matches) != 1):
                raise CandidateBuildError(f"{label}: {op} mapping identity matched {len(matches)} existing rows; expected {'zero' if op == 'create' else 'exactly one'}.")
            before = original[matches[0]] if matches else None
            after = deepcopy(before) if before else blank_row(fields)
            if before is None:
                after.update(criteria)
            evidence = None
            if not is_item:
                if before is not None and "reference_row_sha256" in item:
                    raise CandidateBuildError(f"{label}: Edit preserves the existing reference attributes; reference_row_sha256 is Create-only.")
                if before is None:
                    # Expenditure attributes belong to the exact selected exported reference.
                    # Never copy a code/date from a different project unit or expenditure type.
                    refs = [r for r in original if r["ProjectUnitName"].casefold() == unit.casefold()
                            and r["ExpenditureTypeName"].casefold() == expenditure.casefold()]
                    if current_exception:
                        refs = [r for r in refs if r["BuName"] == bu]
                    if "reference_row_sha256" in item:
                        refs = [r for r in refs if row_hash(r, fields) == item["reference_row_sha256"]]
                    technical = PROJECT_REFERENCE_COLUMNS
                    signatures = {tuple(r[k] for k in technical) for r in refs}
                    if current_exception:
                        signatures = {(*tuple(r[k] for k in technical), r["ProjectUnitName"], r["ExpenditureTypeName"]) for r in refs}
                    if not refs or len(signatures) != 1:
                        if current_exception:
                            raise CandidateBuildError(
                                f"{label}: an unambiguous same-BU Project Unit/expenditure type reference is required in the fresh export."
                            )
                        raise CandidateBuildError(f"{label}: missing or ambiguous exported project reference; resolve the exact Project Unit/expenditure type and reference_row_sha256 from the fresh baseline.")
                    reference = refs[0]
                    if current_exception:
                        effective_on = project_exception_effective_on(reference, owner_row, label)
                        try:
                            reference_values.expenditure_type_name(
                                references, design["environment"], design["baseline_sha256"],
                                reference["ExpenditureTypeName"], effective_on
                            )
                        except ValueError as error:
                            raise CandidateBuildError(
                                f"{label}: Project Unit Exception {unit!r} for {owner!r}: {error}"
                            ) from error
                    for key in technical:
                        after[key] = reference[key]
                    after['ProjectUnitName'] = reference['ProjectUnitName']
                    after['ExpenditureTypeName'] = reference['ExpenditureTypeName']
                    evidence = row_hash(reference, fields)
                elif current_exception:
                    project_exception_effective_on(before, owner_row, label)
                for key in ("EffectiveStartDate", "EffectiveEndDate", "SysEffectiveDate"):
                    if after[key]:
                        date_value(after[key], f"{label}.{key}")
                if after["EffectiveStartDate"] and after["EffectiveEndDate"] and date_value(after["EffectiveEndDate"], label) < date_value(after["EffectiveStartDate"], label):
                    raise CandidateBuildError(f"{label} exported project end date precedes start date.")
            delta = changed_fields(before, after)
            if delta:
                if matches:
                    rows[matches[0]] = after
                else:
                    rows.append(after)
                deltas.append({"member": member, "operation": op, "key": criteria,
                               "row_before_sha256": row_hash(before, fields) if before else None,
                               "row_after_sha256": row_hash(after, fields), "fields": delta,
                               "reference_row_sha256": evidence})
        if rows != original:
            changed[member] = write_csv_member(fields, rows)
        if is_item:
            item_rows_after = rows
    for bu, template, owner in enabled_types:
        included = matching_indexes(item_rows_after, **mapping_parent(bu, template, owner))
        if not included:
            raise CandidateBuildError(f"Enabled/Required type {owner!r} needs included child mappings.")
        for index in included:
            child = item_rows_after[index]
            if len(matching_indexes(type_rows, **{"BuName": child["BuName"],
                    "TemplateName": child["ExpTemplateName"], "Name": child["Name"]})) != 1:
                raise CandidateBuildError(f"Included child mapping for {owner!r} has no unique child expense type.")
    return changed, deltas


def read_card_mapping_rows(members, card_schema):
    required = {
        "EXM_EXPENSE_TEMPLATE.BuName", "EXM_EXPENSE_TEMPLATE.Name",
        "CardExpenseTypeCode", "AutomaticItemizationFlag", "Name", "Name1",
    }
    card_path = "/ExpenseTemplateVO/ExpenseTemplateVORow/CardExpenseTypeMap/CardExpenseTypeMapVORow"
    if (not card_schema or card_schema["node_path"] != card_path
            or set(card_schema["headers"]) != required | WHO_COLUMNS
            or not {"CardExpenseTypeCode", "AutomaticItemizationFlag", "Name", "Name1"} <= set(card_schema["attributes"])):
        raise CandidateBuildError("The fresh export does not match the verified corporate-card mapping schema.")
    return read_csv_member(members[CARD_MAPPING_MEMBER], CARD_MAPPING_MEMBER)


def build_card_mapping_changes(requested, templates, members, card_schema, enabled_codes):
    """Build mappings for existing card-enabled templates using persisted type references."""
    fields, rows = read_card_mapping_rows(members, card_schema)
    _, template_rows = read_csv_member(members[TEMPLATE_MEMBER], TEMPLATE_MEMBER)
    _, type_rows = read_csv_member(members[TYPE_MEMBER], TYPE_MEMBER)
    _, itemizations = read_csv_member(members[ITEMIZATION_MEMBER], ITEMIZATION_MEMBER)
    selected = {(t["business_unit"].casefold(), t["name"].casefold()) for t in templates if t["operation"] == "edit"}
    disabling = {(t["business_unit"].casefold(), t["name"].casefold()) for t in templates
                 if "enable_card_mapping" in t and flag(t["enable_card_mapping"], "enable_card_mapping") == "N"}
    changes = []
    seen = set()

    for index, item in enumerate(requested, 1):
        label = f"card_mappings[{index}]"
        reject_unknown(item, {"business_unit", "template_name", "card_expense_type_code", "expense_type_name",
                              "automatic_itemization", "default_itemization_type_name"}, label)
        bu = require_text(item.get("business_unit"), f"{label}.business_unit", maximum=240)
        name = require_text(item.get("template_name"), f"{label}.template_name", maximum=80)
        code = require_text(item.get("card_expense_type_code"), f"{label}.card_expense_type_code")
        if code not in enabled_codes:
            raise CandidateBuildError(f"{label} requires a verified enabled corporate-card expense type code.")
        if (bu.casefold(), name.casefold()) not in selected:
            raise CandidateBuildError(f"{label} requires a selected existing template.")
        if (bu.casefold(), name.casefold()) in disabling:
            raise CandidateBuildError(f"{label}: do not edit mapping rows while disabling card mapping.")
        parents = matching_indexes(template_rows, BuName=bu, Name=name)
        if len(parents) != 1:
            raise CandidateBuildError(f"{label} requires one existing template in the selected Business Unit.")
        owner = template_rows[parents[0]]
        if owner.get("EnableCcMappingFlag") != "Y":
            raise CandidateBuildError(f"{label} requires an existing card-enabled template.")
        bu, name = owner["BuName"], owner["Name"]
        key = {"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": name, "CardExpenseTypeCode": code}
        identity = (bu.casefold(), name.casefold(), code)
        if identity in seen:
            raise CandidateBuildError(f"{label} duplicates a requested corporate-card mapping.")
        seen.add(identity)
        matches = [i for i in matching_indexes(rows, **key) if rows[i]["CardExpenseTypeCode"] == code]
        operation = infer_target_operation(matches, label)
        before = rows[matches[0]] if matches else None
        after = deepcopy(before) if before is not None else {**blank_row(fields), **key}
        if before is None:
            require_keys(item, {"expense_type_name", "automatic_itemization"}, label)
        for key_name, column in (("expense_type_name", "Name"), ("default_itemization_type_name", "Name1")):
            if key_name in item:
                after[column] = require_text(item[key_name], f"{label}.{key_name}", maximum=80)
            if after[column]:
                criteria = {"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": name,
                            "BuName": bu, "TemplateName": name, "Name": after[column]}
                targets = matching_indexes(type_rows, **criteria)
                if len(targets) != 1:
                    raise CandidateBuildError(f"{label}.{key_name} must match one existing expense type in this template.")
                after[column] = type_rows[targets[0]]["Name"]
        if "automatic_itemization" in item:
            after["AutomaticItemizationFlag"] = flag(item["automatic_itemization"], f"{label}.automatic_itemization")
        automatic = after["AutomaticItemizationFlag"]
        if not after["Name"] or automatic not in {"Y", "N"}:
            raise CandidateBuildError(f"{label} requires a mapped expense type and an explicit automatic-itemization flag.")
        if automatic == "N" and "default_itemization_type_name" in item:
            raise CandidateBuildError(f"{label} can set the default itemization expense type only with automatic itemization enabled.")
        if automatic == "Y" and not after["Name1"]:
            raise CandidateBuildError(f"{label} requires a default itemization expense type when automatic itemization is enabled.")
        if automatic == "Y" and after["Name1"] != after["Name"]:
            child_key = {**mapping_parent(bu, name, after["Name"]), "BuName": bu, "ExpTemplateName": name, "Name": after["Name1"]}
            if len(matching_indexes(itemizations, **child_key)) != 1:
                raise CandidateBuildError(f"{label} requires the default to be an existing itemization child of the mapped expense type.")
        delta = changed_fields(before, after)
        if delta:
            if matches:
                rows[matches[0]] = after
            else:
                rows.append(after)
            changes.append({"member": CARD_MAPPING_MEMBER, "operation": operation, "key": key,
                            "row_before_sha256": row_hash(before, fields) if before else None,
                            "row_after_sha256": row_hash(after, fields), "fields": delta})
    return ({CARD_MAPPING_MEMBER: write_csv_member(fields, rows)} if changes else {}), changes


def read_policy_definitions(path, expected_hash, template_schema):
    """Verify the policy task export and load the present, supported policy families."""
    if path is None:
        raise CandidateBuildError("A fresh Manage Policies by Expense Category export is required.")
    try:
        content = path.read_bytes()
        if sha256_bytes(content) != expected_hash:
            raise CandidateBuildError("The policy export checksum does not match the normalized design.")
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or any("\\" in name for name in names):
                raise CandidateBuildError("The policy export has duplicate or unsafe members.")
            for name in names:
                validate_member_name(name)
            metadata = archive.read(METADATA_MEMBER)
            if b"<!DOCTYPE" in metadata.upper() or b"<!ENTITY" in metadata.upper():
                raise CandidateBuildError("Policy export XML entity declarations are unsupported.")
            root = ET.fromstring(metadata)
            process = template_schema["process"]
            template_start = datetime.fromisoformat(process["ProcessStartDate"])
            policy_start = datetime.fromisoformat(root.findtext(".//ProcessStartDate"))
            if (root.findtext(".//ObjectShortName") != POLICY_TASK_CODE
                    or not process["ProcessEnv"] or root.findtext(".//ProcessEnv") != process["ProcessEnv"]
                    or not template_schema["release"] or root.findtext(".//ProcessRelease") != template_schema["release"]
                    or root.findtext(".//ProcessType") != "EXPORT" or root.findtext(".//ProcessStatus") != "COMPLETED"
                    or process["ProcessType"] != "EXPORT" or process["ProcessStatus"] != "COMPLETED"
                    or abs((policy_start - template_start).total_seconds()) > 86400):
                raise CandidateBuildError("The policy export must be completed for the same environment and release near the template export.")
            objects = root.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
            definitions = {}
            for category, (member, node_path) in POLICY_FAMILIES.items():
                if member not in names:
                    continue
                matches = [row for row in objects if row.findtext("BusinessObjectShortName") == member.removesuffix(".csv")]
                if (len(matches) != 1 or matches[0].findtext("XmlNodePath") != node_path
                        or not {"PolicyName", "Status"} <= set((matches[0].findtext("XmlAttributeList") or "").split(","))):
                    continue
                fields, rows = read_csv_member(archive.read(member), member)
                if {"PolicyName", "Status"} <= set(fields):
                    definitions[category] = rows
            return definitions
    except CandidateBuildError:
        raise
    except (OSError, KeyError, TypeError, ValueError, ET.ParseError, zipfile.BadZipFile) as error:
        raise CandidateBuildError("The policy export is unreadable or lacks required task evidence.") from error


def build_policy_assignment_changes(requested, templates, type_rows, members, schema, policy_definitions):
    """Add category-policy relationships or edit their end dates."""
    policy_schema = schema["members"].get(POLICY_ASSIGNMENT_MEMBER, {})
    path = "/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow/PolExpTypeMap/PolExpTypeMapVORow"
    business_fields = {"PolicyName", "CategoryCode", "StartDate", "EndDate"}
    required = set(mapping_parent("", "", "")) | business_fields
    if (policy_schema.get("node_path") != path
            or set(policy_schema.get("headers", [])) != required | WHO_COLUMNS
            or not business_fields <= set(policy_schema.get("attributes", []))):
        raise CandidateBuildError("The fresh export does not verify the expense-type policy assignment schema.")
    fields, original = read_csv_member(members[POLICY_ASSIGNMENT_MEMBER], POLICY_ASSIGNMENT_MEMBER)
    _, baseline_types = read_csv_member(members[TYPE_MEMBER], TYPE_MEMBER)
    selected = {(template["business_unit"].casefold(), template["name"].casefold())
                for template in templates if template["operation"] == "edit"}
    rows = list(original)
    changes = []
    seen = set()
    changed_owners = {}
    for index, item in enumerate(requested, 1):
        label = f"policy_assignments[{index}]"
        reject_unknown(item, {"business_unit", "template_name", "type_name", "policy_name", "start_date", "end_date"}, label)
        bu = require_text(item.get("business_unit"), f"{label}.business_unit", maximum=240)
        template = require_text(item.get("template_name"), f"{label}.template_name", maximum=80)
        owner = require_text(item.get("type_name"), f"{label}.type_name", maximum=80)
        name = require_text(item.get("policy_name"), f"{label}.policy_name", maximum=80)
        if (bu.casefold(), template.casefold()) not in selected:
            raise CandidateBuildError(f"{label} requires an existing selected template.")
        owner_key = {"EXM_EXPENSE_TEMPLATE.BuName": bu, "EXM_EXPENSE_TEMPLATE.Name": template,
                     "BuName": bu, "TemplateName": template, "Name": owner}
        persisted = matching_indexes(baseline_types, **owner_key)
        effective = matching_indexes(type_rows, **owner_key)
        if len(persisted) != 1 or len(effective) != 1:
            raise CandidateBuildError(f"{label} requires one existing expense type.")
        target = type_rows[effective[0]]
        category = target["CategoryCode"]
        if category not in POLICY_FAMILIES or category != baseline_types[persisted[0]]["CategoryCode"]:
            raise CandidateBuildError(f"{label} requires an existing expense type in a supported, unchanged category.")
        if category not in policy_definitions:
            raise CandidateBuildError(f"{label}: the policy export does not verify the {category} definition schema.")
        parent = mapping_parent(target["BuName"], target["TemplateName"], target["Name"])
        parent_identity = tuple(parent.values())
        start = date_value(item.get("start_date"), f"{label}.start_date")
        clear_end_date = item.get("end_date") == "Clear"
        end = "" if clear_end_date else date_value(item.get("end_date"), f"{label}.end_date")
        target_start = date_value(target["StartDate"], f"{label}.type_start_date")
        target_end = date_value(target["EndDate"], f"{label}.type_end_date")
        if (not start or not target_start or start < target_start or (end and end < start)
                or (target_end and (start > target_end or end > target_end))):
            raise CandidateBuildError(f"{label}: policy dates must be ordered within the expense type's effective period.")
        identity = (*parent_identity, name.casefold(), start)
        if identity in seen:
            raise CandidateBuildError(f"{label} duplicates the expense type policy assignment.")
        seen.add(identity)
        matches = [row for row in policy_definitions[category] if row["PolicyName"].casefold() == name.casefold()]
        if len(matches) != 1 or matches[0]["PolicyName"] != name or matches[0]["Status"] != "ACTIVE":
            raise CandidateBuildError(f"{label}: one exact active {category} policy is required in the policy export.")
        business_values = {"PolicyName": name, "CategoryCode": category, "StartDate": start, "EndDate": end}
        existing = [i for i in matching_indexes(original, **parent, PolicyName=name)
                    if date_value(original[i]["StartDate"], label) == start]
        if existing:
            before = original[existing[0]]
            if len(existing) != 1 or before["PolicyName"] != name or before["CategoryCode"] != category:
                raise CandidateBuildError(f"{label}: the existing policy assignment identity is ambiguous or inconsistent.")
            if (not end and not clear_end_date) or date_value(before["EndDate"], label) == end:
                continue
            after = {**before, "EndDate": end}
            rows[existing[0]] = after
            changes.append({"member": POLICY_ASSIGNMENT_MEMBER, "operation": "edit", "key": {
                **parent, "PolicyName": name, "StartDate": before["StartDate"],
            }, "row_before_sha256": row_hash(before, fields), "row_after_sha256": row_hash(after, fields),
                "fields": changed_fields(before, after)})
            changed_owners[parent_identity] = parent
            continue
        if clear_end_date:
            raise CandidateBuildError(f"{label}: Clear requires one existing policy assignment.")
        for reference in original:
            if (reference["EXM_EXPENSE_TEMPLATE.BuName"] == target["BuName"]
                    and reference["PolicyName"] == name and reference["CategoryCode"] == category):
                ref_start = date_value(reference["StartDate"], f"{label}.reference start date")
                ref_end = date_value(reference["EndDate"], f"{label}.reference end date")
                donor = matching_indexes(baseline_types, **{
                    "EXM_EXPENSE_TEMPLATE.BuName": target["BuName"],
                    "EXM_EXPENSE_TEMPLATE.Name": reference["EXM_EXPENSE_TYPE.TemplateName"],
                    "BuName": target["BuName"], "TemplateName": reference["EXM_EXPENSE_TYPE.TemplateName"],
                    "Name": reference["EXM_EXPENSE_TYPE.Name"], "CategoryCode": category,
                })
                if len(donor) != 1:
                    continue
                donor_row = baseline_types[donor[0]]
                donor_parent = mapping_parent(donor_row["BuName"], donor_row["TemplateName"], donor_row["Name"])
                if (all(reference[key] == value for key, value in donor_parent.items())
                        and ref_start and ref_start <= start and (not ref_end or start <= ref_end)):
                    break
        else:
            raise CandidateBuildError(f"{label}: an effective same-BU assignment for this policy is required in the fresh export.")
        after = {**blank_row(fields), **parent, **business_values}
        rows.append(after)
        changes.append({"member": POLICY_ASSIGNMENT_MEMBER, "operation": "create",
                        "key": {**parent, "PolicyName": name, "StartDate": start},
                        "row_before_sha256": None, "row_after_sha256": row_hash(after, fields),
                        "fields": changed_fields(None, after), "reference_row_sha256": row_hash(reference, fields)})
        changed_owners[parent_identity] = parent
    for parent in changed_owners.values():
        periods = sorted((date_value(rows[i]["StartDate"], "assignment start date"),
                          date_value(rows[i]["EndDate"], "assignment end date"))
                         for i in matching_indexes(rows, **parent))
        if any(not start or (end and start > end) for start, end in periods):
            raise CandidateBuildError("An existing policy assignment has invalid dates.")
        if any(not previous_end or start <= previous_end
               for (_, previous_end), (start, _) in zip(periods, periods[1:])):
            raise CandidateBuildError("The proposed policy assignment dates overlap for an expense type.")
    return ({POLICY_ASSIGNMENT_MEMBER: write_csv_member(fields, rows)} if changes else {}), changes


def read_tax_reference(path, digest, task_code, baseline, members):
    """Read selected members of a checksum-bound, same-pod tax task export."""
    if path is None or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise CandidateBuildError(f"A fresh {task_code} export and its SHA-256 are required.")
    try:
        content = path.read_bytes()
        if sha256_bytes(content) != digest:
            raise CandidateBuildError(f"{task_code} export checksum does not match the normalized design.")
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or any("\\" in name for name in names):
                raise CandidateBuildError(f"{task_code} export has duplicate or unsafe members.")
            for name in names:
                validate_member_name(name)
            metadata = archive.read(METADATA_MEMBER)
            if any(value in metadata.upper() for value in (b"<!DOCTYPE", b"<!ENTITY")):
                raise CandidateBuildError(f"{task_code} export XML entity declarations are unsupported.")
            root = ET.fromstring(metadata)
            process = baseline["process"]
            baseline_start = datetime.fromisoformat(process["ProcessStartDate"])
            exported_start = datetime.fromisoformat(root.findtext(".//ProcessStartDate"))
            if (root.findtext(".//ObjectShortName") != task_code
                    or not process["ProcessEnv"] or root.findtext(".//ProcessEnv") != process["ProcessEnv"]
                    or not baseline["release"] or root.findtext(".//ProcessRelease") != baseline["release"]
                    or root.findtext(".//ProcessType") != "EXPORT" or root.findtext(".//ProcessStatus") != "COMPLETED"
                    or process["ProcessType"] != "EXPORT" or process["ProcessStatus"] != "COMPLETED"
                    or abs((exported_start - baseline_start).total_seconds()) > 86400):
                raise CandidateBuildError(f"{task_code} requires a completed export from the same environment and release within 24 hours of the baseline.")
            objects = root.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
            results = []
            for name, node_path, required_columns in members:
                matches = [item for item in objects if item.findtext("BusinessObjectShortName") == name]
                if len(matches) != 1 or matches[0].findtext("XmlNodePath") != node_path:
                    raise CandidateBuildError(f"{task_code} export is missing the expected {name} node.")
                member = name + ".csv"
                fields, rows = read_csv_member(archive.read(member), member)
                require_columns(fields, required_columns, member)
                results.append(rows)
            return results
    except CandidateBuildError:
        raise
    except (OSError, KeyError, TypeError, ValueError, ET.ParseError, zipfile.BadZipFile) as error:
        raise CandidateBuildError(f"{task_code} export is unreadable or lacks required evidence.") from error


def read_tax_product_references(category_export, options_export, design, baseline):
    category_root = "/ProductGenericFiscalClassificationTypeVO/ProductGenericFiscalClassificationTypeVORow"
    dates = {"EffectiveFrom", "EffectiveTo"}
    code_columns = dates | {"ClassificationTypeCode", "ClassificationCode", "CountryCode"}
    root, definitions, paths = read_tax_reference(
        category_export, design.get("tax_product_export_sha256"),
        "ORA_ZX_MANAGE_PRODUCT_BASED_FISCAL_CLASSIFICATIONS", baseline, (
            ("ORA_ZX_PRODUCT_CLASS_GENERIC", category_root, dates | {"ClassificationTypeCode", "ClassificationTypeCategCode"}),
            ("ORA_ZX_PRODUCT_CLASS_CODE", category_root + "/FiscalClassificationCode/FiscalClassificationCodeVORow",
             code_columns),
            ("ORA_ZX_PRODUCT_CLASS_DENORM", category_root + "/DenormalizedFiscalClassificationCode/DenormalizedFiscalClassificationCodeVORow",
             code_columns | {"ConcatClassifCode", "EnabledFlag"}),
        ),
    )
    options, = read_tax_reference(
        options_export, design.get("tax_options_export_sha256"), "ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS",
        baseline, (("ZX_CONFIGURATION_OWNER_TAX_OPTIONS", "/ApplicationEventClassTaxOptionsVO/ApplicationEventClassTaxOptionsVORow",
                    dates | {"PartyName", "PartyTypeCode", "ApplicationShortName", "EntityCode", "EventClassCode", "EnabledFlag"}),),
    )
    return root, definitions, paths, options


def resolve_tax_product_category(roots, definitions, paths, options, code, business_unit, effective_on):
    on = effective_on.isoformat().replace("-", "/")

    def effective(row):
        start = date_value(row["EffectiveFrom"], "tax reference start date")
        end = date_value(row["EffectiveTo"], "tax reference end date")
        return bool(start) and start <= on and (not end or on <= end)

    root = [row for row in roots if row["ClassificationTypeCode"] == "PRODUCT_CATEGORY"
            and row["ClassificationTypeCategCode"] == "PRODUCT_GENERIC_CLASSIFICATION" and effective(row)]
    definition = [row for row in definitions if row["ClassificationTypeCode"] == "PRODUCT_CATEGORY"
                  and row["ClassificationCode"] == code and not row["CountryCode"] and effective(row)]
    path = [row for row in paths if row["ClassificationTypeCode"] == "PRODUCT_CATEGORY"
            and row["ClassificationCode"] == code and row["ConcatClassifCode"] == code
            and not row["CountryCode"] and row["EnabledFlag"] == "Y" and effective(row)]
    if len(root) != 1 or len(definition) != 1 or len(path) != 1:
        raise CandidateBuildError("Tax Product Category requires one active country-unspecified code whose path equals the code.")
    eligible = [row for row in options if (row["PartyName"], row["PartyTypeCode"], row["ApplicationShortName"],
                row["EntityCode"], row["EventClassCode"], row["EnabledFlag"]) ==
                (business_unit, "OU", "EXM", "EXPENSE_REPORTS", "EMP_EXPENSE_REPORT", "Y") and effective(row)]
    if len(eligible) != 1:
        raise CandidateBuildError("Tax Product Category requires one active Expenses report tax option for the owning BU.")
    return code


def render_candidate(
    baseline_zip: Path, design_path: Path, output_zip: Path, seed_reference_path: Path,
    reference_evidence_path: Path | None = None,
    policy_export_path: Path | None = None,
    tax_product_export_path: Path | None = None,
    tax_options_export_path: Path | None = None,
) -> tuple[bytes, dict[str, Any]]:
    """Validate the design and render its archive without publishing any files."""
    try:
        baseline_bytes = baseline_zip.read_bytes()
    except OSError as error:
        raise CandidateBuildError("The selected baseline ZIP could not be read.") from error
    infos, members = read_baseline(baseline_bytes)
    baseline_sha256 = sha256_bytes(baseline_bytes)
    template_fields, template_rows = read_csv_member(members[TEMPLATE_MEMBER], TEMPLATE_MEMBER)
    type_fields, type_rows = read_csv_member(members[TYPE_MEMBER], TYPE_MEMBER)
    require_columns(
        template_fields,
        {"BuName", "Name", *TEMPLATE_FIELDS.values(), *TEMPLATE_RECEIPT_FIELDS.values(), *TEMPLATE_BEHAVIOR_FIELDS.values()},
        TEMPLATE_MEMBER,
    )
    require_columns(
        type_fields,
        {
            "EXM_EXPENSE_TEMPLATE.BuName", "EXM_EXPENSE_TEMPLATE.Name", "BuName", "TemplateName", "Name",
            *TYPE_FIELDS.values(), *TYPE_RECEIPT_FIELDS.values(), *TYPE_BEHAVIOR_FIELDS.values(),
            "EnableProjectsFlag", "ItemizationBehaviourCode", "ItemizationOnlyFlag", "PrepaidFlag",
        },
        TYPE_MEMBER,
    )
    design = read_json_object(design_path, "Normalized candidate design")
    templates = validate_design(design, baseline_sha256)
    design, templates = resolve_operation_free_design(design, templates, template_rows, type_rows, members)
    references = read_json_object(reference_evidence_path, "Destination reference evidence") if reference_evidence_path else {}
    current_workbook = design.get("schema_version") == "1.5"
    default_requests = [
        template for template in templates if current_workbook and template.get("default_template_intent") not in (None, "")
        and flag(template["default_template_intent"], "default_template_intent") == "Y"
    ]
    card_controls_requested = current_workbook and any(
        not TEMPLATE_CARD_CONTROLS.isdisjoint(template) for template in templates
    )
    baseline_types = list(type_rows) if card_controls_requested else []
    card_requests = design.get("card_mappings", [])
    policy_requests = design.get("policy_assignments", [])
    projects_requested = current_workbook and any(
        has_project_controls(item) for template in templates for item in template.get("expense_types", [])
    )
    project_rows = read_csv_member(members[PROJECT_MEMBER], PROJECT_MEMBER)[1] if projects_requested else []
    tax_requested = current_workbook and any(
        "tax_classification_code" in item for template in templates for item in template.get("expense_types", [])
    )
    tax_product_requested = current_workbook and any(
        "tax_product_category_code" in item for template in templates for item in template.get("expense_types", [])
    )
    card_receipt_members = set()
    if any(has_card_receipts(template) for template in templates):
        card_receipt_members.add(TEMPLATE_MEMBER)
    if any(has_card_receipts(item) for template in templates for item in template.get("expense_types", [])):
        card_receipt_members.add(TYPE_MEMBER)
    task_schema = {}
    schema_report = {}
    if (card_requests or card_receipt_members or card_controls_requested or projects_requested
            or tax_requested or tax_product_requested or policy_requests or default_requests):
        from inspect_fsm_schema import inspect_schema
        try:
            schema_report = inspect_schema(baseline_bytes)
            task_schema = schema_report["members"]
        except (ValueError, KeyError, OSError, ET.ParseError, zipfile.BadZipFile) as error:
            raise CandidateBuildError(f"Task schema verification failed: {error}") from error
        for member in card_receipt_members:
            columns = TEMPLATE_CARD_RECEIPTS if member == TEMPLATE_MEMBER else TYPE_CARD_RECEIPTS
            require_columns(task_schema.get(member, {}).get("attributes", []), set(columns.values()), member)
        if projects_requested or tax_requested or tax_product_requested:
            type_schema = task_schema.get(TYPE_MEMBER, {})
            if type_schema.get("node_path") != "/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow":
                raise CandidateBuildError("The fresh export does not verify the expense type node.")
            if projects_requested:
                require_columns(type_schema["attributes"], PROJECT_TYPE_COLUMNS, TYPE_MEMBER)
            if tax_requested:
                require_columns(type_schema["attributes"], {"TaxClassificationCode"}, TYPE_MEMBER)
            if tax_product_requested:
                tax_columns = {"TaxProductCategoryCode", "LocationBehaviourCode"}
                require_columns(type_schema["attributes"], tax_columns, TYPE_MEMBER)
                require_columns(type_fields, tax_columns, TYPE_MEMBER)
    if tax_product_requested:
        category_roots, category_definitions, category_paths, owner_options = read_tax_product_references(
            tax_product_export_path, tax_options_export_path, design, schema_report
        )
    mapping_scopes = set()
    for section in ("card_mappings", "project_mappings", "policy_assignments"):
        if not current_workbook:
            break
        for index, item in enumerate(design.get(section, []), 1):
            label = f"{section}[{index}]"
            if not isinstance(item, dict):
                raise CandidateBuildError(f"{label} must be an object.")
            bu = require_text(item.get("business_unit"), f"{label}.business_unit")
            name = require_text(item.get("template_name"), f"{label}.template_name")
            mapping_scopes.add((bu.casefold(), name.casefold()))
    category_requested = any("category_code" in item or "category_value" in item
                             for template in templates for item in template.get("expense_types", []))
    try:
        available_categories, seed_map = reference_values.categories(references, design["environment"], baseline_sha256) if category_requested else (set(), {})
    except ValueError as error:
        raise CandidateBuildError(str(error)) from error

    default_business_unit = design.get("business_unit")
    template_deltas: list[dict[str, Any]] = []
    enabled_types = []
    for template_index, template in enumerate(templates, start=1):
        label = f"templates[{template_index}]"
        business_unit = require_text(
            template.get("business_unit", default_business_unit), f"{label}.business_unit", maximum=240
        )
        try:
            resolved_bu = reference_values.business_unit(references, design["environment"], baseline_sha256, business_unit)
        except ValueError as error:
            raise CandidateBuildError(str(error)) from error
        operation = template["operation"]
        expense_types = template.get("expense_types", [])
        if not isinstance(expense_types, list) or any(not isinstance(item, dict) for item in expense_types):
            raise CandidateBuildError(f"{label}.expense_types must be an array of objects.")
        card_receipt_types = [item for item in expense_types if has_card_receipts(item)]
        has_card_controls = current_workbook and not TEMPLATE_CARD_CONTROLS.isdisjoint(template)
        switch_default = template in default_requests
        if switch_default and operation != "edit":
            raise CandidateBuildError("Changing the business-unit default requires an existing template.")
        allow_card = current_workbook and (
            has_card_receipts(template) or bool(card_receipt_types)
            or has_card_controls
            or switch_default
            or (projects_requested and any(has_project_controls(item) for item in expense_types))
            or (tax_requested and any("tax_classification_code" in item for item in expense_types))
            or (business_unit.casefold(), template["name"].casefold()) in mapping_scopes
        )
        if switch_default:
            template = {key: value for key, value in template.items() if key != "default_template_intent"}
        template_after, template_before, existing_template_index = build_template_row(
            template_fields, template_rows, business_unit, template, operation, label,
            cash_only=design.get("schema_version") in {"1.2", "1.3", "1.4", "1.5"},
            allow_card=allow_card,
        )
        if has_card_controls:
            apply_template_card_controls(template, template_after, template_before, template_rows,
                                         baseline_types, members, task_schema, label)
        template = {**template, "name": template_after["Name"]}
        if existing_template_index is None:
            template_rows.append(template_after)
        else:
            template_rows[existing_template_index] = template_after

        type_changes: list[dict[str, Any]] = []
        seen_types: set[str] = set()
        for item in expense_types:
            type_name = require_text(item.get("name"), f"{label}.expense_types[].name", maximum=80)
            normalized_name = type_name.casefold()
            if normalized_name in seen_types:
                raise CandidateBuildError(f"Duplicate expense type in {label}: {type_name}")
            seen_types.add(normalized_name)
            item = deepcopy(item)
            if "category_value" in item and "category_code" not in item:
                submitted = require_text(item["category_value"], f"{label}.category_value", maximum=80)
                item["category_code"] = seed_map.get(submitted.casefold(), "")
            account = item.pop("account_number", ...)
            project_controls = projects_requested and has_project_controls(item)
            tax_control = tax_requested and "tax_classification_code" in item
            tax_product = item.pop("tax_product_category_code", ...) if tax_product_requested else ...
            if tax_control:
                tax_code = item.pop("tax_classification_code")
                if tax_code is not None:
                    tax_code = require_text(tax_code, f"{label}.tax_classification_code", maximum=30)
            type_operation, type_after, type_before, existing_type_index = build_type_row(
                type_fields, type_rows, business_unit, template, operation, item, seed_map,
                available_categories, label, require_explicit_category=design.get("schema_version") in {"1.2", "1.3", "1.4", "1.5"},
                cash_only_no_account_or_projects=design.get("schema_version") in {"1.3", "1.4", "1.5"},
                tax_fields_empty=design.get("schema_version") in {"1.4", "1.5"},
                allow_card_receipts=allow_card and has_card_receipts(item),
                allow_project_controls=project_controls,
                allow_tax_classification=tax_control,
                preserve_existing_tax_projects=current_workbook,
            )
            disabling_projects = project_controls and type_after["EnableProjectsFlag"] == "N"
            if disabling_projects and type_before["EnableProjectsFlag"] == "Y":
                owner = mapping_parent(type_before["BuName"], type_before["TemplateName"], type_before["Name"])
                if matching_indexes(project_rows, **owner):
                    raise CandidateBuildError(f"{label}: disabling Projects with project-unit exceptions is outside the qualified scope.")
            if project_controls and (not disabling_projects or type_before["EnableProjectsFlag"] == "Y"):
                try:
                    type_after["ExpenditureTypeName"] = reference_values.expenditure_type_name(
                        references, design["environment"], baseline_sha256, type_after["ExpenditureTypeName"],
                        expense_type_effective_on(type_after, label)
                    )
                except ValueError as error:
                    raise CandidateBuildError(
                        f"{label}: expense type {type_name!r} in template {template_after['Name']!r}: "
                        f"default Project Expenditure Type {type_after['ExpenditureTypeName']!r}: {error}"
                    ) from error
            if tax_control:
                if tax_code is None:
                    if type_operation != "edit":
                        raise CandidateBuildError(f"{label}: clearing Tax Classification Code requires an existing expense type.")
                    type_after["TaxClassificationCode"] = ""
                else:
                    starts_on = expense_type_start_date(type_after, label)
                    try:
                        type_after["TaxClassificationCode"] = reference_values.tax_classification_code(
                            references, design["environment"], baseline_sha256, resolved_bu, tax_code, starts_on
                        )
                    except ValueError as error:
                        raise CandidateBuildError(
                            f"{business_unit} / {template_after['Name']} / {type_name}: "
                            f"Tax Classification Code {tax_code!r} as of {starts_on}: {error}"
                        ) from error
            if tax_product is not ...:
                if type_operation != "edit":
                    raise CandidateBuildError(f"{label}: Tax Product Category assignment requires an existing expense type.")
                if type_after["LocationBehaviourCode"] != "REQUIRED":
                    raise CandidateBuildError(f"{label}: Tax Product Category requires Expense Location set to Required.")
                code = require_text(tax_product, f"{label}.tax_product_category_code", maximum=30)
                type_after["TaxProductCategoryCode"] = resolve_tax_product_category(
                    category_roots, category_definitions, category_paths, owner_options, code, type_after["BuName"],
                    expense_type_effective_on(type_after, label),
                )
            if type_operation == "create" and (
                account is ... or account is None or (isinstance(account, str) and not account.strip())
            ):
                raise CandidateBuildError(
                    f"{label}.expense_types[{type_name!r}].account_number is required for Create; "
                    "supply the implementor-approved natural expense account."
                )
            if account is not ...:
                if "Segment1" not in type_fields or "LedgerName" not in type_fields:
                    raise CandidateBuildError("Fresh schema must expose Segment1 and LedgerName for an expense account.")
                if account is None:
                    raise CandidateBuildError(
                        "Expense Type Account clearing is unsupported. "
                        "Supply an approved account to replace it or omit the field to preserve it."
                    )
                type_after["Segment1"] = require_text(account, f"{label}.account_number", maximum=25)
                try:
                    type_after["LedgerName"] = reference_values.ledger_name(references, design["environment"], baseline_sha256, resolved_bu)
                except ValueError as error:
                    raise CandidateBuildError(str(error)) from error
            if type_operation == "create":
                type_rows.append(type_after)
            elif type_operation == "edit" and existing_type_index is not None:
                type_rows[existing_type_index] = type_after
            type_name = type_after["Name"]
            if type_after.get("ItemizationBehaviourCode") in {"ENABLED", "REQUIRED"} and (
                type_before is None or type_before.get("ItemizationBehaviourCode") not in {"ENABLED", "REQUIRED"}
            ):
                enabled_types.append((business_unit, template["name"], type_name))
            fields_changed = changed_fields(type_before, type_after)
            if fields_changed:
                type_changes.append(
                    {
                        "operation": type_operation,
                        "key": {"business_unit": business_unit, "template": template["name"], "name": type_name},
                        "row_before_sha256": row_hash(type_before, type_fields) if type_before else None,
                        "row_after_sha256": row_hash(type_after, type_fields),
                        "fields": fields_changed,
                    }
                )

        template_changes = changed_fields(template_before, template_after)
        if template_changes or type_changes:
            template_deltas.append(
                {
                    "operation": operation,
                    "key": {"business_unit": business_unit, "name": template["name"]},
                    "row_before_sha256": row_hash(template_before, template_fields) if template_before else None,
                    "row_after_sha256": row_hash(template_after, template_fields),
                    "fields": template_changes,
                    "expense_types": type_changes,
                }
            )

    mapping_members, mapping_deltas = build_mapping_changes(
        design, templates, type_rows, members, baseline_bytes, enabled_types, references
    )
    if card_requests:
        try:
            codes = reference_values.card_expense_types(references, design["environment"], baseline_sha256)
            card_members, card_deltas = build_card_mapping_changes(
                card_requests, templates, members, task_schema.get(CARD_MAPPING_MEMBER), codes
            )
        except (ValueError, KeyError, OSError, ET.ParseError, zipfile.BadZipFile) as error:
            raise CandidateBuildError(f"Corporate-card mapping verification failed: {error}") from error
        mapping_members.update(card_members)
        mapping_deltas.extend(card_deltas)
    if policy_requests:
        expected_policy_hash = require_text(design["policy_export_sha256"], "policy_export_sha256").lower()
        policy_rows = read_policy_definitions(policy_export_path, expected_policy_hash, schema_report)
        policy_members, policy_deltas = build_policy_assignment_changes(
            policy_requests, templates, type_rows, members, schema_report, policy_rows
        )
        mapping_members.update(policy_members)
        mapping_deltas.extend(policy_deltas)
    if default_requests:
        default_members, default_deltas = build_default_template_changes(
            default_requests, template_rows, members, schema_report, design, references
        )
        mapping_members.update(default_members)
        mapping_deltas.extend(default_deltas)
    if not template_deltas and not mapping_deltas:
        raise CandidateBuildError("The normalized design produces no delta from the fresh baseline.")

    changed_members = {
        TEMPLATE_MEMBER: write_csv_member(template_fields, template_rows),
        TYPE_MEMBER: write_csv_member(type_fields, type_rows),
    }
    changed_members.update(mapping_members)
    # Do not reserialize a parent CSV for a mapping-only request.
    if not any(delta["fields"] for delta in template_deltas):
        changed_members.pop(TEMPLATE_MEMBER)
    if not any(delta["expense_types"] for delta in template_deltas):
        changed_members.pop(TYPE_MEMBER)
    candidate_buffer = io.BytesIO()
    with zipfile.ZipFile(candidate_buffer, "w") as archive:
        for info in infos:
            archive.writestr(info, changed_members.get(info.filename, members[info.filename]))
    with zipfile.ZipFile(candidate_buffer) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(members):
            raise CandidateBuildError("Candidate ZIP verification failed after construction.")
        for name, content in members.items():
            if name not in changed_members and archive.read(name) != content:
                raise CandidateBuildError(f"Protected baseline member changed unexpectedly: {name}")
    candidate_bytes = candidate_buffer.getvalue()
    candidate_sha256 = hashlib.sha256(candidate_bytes).hexdigest()
    preview = {
        "schema_version": design.get("schema_version") if design.get("schema_version") in {"1.2", "1.3", "1.4", "1.5"} else "1.1",
        "status": "candidate_built",
        "environment": design["environment"],
        "task_code": TASK_CODE,
        "operations": [template["operation"] for template in templates],
        "baseline": {
            "process_id": design["baseline_process_id"],
            "zip": str(baseline_zip),
            "sha256": baseline_sha256,
            "inventory": [info.filename for info in infos],
        },
        "normalized_design": {"path": str(design_path), "sha256": canonical_json_sha256(design)},
        "candidate": {"zip": str(output_zip), "sha256": candidate_sha256},
        "delta": {
            "templates": template_deltas,
            "mappings": mapping_deltas,
            "changed_members": sorted(changed_members),
            "protected_members": sorted(set(members) - set(changed_members)),
        },
        "validation": {
            "archive_integrity": "passed",
            "inventory_preserved": True,
            "protected_members_byte_identical": True,
            "baseline_checksum_matched": True,
            "task_schema_headers_matched": True,
            "duplicate_identity_checks": "passed",
            "card_settings": "candidate_checks_passed" if card_requests or card_receipt_members or card_controls_requested else "cash_scope",
            "next_gate": "core.data-loader Task Hook validation and immutable-preview approval",
        },
    }
    return candidate_bytes, preview


def build_candidate(
    baseline_zip: Path, design_path: Path, output_zip: Path, preview_path: Path, seed_reference_path: Path,
    reference_evidence_path: Path | None = None,
    policy_export_path: Path | None = None,
    tax_product_export_path: Path | None = None,
    tax_options_export_path: Path | None = None,
) -> dict[str, Any]:
    if output_zip.resolve() == preview_path.resolve():
        raise CandidateBuildError("Candidate ZIP and preview output must use different paths.")
    for output in (output_zip, preview_path):
        if output.exists() or output.is_symlink():
            raise CandidateBuildError(f"Refusing to overwrite existing output: {output}")
    candidate_bytes, preview = render_candidate(
        baseline_zip, design_path, output_zip, seed_reference_path, reference_evidence_path,
        policy_export_path, tax_product_export_path, tax_options_export_path,
    )
    publish_files({output_zip: candidate_bytes,
                   preview_path: (json.dumps(preview, indent=2, ensure_ascii=False) + "\n").encode("utf-8")})
    return preview


def default_seed_reference() -> Path:
    repository_root = Path(__file__).resolve().parents[6]
    return (
        repository_root
        / "pillars"
        / "erp"
        / "financials"
        / "expenses"
        / "manage-expense-report-templates"
        / "ora-resource"
        / "ora_reference_lookups.md"
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-zip", required=True, type=Path)
    parser.add_argument("--design-json", required=True, type=Path)
    parser.add_argument("--output-zip", required=True, type=Path)
    parser.add_argument("--preview-output", required=True, type=Path)
    parser.add_argument("--seed-reference", type=Path, default=default_seed_reference())
    parser.add_argument("--policy-export-zip", type=Path, help="Fresh Manage Policies by Expense Category export for policy assignments")
    parser.add_argument("--tax-product-export-zip", type=Path, help="Fresh Manage Product-Based Fiscal Classifications export")
    parser.add_argument("--tax-options-export-zip", type=Path, help="Fresh Manage Configuration Owner Tax Options export")
    parser.add_argument("--reference-evidence", required=True, type=Path,
                        help="Fresh core-captured category, BU, ledger, card-code, expenditure-type, and tax evidence as applicable")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        preview = build_candidate(
            args.baseline_zip,
            args.design_json,
            args.output_zip,
            args.preview_output,
            args.seed_reference,
            args.reference_evidence,
            args.policy_export_zip,
            args.tax_product_export_zip,
            args.tax_options_export_zip,
        )
    except CandidateBuildError as error:
        print(f"Candidate build failed: {error}", file=sys.stderr)
        return 2
    print(json.dumps(preview, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
