#!/usr/bin/env python3
"""Generate eligibility Plan Copy XML artifacts and their import package."""

from __future__ import annotations

import argparse
import io
import json
import lzma
import os
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
import zlib


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import excel_to_plan_copy_map_xml as plan_copy_map_xml  # noqa: E402
import excel_to_plan_copy_xml as eligibility_xml  # noqa: E402
import excel_to_plan_copy_derived_factor_xml as derived_factor_xml  # noqa: E402
import excel_to_plan_copy_additional_derived_factor_xml as additional_factor_xml  # noqa: E402
import excel_to_plan_copy_service_area_xml as service_area_xml  # noqa: E402
import processing_limits as processing  # noqa: E402


SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_SAMPLES_DIR = SKILL_ROOT / "assets" / "plan-copy"
DEFAULT_MAPPING_REFERENCE_DIR = (
    SKILL_ROOT / "references" / "eligibility-profile-mapping-reference"
)
SAMPLE_BASENAMES = {
    "eligibility": "BEN_ELIGY_PRFL.xml",
    "postal_code_range": "BEN_PSTL_ZIP_RNG.xml",
    "service_area": "BEN_SVC_AREA.xml",
    "age": "BEN_AGE_FCTR.xml",
    "compensation_level": "BEN_COMP_LVL_FCTR.xml",
    "length_of_service": "BEN_LOS_FCTR.xml",
    "combined_age_los": "BEN_CMBN_AGE_LOS_FCTR.xml",
    "hours_worked": "BEN_HRS_WKD_IN_PERD_FCTR.xml",
    "full_time_equivalent": "BEN_PCT_FL_TM_FCTR.xml",
    "map": "BEN_PL_COPY_MAP.xml",
}

ELIGIBILITY_OUTPUT_NAME = "BEN_ELIGY_PRFL-converted.xml"
POSTAL_CODE_RANGE_OUTPUT_NAME = "BEN_PSTL_ZIP_RNG-converted.xml"
SERVICE_AREA_OUTPUT_NAME = "BEN_SVC_AREA-converted.xml"
AGE_OUTPUT_NAME = "BEN_AGE_FCTR-converted.xml"
COMPENSATION_LEVEL_OUTPUT_NAME = "BEN_COMP_LVL_FCTR-converted.xml"
LENGTH_OF_SERVICE_OUTPUT_NAME = "BEN_LOS_FCTR-converted.xml"
COMBINED_AGE_LOS_OUTPUT_NAME = "BEN_CMBN_AGE_LOS_FCTR-converted.xml"
HOURS_WORKED_OUTPUT_NAME = "BEN_HRS_WKD_IN_PERD_FCTR-converted.xml"
FULL_TIME_EQUIVALENT_OUTPUT_NAME = "BEN_PCT_FL_TM_FCTR-converted.xml"
MAP_OUTPUT_NAME = "BEN_PL_COPY_MAP-converted.xml"
DEFAULT_PACKAGE_NAME = "benefits_eligibility.zip"
ELIGIBILITY_BATCH = "EligibilityProfile/1_BATCH.zip"
BENEFITS_GROUP_BATCH = "BenefitsGroup/1_BATCH.zip"
BENEFIT_BALANCE_BATCH = "BenefitBalance/1_BATCH.zip"
POSTAL_CODE_RANGE_BATCH = "PostalCodeRange/1_BATCH.zip"
SERVICE_AREA_BATCH = "ServiceArea/1_BATCH.zip"
AGE_BATCH = "AgeFactor/1_BATCH.zip"
COMPENSATION_LEVEL_BATCH = "CompensationLevelFactor/1_BATCH.zip"
LENGTH_OF_SERVICE_BATCH = "LengthOfServiceFactor/1_BATCH.zip"
COMBINED_AGE_LOS_BATCH = "CombinedAgeLosFactor/1_BATCH.zip"
HOURS_WORKED_BATCH = "HoursWorkedFactor/1_BATCH.zip"
FULL_TIME_EQUIVALENT_BATCH = "FullTimeEquivalentFactor/1_BATCH.zip"
MAP_BATCH = "PlanCopyMap/1_BATCH.zip"
MIGRATOR_PROPERTIES_NAME = "MIGRATOR_PROPERTIES.xml"
FIXED_ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
MIGRATOR_PROPERTIES = b"""<?xml version="1.0" encoding="UTF-8"?>
<java version="17.0.19" class="java.beans.XMLDecoder">
 <object
  class="oracle.apps.setupHub.remoteApp.publicModel.migrator.MigratorZipProperties"
  id="MigratorZipProperties0">
  <void property="batchImportSequence">
   <void method="add">
    <string>PlanCopyMap</string>
   </void>
   <void method="add">
   <string>BenefitsGroup</string>
   </void>
   <void method="add">
    <string>BenefitBalance</string>
   </void>
   <void method="add">
    <string>PostalCodeRange</string>
   </void>
   <void method="add">
    <string>ServiceArea</string>
   </void>
   <void method="add">
   <string>AgeFactor</string>
   </void>
   <void method="add">
    <string>LengthOfServiceFactor</string>
   </void>
   <void method="add">
    <string>CombinedAgeLosFactor</string>
   </void>
   <void method="add">
    <string>CompensationLevelFactor</string>
   </void>
   <void method="add">
    <string>HoursWorkedFactor</string>
   </void>
   <void method="add">
    <string>FullTimeEquivalentFactor</string>
   </void>
   <void method="add">
    <string>EligibilityProfile</string>
   </void>
  </void>
  <void property="batchMode">
   <boolean>true</boolean>
  </void>
  <void property="batchSizeMap">
   <void method="put">
    <string>PlanCopyMap</string>
    <int>500</int>
   </void>
  </void>
 </object>
</java>
"""

