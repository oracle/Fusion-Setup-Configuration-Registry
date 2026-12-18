#!/usr/bin/env python3
"""Pre-import validator for Performance Templates FSM CSV archives.

The validator checks locally verifiable archive invariants: documented
GroupingKey composition, parent references, FSM section types, known view
instance names, section rating-model restrictions, numeric/duplicate checks,
period dates/ownership and the forbidden literal
``#null``. It does not replace task-level validation or Data Loader approval.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Mapping, Sequence


_archive_spec = importlib.util.spec_from_file_location(
    "performance_management_foreign_keys",
    Path(__file__).resolve().parents[3] / "performance-management-common/scripts/validate_performance_management_foreign_keys.py",
)
_archive = importlib.util.module_from_spec(_archive_spec)
sys.modules[_archive_spec.name] = _archive
_archive_spec.loader.exec_module(_archive)


# Resolve the sibling by path for CLI and importlib-based callers alike.
_checks_spec = importlib.util.spec_from_file_location(
    "performance_template_general_process", Path(__file__).with_name("validate_general_process.py")
)
_checks = importlib.util.module_from_spec(_checks_spec)
_checks_spec.loader.exec_module(_checks)

_section_spec = importlib.util.spec_from_file_location(
    "performance_template_sections_content", Path(__file__).with_name("validate_sections_content.py")
)
_section_checks = importlib.util.module_from_spec(_section_spec)
_section_spec.loader.exec_module(_section_checks)

_period_spec = importlib.util.spec_from_file_location(
    "performance_template_periods", Path(__file__).with_name("validate_periods.py")
)
_period_checks = importlib.util.module_from_spec(_period_spec)
_period_spec.loader.exec_module(_period_checks)


TEMPLATE = ("template_name", "template_date_from", "template_date_to")
ROLE = ("RoleTypeCode", "RoleName", "RoleDateFrom", "RoleDateTo")
SECTION = (
    "SectionDefnName",
    "SectionDefnDescription",
    "SectionDefnDateFrom",
    "SectionDefnDateTo",
)

GROUPING_KEY_FIELDS: Mapping[str, Sequence[object]] = {
    "HRA_TEMPLATE.csv": (TEMPLATE,),
    "HRA_TEMPLATE_TRANSLATION.csv": (TEMPLATE,),
    "HRA_TEMPLATE_ROLE.csv": (TEMPLATE, ROLE),
    "HRA_TEMPLATE_SECTION.csv": (TEMPLATE, SECTION),
    "HRA_TEMPL_SEC_ITEMS.csv": (TEMPLATE, SECTION, "CiName", "CiContextName"),
    "HRA_PROCESS_STEP_ALERTS.csv": (TEMPLATE, "StepCode"),
    "HRA_TMPL_PERIODS.csv": ("CustomaryName",),
    "HRA_TMPL_PERIODS_TRANSLATION.csv": ("CustomaryName",),
    "HRA_TMPL_PERIOD_DATES.csv": ("CustomaryName", "StepCode"),
    "ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv": (
        "CustomaryName",
        "EligibilityProfileName",
    ),
    "ORA_HRA_TMPL_PERIOD_QSTNR.csv": (
        "CustomaryName",
        "UserRoleTypeCode",
        "RoleName",
        "RoleDateFrom",
        "RoleDateTo",
    ),
    "ORA_HRA_TEMPLATE_ROLE_ACTION.csv": (TEMPLATE, ROLE, SECTION),
    # The document-type entity is parent-resolved and must not have a key.
    "ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv": (),
}

PARENT_MEMBER: Mapping[str, str] = {
    "HRA_PROCESS_STEP_ALERTS.csv": "HRA_TEMPLATE.csv",
    "HRA_TEMPLATE_ROLE.csv": "HRA_TEMPLATE.csv",
    "HRA_TEMPLATE_TRANSLATION.csv": "HRA_TEMPLATE.csv",
    "HRA_TEMPLATE_SECTION.csv": "HRA_TEMPLATE.csv",
    "HRA_TEMPL_SEC_ITEMS.csv": "HRA_TEMPLATE_SECTION.csv",
    "ORA_HRA_TEMPLATE_ROLE_ACTION.csv": "HRA_TEMPLATE_SECTION.csv",
    "HRA_TMPL_PERIODS.csv": "HRA_TEMPLATE.csv",
    "HRA_TMPL_PERIODS_TRANSLATION.csv": "HRA_TMPL_PERIODS.csv",
    "HRA_TMPL_PERIOD_DATES.csv": "HRA_TMPL_PERIODS.csv",
    "ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv": "HRA_TMPL_PERIODS.csv",
    "ORA_HRA_TMPL_PERIOD_QSTNR.csv": "HRA_TMPL_PERIODS.csv",
    "ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv": "HRA_TMPL_PERIODS.csv",
}

EXPECTED_VIEW_INSTANCE_NAMES: Mapping[str, str] = {
    # The CSV instance name differs from the metadata XML's node name.
    "ORA_HRA_TMPL_PERIOD_QSTNR.csv": "TemplatePeriodQstnr",
    "ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv": "TmplPeriodElgbltyProfileObj",
}

SECTION_TYPES_WITHOUT_RATING_MODEL = frozenset({"QUESTIONNAIRE", "WFF", "MFF"})


@dataclass(frozen=True)
class CsvRow:
    member: str
    line: int
    values: Mapping[str, str]


@dataclass(frozen=True)
class Issue:
    code: str
    member: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.member}:{self.line}: {self.code}: {self.message}"


def normalized_member_name(name: str) -> str:
    """Return a CSV member's base name, regardless of ZIP folder layout."""
    return Path(name).name


