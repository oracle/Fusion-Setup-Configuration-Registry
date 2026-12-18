#!/usr/bin/env python3
"""Generate BEN_PL_COPY_MAP.xml from an eligibility-profile workbook."""

from __future__ import annotations

import argparse
from collections import OrderedDict
import copy
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_xml as eligibility_xml  # noqa: E402


SKILL_ROOT = SCRIPT_DIR.parent
RULES_PATH = SKILL_ROOT / "references" / "plan-copy-map-criteria.json"
LOOKUP_MAPPINGS_PATH = SKILL_ROOT / "references" / "criterion-lookup-mappings.json"
MAP_ATTRIBUTES = tuple(f"MapAttribute{number}" for number in range(1, 6))
REQUIRED_TEMPLATE_FIELDS = {
    "ViewInstanceName",
    "ColumnName",
    "CompObjId",
    "CompObjType",
    "SrcId",
    "SrcName",
    "SrcTableName",
    "TableName",
    "TrgId",
    "TrgName",
    "PlanCopyName",
}


@dataclass(frozen=True)
class PlanCopyCriterionSpec:
    criterion: str
    reference_criterion: str
    table_name: str
    column_name: str
    source_table_name: str
    resolver_key: str
    lookup_mapping: eligibility_xml.LookupSpec
    literal_fields: tuple[tuple[str, str], ...]
    input_source: str = "eligibility_criterion"


@dataclass(frozen=True)
class PlanCopyMapContract:
    component_object_id: str
    component_object_type: str
    criteria: tuple[PlanCopyCriterionSpec, ...]