BATCH_SPECS = {
    "map": (MAP_BATCH, "PlanCopyMap", "BEN_PL_COPY_MAP.xml", "PlanCopyMapVO", "Plan Copy map"),
    "benefits_group": (
        BENEFITS_GROUP_BATCH,
        "BenefitsGroup",
        "BEN_BENFTS_GRP.xml",
        "BenefitsGroupVO",
        "Benefits Group",
    ),
    "benefit_balance": (
        BENEFIT_BALANCE_BATCH,
        "BenefitBalance",
        "BEN_BNFTS_BAL_F.xml",
        "BenefitBalanceVO",
        "Benefit Balance",
    ),
    "postal_code_range": (
        POSTAL_CODE_RANGE_BATCH,
        "PostalCodeRange",
        "BEN_PSTL_ZIP_RNG.xml",
        "PostalZipRangeVO",
        "Postal Code Range",
    ),
    "service_area": (
        SERVICE_AREA_BATCH,
        "ServiceArea",
        "BEN_SVC_AREA.xml",
        "ServiceAreaVO",
        "Service Area",
    ),
    "age": (AGE_BATCH, "AgeFactor", "BEN_AGE_FCTR.xml", "AgeFactorVO", "Age factor"),
    "length_of_service": (
        LENGTH_OF_SERVICE_BATCH,
        "LengthOfServiceFactor",
        "BEN_LOS_FCTR.xml",
        "LengthOfServiceFactorVO",
        "Length of Service factor",
    ),
    "combined_age_los": (
        COMBINED_AGE_LOS_BATCH,
        "CombinedAgeLosFactor",
        "BEN_CMBN_AGE_LOS_FCTR.xml",
        "CombinedAgeLosFactorVO",
        "Age and Service factor",
    ),
    "compensation_level": (
        COMPENSATION_LEVEL_BATCH,
        "CompensationLevelFactor",
        "BEN_COMP_LVL_FCTR.xml",
        "CompensationLevelFactorVO",
        "Compensation factor",
    ),
    "hours_worked": (
        HOURS_WORKED_BATCH,
        "HoursWorkedFactor",
        "BEN_HRS_WKD_IN_PERD_FCTR.xml",
        "HoursWorkedFactorVO",
        "Hours Worked factor",
    ),
    "full_time_equivalent": (
        FULL_TIME_EQUIVALENT_BATCH,
        "FullTimeEquivalentFactor",
        "BEN_PCT_FL_TM_FCTR.xml",
        "FullTimeEquivalentFactorVO",
        "Full-Time Equivalent factor",
    ),
    "eligibility": (
        ELIGIBILITY_BATCH,
        "EligibilityProfile",
        "BEN_ELIGY_PRFL.xml",
        "EligibilityProfileVO",
        "eligibility profile",
    ),
}

GENERAL_BENEFITS_CONFIG_BATCH_KEYS = (
    "map",
    "benefits_group",
    "benefit_balance",
    "eligibility",
)
ELIGIBILITY_BATCH_KEYS = (
    "map",
    "postal_code_range",
    "service_area",
    "age",
    "length_of_service",
    "combined_age_los",
    "compensation_level",
    "hours_worked",
    "full_time_equivalent",
    "eligibility",
)
COMBINED_BATCH_KEYS = (
    "map",
    "benefits_group",
    "benefit_balance",
    "postal_code_range",
    "service_area",
    "age",
    "length_of_service",
    "combined_age_los",
    "compensation_level",
    "hours_worked",
    "full_time_equivalent",
    "eligibility",
)

# Admission ceilings for supplied Plan Copy packages. Share one core budget
# across both ZIP layers; stricter active Data Loader limits also apply. The
# member ceiling matches the existing 20 MiB eligibility template ceiling.
MAX_PACKAGE_BYTES = 20 * 1024 * 1024
MAX_MEMBER_BYTES = 20 * 1024 * 1024
MAX_TOTAL_EXPANDED_BYTES = 100 * 1024 * 1024
MAX_PACKAGE_ENTRIES = 2 * len(COMBINED_BATCH_KEYS) + 1
MAX_NESTED_DEPTH = 1  # Outer package -> batch -> XML, never another archive.
MAX_COMPRESSION_RATIO = 200
MAX_PROCESSING_SECONDS = 30