def read_csv_members(source: Path) -> tuple[dict[str, list[CsvRow]], list[Issue]]:
    """Read CSV files from an extracted archive directory or a ZIP file."""
    members: dict[str, list[CsvRow]] = {}
    issues: list[Issue] = []
    try:
        for source_name, header, rows in _archive.csv_members(source):
            member = normalized_member_name(source_name)
            if member in members:
                issues.append(
                    Issue("DUPLICATE_MEMBER", member, 0, "archive contains multiple CSV members with this name")
                )
                continue
            if not header:
                issues.append(Issue("EMPTY_MEMBER", member, 0, "CSV member has no header row"))
                continue
            members[member] = [
                CsvRow(member, row_number, {key: value or "" for key, value in row.items() if key})
                for row_number, row in enumerate(rows, start=2)
            ]
    except _archive.CsvInputError as error:
        return {}, [Issue("INPUT", str(source), 0, str(error))]
    return members, issues


def value_for(row: CsvRow, field: str, *, scope: str = "") -> str | None:
    """Get a field, accepting the documented qualified parent-reference forms."""
    candidates = {
        "template_name": (
            "HRA_TEMPLATE.Name",
            "TmplDefnName",
            "HRA_TMPL_PERIODS.TmplDefnName",
            "HRA_TEMPLATE_SECTION.TmplDefnName",
            "Name",
        ),
        "template_date_from": (
            "HRA_TEMPLATE.DateFrom",
            "TmplDefnDateFrom",
            "HRA_TMPL_PERIODS.TmplDefnDateFrom",
            "HRA_TEMPLATE_SECTION.TmplDefnDateFrom",
            "DateFrom",
        ),
        "template_date_to": (
            "HRA_TEMPLATE.DateTo",
            "TmplDefnDateTo",
            "HRA_TMPL_PERIODS.TmplDefnDateTo",
            "HRA_TEMPLATE_SECTION.TmplDefnDateTo",
            "DateTo",
        ),
        # Oracle's exported role-action rows use UserRoleTypeCode rather than
        # the RoleTypeCode field used by template-role rows.  They represent
        # the same business-key component in their respective CSV members.
        "RoleTypeCode": ("RoleTypeCode", "UserRoleTypeCode"),
        # Period children normally carry their parent as a qualified field.
        # Accept that exported form when validating their GroupingKey.
        "CustomaryName": ("CustomaryName", "HRA_TMPL_PERIODS.CustomaryName"),
    }.get(field, (field,))
    if scope == "root_template":
        candidates = {"template_name": ("Name",), "template_date_from": ("DateFrom",), "template_date_to": ("DateTo",)}.get(field, candidates)
    for candidate in candidates:
        if candidate in row.values:
            return row.values[candidate]
    return None


def format_key_value(field: str, value: str) -> str:
    if "date" not in field.lower():
        return value
    for pattern in ("%Y/%m/%d", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, pattern).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return value


def key_components(row: CsvRow, specification: Sequence[object]) -> tuple[list[str] | None, list[str]]:
    values: list[str] = []
    missing: list[str] = []
    for item in specification:
        fields = item if isinstance(item, tuple) else (item,)
        for field in fields:
            value = value_for(row, field, scope="root_template" if row.member == "HRA_TEMPLATE.csv" else "")
            if value is None or value == "":
                missing.append(str(field))
            else:
                values.append(format_key_value(str(field), value))
    return (None if missing else values), missing


