#!/usr/bin/env python3
"""Convert Age and Compensation derived-factor worksheets to Plan Copy XML."""

from __future__ import annotations

import argparse
import copy
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_xml as eligibility_xml  # noqa: E402


AGE_SHEET_NAMES = ("Derived Factors - Age", "Age")
COMPENSATION_SHEET_NAMES = (
    "Derived Factors - Comp",
    "Comp derived factors",
)

# Bound the coefficient and scale lexically before Decimal construction or
# fixed-point formatting. Commas are optional, but must group thousands.
FACTOR_NUMBER_PATTERN = re.compile(
    r"\+?(?:(?:[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3})"
    r"(?:\.[0-9]{0,2})?|\.[0-9]{1,2})"
)
MAX_FACTOR_NUMBER = Decimal("999999999999")

COMMON_LOOKUP_ENDPOINT = "/fscmRestApi/resources/11.13.18.05/commonLookupsLOV"
GENERIC_LOOKUP_ENDPOINT = "/fscmRestApi/resources/11.13.18.05/genericLookups"
CURRENCY_ENDPOINT = "/fscmRestApi/resources/11.13.18.05/currenciesLOV"
FORMULA_ENDPOINT = "/hcmRestApi/resources/11.13.18.05/fastFormulas"
BENEFIT_BALANCE_ENDPOINT = "/hcmRestApi/resources/11.13.18.05/benefitBalancesLOV"

AGE_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "AgeDetCd",
    "AgeToUseCd",
    "AgeUom",
    "MnAgeNum",
    "MxAgeNum",
    "Name",
    "NoMnAgeFlag",
    "NoMxAgeFlag",
    "RndgCd",
    "AgeFactorName",
    "AgeCalcRl",
    "AgeDetRl",
    "AgeFctrId",
    "RndgRl",
}

COMPENSATION_REQUIRED_FIELDS = {
    "ViewInstanceName",
    "GroupingKey",
    "CompLvlDetCd",
    "CompLvlUom",
    "CompSrcCd",
    "MnCompVal",
    "MxCompVal",
    "Name",
    "NoMnCompFlag",
    "NoMxCompFlag",
    "RndgCd",
    "CompensationLevelFactorName",
    "BnftsBalId",
    "CompCalcRl",
    "CompLvlDetRl",
    "CompLvlFctrId",
    "DefinedBalanceId",
    "RndgRl",
}


@dataclass(frozen=True)
class AgeFactor:
    name: str
    age_to_use: str
    units: str
    calculation_formula: str
    minimum_age: str
    maximum_age: str
    determination_rule: str
    determination_formula: str
    rounding_rule: str
    rounding_formula: str


@dataclass(frozen=True)
class CompensationFactor:
    name: str
    unit_of_measure: str
    source: str
    source_value: str
    minimum_compensation: str
    maximum_compensation: str
    determination_rule: str
    determination_formula: str
    rounding_rule: str
    rounding_formula: str


def _cell(row: tuple[str, ...], index: int) -> str:
    return row[index].strip() if index < len(row) else ""


def _find_header(
    rows: tuple[tuple[str, ...], ...],
    alternatives: dict[str, tuple[str, ...]],
    description: str,
) -> tuple[int, dict[str, int]]:
    for row_index, row in enumerate(rows):
        normalized = [eligibility_xml._normalized(value) for value in row]
        columns: dict[str, int] = {}
        for field, headers in alternatives.items():
            matches = [normalized.index(header) for header in headers if header in normalized]
            if matches:
                columns[field] = matches[0]
        if len(columns) == len(alternatives):
            return row_index, columns
    expected = ", ".join(headers[0] for headers in alternatives.values())
    raise eligibility_xml.ConversionError(
        f"No {description} header row was found; expected {expected}."
    )