def _package_budget() -> processing.Budget:
    active = processing.current_limits()
    ceilings = {
        "file.maxBytes": MAX_MEMBER_BYTES,
        "zip.maxCompressedBytes": min(MAX_PACKAGE_BYTES, active["file.maxBytes"]),
        "zip.maxTotalExpandedBytes": MAX_TOTAL_EXPANDED_BYTES,
        "zip.maxEntries": MAX_PACKAGE_ENTRIES,
        "zip.maxNestedDepth": MAX_NESTED_DEPTH,
        "zip.processingTimeoutSeconds": MAX_PROCESSING_SECONDS,
    }
    return processing.Budget(processing.Limits(tuple(
        (key, min(active[key], value)) for key, value in ceilings.items()
    )), "Plan Copy package")


def _check_archive(contents, budget, source, depth):
    """Bound metadata allocation and expansion before opening any member."""
    budget.check_time()
    budget.limits.check("zip.maxCompressedBytes", len(contents), source)
    budget.limits.check("zip.maxNestedDepth", depth, source)
    # Reuse the existing core preflight without changing the core module.
    processing._central_directory(contents, budget, source)


def _check_members(archive, budget, source):
    for info in archive.infolist():
        label = f"{source}:{info.filename}"
        budget.limits.check("file.maxBytes", info.file_size, label)
        if info.file_size > MAX_COMPRESSION_RATIO * max(1, info.compress_size):
            raise eligibility_xml.ConversionError(
                f"{label}: compression ratio exceeds {MAX_COMPRESSION_RATIO}."
            )
        if info.flag_bits & 1:
            raise eligibility_xml.ConversionError(f"{label}: encrypted ZIP members are unsupported.")
    budget.limits.check(
        "zip.maxTotalExpandedBytes",
        budget.expanded + sum(info.file_size for info in archive.infolist()), source,
    )


def _read_member(archive, name, budget):
    # Core decodes raw compressed data with an output cap, verifies actual size
    # and CRC, and charges every chunk before it is retained. This also catches
    # forged size metadata that ZipExtFile.read() can silently truncate.
    info = archive.getinfo(name)
    return b"".join(processing.member_chunks(archive, info, budget, name))


# The Plan Copy REST package validator requires an EligibilityProfile batch for
# every package whose ComponentObjType is ELIG. Retain this marker for the
# compatibility package builder used by older callers.
EMPTY_ELIGIBILITY_COMPONENT_XML = (
    b'<?xml version="1.0" encoding="UTF-8"?>\n'
    b'<EligibilityProfileVO />\n'
)


def _zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, FIXED_ZIP_TIMESTAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o600 << 16
    return info


def _single_file_zip(name: str, contents: bytes) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, mode="w") as archive:
        archive.writestr(_zip_info(name), contents)
    return output.getvalue()


def _xml_root(contents: bytes, description: str) -> ET.Element:
    try:
        return ET.fromstring(contents)
    except ET.ParseError as exc:
        raise eligibility_xml.ConversionError(
            f"Generated {description} is not well-formed XML: {exc}"
        ) from exc


def _validate_xml_root(contents: bytes, expected_root: str, description: str) -> None:
    root = _xml_root(contents, description)
    if eligibility_xml._local_name(root.tag) != expected_root:
        raise eligibility_xml.ConversionError(
            f"Generated {description} root must be {expected_root}."
        )


def _migrator_properties(batch_keys: tuple[str, ...]) -> bytes:
    sequence = "\n".join(
        "   <void method=\"add\">\n"
        f"    <string>{BATCH_SPECS[key][1]}</string>\n"
        "   </void>"
        for key in batch_keys
    )
    return (
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<java version=\"17.0.19\" class=\"java.beans.XMLDecoder\">\n"
        " <object\n"
        "  class=\"oracle.apps.setupHub.remoteApp.publicModel.migrator.MigratorZipProperties\"\n"
        "  id=\"MigratorZipProperties0\">\n"
        "  <void property=\"batchImportSequence\">\n"
        f"{sequence}\n"
        "  </void>\n"
        "  <void property=\"batchMode\">\n"
        "   <boolean>true</boolean>\n"
        "  </void>\n"
        "  <void property=\"batchSizeMap\">\n"
        "   <void method=\"put\">\n"
        "    <string>PlanCopyMap</string>\n"
        "    <int>500</int>\n"
        "   </void>\n"
        "  </void>\n"
        " </object>\n"
        "</java>\n"
    ).encode("utf-8")


def _build_scoped_import_package(
    batch_keys: tuple[str, ...], batch_contents: dict[str, bytes]
) -> bytes:
    if set(batch_contents) != set(batch_keys):
        raise eligibility_xml.ConversionError(
            "Generated package contents do not match the selected Plan Copy scope."
        )
    output = io.BytesIO()
    with zipfile.ZipFile(output, mode="w") as archive:
        for key in batch_keys:
            batch_name, _sequence_name, member_name, root_name, description = BATCH_SPECS[key]
            contents = batch_contents[key]
            _validate_xml_root(contents, root_name, description)
            archive.writestr(
                _zip_info(batch_name),
                _single_file_zip(member_name, contents),
            )
        archive.writestr(
            _zip_info(MIGRATOR_PROPERTIES_NAME), _migrator_properties(batch_keys)
        )
    package = output.getvalue()
    validate_import_package(package)
    return package