def root_identity(row: CsvRow) -> tuple[str, str, str] | None:
    components, missing = key_components(row, TEMPLATE)
    return tuple(components) if not missing and components else None  # type: ignore[return-value]


def period_identity(row: CsvRow) -> tuple[str, str, str, str] | None:
    root = root_identity(row)
    customary_name = value_for(row, "CustomaryName")
    if root is None or not customary_name:
        return None
    return (*root, customary_name)


def section_identity(row: CsvRow) -> tuple[str, ...] | None:
    root = root_identity(row)
    section, missing = key_components(row, SECTION)
    if root is None or missing or section is None:
        return None
    return (*root, *section)


def parent_reference(row: CsvRow, parent_member: str) -> tuple[str, ...] | None:
    if parent_member == "HRA_TEMPLATE.csv":
        if row.member == "HRA_TEMPLATE_TRANSLATION.csv" and all(
            field in row.values for field in ("TmplDefnName", "TmplDefnDateFrom", "TmplDefnDateTo")
        ):
            return (
                row.values["TmplDefnName"],
                format_key_value("template_date_from", row.values["TmplDefnDateFrom"]),
                format_key_value("template_date_to", row.values["TmplDefnDateTo"]),
            )
        values, missing = key_components(row, TEMPLATE)
        return tuple(values) if values is not None and not missing else None
    if parent_member == "HRA_TMPL_PERIODS.csv":
        # Period document-type children also carry their own unqualified
        # Name/DateFrom/DateTo fields.  Prefer the qualified period-parent
        # reference so those child fields cannot be mistaken for the root
        # template identity.
        parent_name = (
            row.values.get("HRA_TMPL_PERIODS.TmplDefnName")
            or row.values.get("TmplDefnName")
            or row.values.get("HRA_TEMPLATE.Name")
            or row.values.get("Name")
        )
        parent_from = (
            row.values.get("HRA_TMPL_PERIODS.TmplDefnDateFrom")
            or row.values.get("TmplDefnDateFrom")
            or row.values.get("HRA_TEMPLATE.DateFrom")
            or row.values.get("DateFrom")
        )
        parent_to = (
            row.values.get("HRA_TMPL_PERIODS.TmplDefnDateTo")
            or row.values.get("TmplDefnDateTo")
            or row.values.get("HRA_TEMPLATE.DateTo")
            or row.values.get("DateTo")
        )
        customary_name = value_for(row, "HRA_TMPL_PERIODS.CustomaryName") or value_for(row, "CustomaryName")
        if not parent_name or not parent_from or not parent_to or not customary_name:
            return None
        return (
            parent_name,
            format_key_value("template_date_from", parent_from),
            format_key_value("template_date_to", parent_to),
            customary_name,
        )
    if parent_member == "HRA_TEMPLATE_SECTION.csv":
        root, root_missing = key_components(row, TEMPLATE)
        section, section_missing = key_components(row, SECTION)
        if root is None or section is None or root_missing or section_missing:
            return None
        return (*root, *section)
    raise ValueError(f"No parent-reference resolver for {parent_member}")


