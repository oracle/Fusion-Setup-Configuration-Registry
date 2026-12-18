#!/usr/bin/env python3
"""Generate the eligibility-only Benefits Plan Copy package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_package as common  # noqa: E402


eligibility_xml = common.eligibility_xml
plan_copy_map_xml = common.plan_copy_map_xml
derived_factor_xml = common.derived_factor_xml
additional_factor_xml = common.additional_factor_xml
service_area_xml = common.service_area_xml

DEFAULT_PACKAGE_NAME = "benefits_eligibility.zip"
OUTPUT_NAMES = {
    "eligibility": common.ELIGIBILITY_OUTPUT_NAME,
    "postal_code_range": common.POSTAL_CODE_RANGE_OUTPUT_NAME,
    "service_area": common.SERVICE_AREA_OUTPUT_NAME,
    "age": common.AGE_OUTPUT_NAME,
    "compensation_level": common.COMPENSATION_LEVEL_OUTPUT_NAME,
    "length_of_service": common.LENGTH_OF_SERVICE_OUTPUT_NAME,
    "combined_age_los": common.COMBINED_AGE_LOS_OUTPUT_NAME,
    "hours_worked": common.HOURS_WORKED_OUTPUT_NAME,
    "full_time_equivalent": common.FULL_TIME_EQUIVALENT_OUTPUT_NAME,
    "map": common.MAP_OUTPUT_NAME,
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate the eligibility-profile, service-area, derived-factor, and "
            "Plan Copy map batches from Fusion_Elpro_Setup.xlsx."
        ),
        allow_abbrev=False,
    )
    parser.add_argument(
        "--input", required=True, type=Path, help="Fusion_Elpro_Setup.xlsx workbook."
    )
    parser.add_argument(
        "--samples-dir",
        type=Path,
        default=common.DEFAULT_SAMPLES_DIR,
        help="Directory containing convention-named Plan Copy XML samples.",
    )
    parser.add_argument(
        "--mapping-reference-dir",
        type=Path,
        default=common.DEFAULT_MAPPING_REFERENCE_DIR,
        help="Directory containing the maintained eligibility mapping CSV files.",
    )
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--zip-output", type=Path)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--component-object-id")
    parser.add_argument(
        "--properties",
        type=Path,
        default=eligibility_xml.rest_client_common.DEFAULT_PROPERTIES_PATH,
    )
    parser.add_argument("--token-cache", type=Path, default=Path("auto"))
    parser.add_argument("--no-open-browser", action="store_true")
    return parser.parse_args(argv)


def _sample_paths(samples_dir: Path) -> dict[str, Path]:
    return {
        key: samples_dir / common.SAMPLE_BASENAMES[key]
        for key in OUTPUT_NAMES
    }


def prepare_workbook(input_path, samples, mapping_reference_dir, resolver=None, *, component_object_id=None, resolver_factory=None):
    """Validate captured workbook data and resolve XML in memory; never write or ZIP."""
    profiles = eligibility_xml.read_workbook_profiles(input_path)
    postal_code_ranges, service_areas = service_area_xml.read_workbook_service_area_setup(
        input_path
    )
    age_factors, compensation_factors = derived_factor_xml.read_workbook_derived_factors(
        input_path
    )
    (
        length_of_service_factors,
        combined_age_los_factors,
        hours_worked_factors,
        full_time_equivalent_factors,
    ) = additional_factor_xml.read_workbook_additional_factors(input_path)
    eligibility_xml._require_setup_objects(
        profiles, postal_code_ranges, service_areas, age_factors,
        compensation_factors, length_of_service_factors, combined_age_los_factors,
        hours_worked_factors, full_time_equivalent_factors,
    )
    criterion_count = sum(len(profile.criteria) for profile in profiles)

    if resolver is None:
        resolver = resolver_factory()
    map_template = plan_copy_map_xml.load_map_template(samples["map"])
    map_contract = plan_copy_map_xml.load_plan_copy_map_contract(mapping_reference_dir)
    map_converted = plan_copy_map_xml.convert_plan_copy_map(
        map_template,
        profiles,
        map_contract,
        resolver,
        benefit_group_legal_employers=(),
        benefit_balance_legal_employers=(),
        component_object_id=component_object_id,
    )

    package_references = {
        "Age": (factor.name for factor in age_factors),
        "Compensation": (factor.name for factor in compensation_factors),
        "Length of Service": (factor.name for factor in length_of_service_factors),
        "Age and Service": (factor.name for factor in combined_age_los_factors),
        "Combined Age and Length of Service": (
            factor.name for factor in combined_age_los_factors
        ),
        "Hours Worked": (factor.name for factor in hours_worked_factors),
        "Full-Time Equivalent": (factor.name for factor in full_time_equivalent_factors),
        "Postal Code Range": (item.name for item in postal_code_ranges),
        "Postal Code Ranges": (item.name for item in postal_code_ranges),
        "Service Area": (item.name for item in service_areas),
        "Service Areas": (item.name for item in service_areas),
    }
    eligibility_converted = eligibility_xml.convert_profiles(
        eligibility_xml.load_template(samples["eligibility"]),
        profiles,
        lookup_resolver=resolver,
        package_reference_names=package_references,
    )
    postal_code_range_converted = service_area_xml.convert_postal_code_ranges(
        service_area_xml.load_postal_code_range_template(samples["postal_code_range"]),
        postal_code_ranges,
    )
    service_area_converted = service_area_xml.convert_service_areas(
        service_area_xml.load_service_area_template(samples["service_area"]),
        service_areas,
        resolver,
    )
    age_converted = derived_factor_xml.convert_age_factors(
        derived_factor_xml.load_age_template(samples["age"]), age_factors, resolver
    )
    compensation_converted = derived_factor_xml.convert_compensation_factors(
        derived_factor_xml.load_compensation_template(samples["compensation_level"]),
        compensation_factors,
        resolver,
        package_benefit_balance_names=set(),
    )
    length_of_service_converted = additional_factor_xml.convert_length_of_service_factors(
        additional_factor_xml.load_length_of_service_template(samples["length_of_service"]),
        length_of_service_factors,
        resolver,
    )
    combined_age_los_converted = additional_factor_xml.convert_combined_age_los_factors(
        additional_factor_xml.load_combined_age_los_template(samples["combined_age_los"]),
        combined_age_los_factors,
        age_factor_names={eligibility_xml._exact_text_key(item.name) for item in age_factors},
        los_factor_names={
            eligibility_xml._exact_text_key(item.name) for item in length_of_service_factors
        },
    )
    hours_worked_converted = additional_factor_xml.convert_hours_worked_factors(
        additional_factor_xml.load_hours_worked_template(samples["hours_worked"]),
        hours_worked_factors,
        resolver,
        package_benefit_balance_names=set(),
    )
    fte_converted = additional_factor_xml.convert_fte_factors(
        additional_factor_xml.load_fte_template(samples["full_time_equivalent"]),
        full_time_equivalent_factors,
        resolver,
    )

    rendered = {
        "eligibility": eligibility_xml.render_xml_bytes(eligibility_converted),
        "map": eligibility_xml.render_xml_bytes(map_converted),
        "postal_code_range": eligibility_xml.render_xml_bytes(postal_code_range_converted),
        "service_area": eligibility_xml.render_xml_bytes(service_area_converted),
        "age": eligibility_xml.render_xml_bytes(age_converted),
        "compensation_level": eligibility_xml.render_xml_bytes(compensation_converted),
        "length_of_service": eligibility_xml.render_xml_bytes(length_of_service_converted),
        "combined_age_los": eligibility_xml.render_xml_bytes(combined_age_los_converted),
        "hours_worked": eligibility_xml.render_xml_bytes(hours_worked_converted),
        "full_time_equivalent": eligibility_xml.render_xml_bytes(fte_converted),
    }
    summary = {
        "event": "package_ready",
        "workbook": input_path.name,
        "batchCount": len(common.ELIGIBILITY_BATCH_KEYS),
        "eligibilityProfileCount": len(profiles),
        "eligibilityCriterionRowCount": criterion_count,
        "postalCodeRangeCount": len(postal_code_ranges),
        "serviceAreaCount": len(service_areas),
        "ageFactorCount": len(age_factors),
        "compensationFactorCount": len(compensation_factors),
        "lengthOfServiceFactorCount": len(length_of_service_factors),
        "combinedAgeLosFactorCount": len(combined_age_los_factors),
        "hoursWorkedFactorCount": len(hours_worked_factors),
        "fullTimeEquivalentFactorCount": len(full_time_equivalent_factors),
    }

    return rendered, summary


def _run(args: argparse.Namespace) -> dict[str, object]:
    input_path = args.input.resolve(strict=True)
    output_dir = args.output_dir.resolve()
    samples = _sample_paths(args.samples_dir.resolve(strict=True))
    mapping_reference_dir = args.mapping_reference_dir.resolve()
    outputs = {key: output_dir / name for key, name in OUTPUT_NAMES.items()}
    zip_output = (
        args.zip_output.resolve()
        if args.zip_output is not None
        else output_dir / DEFAULT_PACKAGE_NAME
    )
    if zip_output.suffix.casefold() != ".zip":
        raise eligibility_xml.ConversionError("--zip-output must end in .zip.")
    all_outputs = tuple(outputs.values()) + (zip_output,)
    protected_inputs = {input_path, *samples.values()}
    if protected_inputs.intersection(all_outputs):
        raise eligibility_xml.ConversionError(
            "Generated outputs must not replace the workbook or XML samples."
        )
    common._preflight_outputs(all_outputs, force=args.force)

    common._status("Reading Fusion_Elpro_Setup.xlsx and eligibility XML samples.")
    rendered, summary = prepare_workbook(
        input_path, samples, mapping_reference_dir,
        resolver_factory=lambda: common._resolver(args),
        component_object_id=args.component_object_id,
    )
    package_contents = common.build_eligibility_import_package(
        eligibility_contents=rendered["eligibility"],
        map_contents=rendered["map"],
        postal_code_range_contents=rendered["postal_code_range"],
        service_area_contents=rendered["service_area"],
        age_contents=rendered["age"],
        compensation_level_contents=rendered["compensation_level"],
        length_of_service_contents=rendered["length_of_service"],
        combined_age_los_contents=rendered["combined_age_los"],
        hours_worked_contents=rendered["hours_worked"],
        full_time_equivalent_contents=rendered["full_time_equivalent"],
    )
    common.write_artifacts(
        tuple((outputs[key], contents) for key, contents in rendered.items())
        + ((zip_output, package_contents),),
        force=args.force,
    )
    return {**summary, "archive": str(zip_output)}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        event = _run(args)
        print(f"Created {event['archive']}")
        return 0
    except (OSError, eligibility_xml.ConversionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