def build_general_benefits_config_package(
    *, map_contents: bytes, benefits_group_contents: bytes, benefit_balance_contents: bytes
) -> bytes:
    """Build Benefit Groups/Balances plus the required empty ELIG marker."""
    return _build_scoped_import_package(
        GENERAL_BENEFITS_CONFIG_BATCH_KEYS,
        {
            "map": map_contents,
            "benefits_group": benefits_group_contents,
            "benefit_balance": benefit_balance_contents,
            "eligibility": EMPTY_ELIGIBILITY_COMPONENT_XML,
        },
    )


def build_eligibility_import_package(
    *,
    eligibility_contents: bytes,
    map_contents: bytes,
    postal_code_range_contents: bytes,
    service_area_contents: bytes,
    age_contents: bytes,
    compensation_level_contents: bytes,
    length_of_service_contents: bytes,
    combined_age_los_contents: bytes,
    hours_worked_contents: bytes,
    full_time_equivalent_contents: bytes,
) -> bytes:
    """Build the eligibility, service-area, and derived-factor Plan Copy package."""
    return _build_scoped_import_package(
        ELIGIBILITY_BATCH_KEYS,
        {
            "map": map_contents,
            "postal_code_range": postal_code_range_contents,
            "service_area": service_area_contents,
            "age": age_contents,
            "length_of_service": length_of_service_contents,
            "combined_age_los": combined_age_los_contents,
            "compensation_level": compensation_level_contents,
            "hours_worked": hours_worked_contents,
            "full_time_equivalent": full_time_equivalent_contents,
            "eligibility": eligibility_contents,
        },
    )


def build_import_package(
    eligibility_contents: bytes,
    map_contents: bytes,
    benefits_group_contents: bytes,
    benefit_balance_contents: bytes,
    postal_code_range_contents: bytes,
    service_area_contents: bytes,
    age_contents: bytes,
    compensation_level_contents: bytes,
    length_of_service_contents: bytes,
    combined_age_los_contents: bytes,
    hours_worked_contents: bytes,
    full_time_equivalent_contents: bytes,
) -> bytes:
    """Build and validate the nested Benefits setup Plan Copy import archive."""
    _validate_xml_root(eligibility_contents, "EligibilityProfileVO", "eligibility profile")
    _validate_xml_root(map_contents, "PlanCopyMapVO", "Plan Copy map")
    _validate_xml_root(benefits_group_contents, "BenefitsGroupVO", "Benefits Group")
    _validate_xml_root(benefit_balance_contents, "BenefitBalanceVO", "Benefit Balance")
    _validate_xml_root(
        postal_code_range_contents, "PostalZipRangeVO", "Postal Code Range"
    )
    _validate_xml_root(service_area_contents, "ServiceAreaVO", "Service Area")
    _validate_xml_root(age_contents, "AgeFactorVO", "Age factor")
    _validate_xml_root(
        compensation_level_contents,
        "CompensationLevelFactorVO",
        "Compensation factor",
    )
    _validate_xml_root(
        length_of_service_contents,
        "LengthOfServiceFactorVO",
        "Length of Service factor",
    )
    _validate_xml_root(
        combined_age_los_contents,
        "CombinedAgeLosFactorVO",
        "Age and Service factor",
    )
    _validate_xml_root(
        hours_worked_contents,
        "HoursWorkedFactorVO",
        "Hours Worked factor",
    )
    _validate_xml_root(
        full_time_equivalent_contents,
        "FullTimeEquivalentFactorVO",
        "Full-Time Equivalent factor",
    )

    output = io.BytesIO()
    with zipfile.ZipFile(output, mode="w") as archive:
        archive.writestr(
            _zip_info(MAP_BATCH),
            _single_file_zip("BEN_PL_COPY_MAP.xml", map_contents),
        )
        archive.writestr(
            _zip_info(BENEFITS_GROUP_BATCH),
            _single_file_zip("BEN_BENFTS_GRP.xml", benefits_group_contents),
        )
        archive.writestr(
            _zip_info(BENEFIT_BALANCE_BATCH),
            _single_file_zip("BEN_BNFTS_BAL_F.xml", benefit_balance_contents),
        )
        archive.writestr(
            _zip_info(POSTAL_CODE_RANGE_BATCH),
            _single_file_zip("BEN_PSTL_ZIP_RNG.xml", postal_code_range_contents),
        )
        archive.writestr(
            _zip_info(SERVICE_AREA_BATCH),
            _single_file_zip("BEN_SVC_AREA.xml", service_area_contents),
        )
        archive.writestr(
            _zip_info(AGE_BATCH),
            _single_file_zip("BEN_AGE_FCTR.xml", age_contents),
        )
        archive.writestr(
            _zip_info(LENGTH_OF_SERVICE_BATCH),
            _single_file_zip("BEN_LOS_FCTR.xml", length_of_service_contents),
        )
        archive.writestr(
            _zip_info(COMBINED_AGE_LOS_BATCH),
            _single_file_zip("BEN_CMBN_AGE_LOS_FCTR.xml", combined_age_los_contents),
        )
        archive.writestr(
            _zip_info(COMPENSATION_LEVEL_BATCH),
            _single_file_zip("BEN_COMP_LVL_FCTR.xml", compensation_level_contents),
        )
        archive.writestr(
            _zip_info(HOURS_WORKED_BATCH),
            _single_file_zip("BEN_HRS_WKD_IN_PERD_FCTR.xml", hours_worked_contents),
        )
        archive.writestr(
            _zip_info(FULL_TIME_EQUIVALENT_BATCH),
            _single_file_zip("BEN_PCT_FL_TM_FCTR.xml", full_time_equivalent_contents),
        )
        archive.writestr(
            _zip_info(ELIGIBILITY_BATCH),
            _single_file_zip("BEN_ELIGY_PRFL.xml", eligibility_contents),
        )
        archive.writestr(_zip_info(MIGRATOR_PROPERTIES_NAME), MIGRATOR_PROPERTIES)
    package = output.getvalue()
    validate_import_package(package)
    return package


