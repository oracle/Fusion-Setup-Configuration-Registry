#!/usr/bin/env python3
"""Convert Postal Code Ranges and Service Areas worksheets to Plan Copy XML."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_derived_factor_xml as derived_factor_xml  # noqa: E402
import excel_to_plan_copy_xml as eligibility_xml  # noqa: E402


POSTAL_CODE_RANGES_SHEET = "Postal Code Ranges"
SERVICE_AREAS_SHEET = "Service Areas"

POSTAL_RANGE_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "StartDate",
    "EndDate",
    "FromValue",
    "ToValue",
    "ZipRange",
    "PostalZipRange",
    "PstlZipRngId",
}
SERVICE_AREA_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "EndDate",
    "Name",
    "OrgUnitPrdct",
    "StartDate",
    "ServiceAreaName",
    "SvcAreaId",
    "PostalZipRangesInServiceAreaVO",
}
SERVICE_AREA_POSTAL_RANGE_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "StartDate",
    "EndDate",
    "ServiceAreaName",
    "PostalZipRange",
    "SvcAreaPstlZipRngId",
    "SvcAreaId",
    "PstlZipRngId",
}


@dataclass(frozen=True)
class PostalCodeRange:
    from_value: str
    to_value: str
    start_date: str
    end_date: str

    @property
    def name(self) -> str:
        return f"{self.from_value}-{self.to_value}"


@dataclass(frozen=True)
class ServiceAreaPostalRange:
    postal_code_range: str
    start_date: str
    end_date: str


@dataclass(frozen=True)
class ServiceArea:
    name: str
    service_type: str
    start_date: str
    end_date: str
    postal_code_ranges: tuple[ServiceAreaPostalRange, ...]


def _cell(row: tuple[str, ...], index: int) -> str:
    return row[index].strip() if index < len(row) else ""


def _required(value: str, *, worksheet: str, row_number: int, field: str) -> str:
    if not value:
        raise eligibility_xml.ConversionError(
            f"{worksheet} worksheet row {row_number} requires {field}."
        )
    return value


def _parse_date(
    value: str, *, worksheet: str, row_number: int, field: str, required: bool
) -> str:
    if not value:
        if required:
            raise eligibility_xml.ConversionError(
                f"{worksheet} worksheet row {row_number} requires {field}."
            )
        return ""
    for pattern in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            pass
    try:
        return date.fromisoformat(value[:10]).isoformat()
    except ValueError as exc:
        raise eligibility_xml.ConversionError(
            f"{worksheet} worksheet row {row_number} has invalid {field} '{value}'; "
            "use YYYY-MM-DD or YYYY/MM/DD."
        ) from exc


def _validate_date_range(
    start_date: str, end_date: str, *, worksheet: str, row_number: int
) -> None:
    if end_date and end_date < start_date:
        raise eligibility_xml.ConversionError(
            f"{worksheet} worksheet row {row_number} has End Date before Start Date."
        )


def _find_postal_header(rows: tuple[tuple[str, ...], ...]) -> int:
    expected = ("from value", "to value", "start date", "end date")
    for row_index, row in enumerate(rows):
        if tuple(eligibility_xml._normalized(value) for value in row[:4]) == expected:
            return row_index
    raise eligibility_xml.ConversionError(
        "No Postal Code Ranges header row was found; expected From Value, To Value, "
        "Start Date, and End Date."
    )


def parse_postal_code_ranges(
    rows: tuple[tuple[str, ...], ...]
) -> list[PostalCodeRange]:
    """Parse and validate unique package-local postal-code ranges."""
    header_index = _find_postal_header(rows)
    ranges: list[PostalCodeRange] = []
    seen: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        from_value = _required(
            _cell(row, 0),
            worksheet=POSTAL_CODE_RANGES_SHEET,
            row_number=row_number,
            field="From Value",
        )
        to_value = _required(
            _cell(row, 1),
            worksheet=POSTAL_CODE_RANGES_SHEET,
            row_number=row_number,
            field="To Value",
        )
        start_date = _parse_date(
            _cell(row, 2),
            worksheet=POSTAL_CODE_RANGES_SHEET,
            row_number=row_number,
            field="Start Date",
            required=True,
        )
        end_date = _parse_date(
            _cell(row, 3),
            worksheet=POSTAL_CODE_RANGES_SHEET,
            row_number=row_number,
            field="End Date",
            required=False,
        )
        _validate_date_range(
            start_date,
            end_date,
            worksheet=POSTAL_CODE_RANGES_SHEET,
            row_number=row_number,
        )
        postal_range = PostalCodeRange(from_value, to_value, start_date, end_date)
        key = eligibility_xml._exact_text_key(postal_range.name)
        if key in seen:
            raise eligibility_xml.ConversionError(
                f"Postal Code Ranges worksheet row {row_number} repeats range "
                f"'{postal_range.name}'."
            )
        seen.add(key)
        ranges.append(postal_range)
    return ranges


def _find_service_area_header(rows: tuple[tuple[str, ...], ...]) -> int:
    expected = (
        "name",
        "service type",
        "start date",
        "end date",
        "from value",
        "to value",
        "start date",
        "end date",
    )
    for row_index, row in enumerate(rows):
        normalized = tuple(eligibility_xml._normalized(value) for value in row[:8])
        if normalized == expected:
            return row_index
    raise eligibility_xml.ConversionError(
        "No Service Areas header row was found; expected Name, Service Type, Start Date, "
        "End Date, From Value, To Value, Start Date, and End Date."
    )


def parse_service_areas(rows: tuple[tuple[str, ...], ...]) -> list[ServiceArea]:
    """Parse service areas and their package-local postal-code-range links."""
    header_index = _find_service_area_header(rows)
    details: dict[str, tuple[str, str, str, str]] = {}
    associations: dict[str, list[ServiceAreaPostalRange]] = {}
    display_names: dict[str, str] = {}
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        name = _required(
            _cell(row, 0),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Name",
        )
        service_type = _required(
            _cell(row, 1),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Service Type",
        )
        start_date = _parse_date(
            _cell(row, 2),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Start Date",
            required=True,
        )
        end_date = _parse_date(
            _cell(row, 3),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="End Date",
            required=False,
        )
        _validate_date_range(
            start_date, end_date, worksheet=SERVICE_AREAS_SHEET, row_number=row_number
        )
        postal_from = _required(
            _cell(row, 4),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Postal Code Ranges From Value",
        )
        postal_to = _required(
            _cell(row, 5),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Postal Code Ranges To Value",
        )
        postal_start_date = _parse_date(
            _cell(row, 6),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Postal Code Ranges Start Date",
            required=True,
        )
        postal_end_date = _parse_date(
            _cell(row, 7),
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
            field="Postal Code Ranges End Date",
            required=False,
        )
        _validate_date_range(
            postal_start_date,
            postal_end_date,
            worksheet=SERVICE_AREAS_SHEET,
            row_number=row_number,
        )
        if postal_start_date < start_date or (end_date and postal_start_date > end_date):
            raise eligibility_xml.ConversionError(
                f"Service Areas worksheet row {row_number} postal-code range start date "
                "must be within the Service Area effective dates."
            )
        if postal_end_date and (postal_end_date < start_date or (end_date and postal_end_date > end_date)):
            raise eligibility_xml.ConversionError(
                f"Service Areas worksheet row {row_number} postal-code range end date "
                "must be within the Service Area effective dates."
            )
        if end_date and not postal_end_date:
            raise eligibility_xml.ConversionError(
                f"Service Areas worksheet row {row_number} requires Postal Code Ranges "
                "End Date when the Service Area has an End Date."
            )
        key = eligibility_xml._exact_text_key(name)
        attributes = (name, service_type, start_date, end_date)
        if key in details and details[key] != attributes:
            raise eligibility_xml.ConversionError(
                f"Service Areas worksheet row {row_number} repeats Service Area '{name}' "
                "with inconsistent Service Type or effective dates."
            )
        details[key] = attributes
        display_names[key] = name
        postal_range = f"{postal_from}-{postal_to}"
        association = ServiceAreaPostalRange(
            postal_range, postal_start_date, postal_end_date
        )
        area_associations = associations.setdefault(key, [])
        if association in area_associations:
            raise eligibility_xml.ConversionError(
                f"Service Areas worksheet row {row_number} repeats postal-code range "
                f"'{postal_range}' for Service Area '{name}'."
            )
        area_associations.append(association)
    return [
        ServiceArea(*details[key], tuple(associations[key]))
        for key in display_names
    ]


def _one_visible_sheet(workbook, sheet_name: str):
    matches = [
        sheet
        for sheet in workbook.sheets
        if eligibility_xml._normalized(sheet.title) == eligibility_xml._normalized(sheet_name)
    ]
    if not matches:
        return None
    if len(matches) != 1:
        raise eligibility_xml.ConversionError(
            f"The workbook must contain exactly one '{sheet_name}' worksheet."
        )
    sheet = matches[0]
    if sheet.state != "visible":
        raise eligibility_xml.ConversionError(f"The '{sheet_name}' worksheet must be visible.")
    return sheet


def read_workbook_service_area_setup(
    path: Path,
) -> tuple[list[PostalCodeRange], list[ServiceArea]]:
    """Read both service-area worksheets from the current Benefits workbook."""
    if path.suffix.casefold() != ".xlsx":
        raise eligibility_xml.ConversionError(
            "The input must be an .xlsx workbook; legacy .xls files are not supported."
        )
    try:
        workbook = eligibility_xml.benefits_workbook.read_workbook(path)
    except Exception as exc:
        raise eligibility_xml.ConversionError(
            f"Unable to read Benefits setup workbook {path}: {exc}"
        ) from exc
    postal_ranges = eligibility_xml._parse_optional_sheet(
        _one_visible_sheet(workbook, POSTAL_CODE_RANGES_SHEET), parse_postal_code_ranges
    )
    service_areas = eligibility_xml._parse_optional_sheet(
        _one_visible_sheet(workbook, SERVICE_AREAS_SHEET), parse_service_areas
    )
    validate_service_area_postal_ranges(service_areas, postal_ranges)
    return postal_ranges, service_areas


def validate_service_area_postal_ranges(
    service_areas: list[ServiceArea], postal_ranges: list[PostalCodeRange]
) -> None:
    """Require every service-area link to point at a range in this package."""
    ranges_by_name = {
        eligibility_xml._exact_text_key(postal_range.name): postal_range
        for postal_range in postal_ranges
    }
    for service_area in service_areas:
        for association in service_area.postal_code_ranges:
            range_key = eligibility_xml._exact_text_key(association.postal_code_range)
            postal_range = ranges_by_name.get(range_key)
            if postal_range is None:
                raise eligibility_xml.ConversionError(
                    f"Service Area '{service_area.name}' references postal-code range "
                    f"'{association.postal_code_range}' that is not defined in the "
                    "Postal Code Ranges worksheet."
                )
            if association.start_date < postal_range.start_date or (
                postal_range.end_date and association.start_date > postal_range.end_date
            ):
                raise eligibility_xml.ConversionError(
                    f"Service Area '{service_area.name}' postal-code range "
                    f"'{association.postal_code_range}' starts outside that Postal Code "
                    "Range's effective dates."
                )
            if association.end_date and (
                association.end_date < postal_range.start_date
                or (postal_range.end_date and association.end_date > postal_range.end_date)
            ):
                raise eligibility_xml.ConversionError(
                    f"Service Area '{service_area.name}' postal-code range "
                    f"'{association.postal_code_range}' ends outside that Postal Code "
                    "Range's effective dates."
                )
            if postal_range.end_date and not association.end_date:
                raise eligibility_xml.ConversionError(
                    f"Service Area '{service_area.name}' postal-code range "
                    f"'{association.postal_code_range}' requires an End Date because "
                    "the referenced Postal Code Range has an End Date."
                )


def _load_template(
    path: Path, root_name: str, row_name: str, required_fields: set[str]
) -> tuple[ET.Element, ET.Element]:
    root, rows = derived_factor_xml._template_rows(path, root_name, row_name)
    fields = {eligibility_xml._local_name(child.tag) for child in rows[0]}
    missing = sorted(required_fields - fields)
    if missing:
        raise eligibility_xml.ConversionError(
            f"{root_name} sample row is missing: " + ", ".join(missing)
        )
    return root, rows[0]


def load_postal_code_range_template(path: Path) -> ET.Element:
    root, _ = _load_template(
        path,
        "PostalZipRangeVO",
        "PostalZipRangeVORow",
        POSTAL_RANGE_REQUIRED_FIELDS,
    )
    return root


def load_service_area_template(path: Path) -> ET.Element:
    root, row = _load_template(
        path,
        "ServiceAreaVO",
        "ServiceAreaVORow",
        SERVICE_AREA_REQUIRED_FIELDS,
    )
    child_container = eligibility_xml._direct_child(row, "PostalZipRangesInServiceAreaVO")
    assert child_container is not None
    child_rows = [
        child
        for child in child_container
        if eligibility_xml._local_name(child.tag) == "PostalZipRangesInServiceAreaVORow"
    ]
    if not child_rows:
        raise eligibility_xml.ConversionError(
            "ServiceArea sample has no PostalZipRangesInServiceAreaVORow."
        )
    fields = {eligibility_xml._local_name(child.tag) for child in child_rows[0]}
    missing = sorted(SERVICE_AREA_POSTAL_RANGE_REQUIRED_FIELDS - fields)
    if missing:
        raise eligibility_xml.ConversionError(
            "ServiceArea postal-code range sample row is missing: " + ", ".join(missing)
        )
    return root


SERVICE_TYPE_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Service Area service type", "BEN_PRDCT", "OrgUnitPrdct"
)


def _empty_output(template_root: ET.Element, row_name: str) -> tuple[ET.Element, ET.Element]:
    template_row = next(
        child for child in template_root if eligibility_xml._local_name(child.tag) == row_name
    )
    output = copy.deepcopy(template_root)
    for child in list(output):
        if eligibility_xml._local_name(child.tag) == row_name:
            output.remove(child)
    return output, template_row


def convert_postal_code_ranges(
    template_root: ET.Element, postal_ranges: list[PostalCodeRange]
) -> ET.Element:
    """Clone the exported postal-code range row for every validated range."""
    output, template_row = _empty_output(template_root, "PostalZipRangeVORow")
    for postal_range in postal_ranges:
        row = copy.deepcopy(template_row)
        values = {
            "ViewInstanceName": "PostalCodeRange",
            "GroupingKey": postal_range.name,
            "StartDate": postal_range.start_date,
            "EndDate": postal_range.end_date,
            "FromValue": postal_range.from_value,
            "ToValue": postal_range.to_value,
            "ZipRange": postal_range.name,
            "PostalZipRange": postal_range.name,
            "PstlZipRngId": "",
        }
        for field_name, value in values.items():
            eligibility_xml._set_element(row, field_name, value)
        output.append(row)
    return output


def convert_service_areas(
    template_root: ET.Element,
    service_areas: list[ServiceArea],
    resolver: eligibility_xml.LookupResolver,
) -> ET.Element:
    """Render service areas and their package-local postal-code-range links."""
    output, template_row = _empty_output(template_root, "ServiceAreaVORow")
    for service_area in service_areas:
        row = copy.deepcopy(template_row)
        service_type = resolver.resolve(SERVICE_TYPE_LOOKUP, service_area.service_type)[
            "OrgUnitPrdct"
        ]
        values = {
            "ViewInstanceName": "ServiceArea",
            "GroupingKey": service_area.name,
            "EndDate": service_area.end_date,
            "Name": service_area.name,
            "OrgUnitPrdct": service_type,
            "StartDate": service_area.start_date,
            "ServiceAreaName": service_area.name,
            "SvcAreaId": "",
        }
        for field_name, value in values.items():
            eligibility_xml._set_element(row, field_name, value)

        container = eligibility_xml._direct_child(row, "PostalZipRangesInServiceAreaVO")
        assert container is not None
        child_template = next(
            child
            for child in container
            if eligibility_xml._local_name(child.tag)
            == "PostalZipRangesInServiceAreaVORow"
        )
        for child in list(container):
            if eligibility_xml._local_name(child.tag) == "PostalZipRangesInServiceAreaVORow":
                container.remove(child)
        for association in service_area.postal_code_ranges:
            child = copy.deepcopy(child_template)
            child_values = {
                "ViewInstanceName": "PostalCodeRangesInServiceArea",
                "GroupingKey": f"{association.postal_code_range},{service_area.name}",
                "StartDate": association.start_date,
                "EndDate": association.end_date,
                "ServiceAreaName": service_area.name,
                "PostalZipRange": association.postal_code_range,
                "SvcAreaPstlZipRngId": "",
                "SvcAreaId": "",
                "PstlZipRngId": "",
            }
            for field_name, value in child_values.items():
                eligibility_xml._set_element(child, field_name, value)
            container.append(child)
        output.append(row)
    return output