def validate_grouping_keys(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    issues: list[Issue] = []
    for member, rows in members.items():
        if member not in GROUPING_KEY_FIELDS:
            continue
        specification = GROUPING_KEY_FIELDS[member]
        for row in rows:
            actual = row.values.get("GroupingKey")
            if not specification:
                if actual:
                    issues.append(Issue("GROUPING_KEY_MUST_BE_BLANK", member, row.line, "this record is parent-resolved"))
                continue
            components, missing = key_components(row, specification)
            if missing:
                issues.append(Issue("MISSING_KEY_COMPONENT", member, row.line, f"missing {', '.join(missing)}"))
                continue
            expected = ",".join(components or [])
            if actual != expected:
                issues.append(Issue("GROUPING_KEY_MISMATCH", member, row.line, f"expected {expected!r}; found {actual!r}"))
    return issues


def validate_parent_references(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    issues: list[Issue] = []
    parent_identities = {
        "HRA_TEMPLATE.csv": {identity for row in members.get("HRA_TEMPLATE.csv", []) if (identity := root_identity(row))},
        "HRA_TMPL_PERIODS.csv": {identity for row in members.get("HRA_TMPL_PERIODS.csv", []) if (identity := period_identity(row))},
        "HRA_TEMPLATE_SECTION.csv": {identity for row in members.get("HRA_TEMPLATE_SECTION.csv", []) if (identity := section_identity(row))},
    }
    for member, parent_member in PARENT_MEMBER.items():
        rows = members.get(member, [])
        if rows and parent_member not in members:
            issues.append(Issue("MISSING_PARENT_MEMBER", member, 0, f"requires {parent_member}"))
            continue
        for row in rows:
            reference = parent_reference(row, parent_member)
            if reference is None:
                issues.append(Issue("MISSING_PARENT_REFERENCE", member, row.line, f"cannot form {parent_member} identity"))
            elif reference not in parent_identities[parent_member]:
                issues.append(Issue("STALE_PARENT_REFERENCE", member, row.line, f"does not resolve to a {parent_member} row"))
    return issues


def validate_forbidden_nulls(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    return [
        Issue("FORBIDDEN_HASH_NULL", member, row.line, f"{field} contains #null; leave generated IDs empty")
        for member, rows in members.items()
        for row in rows
        for field, value in row.values.items()
        if value.strip().lower() == "#null"
    ]


def validate_fsm_section_types(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    """Reject REST/export-only section type codes that FSM does not accept."""
    return [
        Issue(
            "NONCANONICAL_FSM_SECTION_TYPE",
            row.member,
            row.line,
            "SectionTypeCode GOALS is a REST/export value; use the FSM lookup code GOAL",
        )
        for row in members.get("HRA_TEMPLATE_SECTION.csv", [])
        if row.values.get("SectionTypeCode") == "GOALS"
    ]


def validate_view_instance_names(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    """Check known CSV instance names without deriving them from XML nodes."""
    return [
        Issue(
            "INVALID_VIEW_INSTANCE_NAME",
            row.member,
            row.line,
            f"ViewInstanceName must be {expected!r}; found {row.values.get('ViewInstanceName')!r}",
        )
        for member, expected in EXPECTED_VIEW_INSTANCE_NAMES.items()
        for row in members.get(member, [])
        if row.values.get("ViewInstanceName") != expected
    ]


def validate_section_rating_models(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    """Reject the section rating-model combinations forbidden by HRA-960300."""
    issues: list[Issue] = []
    for row in members.get("HRA_TEMPLATE_SECTION.csv", []):
        model = row.values.get("SectionRatingModelCode", "")
        if not model:
            continue
        section_type = row.values.get("SectionTypeCode")
        rate_section = row.values.get("RateSectionFlag")
        if section_type in SECTION_TYPES_WITHOUT_RATING_MODEL or rate_section != "Y":
            section = row.values.get("SectionDefnName", "")
            issues.append(
                Issue(
                    "SECTION_RATING_MODEL_NOT_ALLOWED",
                    row.member,
                    row.line,
                    f"SectionRatingModelCode must be blank for section {section!r} "
                    f"with SectionTypeCode={section_type!r} and RateSectionFlag={rate_section!r}; "
                    f"found {model!r} (HRA-960300)",
                )
            )
    return issues


def validate_general_process_numbers(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    pairs = {
        "HRA_TEMPLATE.csv": _checks.ROOT_NUMBERS,
        "HRA_TEMPLATE_ROLE.csv": _checks.ROLE_NUMBERS,
        "HRA_PROCESS_STEP_ALERTS.csv": _checks.ALERT_NUMBERS,
    }
    return [
        Issue("GENERAL_PROCESS_VALUE", member, row.line, f"{field} {message}")
        for member, checks in pairs.items()
        for row in members.get(member, [])
        for field, message in _checks.numeric_issues(row.values, checks)
    ]


def validate_section_content_values(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    """Validate final numeric values and duplicate identities within their parents."""
    issues, sequences = [], set()
    for member in ("HRA_TEMPLATE_SECTION.csv", "HRA_TEMPL_SEC_ITEMS.csv", "ORA_HRA_TEMPLATE_ROLE_ACTION.csv"):
        identities = set()
        for row in members.get(member, []):
            parts, missing = key_components(row, GROUPING_KEY_FIELDS[member])
            if not missing:
                key = tuple(parts)
                if key in identities:
                    issues.append(Issue("DUPLICATE_CHILD", member, row.line, "duplicate child business identity within its parent"))
                identities.add(key)
            if member == "ORA_HRA_TEMPLATE_ROLE_ACTION.csv":
                continue
            is_section = member == "HRA_TEMPLATE_SECTION.csv"
            fields = ("SectionMinimumWeight", "SectionWeight") if is_section else ("MinimumWeight", "Weight")
            for field, message in _section_checks.weight_issues(row.values, *fields, item=not is_section):
                issues.append(Issue("SECTION_CONTENT_VALUE", member, row.line, f"{field} {message}"))
            if is_section and row.values.get("SequenceNumber") not in (None, ""):
                error = _section_checks.sequence_issue(row.values["SequenceNumber"])
                if error:
                    issues.append(Issue("SECTION_CONTENT_VALUE", member, row.line, error))
                elif root_identity(row) is not None:
                    sequence = (root_identity(row), Decimal(row.values["SequenceNumber"]))
                    if sequence in sequences:
                        issues.append(Issue("DUPLICATE_SECTION_SEQUENCE", member, row.line, "section sequence must be unique within the template"))
                    sequences.add(sequence)
    return issues


def validate_period_values(members: Mapping[str, list[CsvRow]]) -> list[Issue]:
    """Final archive checks; live lifecycle/lookup evidence remains in preflight."""
    issues = []
    roots = {root_identity(row): row.values for row in members.get("HRA_TEMPLATE.csv", [])}
    periods = {period_identity(row): row.values for row in members.get("HRA_TMPL_PERIODS.csv", [])}
    for member in ("HRA_TMPL_PERIODS.csv", "HRA_TMPL_PERIOD_DATES.csv",
                   "ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv", "ORA_HRA_TMPL_PERIOD_QSTNR.csv",
                   "ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv"):
        seen = set()
        for row in members.get(member, []):
            values = dict(row.values)
            parent = parent_reference(row, "HRA_TMPL_PERIODS.csv") if member != "HRA_TMPL_PERIODS.csv" else period_identity(row)
            period = periods.get(parent, {}) if parent is not None else {}
            root = roots.get(parent[:3], {}) if parent is not None else {}
            if member == "ORA_HRA_TMPL_PERIOD_DOCUMENT_TYPE.csv":
                key = (parent, values.get("Name"), values.get("DateFrom"), values.get("DateTo")) if parent and all(values.get(f) for f in ("Name", "DateFrom", "DateTo")) else None
            else:
                parts, missing = key_components(row, GROUPING_KEY_FIELDS[member])
                key = tuple(parts) if not missing else None
            if key is not None and key in seen:
                issues.append(Issue("DUPLICATE_PERIOD_CHILD", member, row.line, "duplicate period or child business identity"))
            seen.add(key)
            if member == "HRA_TMPL_PERIOD_DATES.csv":
                if "NominalFromDate" in period:
                    values["NominalFromDate"] = period["NominalFromDate"]
                values["TemplateTypeCode"] = root.get("TemplateTypeCode")
            if member in ("HRA_TMPL_PERIODS.csv", "HRA_TMPL_PERIOD_DATES.csv"):
                for field, message in _period_checks.period_value_issues(values):
                    issues.append(Issue("PERIOD_VALUE", member, row.line, f"{field} {message}"))
            if member == "HRA_TMPL_PERIODS.csv":
                for field, bound, before in (("NominalFromDate", "DateFrom", True), ("NominalToDate", "DateTo", False)):
                    try:
                        actual, boundary = _period_checks.day(values.get(field)), _period_checks.day(root.get(bound))
                    except ValueError:
                        continue  # Missing schema/parent fields are owned by the existing graph gates.
                    outside = actual < boundary if before else actual > boundary
                    if outside:
                        issues.append(Issue("PERIOD_VALUE", member, row.line, f"{field} lies outside the template date range"))
            if member == "ORA_TMPL_PERIOD_ELIGIBILITY_PROFILE.csv" and period.get("ShortName"):
                # Native FSM exports use BenColumnValue for REST ColumnValue.
                column_value = values.get("BenColumnValue", values.get("ColumnValue"))
                if column_value != period["ShortName"]:
                    issues.append(Issue("PERIOD_ELIGIBILITY_OWNER", member, row.line, "ColumnValue must equal the final parent period ShortName"))
    return issues


def validate(source: Path) -> list[Issue]:
    """Return all locally detectable validation issues for *source*."""
    members, issues = read_csv_members(source)
    if issues and not members:
        return issues
    return [
        *issues,
        *validate_forbidden_nulls(members),
        *validate_fsm_section_types(members),
        *validate_view_instance_names(members),
        *validate_section_rating_models(members),
        *validate_general_process_numbers(members),
        *validate_section_content_values(members),
        *validate_period_values(members),
        *validate_grouping_keys(members),
        *validate_parent_references(members),
    ]


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="extracted FSM archive directory or ZIP file")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    issues = validate(args.archive)
    if not issues:
        print("PASS: FSM section-type, view-instance, section-rating-model, General/Process numeric, Sections/Content numeric/duplicate, Periods value/duplicate/owner, GroupingKey, parent-reference, and #null checks passed.")
        return 0
    for issue in issues:
        print(f"ERROR: {issue}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