def validate_import_package(contents: bytes) -> None:
    """Fail closed unless the archive matches one supported exact batch scope."""
    read_import_package(contents)


def read_import_package(contents: bytes) -> dict[str, bytes]:
    """Validate once and return bounded XML batches for the preview inventory."""
    try:
        budget = _package_budget()
        _check_archive(contents, budget, "Plan Copy package", 0)
        captured = {}
        with zipfile.ZipFile(io.BytesIO(contents)) as outer:
            names = outer.namelist()
            if len(names) != len(set(names)):
                raise eligibility_xml.ConversionError(
                    "Generated package does not contain the exact Plan Copy batch members."
                )
            outer_names = set(names)
            matching_scopes = [
                batch_keys
                for batch_keys in (
                    GENERAL_BENEFITS_CONFIG_BATCH_KEYS,
                    ELIGIBILITY_BATCH_KEYS,
                    COMBINED_BATCH_KEYS,
                )
                if outer_names
                == {BATCH_SPECS[key][0] for key in batch_keys}
                | {MIGRATOR_PROPERTIES_NAME}
            ]
            if len(matching_scopes) != 1:
                raise eligibility_xml.ConversionError(
                    "Generated package does not contain one supported exact Plan Copy scope."
                )
            batch_keys = matching_scopes[0]
            _check_members(outer, budget, "Plan Copy package")
            _validate_xml_root(
                _read_member(outer, MIGRATOR_PROPERTIES_NAME, budget), "java", "migrator properties"
            )
            for key in batch_keys:
                batch_name, _sequence_name, member_name, root_name, description = BATCH_SPECS[key]
                batch_contents = _read_member(outer, batch_name, budget)
                _check_archive(batch_contents, budget, batch_name, 1)
                with zipfile.ZipFile(io.BytesIO(batch_contents)) as batch:
                    if batch.namelist() != [member_name]:
                        raise eligibility_xml.ConversionError(
                            f"Generated {batch_name} must contain only {member_name}."
                        )
                    _check_members(batch, budget, batch_name)
                    xml = _read_member(batch, member_name, budget)
                    _validate_xml_root(xml, root_name, description)
                    captured[key] = xml
                    budget.check_time()
            if any("checksum" in name.casefold() for name in names):
                raise eligibility_xml.ConversionError(
                    "Generated package unexpectedly contains a checksum member."
                )
        return captured
    except (zipfile.BadZipFile, processing.Error, RuntimeError, NotImplementedError,
            zlib.error, lzma.LZMAError, EOFError, OSError) as exc:
        raise eligibility_xml.ConversionError(
            f"Generated package is not a valid ZIP archive: {exc}"
        ) from exc


def _preflight_outputs(paths: tuple[Path, ...], *, force: bool) -> None:
    if len(paths) != len(set(paths)):
        raise eligibility_xml.ConversionError("Generated output paths must be distinct.")
    existing = [path for path in paths if path.exists()]
    if existing and not force:
        rendered = ", ".join(str(path) for path in existing)
        raise eligibility_xml.ConversionError(
            f"Output already exists: {rendered}; use --force to replace generated artifacts."
        )


def write_artifacts(artifacts: tuple[tuple[Path, bytes], ...], *, force: bool) -> None:
    """Write all validated artifacts through temporary files before replacement."""
    paths = tuple(path for path, _ in artifacts)
    _preflight_outputs(paths, force=force)
    temporary_files: list[tuple[Path, Path]] = []
    try:
        for output, contents in artifacts:
            output.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="wb",
                prefix=output.name + ".",
                suffix=".tmp",
                dir=output.parent,
                delete=False,
            ) as handle:
                temporary = Path(handle.name)
                handle.write(contents)
                handle.flush()
                os.fsync(handle.fileno())
            temporary_files.append((temporary, output))
        _preflight_outputs(paths, force=force)
        for temporary, output in temporary_files:
            os.replace(temporary, output)
    except OSError as exc:
        raise eligibility_xml.ConversionError(
            f"Unable to write generated artifacts: {exc}"
        ) from exc
    finally:
        for temporary, _ in temporary_files:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass
            except OSError:
                pass


def _resolver(args: argparse.Namespace) -> eligibility_xml.FusionLookupResolver:
    return eligibility_xml.FusionLookupResolver(
        properties_path=args.properties.resolve(),
        token_cache=args.token_cache,
        open_browser=not args.no_open_browser,
        status_callback=_status,
    )