def _number(value: str, *, row_number: int, field: str) -> str:
    if not value:
        return ""
    if FACTOR_NUMBER_PATTERN.fullmatch(value) is None:
        raise eligibility_xml.ConversionError(
            f"Row {row_number} {field} must be a nonnegative decimal number "
            "with at most 12 integer digits and two decimal places; "
            "scientific notation is not allowed."
        )
    number = Decimal(value.replace(",", ""))
    if number > MAX_FACTOR_NUMBER:
        raise eligibility_xml.ConversionError(
            f"Row {row_number} {field} must be between 0 and 999,999,999,999."
        )
    rendered = format(number, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def _validate_range(
    minimum: str, maximum: str, *, row_number: int, description: str
) -> None:
    if minimum and maximum and Decimal(minimum) >= Decimal(maximum):
        raise eligibility_xml.ConversionError(
            f"Row {row_number} {description} minimum must be less than its maximum."
        )


def _validate_formula_pair(
    rule: str,
    formula: str,
    *,
    row_number: int,
    rule_field: str,
    formula_field: str,
) -> None:
    is_formula = eligibility_xml._normalized(rule) == "formula"
    if is_formula and not formula:
        raise eligibility_xml.ConversionError(
            f"Row {row_number} requires {formula_field} when {rule_field} is Formula."
        )
    if formula and not is_formula:
        raise eligibility_xml.ConversionError(
            f"Row {row_number} must use Formula in {rule_field} when {formula_field} is populated."
        )


def parse_age_factors(rows: tuple[tuple[str, ...], ...]) -> list[AgeFactor]:
    """Parse and validate the Age derived-factor worksheet."""
    headers = {
        "name": ("derived factor name", "name"),
        "age_to_use": ("age to use",),
        "units": ("units", "unit of measure"),
        "calculation_formula": ("calculation formula", "calcualtion formula"),
        "minimum_age": ("greater than or equal to age",),
        "maximum_age": ("less than age",),
        "determination_rule": ("determination rule",),
        "determination_formula": ("determination formula",),
        "rounding_rule": ("rounding rule",),
        "rounding_formula": ("rounding formula",),
    }
    header_index, columns = _find_header(rows, headers, "Age derived-factor")
    factors: list[AgeFactor] = []
    names: set[str] = set()
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = {field: _cell(row, index) for field, index in columns.items()}
        for field, label in (
            ("name", "Derived factor Name"),
            ("age_to_use", "Age to use"),
            ("units", "Units"),
            ("determination_rule", "Determination Rule"),
        ):
            if not values[field]:
                raise eligibility_xml.ConversionError(
                    f"Age worksheet row {row_number} requires {label}."
                )
        name_key = eligibility_xml._exact_text_key(values["name"])
        if name_key in names:
            raise eligibility_xml.ConversionError(
                f"Age worksheet row {row_number} repeats derived factor name '{values['name']}'."
            )
        names.add(name_key)
        minimum = _number(
            values["minimum_age"], row_number=row_number, field="minimum age"
        )
        maximum = _number(
            values["maximum_age"], row_number=row_number, field="maximum age"
        )
        _validate_range(minimum, maximum, row_number=row_number, description="age")
        _validate_formula_pair(
            values["determination_rule"],
            values["determination_formula"],
            row_number=row_number,
            rule_field="Determination Rule",
            formula_field="Determination Formula",
        )
        if values["rounding_formula"] and not values["rounding_rule"]:
            raise eligibility_xml.ConversionError(
                f"Age worksheet row {row_number} requires Rounding Rule when Rounding Formula is populated."
            )
        if values["rounding_rule"]:
            _validate_formula_pair(
                values["rounding_rule"],
                values["rounding_formula"],
                row_number=row_number,
                rule_field="Rounding Rule",
                formula_field="Rounding Formula",
            )
        factors.append(
            AgeFactor(
                values["name"],
                values["age_to_use"],
                values["units"],
                values["calculation_formula"],
                minimum,
                maximum,
                values["determination_rule"],
                values["determination_formula"],
                values["rounding_rule"],
                values["rounding_formula"],
            )
        )
    return factors


def parse_compensation_factors(
    rows: tuple[tuple[str, ...], ...]
) -> list[CompensationFactor]:
    """Parse and validate the Compensation derived-factor worksheet."""
    headers = {
        "name": ("name", "derived factor name"),
        "unit_of_measure": ("unit of measure", "units"),
        "source": ("source",),
        "source_value": ("stated salary calc formula benbaltype",),
        "minimum_compensation": ("greater than or equal to compensation",),
        "maximum_compensation": ("less than compensation",),
        "determination_rule": ("determination rule",),
        "determination_formula": ("determination formula",),
        "rounding_rule": ("rounding rule",),
        "rounding_formula": ("rounding formula",),
    }
    header_index, columns = _find_header(rows, headers, "Compensation derived-factor")
    factors: list[CompensationFactor] = []
    names: set[str] = set()
    supported_sources = {"formula", "benefits balance type"}
    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        if not any(value.strip() for value in row):
            continue
        values = {field: _cell(row, index) for field, index in columns.items()}
        for field, label in (
            ("name", "Name"),
            ("unit_of_measure", "Unit of Measure"),
            ("source", "Source"),
            ("source_value", "Stated Salary/Calc Formula/BenBalType"),
            ("determination_rule", "Determination Rule"),
        ):
            if not values[field]:
                raise eligibility_xml.ConversionError(
                    f"Compensation worksheet row {row_number} requires {label}."
                )
        source_key = eligibility_xml._normalized(values["source"])
        if source_key not in supported_sources:
            raise eligibility_xml.ConversionError(
                f"Compensation worksheet row {row_number} Source '{values['source']}' is not "
                "supported by the exported sample; use Formula or Benefits balance type."
            )
        name_key = eligibility_xml._exact_text_key(values["name"])
        if name_key in names:
            raise eligibility_xml.ConversionError(
                f"Compensation worksheet row {row_number} repeats derived factor name '{values['name']}'."
            )
        names.add(name_key)
        minimum = _number(
            values["minimum_compensation"],
            row_number=row_number,
            field="minimum compensation",
        )
        maximum = _number(
            values["maximum_compensation"],
            row_number=row_number,
            field="maximum compensation",
        )
        _validate_range(
            minimum, maximum, row_number=row_number, description="compensation"
        )
        _validate_formula_pair(
            values["determination_rule"],
            values["determination_formula"],
            row_number=row_number,
            rule_field="Determination Rule",
            formula_field="Determination Formula",
        )
        if values["rounding_formula"] and not values["rounding_rule"]:
            raise eligibility_xml.ConversionError(
                f"Compensation worksheet row {row_number} requires Rounding Rule when Rounding Formula is populated."
            )
        if values["rounding_rule"]:
            _validate_formula_pair(
                values["rounding_rule"],
                values["rounding_formula"],
                row_number=row_number,
                rule_field="Rounding Rule",
                formula_field="Rounding Formula",
            )
        factors.append(
            CompensationFactor(
                values["name"],
                values["unit_of_measure"],
                values["source"],
                values["source_value"],
                minimum,
                maximum,
                values["determination_rule"],
                values["determination_formula"],
                values["rounding_rule"],
                values["rounding_formula"],
            )
        )
    return factors


def _one_visible_sheet(workbook: object, names: tuple[str, ...], description: str) -> object | None:
    normalized_names = {eligibility_xml._normalized(name) for name in names}
    matches = [
        sheet
        for sheet in workbook.sheets
        if eligibility_xml._normalized(sheet.title) in normalized_names
    ]
    if not matches:
        return None
    if len(matches) != 1:
        expected = " or ".join(repr(name) for name in names)
        raise eligibility_xml.ConversionError(
            f"The workbook must contain exactly one visible {description} worksheet named {expected}."
        )
    if matches[0].state != "visible":
        raise eligibility_xml.ConversionError(
            f"The '{matches[0].title}' worksheet must be visible."
        )
    return matches[0]


def read_workbook_derived_factors(
    path: Path,
) -> tuple[list[AgeFactor], list[CompensationFactor]]:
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
    age_sheet = _one_visible_sheet(workbook, AGE_SHEET_NAMES, "Age derived-factor")
    compensation_sheet = _one_visible_sheet(
        workbook, COMPENSATION_SHEET_NAMES, "Compensation derived-factor"
    )
    return (
        eligibility_xml._parse_optional_sheet(age_sheet, parse_age_factors),
        eligibility_xml._parse_optional_sheet(compensation_sheet, parse_compensation_factors),
    )


def _template_rows(path: Path, root_name: str, row_name: str) -> tuple[ET.Element, list[ET.Element]]:
    try:
        root = ET.fromstring(eligibility_xml.read_template_bytes(path))
    except OSError as exc:
        raise eligibility_xml.ConversionError(
            f"Unable to read {root_name} sample {path}: {exc}"
        ) from exc
    except ET.ParseError as exc:
        raise eligibility_xml.ConversionError(
            f"{root_name} sample is not well formed: {exc}"
        ) from exc
    if eligibility_xml._local_name(root.tag) != root_name:
        raise eligibility_xml.ConversionError(
            f"Derived-factor sample root must be {root_name}."
        )
    rows = [child for child in root if eligibility_xml._local_name(child.tag) == row_name]
    if not rows:
        raise eligibility_xml.ConversionError(
            f"{root_name} sample has no {row_name}."
        )
    return root, rows


def load_age_template(path: Path) -> ET.Element:
    root, rows = _template_rows(path, "AgeFactorVO", "AgeFactorVORow")
    fields = {eligibility_xml._local_name(child.tag) for child in rows[0]}
    missing = sorted(AGE_REQUIRED_FIELDS - fields)
    if missing:
        raise eligibility_xml.ConversionError(
            "Age factor sample row is missing: " + ", ".join(missing)
        )
    return root


def load_compensation_template(path: Path) -> ET.Element:
    root, rows = _template_rows(
        path, "CompensationLevelFactorVO", "CompensationLevelFactorVORow"
    )
    for row in rows:
        fields = {eligibility_xml._local_name(child.tag) for child in row}
        missing = sorted(COMPENSATION_REQUIRED_FIELDS - fields)
        if missing:
            raise eligibility_xml.ConversionError(
                "Compensation factor sample row is missing: " + ", ".join(missing)
            )
    if not any(eligibility_xml._direct_child(row, "CompensationCalculationFormulaName", required=False) is not None for row in rows):
        raise eligibility_xml.ConversionError(
            "Compensation factor sample has no Formula source row."
        )
    if not any(eligibility_xml._direct_child(row, "BenefitBalanceName", required=False) is not None for row in rows):
        raise eligibility_xml.ConversionError(
            "Compensation factor sample has no Benefits balance type source row."
        )
    return root


def _lookup_spec(
    criterion: str,
    lookup_type: str,
    target_field: str,
) -> eligibility_xml.LookupSpec:
    return eligibility_xml.LookupSpec(
        criterion=criterion,
        endpoint=COMMON_LOOKUP_ENDPOINT,
        catalog=f"{lookup_type} common lookup",
        source_fields=("Meaning", "LookupCode"),
        target_fields=((target_field, "LookupCode"),),
        query=(("finder", f"LookupTypeFinder;LookupType={lookup_type},ActiveDate={{active_date}}"),),
        required_values=(("LookupType", lookup_type),),
    )


def _hcm_standard_lookup_spec(
    criterion: str,
    lookup_type: str,
    target_field: str,
) -> eligibility_xml.LookupSpec:
    return eligibility_xml.LookupSpec(
        criterion=criterion,
        endpoint=GENERIC_LOOKUP_ENDPOINT,
        catalog=f"{lookup_type} HCM_LOOKUPS REST lookup",
        source_fields=("Meaning", "LookupCode"),
        target_fields=((target_field, "LookupCode"),),
        query=(("finder", f"LookupTypeFinder;LookupType={lookup_type},ViewApplicationId=3"),),
        required_values=(("EnabledFlag", "Y"),),
        items_path=("lookupCodes",),
        active_date_fields=("StartDateActive", "EndDateActive"),
    )


AGE_TO_USE_LOOKUP = _lookup_spec("Age to use", "BEN_AGE_TO_USE_CD", "AgeToUseCd")
AGE_UNITS_LOOKUP = _lookup_spec("Age units", "BEN_TM_UOM", "AgeUom")
AGE_DETERMINATION_LOOKUP = _lookup_spec(
    "Age determination rule", "BEN_AGE_DET", "AgeDetCd"
)
AGE_ROUNDING_LOOKUP = _lookup_spec("Age rounding rule", "BEN_RNDG", "RndgCd")
COMPENSATION_SOURCE_LOOKUP = _hcm_standard_lookup_spec(
    "Compensation source", "BEN_COMP_SRC", "CompSrcCd"
)
COMPENSATION_DETERMINATION_LOOKUP = _hcm_standard_lookup_spec(
    "Compensation determination rule", "BEN_COMP_LVL_DET", "CompLvlDetCd"
)
COMPENSATION_ROUNDING_LOOKUP = _lookup_spec(
    "Compensation rounding rule", "BEN_RNDG", "RndgCd"
)
CURRENCY_LOOKUP = eligibility_xml.LookupSpec(
    criterion="Compensation unit of measure",
    endpoint=CURRENCY_ENDPOINT,
    catalog="currenciesLOV",
    source_fields=("Name", "CurrencyCode"),
    target_fields=(("CompLvlUom", "CurrencyCode"),),
    query=(),
    required_values=(),
)
FORMULA_LOOKUP = eligibility_xml.LookupSpec(
    criterion="Fast Formula dependency",
    endpoint=FORMULA_ENDPOINT,
    catalog="fastFormulas",
    source_fields=("FormulaName",),
    target_fields=(("FormulaId", "FormulaId"), ("FormulaName", "FormulaName")),
    query=(("q", "FormulaName='{meaning}'"),),
    required_values=(),
)
BENEFIT_BALANCE_LOOKUP = eligibility_xml.LookupSpec(
    criterion="Benefit Balance dependency",
    endpoint=BENEFIT_BALANCE_ENDPOINT,
    catalog="benefitBalancesLOV",
    source_fields=("BenefitBalanceName",),
    target_fields=(
        ("BenefitBalanceId", "BenefitBalanceId"),
        ("BenefitBalanceName", "BenefitBalanceName"),
    ),
    query=(("q", "BenefitBalanceName='{meaning}'"),),
    required_values=(),
)


def _set_literal_null(row: ET.Element, name: str) -> None:
    element = eligibility_xml._direct_child(row, name)
    assert element is not None
    element.attrib.pop("null", None)
    element.text = "#null"


def _remove_child(row: ET.Element, name: str) -> None:
    child = eligibility_xml._direct_child(row, name, required=False)
    if child is not None:
        row.remove(child)


def _set_or_insert_before(
    row: ET.Element, name: str, value: str, before_name: str
) -> None:
    existing = eligibility_xml._direct_child(row, name, required=False)
    if existing is not None:
        existing.attrib.pop("null", None)
        existing.text = value
        return
    before = eligibility_xml._direct_child(row, before_name)
    assert before is not None
    prefix = before.tag[: -len(eligibility_xml._local_name(before.tag))]
    element = ET.Element(prefix + name)
    element.text = value
    row.insert(list(row).index(before), element)


def _validate_formula_dependency(
    resolver: eligibility_xml.LookupResolver, formula_name: str
) -> None:
    if formula_name:
        resolver.resolve(FORMULA_LOOKUP, formula_name)


def convert_age_factors(
    template_root: ET.Element,
    factors: list[AgeFactor],
    resolver: eligibility_xml.LookupResolver,
) -> ET.Element:
    """Clone the exported Age row and populate target-validated workbook values."""
    template_row = next(
        child
        for child in template_root
        if eligibility_xml._local_name(child.tag) == "AgeFactorVORow"
    )
    output = copy.deepcopy(template_root)
    for child in list(output):
        if eligibility_xml._local_name(child.tag) == "AgeFactorVORow":
            output.remove(child)
    for factor in factors:
        row = copy.deepcopy(template_row)
        age_to_use = resolver.resolve(AGE_TO_USE_LOOKUP, factor.age_to_use)["AgeToUseCd"]
        units = resolver.resolve(AGE_UNITS_LOOKUP, factor.units)["AgeUom"]
        determination = resolver.resolve(
            AGE_DETERMINATION_LOOKUP, factor.determination_rule
        )["AgeDetCd"]
        rounding = ""
        if factor.rounding_rule:
            rounding = resolver.resolve(AGE_ROUNDING_LOOKUP, factor.rounding_rule)[
                "RndgCd"
            ]
        for formula_name in (
            factor.calculation_formula,
            factor.determination_formula,
            factor.rounding_formula,
        ):
            _validate_formula_dependency(resolver, formula_name)
        values = {
            "ViewInstanceName": "AgeFactor",
            "GroupingKey": factor.name,
            "AgeDetCd": determination,
            "AgeToUseCd": age_to_use,
            "AgeUom": units,
            "MnAgeNum": factor.minimum_age,
            "MxAgeNum": factor.maximum_age,
            "Name": factor.name,
            "NoMnAgeFlag": "Y",
            "NoMxAgeFlag": "Y",
            "RndgCd": rounding,
            "AgeFactorName": factor.name,
            "AgeFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        formula_fields = (
            ("AgeCalculationFormulaName", "AgeCalcRl", factor.calculation_formula),
            ("AgeDeterminationDateFormulaName", "AgeDetRl", factor.determination_formula),
            ("RoundingFormulaName", "RndgRl", factor.rounding_formula),
        )
        for name_field, id_field, formula_name in formula_fields:
            _remove_child(row, name_field)
            if formula_name:
                _set_or_insert_before(row, name_field, formula_name, id_field)
                eligibility_xml._set_element(row, id_field, "")
            else:
                _set_literal_null(row, id_field)
        output.append(row)
    return output


def _compensation_template_row(
    template_root: ET.Element, source_code: str
) -> ET.Element:
    required_reference = (
        "CompensationCalculationFormulaName" if source_code == "RL" else "BenefitBalanceName"
    )
    for row in template_root:
        if (
            eligibility_xml._local_name(row.tag) == "CompensationLevelFactorVORow"
            and eligibility_xml._direct_child(row, required_reference, required=False)
            is not None
        ):
            return row
    raise eligibility_xml.ConversionError(
        f"Compensation factor sample has no row containing {required_reference}."
    )


def convert_compensation_factors(
    template_root: ET.Element,
    factors: list[CompensationFactor],
    resolver: eligibility_xml.LookupResolver,
    *,
    package_benefit_balance_names: set[str] | None = None,
) -> ET.Element:
    """Clone the matching exported Compensation row for each workbook factor."""
    output = copy.deepcopy(template_root)
    for child in list(output):
        if eligibility_xml._local_name(child.tag) == "CompensationLevelFactorVORow":
            output.remove(child)
    for factor in factors:
        source = resolver.resolve(COMPENSATION_SOURCE_LOOKUP, factor.source)["CompSrcCd"]
        if source not in {"RL", "BNFTBALTYP"}:
            raise eligibility_xml.ConversionError(
                f"Compensation source '{factor.source}' resolved to unsupported code {source}."
            )
        row = copy.deepcopy(_compensation_template_row(template_root, source))
        unit = resolver.resolve(CURRENCY_LOOKUP, factor.unit_of_measure)["CompLvlUom"]
        determination = resolver.resolve(
            COMPENSATION_DETERMINATION_LOOKUP, factor.determination_rule
        )["CompLvlDetCd"]
        rounding = ""
        if factor.rounding_rule:
            rounding = resolver.resolve(
                COMPENSATION_ROUNDING_LOOKUP, factor.rounding_rule
            )["RndgCd"]
        _validate_formula_dependency(resolver, factor.determination_formula)
        _validate_formula_dependency(resolver, factor.rounding_formula)
        values = {
            "ViewInstanceName": "CompensationLevelFactor",
            "GroupingKey": factor.name,
            "CompLvlDetCd": determination,
            "CompLvlUom": unit,
            "CompSrcCd": source,
            "MnCompVal": factor.minimum_compensation,
            "MxCompVal": factor.maximum_compensation,
            "Name": factor.name,
            "NoMnCompFlag": "N",
            "NoMxCompFlag": "N",
            "RndgCd": rounding,
            "CompensationLevelFactorName": factor.name,
            "CompLvlFctrId": "",
        }
        for field, value in values.items():
            eligibility_xml._set_element(row, field, value)
        for optional_reference in (
            "CompensationCalculationFormulaName",
            "BenefitBalanceName",
            "CompensationDeterminationDateFormulaName",
            "RoundingFormulaName",
        ):
            _remove_child(row, optional_reference)
        if source == "RL":
            resolver.resolve(FORMULA_LOOKUP, factor.source_value)
            _set_or_insert_before(
                row,
                "CompensationCalculationFormulaName",
                factor.source_value,
                "CompCalcRl",
            )
            eligibility_xml._set_element(row, "CompCalcRl", "")
            _set_literal_null(row, "BnftsBalId")
        else:
            if (
                package_benefit_balance_names is None
                or eligibility_xml._exact_text_key(factor.source_value)
                not in package_benefit_balance_names
            ):
                resolver.resolve(BENEFIT_BALANCE_LOOKUP, factor.source_value)
            _set_or_insert_before(
                row, "BenefitBalanceName", factor.source_value, "BnftsBalId"
            )
            eligibility_xml._set_element(row, "BnftsBalId", "")
            _set_literal_null(row, "CompCalcRl")
        formula_fields = (
            (
                "CompensationDeterminationDateFormulaName",
                "CompLvlDetRl",
                factor.determination_formula,
            ),
            ("RoundingFormulaName", "RndgRl", factor.rounding_formula),
        )
        for name_field, id_field, formula_name in formula_fields:
            if formula_name:
                _set_or_insert_before(row, name_field, formula_name, id_field)
                eligibility_xml._set_element(row, id_field, "")
            else:
                _set_literal_null(row, id_field)
        _set_literal_null(row, "DefinedBalanceId")
        output.append(row)
    return output


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Convert the Age and Compensation derived-factor worksheets in "
            "Fusion_Elpro_Setup.xlsx into Plan Copy XML."
        )
    )
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--age-sample", required=True, type=Path)
    parser.add_argument("--compensation-level-sample", required=True, type=Path)
    parser.add_argument("--age-output", required=True, type=Path)
    parser.add_argument("--compensation-level-output", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--properties",
        type=Path,
        default=eligibility_xml.rest_client_common.DEFAULT_PROPERTIES_PATH,
    )
    parser.add_argument("--token-cache", type=Path, default=Path("auto"))
    parser.add_argument("--no-open-browser", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        input_path = args.input.resolve()
        age_sample = args.age_sample.resolve()
        compensation_sample = args.compensation_level_sample.resolve()
        age_output = args.age_output.resolve()
        compensation_output = args.compensation_level_output.resolve()
        if len({input_path, age_sample, compensation_sample, age_output, compensation_output}) != 5:
            raise eligibility_xml.ConversionError(
                "Workbook, samples, and generated outputs must use distinct paths."
            )
        for output in (age_output, compensation_output):
            if output.exists() and not args.force:
                raise eligibility_xml.ConversionError(
                    f"Output already exists: {output}; use --force to replace it."
                )
        age_factors, compensation_factors = read_workbook_derived_factors(input_path)
        resolver = eligibility_xml.FusionLookupResolver(
            properties_path=args.properties.resolve(),
            token_cache=args.token_cache,
            open_browser=not args.no_open_browser,
        )
        age_root = convert_age_factors(
            load_age_template(age_sample), age_factors, resolver
        )
        compensation_root = convert_compensation_factors(
            load_compensation_template(compensation_sample),
            compensation_factors,
            resolver,
        )
        eligibility_xml.write_xml(age_root, age_output, force=args.force)
        eligibility_xml.write_xml(
            compensation_root, compensation_output, force=args.force
        )
        print(f"Generated {age_output} with {len(age_factors)} Age factor(s).")
        print(
            f"Generated {compensation_output} with "
            f"{len(compensation_factors)} Compensation factor(s)."
        )
        return 0
    except eligibility_xml.ConversionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