def _read_json(path: Path, description: str) -> dict[str, object]:
    try:
        payload = json.loads(eligibility_xml.read_contract_bytes(path))
    except OSError as exc:
        raise eligibility_xml.ConversionError(f"Unable to read {description} {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise eligibility_xml.ConversionError(f"{description.capitalize()} is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise eligibility_xml.ConversionError(f"{description.capitalize()} must be a JSON object.")
    return payload


def _read_csv_index(path: Path, key: str) -> dict[str, dict[str, str]]:
    try:
        if not path.exists():
            catalog_path = path.parent / "mapping-reference.json"
            catalog = _read_json(catalog_path, "Consolidated mapping reference")
            if catalog.get("version") != 1:
                raise eligibility_xml.ConversionError("Mapping reference requires version 1.")
            rows = catalog.get(path.stem.replace("-", "_"))
            if not isinstance(rows, list) or not rows:
                raise eligibility_xml.ConversionError(f"Missing or empty mapping section: {path.stem}")
            if any(not isinstance(row, dict) or key not in row or any(
                not isinstance(name, str) or not isinstance(value, str)
                for name, value in row.items()
            ) for row in rows):
                raise eligibility_xml.ConversionError(f"Invalid mapping section: {path.stem}")
        else:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames is None or key not in reader.fieldnames:
                    raise eligibility_xml.ConversionError(
                        f"Mapping reference {path.name} has no {key} column."
                    )
                rows = list(reader)
    except OSError as exc:
        raise eligibility_xml.ConversionError(f"Unable to read mapping reference {path}: {exc}") from exc
    indexed: dict[str, dict[str, str]] = {}
    for row_number, row in enumerate(rows, 2):
        value = (row.get(key) or "").strip()
        if not value:
            raise eligibility_xml.ConversionError(
                f"Mapping reference {path.name} row {row_number} has no {key}."
            )
        if value in indexed:
            raise eligibility_xml.ConversionError(
                f"Mapping reference {path.name} contains duplicate {key} '{value}'."
            )
        indexed[value] = {name: (cell or "").strip() for name, cell in row.items() if name}
    return indexed


def _required_text(raw: dict[str, object], name: str, context: str) -> str:
    value = raw.get(name)
    if not isinstance(value, str) or not value.strip():
        raise eligibility_xml.ConversionError(f"{context} requires a non-empty {name}.")
    return value.strip()


def _string_pairs(raw: object, name: str, context: str) -> tuple[tuple[str, str], ...]:
    if raw is None:
        return ()
    if not isinstance(raw, dict) or any(
        not isinstance(key, str)
        or not key.strip()
        or not isinstance(value, str)
        or not value.strip()
        for key, value in raw.items()
    ):
        raise eligibility_xml.ConversionError(f"{context} {name} must contain string pairs.")
    return tuple((key.strip(), value.strip()) for key, value in raw.items())


def load_plan_copy_map_contract(
    mapping_reference_dir: Path,
    *,
    rules_path: Path = RULES_PATH,
    lookup_mappings_path: Path = LOOKUP_MAPPINGS_PATH,
) -> PlanCopyMapContract:
    """Join maintained mapping catalogs to the workbook-to-map declarations."""
    rules = _read_json(rules_path, "Plan Copy map rules")
    if rules.get("version") != 1:
        raise eligibility_xml.ConversionError("Plan Copy map rules must use schema version 1.")
    component_object_id = _required_text(rules, "component_object_id", "Plan Copy map rules")
    component_object_type = _required_text(rules, "component_object_type", "Plan Copy map rules")
    if not component_object_id.isdigit():
        raise eligibility_xml.ConversionError("Plan Copy map component_object_id must be numeric.")
    if component_object_type != "ELIG":
        raise eligibility_xml.ConversionError("Plan Copy map component_object_type must be ELIG.")
    raw_criteria = rules.get("criteria")
    if not isinstance(raw_criteria, dict) or not raw_criteria:
        raise eligibility_xml.ConversionError("Plan Copy map rules require a criteria object.")

    criteria_rows = _read_csv_index(mapping_reference_dir / "criteria-mapping.csv", "criterion")
    link_rows = _read_csv_index(mapping_reference_dir / "criteria-resolver-links.csv", "criterion")
    resolver_rows = _read_csv_index(mapping_reference_dir / "rest-api-resolvers.csv", "resolver_key")
    lookup_mappings = eligibility_xml.load_lookup_mappings(lookup_mappings_path)
    specs: list[PlanCopyCriterionSpec] = []

    for criterion, raw_rule in raw_criteria.items():
        context = f"Plan Copy map criterion '{criterion}'"
        if not isinstance(criterion, str) or not criterion.strip() or not isinstance(raw_rule, dict):
            raise eligibility_xml.ConversionError("Each Plan Copy map criterion must be a named object.")
        criterion = criterion.strip()
        reference_criterion = _required_text(raw_rule, "reference_criterion", context)
        display_field = _required_text(raw_rule, "display_field", context)
        input_source = str(raw_rule.get("input_source") or "eligibility_criterion").strip()
        if input_source not in {
            "eligibility_criterion",
            "benefit_group_legal_employer",
            "benefit_balance_legal_employer",
        }:
            raise eligibility_xml.ConversionError(
                f"{context} has unsupported input_source '{input_source}'."
            )
        expected_classification = str(
            raw_rule.get("classification") or "REQUIRED"
        ).strip()
        if expected_classification not in {"REQUIRED", "CONDITIONAL"}:
            raise eligibility_xml.ConversionError(
                f"{context} classification must be REQUIRED or CONDITIONAL."
            )
        lookup_criterion = str(raw_rule.get("lookup_criterion") or criterion).strip()
        if not lookup_criterion:
            raise eligibility_xml.ConversionError(
                f"{context} requires a non-empty lookup_criterion."
            )
        attribute_fields = _string_pairs(raw_rule.get("attribute_fields"), "attribute_fields", context)
        literal_fields = _string_pairs(raw_rule.get("literal_fields"), "literal_fields", context)
        if any(name not in MAP_ATTRIBUTES for name, _ in (*attribute_fields, *literal_fields)):
            raise eligibility_xml.ConversionError(
                f"{context} may set only MapAttribute1 through MapAttribute5."
            )
        if set(dict(attribute_fields)).intersection(dict(literal_fields)):
            raise eligibility_xml.ConversionError(f"{context} repeats a dynamic and literal field.")

        criterion_row = criteria_rows.get(reference_criterion)
        link_row = link_rows.get(reference_criterion)
        if criterion_row is None or link_row is None:
            raise eligibility_xml.ConversionError(
                f"{context} is absent from the maintained criterion/link catalogs."
            )
        if criterion_row.get("classification") != expected_classification:
            raise eligibility_xml.ConversionError(
                f"{context} must be classified {expected_classification}."
            )
        resolver_key = link_row.get("resolver_key", "")
        resolver_row = resolver_rows.get(resolver_key)
        if resolver_row is None:
            raise eligibility_xml.ConversionError(
                f"{context} references missing resolver_key '{resolver_key}'."
            )
        table_name = criterion_row.get("criterion_table", "")
        source_table_name = criterion_row.get("target_reference", "")
        catalog_column = criterion_row.get("source_column", "")
        column_name = str(raw_rule.get("column_name") or catalog_column).strip()
        allowed_columns = {part.strip() for part in catalog_column.split("/") if part.strip()}
        if not table_name or not source_table_name or column_name not in allowed_columns:
            raise eligibility_xml.ConversionError(
                f"{context} has inconsistent table or column metadata."
            )
        if (
            link_row.get("criterion_table") != table_name
            or link_row.get("source_column") != catalog_column
        ):
            raise eligibility_xml.ConversionError(f"{context} disagrees with criteria-resolver-links.csv.")

        lookup_mapping = lookup_mappings.get(
            eligibility_xml._criterion_key(lookup_criterion)
        )
        if lookup_mapping is None:
            raise eligibility_xml.ConversionError(f"{context} has no Fusion lookup declaration.")
        resolver_path = resolver_row.get("path", "")
        if resolver_path != lookup_mapping.endpoint:
            raise eligibility_xml.ConversionError(
                f"{context} endpoint differs between lookup and resolver catalogs."
            )
        result_id = resolver_row.get("result_id", "")
        if not result_id:
            raise eligibility_xml.ConversionError(f"{context} resolver has no result_id.")
        target_fields = (
            ("SrcId", result_id),
            ("SrcName", display_field),
            ("TrgId", result_id),
            ("TrgName", display_field),
            *attribute_fields,
        )
        map_lookup = eligibility_xml.LookupSpec(
            criterion=criterion,
            endpoint=lookup_mapping.endpoint,
            catalog=lookup_mapping.catalog,
            source_fields=lookup_mapping.source_fields,
            target_fields=target_fields,
            query=lookup_mapping.query,
            required_values=lookup_mapping.required_values,
            multiple_match_policy=lookup_mapping.multiple_match_policy,
        )
        specs.append(
            PlanCopyCriterionSpec(
                criterion=criterion,
                reference_criterion=reference_criterion,
                table_name=table_name,
                column_name=column_name,
                source_table_name=source_table_name,
                resolver_key=resolver_key,
                lookup_mapping=map_lookup,
                literal_fields=literal_fields,
                input_source=input_source,
            )
        )
    return PlanCopyMapContract(component_object_id, component_object_type, tuple(specs))


def _local_name(element: ET.Element) -> str:
    return eligibility_xml._local_name(element.tag)


def _child_text(parent: ET.Element, name: str) -> str:
    child = eligibility_xml._direct_child(parent, name)
    assert child is not None
    return (child.text or "").strip()


def load_map_template(path: Path) -> ET.Element:
    try:
        root = ET.fromstring(eligibility_xml.read_template_bytes(path))
    except OSError as exc:
        raise eligibility_xml.ConversionError(f"Unable to read Plan Copy map sample {path}: {exc}") from exc
    except ET.ParseError as exc:
        raise eligibility_xml.ConversionError(f"Plan Copy map sample is not well formed: {exc}") from exc
    if _local_name(root) != "PlanCopyMapVO":
        raise eligibility_xml.ConversionError("Plan Copy map sample root must be PlanCopyMapVO.")
    rows = [child for child in root if _local_name(child) == "PlanCopyMapVORow"]
    if not rows:
        raise eligibility_xml.ConversionError("Plan Copy map sample has no PlanCopyMapVORow.")
    for row in rows:
        fields = {_local_name(child) for child in row}
        missing = sorted(REQUIRED_TEMPLATE_FIELDS - fields)
        if missing:
            raise eligibility_xml.ConversionError(
                "Plan Copy map sample row is missing: " + ", ".join(missing)
            )
    return root


def _template_row(root: ET.Element, spec: PlanCopyCriterionSpec, display_name: str) -> ET.Element:
    candidates = [
        row
        for row in root
        if _local_name(row) == "PlanCopyMapVORow"
        and _child_text(row, "ColumnName") == spec.column_name
        and _child_text(row, "SrcTableName") == spec.source_table_name
        and _child_text(row, "TableName") == spec.table_name
    ]
    if not candidates:
        # Plan Copy map rows have a shared schema. Reuse the exported row for
        # the same referenced source and column when a new setup object has no
        # dedicated sample row; fixed fields below set its target table.
        candidates = [
            row
            for row in root
            if _local_name(row) == "PlanCopyMapVORow"
            and _child_text(row, "ColumnName") == spec.column_name
            and _child_text(row, "SrcTableName") == spec.source_table_name
        ]
    if not candidates:
        raise eligibility_xml.ConversionError(
            f"Plan Copy map sample has no row template for {spec.criterion}."
        )
    for row in candidates:
        if eligibility_xml._exact_text_key(_child_text(row, "SrcName")) == eligibility_xml._exact_text_key(display_name):
            return row
    return candidates[0]


def convert_plan_copy_map(
    template_root: ET.Element,
    profiles: list[eligibility_xml.Profile],
    contract: PlanCopyMapContract,
    resolver: eligibility_xml.LookupResolver,
    *,
    benefit_group_legal_employers: tuple[str, ...] = (),
    benefit_balance_legal_employers: tuple[str, ...] = (),
    component_object_id: str | None = None,
) -> ET.Element:
    resolved_component_id = component_object_id or contract.component_object_id
    if not resolved_component_id.isdigit():
        raise eligibility_xml.ConversionError("Component object ID must be numeric.")
    values_by_criterion: OrderedDict[str, list[eligibility_xml.Criterion]] = OrderedDict()
    seen: set[tuple[str, str]] = set()
    for profile in profiles:
        for criterion in profile.criteria:
            criterion_key = eligibility_xml._criterion_key(criterion.kind)
            value_key = (criterion_key, eligibility_xml._exact_text_key(criterion.name))
            if value_key in seen:
                continue
            seen.add(value_key)
            values_by_criterion.setdefault(criterion_key, []).append(criterion)
    def unique_legal_employers(values: tuple[str, ...]) -> list[str]:
        resolved_values: list[str] = []
        seen_values: set[str] = set()
        for legal_employer in values:
            normalized_name = eligibility_xml._exact_text_key(legal_employer)
            if not legal_employer.strip() or normalized_name in seen_values:
                continue
            seen_values.add(normalized_name)
            resolved_values.append(legal_employer.strip())
        return resolved_values

    benefit_group_values = unique_legal_employers(benefit_group_legal_employers)
    benefit_balance_values = unique_legal_employers(benefit_balance_legal_employers)

    output = copy.deepcopy(template_root)
    for child in list(output):
        if _local_name(child) == "PlanCopyMapVORow":
            output.remove(child)
    emitted_mapping_keys: set[tuple[str, ...]] = set()
    for spec in contract.criteria:
        if spec.input_source == "benefit_group_legal_employer":
            source_values = [
                eligibility_xml.Criterion(spec.criterion, "", value, "N")
                for value in benefit_group_values
            ]
        elif spec.input_source == "benefit_balance_legal_employer":
            source_values = [
                eligibility_xml.Criterion(spec.criterion, "", value, "N")
                for value in benefit_balance_values
            ]
        else:
            source_values = values_by_criterion.get(
                eligibility_xml._criterion_key(spec.criterion), []
            )
        for criterion in source_values:
            values = resolver.resolve(spec.lookup_mapping, criterion.name)
            template_row = _template_row(template_root, spec, values["SrcName"])
            row = copy.deepcopy(template_row)
            for attribute in MAP_ATTRIBUTES:
                eligibility_xml._set_element(row, attribute, "")
            fixed_fields = {
                "ViewInstanceName": "PlanCopyMap",
                "ColumnName": spec.column_name,
                "CompObjId": resolved_component_id,
                "CompObjType": contract.component_object_type,
                "SrcId": values["SrcId"],
                "SrcName": values["SrcName"],
                "SrcTableName": spec.source_table_name,
                "TableName": spec.table_name,
                "TrgId": values["TrgId"],
                "TrgName": values["TrgName"],
            }
            for field_name, value in (*fixed_fields.items(), *spec.literal_fields):
                eligibility_xml._set_element(row, field_name, value)
            for attribute in MAP_ATTRIBUTES:
                if attribute in values:
                    eligibility_xml._set_element(row, attribute, values[attribute])
            logical_mapping_key = tuple(
                _child_text(row, field)
                for field in ("SrcTableName", "SrcId", "SrcName", *MAP_ATTRIBUTES)
            )
            if logical_mapping_key in emitted_mapping_keys:
                continue
            emitted_mapping_keys.add(logical_mapping_key)
            output.append(row)
    # Criteria and supporting setup without target IDs need no mapping rows.
    return output


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate BEN_PL_COPY_MAP.xml from Fusion_Elpro_Setup.xlsx, a Plan Copy "
            "map sample, maintained mapping catalogs, and read-only Fusion lookups."
        )
    )
    parser.add_argument(
        "--input", type=Path, required=True, help="Fusion_Elpro_Setup.xlsx workbook."
    )
    parser.add_argument("--sample", type=Path, required=True, help="Oracle-exported BEN_PL_COPY_MAP.xml sample.")
    parser.add_argument(
        "--mapping-reference-dir",
        type=Path,
        required=True,
        help="Directory containing mapping-reference.json (or custom legacy CSV catalogs).",
    )
    parser.add_argument("--output", type=Path, required=True, help="Destination BEN_PL_COPY_MAP.xml.")
    parser.add_argument("--force", action="store_true", help="Replace an existing output file.")
    parser.add_argument(
        "--component-object-id",
        help="Override the static component object ID declared by the maintained map rules.",
    )
    parser.add_argument(
        "--properties",
        type=Path,
        default=eligibility_xml.rest_client_common.DEFAULT_PROPERTIES_PATH,
        help="Fusion OAuth environment properties file.",
    )
    parser.add_argument("--token-cache", type=Path, default=Path("auto"))
    parser.add_argument("--no-open-browser", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        input_path = args.input.resolve()
        sample_path = args.sample.resolve()
        output_path = args.output.resolve()
        if output_path in {input_path, sample_path}:
            raise eligibility_xml.ConversionError("Output must not replace the workbook or sample XML.")
        profiles = eligibility_xml.read_workbook_profiles(input_path)
        template = load_map_template(sample_path)
        contract = load_plan_copy_map_contract(args.mapping_reference_dir.resolve())
        resolver = eligibility_xml.FusionLookupResolver(
            properties_path=args.properties.resolve(),
            token_cache=args.token_cache,
            open_browser=not args.no_open_browser,
        )
        converted = convert_plan_copy_map(
            template,
            profiles,
            contract,
            resolver,
            benefit_group_legal_employers=(),
            benefit_balance_legal_employers=(),
            component_object_id=args.component_object_id,
        )
        eligibility_xml.write_xml(converted, output_path, force=args.force)
        row_count = sum(1 for child in converted if _local_name(child) == "PlanCopyMapVORow")
        print(f"Generated {output_path} with {row_count} Plan Copy mapping row(s).")
        print("No ZIP package or checksum was created or modified.")
        return 0
    except eligibility_xml.ConversionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
