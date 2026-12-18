#!/usr/bin/env python3
"""Convert LOS, combined Age/LOS, Hours Worked, and FTE worksheets."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_derived_factor_xml as derived_factor_xml  # noqa: E402
import excel_to_plan_copy_xml as eligibility_xml  # noqa: E402


LOS_SHEET_NAMES = ("Derived Factors - LOS", "Length of Service")
COMBINED_AGE_LOS_SHEET_NAMES = (
    "Derived Factors - Age and LOS",
    "Age and Service",
)
HOURS_WORKED_SHEET_NAMES = ("Derived Factors - Hours Worked", "Hours Worked")
FTE_SHEET_NAMES = ("Derived Factors - FTE", "Full-Time Equivalent")

LOS_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "LosDetCd",
    "LosDtToUseCd",
    "LosUom",
    "MnLosNum",
    "MxLosNum",
    "Name",
    "NoMnLosNumAplsFlag",
    "NoMxLosNumAplsFlag",
    "RndgCd",
    "UseOveridSvcDtFlag",
    "LosFactorName",
    "ConfigId1",
    "LosCalcRl",
    "LosDetRl",
    "LosDtToUseRl",
    "LosFctrId",
    "RndgRl",
}
COMBINED_AGE_LOS_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "CmbndMaxVal",
    "CmbndMinVal",
    "Name",
    "CombinedAgeLosFactorName",
    "AgeFactorName",
    "LosFactorName",
    "AgeFctrId",
    "CmbnAgeLosFctrId",
    "LosFctrId",
}
HOURS_WORKED_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "HrsSrcCd",
    "HrsWkdDetCd",
    "MnHrsNum",
    "MxHrsNum",
    "Name",
    "NoMnHrsWkdFlag",
    "NoMxHrsWkdFlag",
    "PyrlFreqCd",
    "RndgCd",
    "HoursWorkedFactorName",
    "BenefitBalanceName",
    "BnftsBalId",
    "DefinedBalanceId",
    "HrsWkdCalcRl",
    "HrsWkdDetRl",
    "HrsWkdInPerdFctrId",
    "RndgRl",
}
FTE_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "AssignmentTypeName",
    "MnPctVal",
    "MxPctVal",
    "Name",
    "NoMnPctValFlag",
    "NoMxPctValFlag",
    "RndgCd",
    "UsePrmryAsntOnlyFlag",
    "UseSumOfAllAsntsFlag",
    "FullTimeEquivalentFactorName",
    "PctFlTmFctrId",
    "RndgRl",
}


@dataclass(frozen=True)
class LengthOfServiceFactor:
    name: str
    unit_of_measure: str
    minimum_length: str
    maximum_length: str
    determination_rule: str
    determination_formula: str
    rounding_rule: str
    rounding_formula: str
    period_start_date_rule: str


@dataclass(frozen=True)
class CombinedAgeLosFactor:
    name: str
    age_factor: str
    length_of_service_factor: str
    minimum_value: str
    maximum_value: str


@dataclass(frozen=True)
class HoursWorkedFactor:
    name: str
    source: str
    benefit_balance: str
    payroll_frequency: str
    minimum_hours: str
    maximum_hours: str
    determination_rule: str
    determination_formula: str
    rounding_rule: str
    rounding_formula: str


@dataclass(frozen=True)
class FullTimeEquivalentFactor:
    name: str
    assignment_to_use: str
    minimum_value: str
    maximum_value: str
    rounding_rule: str
    rounding_formula: str


def _values(
    row: tuple[str, ...], columns: dict[str, int]
) -> dict[str, str]:
    return {
        field: derived_factor_xml._cell(row, index)
        for field, index in columns.items()
    }


def _require(
    values: dict[str, str], fields: tuple[tuple[str, str], ...], description: str, row: int
) -> None:
    for field, label in fields:
        if not values[field]:
            raise eligibility_xml.ConversionError(
                f"{description} worksheet row {row} requires {label}."
            )


def _unique_name(name: str, names: set[str], description: str, row: int) -> None:
    key = eligibility_xml._exact_text_key(name)
    if key in names:
        raise eligibility_xml.ConversionError(
            f"{description} worksheet row {row} repeats derived factor name '{name}'."
        )
    names.add(key)


def parse_length_of_service_factors(
    rows: tuple[tuple[str, ...], ...]
) -> list[LengthOfServiceFactor]:
    headers = {
        "name": ("name",),
        "unit_of_measure": ("unit of measure", "units"),
        "minimum_length": ("greater than or equal to length of service",),
        "maximum_length": ("less than length of service",),
        "determination_rule": ("determination rule",),
        "determination_formula": ("determination formula",),
        "rounding_rule": ("rounding rule",),
        "rounding_formula": ("rounding formula",),
        "period_start_date_rule": ("period start date rule",),
    }
    header_index, columns = derived_factor_xml._find_header(
        rows, headers, "Length of Service derived-factor"
    )
    factors: list[LengthOfServiceFactor] = []
    names: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = _values(row, columns)
        _require(
            values,
            (
                ("name", "Name"),
                ("unit_of_measure", "Unit of Measure"),
                ("determination_rule", "Determination Rule"),
                ("period_start_date_rule", "Period Start Date Rule"),
            ),
            "Length of Service",
            row_number,
        )
        _unique_name(values["name"], names, "Length of Service", row_number)
        minimum = derived_factor_xml._number(
            values["minimum_length"], row_number=row_number, field="minimum length of service"
        )
        maximum = derived_factor_xml._number(
            values["maximum_length"], row_number=row_number, field="maximum length of service"
        )
        derived_factor_xml._validate_range(
            minimum, maximum, row_number=row_number, description="length of service"
        )
        derived_factor_xml._validate_formula_pair(
            values["determination_rule"],
            values["determination_formula"],
            row_number=row_number,
            rule_field="Determination Rule",
            formula_field="Determination Formula",
        )
        if values["rounding_formula"] and not values["rounding_rule"]:
            raise eligibility_xml.ConversionError(
                f"Length of Service worksheet row {row_number} requires Rounding Rule "
                "when Rounding Formula is populated."
            )
        if values["rounding_rule"]:
            derived_factor_xml._validate_formula_pair(
                values["rounding_rule"],
                values["rounding_formula"],
                row_number=row_number,
                rule_field="Rounding Rule",
                formula_field="Rounding Formula",
            )
        factors.append(
            LengthOfServiceFactor(
                values["name"],
                values["unit_of_measure"],
                minimum,
                maximum,
                values["determination_rule"],
                values["determination_formula"],
                values["rounding_rule"],
                values["rounding_formula"],
                values["period_start_date_rule"],
            )
        )
    return factors


def parse_combined_age_los_factors(
    rows: tuple[tuple[str, ...], ...]
) -> list[CombinedAgeLosFactor]:
    headers = {
        "name": ("name",),
        "age_factor": ("age factor",),
        "length_of_service_factor": ("length of service factor",),
        "minimum_value": ("greater than or equal to age and service",),
        "maximum_value": ("less than age and service",),
    }
    header_index, columns = derived_factor_xml._find_header(
        rows, headers, "Age and Service derived-factor"
    )
    factors: list[CombinedAgeLosFactor] = []
    names: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = _values(row, columns)
        _require(
            values,
            (
                ("name", "Name"),
                ("age_factor", "Age Factor"),
                ("length_of_service_factor", "Length of Service Factor"),
                ("minimum_value", "Greater than or Equal to Age and Service"),
                ("maximum_value", "Less Than Age and Service"),
            ),
            "Age and Service",
            row_number,
        )
        _unique_name(values["name"], names, "Age and Service", row_number)
        minimum = derived_factor_xml._number(
            values["minimum_value"], row_number=row_number, field="minimum age and service"
        )
        maximum = derived_factor_xml._number(
            values["maximum_value"], row_number=row_number, field="maximum age and service"
        )
        derived_factor_xml._validate_range(
            minimum, maximum, row_number=row_number, description="age and service"
        )
        factors.append(
            CombinedAgeLosFactor(
                values["name"],
                values["age_factor"],
                values["length_of_service_factor"],
                minimum,
                maximum,
            )
        )
    return factors


def parse_hours_worked_factors(
    rows: tuple[tuple[str, ...], ...]
) -> list[HoursWorkedFactor]:
    headers = {
        "name": ("name",),
        "source": ("source",),
        "benefit_balance": ("benefit balance",),
        "payroll_frequency": ("payroll frequency",),
        "minimum_hours": ("greater than or equal to hours worked",),
        "maximum_hours": ("less than hours worked",),
        "determination_rule": ("determination rule",),
        "determination_formula": ("determination formula",),
        "rounding_rule": ("rounding rule",),
        "rounding_formula": ("rounding formula",),
    }
    header_index, columns = derived_factor_xml._find_header(
        rows, headers, "Hours Worked derived-factor"
    )
    factors: list[HoursWorkedFactor] = []
    names: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = _values(row, columns)
        _require(
            values,
            (
                ("name", "Name"),
                ("source", "Source"),
                ("benefit_balance", "Benefit Balance"),
                ("payroll_frequency", "Payroll Frequency"),
                ("determination_rule", "Determination Rule"),
            ),
            "Hours Worked",
            row_number,
        )
        _unique_name(values["name"], names, "Hours Worked", row_number)
        minimum = derived_factor_xml._number(
            values["minimum_hours"], row_number=row_number, field="minimum hours worked"
        )
        maximum = derived_factor_xml._number(
            values["maximum_hours"], row_number=row_number, field="maximum hours worked"
        )
        derived_factor_xml._validate_range(
            minimum, maximum, row_number=row_number, description="hours worked"
        )
        derived_factor_xml._validate_formula_pair(
            values["determination_rule"],
            values["determination_formula"],
            row_number=row_number,
            rule_field="Determination Rule",
            formula_field="Determination Formula",
        )
        if values["rounding_formula"] and not values["rounding_rule"]:
            raise eligibility_xml.ConversionError(
                f"Hours Worked worksheet row {row_number} requires Rounding Rule "
                "when Rounding Formula is populated."
            )
        if values["rounding_rule"]:
            derived_factor_xml._validate_formula_pair(
                values["rounding_rule"],
                values["rounding_formula"],
                row_number=row_number,
                rule_field="Rounding Rule",
                formula_field="Rounding Formula",
            )
        factors.append(
            HoursWorkedFactor(
                values["name"],
                values["source"],
                values["benefit_balance"],
                values["payroll_frequency"],
                minimum,
                maximum,
                values["determination_rule"],
                values["determination_formula"],
                values["rounding_rule"],
                values["rounding_formula"],
            )
        )
    return factors


def parse_fte_factors(
    rows: tuple[tuple[str, ...], ...]
) -> list[FullTimeEquivalentFactor]:
    headers = {
        "name": ("name",),
        "assignment_to_use": ("assignment to use",),
        "minimum_value": ("greater than or equal to full time equivalent",),
        "maximum_value": ("less than full time equivalent",),
        "rounding_rule": ("rounding rule",),
        "rounding_formula": ("rounding formula",),
    }
    header_index, columns = derived_factor_xml._find_header(
        rows, headers, "Full-Time Equivalent derived-factor"
    )
    factors: list[FullTimeEquivalentFactor] = []
    names: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = _values(row, columns)
        _require(
            values,
            (("name", "Name"), ("assignment_to_use", "Assignment to Use")),
            "Full-Time Equivalent",
            row_number,
        )
        _unique_name(values["name"], names, "Full-Time Equivalent", row_number)
        if eligibility_xml._normalized(values["assignment_to_use"]) not in {
            "primary assignment",
            "sum of all assignments",
        }:
            raise eligibility_xml.ConversionError(
                f"Full-Time Equivalent worksheet row {row_number} Assignment to Use "
                f"'{values['assignment_to_use']}' is unsupported; use Primary Assignment "
                "or Sum of all assignments."
            )
        minimum = derived_factor_xml._number(
            values["minimum_value"], row_number=row_number, field="minimum full-time equivalent"
        )
        maximum = derived_factor_xml._number(
            values["maximum_value"], row_number=row_number, field="maximum full-time equivalent"
        )
        derived_factor_xml._validate_range(
            minimum, maximum, row_number=row_number, description="full-time equivalent"
        )
        if values["rounding_formula"] and not values["rounding_rule"]:
            raise eligibility_xml.ConversionError(
                f"Full-Time Equivalent worksheet row {row_number} requires Rounding Rule "
                "when Rounding Formula is populated."
            )
        if values["rounding_rule"]:
            derived_factor_xml._validate_formula_pair(
                values["rounding_rule"],
                values["rounding_formula"],
                row_number=row_number,
                rule_field="Rounding Rule",
                formula_field="Rounding Formula",
            )
        factors.append(
            FullTimeEquivalentFactor(
                values["name"],
                values["assignment_to_use"],
                minimum,
                maximum,
                values["rounding_rule"],
                values["rounding_formula"],
            )
        )
    return factors


def read_workbook_additional_factors(
    path: Path,
) -> tuple[
    list[LengthOfServiceFactor],
    list[CombinedAgeLosFactor],
    list[HoursWorkedFactor],
    list[FullTimeEquivalentFactor],
]:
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
    los_sheet = derived_factor_xml._one_visible_sheet(
        workbook, LOS_SHEET_NAMES, "Length of Service derived-factor"
    )
    combined_sheet = derived_factor_xml._one_visible_sheet(
        workbook, COMBINED_AGE_LOS_SHEET_NAMES, "Age and Service derived-factor"
    )
    hours_sheet = derived_factor_xml._one_visible_sheet(
        workbook, HOURS_WORKED_SHEET_NAMES, "Hours Worked derived-factor"
    )
    fte_sheet = derived_factor_xml._one_visible_sheet(
        workbook, FTE_SHEET_NAMES, "Full-Time Equivalent derived-factor"
    )
    return (
        eligibility_xml._parse_optional_sheet(los_sheet, parse_length_of_service_factors),
        eligibility_xml._parse_optional_sheet(combined_sheet, parse_combined_age_los_factors),
        eligibility_xml._parse_optional_sheet(hours_sheet, parse_hours_worked_factors),
        eligibility_xml._parse_optional_sheet(fte_sheet, parse_fte_factors),
    )


def _load_template(
    path: Path,
    root_name: str,
    row_name: str,
    required_fields: set[str],
) -> ET.Element:
    root, rows = derived_factor_xml._template_rows(path, root_name, row_name)
    fields = {eligibility_xml._local_name(child.tag) for child in rows[0]}
    missing = sorted(required_fields - fields)
    if missing:
        raise eligibility_xml.ConversionError(
            f"{root_name} sample row is missing: " + ", ".join(missing)
        )
    return root


def load_length_of_service_template(path: Path) -> ET.Element:
    return _load_template(
        path,
        "LengthOfServiceFactorVO",
        "LengthOfServiceFactorVORow",
        LOS_REQUIRED_FIELDS,
    )


def load_combined_age_los_template(path: Path) -> ET.Element:
    return _load_template(
        path,
        "CombinedAgeLosFactorVO",
        "CombinedAgeLosFactorVORow",
        COMBINED_AGE_LOS_REQUIRED_FIELDS,
    )


def load_hours_worked_template(path: Path) -> ET.Element:
    return _load_template(
        path,
        "HoursWorkedFactorVO",
        "HoursWorkedFactorVORow",
        HOURS_WORKED_REQUIRED_FIELDS,
    )


def load_fte_template(path: Path) -> ET.Element:
    return _load_template(
        path,
        "FullTimeEquivalentFactorVO",
        "FullTimeEquivalentFactorVORow",
        FTE_REQUIRED_FIELDS,
    )


LOS_UNITS_LOOKUP = derived_factor_xml._lookup_spec(
    "Length of Service unit", "BEN_TM_UOM", "LosUom"
)
LOS_DETERMINATION_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Length of Service determination rule", "BEN_LOS_DET", "LosDetCd"
)
LOS_PERIOD_START_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Length of Service period start date rule", "BEN_LOS_DT_TO_USE", "LosDtToUseCd"
)
LOS_ROUNDING_LOOKUP = derived_factor_xml._lookup_spec(
    "Length of Service rounding rule", "BEN_RNDG", "RndgCd"
)
HOURS_SOURCE_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Hours Worked source", "BEN_HRS_WKD_SRC", "HrsSrcCd"
)
HOURS_FREQUENCY_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Hours Worked payroll frequency", "BEN_FREQ", "PyrlFreqCd"
)
HOURS_DETERMINATION_LOOKUP = derived_factor_xml._hcm_standard_lookup_spec(
    "Hours Worked determination rule", "BEN_HRS_WKD_DET", "HrsWkdDetCd"
)
HOURS_ROUNDING_LOOKUP = derived_factor_xml._lookup_spec(
    "Hours Worked rounding rule", "BEN_RNDG", "RndgCd"
)
FTE_ROUNDING_LOOKUP = derived_factor_xml._lookup_spec(
    "Full-Time Equivalent rounding rule", "BEN_RNDG", "RndgCd"
)


def _empty_output(template_root: ET.Element, row_name: str) -> tuple[ET.Element, ET.Element]:
    template_row = next(
        child
        for child in template_root
        if eligibility_xml._local_name(child.tag) == row_name
    )
    output = copy.deepcopy(template_root)
    for child in list(output):
        if eligibility_xml._local_name(child.tag) == row_name:
            output.remove(child)
    return output, template_row


def _formula_field(
    row: ET.Element, name_field: str, id_field: str, formula_name: str
) -> None:
    derived_factor_xml._remove_child(row, name_field)
    if formula_name:
        derived_factor_xml._set_or_insert_before(
            row, name_field, formula_name, id_field
        )
        eligibility_xml._set_element(row, id_field, "")
    else:
        derived_factor_xml._set_literal_null(row, id_field)


def _validate_formula(
    resolver: eligibility_xml.LookupResolver, formula_name: str
) -> None:
    if formula_name:
        resolver.resolve(derived_factor_xml.FORMULA_LOOKUP, formula_name)


def convert_length_of_service_factors(
    template_root: ET.Element,
    factors: list[LengthOfServiceFactor],
    resolver: eligibility_xml.LookupResolver,
) -> ET.Element:
    output, template_row = _empty_output(
        template_root, "LengthOfServiceFactorVORow"
    )
    for factor in factors:
        row = copy.deepcopy(template_row)
        units = resolver.resolve(LOS_UNITS_LOOKUP, factor.unit_of_measure)["LosUom"]
        determination = resolver.resolve(
            LOS_DETERMINATION_LOOKUP, factor.determination_rule
        )["LosDetCd"]
        period_start = resolver.resolve(
            LOS_PERIOD_START_LOOKUP, factor.period_start_date_rule
        )["LosDtToUseCd"]
        rounding = ""
        if factor.rounding_rule:
            rounding = resolver.resolve(LOS_ROUNDING_LOOKUP, factor.rounding_rule)[
                "RndgCd"
            ]
        _validate_formula(resolver, factor.determination_formula)
        _validate_formula(resolver, factor.rounding_formula)
        values = {
            "ViewInstanceName": "LengthOfServiceFactor",
            "GroupingKey": factor.name,
            "LosDetCd": determination,
            "LosDtToUseCd": period_start,
            "LosUom": units,
            "MnLosNum": factor.minimum_length,
            "MxLosNum": factor.maximum_length,
            "Name": factor.name,
            "NoMnLosNumAplsFlag": "Y",
            "NoMxLosNumAplsFlag": "Y",
            "RndgCd": rounding,
            "UseOveridSvcDtFlag": "Y",
            "LosFactorName": factor.name,
            "LosFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        derived_factor_xml._set_literal_null(row, "ConfigId1")
        derived_factor_xml._set_literal_null(row, "LosCalcRl")
        derived_factor_xml._set_literal_null(row, "LosDtToUseRl")
        _formula_field(
            row,
            "LengthofServiceDeterminationDateFormulaName",
            "LosDetRl",
            factor.determination_formula,
        )
        _formula_field(
            row, "RoundingFormulaName", "RndgRl", factor.rounding_formula
        )
        output.append(row)
    return output


def convert_combined_age_los_factors(
    template_root: ET.Element,
    factors: list[CombinedAgeLosFactor],
    *,
    age_factor_names: set[str],
    los_factor_names: set[str],
) -> ET.Element:
    output, template_row = _empty_output(
        template_root, "CombinedAgeLosFactorVORow"
    )
    for factor in factors:
        if eligibility_xml._exact_text_key(factor.age_factor) not in age_factor_names:
            raise eligibility_xml.ConversionError(
                f"Age and Service factor '{factor.name}' references Age factor "
                f"'{factor.age_factor}', which was not found in the Age worksheet."
            )
        if (
            eligibility_xml._exact_text_key(factor.length_of_service_factor)
            not in los_factor_names
        ):
            raise eligibility_xml.ConversionError(
                f"Age and Service factor '{factor.name}' references Length of Service "
                f"factor '{factor.length_of_service_factor}', which was not found in "
                "the Length of Service worksheet."
            )
        row = copy.deepcopy(template_row)
        values = {
            "ViewInstanceName": "CombinedAgeLosFactor",
            "GroupingKey": factor.name,
            "CmbndMaxVal": factor.maximum_value,
            "CmbndMinVal": factor.minimum_value,
            "Name": factor.name,
            "CombinedAgeLosFactorName": factor.name,
            "AgeFactorName": factor.age_factor,
            "LosFactorName": factor.length_of_service_factor,
            "AgeFctrId": "",
            "CmbnAgeLosFctrId": "",
            "LosFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        output.append(row)
    return output


def convert_hours_worked_factors(
    template_root: ET.Element,
    factors: list[HoursWorkedFactor],
    resolver: eligibility_xml.LookupResolver,
    *,
    package_benefit_balance_names: set[str] | None = None,
) -> ET.Element:
    output, template_row = _empty_output(template_root, "HoursWorkedFactorVORow")
    for factor in factors:
        source = resolver.resolve(HOURS_SOURCE_LOOKUP, factor.source)["HrsSrcCd"]
        if source != "BNFTBALTYP":
            raise eligibility_xml.ConversionError(
                f"Hours Worked source '{factor.source}' resolved to unsupported code "
                f"{source}; the maintained worksheet and sample require Benefits balance."
            )
        if (
            package_benefit_balance_names is None
            or eligibility_xml._exact_text_key(factor.benefit_balance)
            not in package_benefit_balance_names
        ):
            resolver.resolve(
                derived_factor_xml.BENEFIT_BALANCE_LOOKUP, factor.benefit_balance
            )
        frequency = resolver.resolve(
            HOURS_FREQUENCY_LOOKUP, factor.payroll_frequency
        )["PyrlFreqCd"]
        determination = resolver.resolve(
            HOURS_DETERMINATION_LOOKUP, factor.determination_rule
        )["HrsWkdDetCd"]
        rounding = ""
        if factor.rounding_rule:
            rounding = resolver.resolve(HOURS_ROUNDING_LOOKUP, factor.rounding_rule)[
                "RndgCd"
            ]
        _validate_formula(resolver, factor.determination_formula)
        _validate_formula(resolver, factor.rounding_formula)
        row = copy.deepcopy(template_row)
        values = {
            "ViewInstanceName": "HoursWorkedFactor",
            "GroupingKey": factor.name,
            "HrsSrcCd": source,
            "HrsWkdDetCd": determination,
            "MnHrsNum": factor.minimum_hours,
            "MxHrsNum": factor.maximum_hours,
            "Name": factor.name,
            "NoMnHrsWkdFlag": "Y",
            "NoMxHrsWkdFlag": "Y",
            "PyrlFreqCd": frequency,
            "RndgCd": rounding,
            "HoursWorkedFactorName": factor.name,
            "BenefitBalanceName": factor.benefit_balance,
            "BnftsBalId": "",
            "HrsWkdInPerdFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        for field in ("HrsAltValToUseCd", "HrsWkdBndryPerdCd", "OnceRCntugCd"):
            element = eligibility_xml._direct_child(row, field, required=False)
            if element is not None:
                eligibility_xml._set_element(row, field, "")
        derived_factor_xml._set_literal_null(row, "DefinedBalanceId")
        derived_factor_xml._set_literal_null(row, "HrsWkdCalcRl")
        _formula_field(
            row,
            "HoursWorkedDeterminationDateFormulaName",
            "HrsWkdDetRl",
            factor.determination_formula,
        )
        _formula_field(
            row, "RoundingFormulaName", "RndgRl", factor.rounding_formula
        )
        output.append(row)
    return output


def convert_fte_factors(
    template_root: ET.Element,
    factors: list[FullTimeEquivalentFactor],
    resolver: eligibility_xml.LookupResolver,
) -> ET.Element:
    output, template_row = _empty_output(
        template_root, "FullTimeEquivalentFactorVORow"
    )
    for factor in factors:
        assignment_key = eligibility_xml._normalized(factor.assignment_to_use)
        primary = assignment_key == "primary assignment"
        assignment_name = (
            "Primary Assignment" if primary else "Sum of all assignments"
        )
        rounding = ""
        if factor.rounding_rule:
            rounding = resolver.resolve(FTE_ROUNDING_LOOKUP, factor.rounding_rule)[
                "RndgCd"
            ]
        _validate_formula(resolver, factor.rounding_formula)
        row = copy.deepcopy(template_row)
        values = {
            "ViewInstanceName": "FullTimeEquivalentFactor",
            "GroupingKey": factor.name,
            "AssignmentTypeName": assignment_name,
            "MnPctVal": factor.minimum_value,
            "MxPctVal": factor.maximum_value,
            "Name": factor.name,
            "NoMnPctValFlag": "Y",
            "NoMxPctValFlag": "Y",
            "RndgCd": rounding,
            "UsePrmryAsntOnlyFlag": "Y" if primary else "N",
            "UseSumOfAllAsntsFlag": "N" if primary else "Y",
            "FullTimeEquivalentFactorName": factor.name,
            "PctFlTmFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        _formula_field(
            row, "RoundingFormulaName", "RndgRl", factor.rounding_formula
        )
        output.append(row)
    return output