def _diagnostic_text(message: str) -> str:
    """Keep untrusted values inert in a single terminal/log record."""
    return "".join(
        char if char.isprintable() else char.encode("unicode_escape").decode("ascii")
        for char in message
    )


def _status(message: str) -> None:
    print(f"STATUS: {_diagnostic_text(message)}", flush=True)


def resolve_sample_paths(args: argparse.Namespace) -> dict[str, Path]:
    """Resolve convention-named samples, retaining hidden per-file overrides."""
    samples_dir = args.samples_dir.resolve()
    paths: dict[str, Path] = {}
    for key, basename in SAMPLE_BASENAMES.items():
        override = getattr(args, f"{key}_sample", None)
        paths[key] = override.resolve() if override is not None else samples_dir / basename
    return paths


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate BEN_ELIGY_PRFL.xml, BEN_PL_COPY_MAP.xml, "
            "Postal Code Range and Service Area XML files, all six maintained "
            "derived-factor XML files, and the nested "
            "benefits_eligibility.zip Plan Copy import package in one command."
        )
    )
    parser.add_argument(
        "--input", required=True, type=Path, help="End-user eligibility setup XLSX workbook."
    )
    parser.add_argument(
        "--samples-dir",
        type=Path,
        default=DEFAULT_SAMPLES_DIR,
        help=(
            "Directory containing convention-named Plan Copy XML samples; defaults "
            "to this skill's assets/plan-copy directory."
        ),
    )
    # Retain the original per-file flags for existing automation, but keep the
    # scalable directory interface as the documented contract.
    parser.add_argument(
        "--eligibility-sample", type=Path, help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--age-sample",
        type=Path,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--compensation-level-sample",
        type=Path,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--map-sample",
        type=Path,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--mapping-reference-dir",
        type=Path,
        default=DEFAULT_MAPPING_REFERENCE_DIR,
        help="Directory containing the maintained eligibility mapping CSV files.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        type=Path,
        help=(
            "Directory for BEN_ELIGY_PRFL-converted.xml, "
            "BEN_AGE_FCTR-converted.xml, "
            "BEN_PSTL_ZIP_RNG-converted.xml, BEN_SVC_AREA-converted.xml, "
            "BEN_COMP_LVL_FCTR-converted.xml, BEN_LOS_FCTR-converted.xml, "
            "BEN_CMBN_AGE_LOS_FCTR-converted.xml, "
            "BEN_HRS_WKD_IN_PERD_FCTR-converted.xml, "
            "BEN_PCT_FL_TM_FCTR-converted.xml, BEN_PL_COPY_MAP-converted.xml, "
            "and the default ZIP."
        ),
    )
    parser.add_argument(
        "--zip-output",
        type=Path,
        help=f"ZIP destination; defaults to <output-dir>/{DEFAULT_PACKAGE_NAME}.",
    )
    parser.add_argument(
        "--force", action="store_true", help="Replace existing generated artifacts."
    )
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
    args = parse_args(argv)
    return _run(args)


def _run(args: argparse.Namespace) -> int:
    try:
        _status("Preflighting input and output paths.")
        input_path = args.input.resolve()
        sample_paths = resolve_sample_paths(args)
        eligibility_sample = sample_paths["eligibility"]
        postal_code_range_sample = sample_paths["postal_code_range"]
        service_area_sample = sample_paths["service_area"]
        age_sample = sample_paths["age"]
        compensation_level_sample = sample_paths["compensation_level"]
        length_of_service_sample = sample_paths["length_of_service"]
        combined_age_los_sample = sample_paths["combined_age_los"]
        hours_worked_sample = sample_paths["hours_worked"]
        full_time_equivalent_sample = sample_paths["full_time_equivalent"]
        map_sample = sample_paths["map"]
        mapping_reference_dir = args.mapping_reference_dir.resolve()
        output_dir = args.output_dir.resolve()
        eligibility_output = output_dir / ELIGIBILITY_OUTPUT_NAME
        postal_code_range_output = output_dir / POSTAL_CODE_RANGE_OUTPUT_NAME
        service_area_output = output_dir / SERVICE_AREA_OUTPUT_NAME
        age_output = output_dir / AGE_OUTPUT_NAME
        compensation_level_output = output_dir / COMPENSATION_LEVEL_OUTPUT_NAME
        length_of_service_output = output_dir / LENGTH_OF_SERVICE_OUTPUT_NAME
        combined_age_los_output = output_dir / COMBINED_AGE_LOS_OUTPUT_NAME
        hours_worked_output = output_dir / HOURS_WORKED_OUTPUT_NAME
        full_time_equivalent_output = output_dir / FULL_TIME_EQUIVALENT_OUTPUT_NAME
        map_output = output_dir / MAP_OUTPUT_NAME
        zip_output = (
            args.zip_output.resolve()
            if args.zip_output is not None
            else output_dir / DEFAULT_PACKAGE_NAME
        )
        outputs = (
            eligibility_output,
            postal_code_range_output,
            service_area_output,
            age_output,
            compensation_level_output,
            length_of_service_output,
            combined_age_los_output,
            hours_worked_output,
            full_time_equivalent_output,
            map_output,
            zip_output,
        )
        protected_inputs = {
            input_path,
            eligibility_sample,
            postal_code_range_sample,
            service_area_sample,
            age_sample,
            compensation_level_sample,
            length_of_service_sample,
            combined_age_los_sample,
            hours_worked_sample,
            full_time_equivalent_sample,
            map_sample,
        }
        if protected_inputs.intersection(outputs):
            raise eligibility_xml.ConversionError(
                "Generated outputs must not replace the workbook or XML samples."
            )
        if zip_output.suffix.casefold() != ".zip":
            raise eligibility_xml.ConversionError("--zip-output must end in .zip.")
        _preflight_outputs(outputs, force=args.force)

        _status("Reading the workbook and Oracle-exported XML samples.")
        profiles = eligibility_xml.read_workbook_profiles(input_path)
        postal_code_ranges, service_areas = (
            service_area_xml.read_workbook_service_area_setup(input_path)
        )
        age_factors, compensation_factors = (
            derived_factor_xml.read_workbook_derived_factors(input_path)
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
        eligibility_template = eligibility_xml.load_template(eligibility_sample)
        postal_code_range_template = service_area_xml.load_postal_code_range_template(
            postal_code_range_sample
        )
        service_area_template = service_area_xml.load_service_area_template(
            service_area_sample
        )
        age_template = derived_factor_xml.load_age_template(age_sample)
        compensation_level_template = derived_factor_xml.load_compensation_template(
            compensation_level_sample
        )
        length_of_service_template = (
            additional_factor_xml.load_length_of_service_template(
                length_of_service_sample
            )
        )
        combined_age_los_template = additional_factor_xml.load_combined_age_los_template(
            combined_age_los_sample
        )
        hours_worked_template = additional_factor_xml.load_hours_worked_template(
            hours_worked_sample
        )
        full_time_equivalent_template = additional_factor_xml.load_fte_template(
            full_time_equivalent_sample
        )
        criterion_count = sum(len(profile.criteria) for profile in profiles)
        _status(
            f"Loaded {len(profiles)} eligibility profile(s) with "
            f"{criterion_count} criterion row(s), "
            f"{len(postal_code_ranges)} Postal Code Range(s), "
            f"{len(service_areas)} Service Area(s), "
            f"{len(age_factors)} Age factor(s), and "
            f"{len(compensation_factors)} Compensation factor(s), "
            f"{len(length_of_service_factors)} Length of Service factor(s), "
            f"{len(combined_age_los_factors)} Age and Service factor(s), "
            f"{len(hours_worked_factors)} Hours Worked factor(s), and "
            f"{len(full_time_equivalent_factors)} Full-Time Equivalent factor(s)."
        )
        _status("Loading and validating the Plan Copy mapping contract.")
        map_template = plan_copy_map_xml.load_map_template(map_sample)
        map_contract = plan_copy_map_xml.load_plan_copy_map_contract(mapping_reference_dir)
        _status(f"Loaded {len(map_contract.criteria)} mapping contract(s).")
        resolver = _resolver(args)
        _status("Resolving Plan Copy mapping IDs and display names.")
        map_converted = plan_copy_map_xml.convert_plan_copy_map(
            map_template,
            profiles,
            map_contract,
            resolver,
            benefit_group_legal_employers=(),
            benefit_balance_legal_employers=(),
            component_object_id=args.component_object_id,
        )
        map_row_count = sum(
            1
            for child in map_converted
            if eligibility_xml._local_name(child.tag) == "PlanCopyMapVORow"
        )
        _status(f"Resolved {map_row_count} Plan Copy mapping row(s).")

        _status("Resolving eligibility XML lookup values.")
        eligibility_converted = eligibility_xml.convert_profiles(
            eligibility_template,
            profiles,
            lookup_resolver=resolver,
            package_reference_names={
                "Age": (factor.name for factor in age_factors),
                "Compensation": (factor.name for factor in compensation_factors),
                "Length of Service": (
                    factor.name for factor in length_of_service_factors
                ),
                "Age and Service": (
                    factor.name for factor in combined_age_los_factors
                ),
                "Combined Age and Length of Service": (
                    factor.name for factor in combined_age_los_factors
                ),
                "Hours Worked": (factor.name for factor in hours_worked_factors),
                "Full-Time Equivalent": (
                    factor.name for factor in full_time_equivalent_factors
                ),
                "Postal Code Range": (
                    postal_code_range.name for postal_code_range in postal_code_ranges
                ),
                "Postal Code Ranges": (
                    postal_code_range.name for postal_code_range in postal_code_ranges
                ),
                "Service Area": (service_area.name for service_area in service_areas),
                "Service Areas": (service_area.name for service_area in service_areas),
            },
        )
        _status("Eligibility XML lookup resolution completed.")

        _status("Rendering Postal Code Ranges XML.")
        postal_code_range_converted = service_area_xml.convert_postal_code_ranges(
            postal_code_range_template, postal_code_ranges
        )
        _status("Resolving and rendering Service Areas XML.")
        service_area_converted = service_area_xml.convert_service_areas(
            service_area_template, service_areas, resolver
        )

        _status("Resolving and rendering Age derived factors.")
        age_converted = derived_factor_xml.convert_age_factors(
            age_template, age_factors, resolver
        )
        _status("Resolving and rendering Compensation derived factors.")
        package_benefit_balance_names: set[str] = set()
        compensation_level_converted = derived_factor_xml.convert_compensation_factors(
            compensation_level_template,
            compensation_factors,
            resolver,
            package_benefit_balance_names=package_benefit_balance_names,
        )
        _status("Resolving and rendering Length of Service derived factors.")
        length_of_service_converted = (
            additional_factor_xml.convert_length_of_service_factors(
                length_of_service_template, length_of_service_factors, resolver
            )
        )
        _status("Cross-validating and rendering Age and Service derived factors.")
        combined_age_los_converted = (
            additional_factor_xml.convert_combined_age_los_factors(
                combined_age_los_template,
                combined_age_los_factors,
                age_factor_names={
                    eligibility_xml._exact_text_key(factor.name)
                    for factor in age_factors
                },
                los_factor_names={
                    eligibility_xml._exact_text_key(factor.name)
                    for factor in length_of_service_factors
                },
            )
        )
        _status("Resolving and rendering Hours Worked derived factors.")
        hours_worked_converted = additional_factor_xml.convert_hours_worked_factors(
            hours_worked_template,
            hours_worked_factors,
            resolver,
            package_benefit_balance_names=package_benefit_balance_names,
        )
        _status("Resolving and rendering Full-Time Equivalent derived factors.")
        full_time_equivalent_converted = additional_factor_xml.convert_fte_factors(
            full_time_equivalent_template, full_time_equivalent_factors, resolver
        )

        _status("Rendering all XML files and validating the nested ZIP package.")
        eligibility_contents = eligibility_xml.render_xml_bytes(eligibility_converted)
        postal_code_range_contents = eligibility_xml.render_xml_bytes(
            postal_code_range_converted
        )
        service_area_contents = eligibility_xml.render_xml_bytes(service_area_converted)
        age_contents = eligibility_xml.render_xml_bytes(age_converted)
        compensation_level_contents = eligibility_xml.render_xml_bytes(
            compensation_level_converted
        )
        length_of_service_contents = eligibility_xml.render_xml_bytes(
            length_of_service_converted
        )
        combined_age_los_contents = eligibility_xml.render_xml_bytes(
            combined_age_los_converted
        )
        hours_worked_contents = eligibility_xml.render_xml_bytes(
            hours_worked_converted
        )
        full_time_equivalent_contents = eligibility_xml.render_xml_bytes(
            full_time_equivalent_converted
        )
        map_contents = eligibility_xml.render_xml_bytes(map_converted)
        package_contents = build_eligibility_import_package(
            eligibility_contents=eligibility_contents,
            map_contents=map_contents,
            postal_code_range_contents=postal_code_range_contents,
            service_area_contents=service_area_contents,
            age_contents=age_contents,
            compensation_level_contents=compensation_level_contents,
            length_of_service_contents=length_of_service_contents,
            combined_age_los_contents=combined_age_los_contents,
            hours_worked_contents=hours_worked_contents,
            full_time_equivalent_contents=full_time_equivalent_contents,
        )
        _status("Package validation completed; writing all generated artifacts.")
        write_artifacts(
            (
                (eligibility_output, eligibility_contents),
                (postal_code_range_output, postal_code_range_contents),
                (service_area_output, service_area_contents),
                (age_output, age_contents),
                (compensation_level_output, compensation_level_contents),
                (length_of_service_output, length_of_service_contents),
                (combined_age_los_output, combined_age_los_contents),
                (hours_worked_output, hours_worked_contents),
                (full_time_equivalent_output, full_time_equivalent_contents),
                (map_output, map_contents),
                (zip_output, package_contents),
            ),
            force=args.force,
        )
        _status("All generated artifacts were written successfully.")

        print(
            f"Generated {eligibility_output} with {len(profiles)} eligibility profile(s) "
            f"and {criterion_count} criterion row(s)."
        )
        print(
            f"Generated {postal_code_range_output} with "
            f"{len(postal_code_ranges)} Postal Code Range(s)."
        )
        print(f"Generated {service_area_output} with {len(service_areas)} Service Area(s).")
        print(f"Generated {age_output} with {len(age_factors)} Age factor(s).")
        print(
            f"Generated {compensation_level_output} with "
            f"{len(compensation_factors)} Compensation factor(s)."
        )
        print(
            f"Generated {length_of_service_output} with "
            f"{len(length_of_service_factors)} Length of Service factor(s)."
        )
        print(
            f"Generated {combined_age_los_output} with "
            f"{len(combined_age_los_factors)} Age and Service factor(s)."
        )
        print(
            f"Generated {hours_worked_output} with "
            f"{len(hours_worked_factors)} Hours Worked factor(s)."
        )
        print(
            f"Generated {full_time_equivalent_output} with "
            f"{len(full_time_equivalent_factors)} Full-Time Equivalent factor(s)."
        )
        print(f"Generated {map_output} with {map_row_count} Plan Copy mapping row(s).")
        print(f"Generated {zip_output} with the ten nested Plan Copy XML batches.")
        print("No checksum was created or modified.")
        return 0
    except eligibility_xml.ConversionError as exc:
        print(f"ERROR: {_diagnostic_text(str(exc))}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
