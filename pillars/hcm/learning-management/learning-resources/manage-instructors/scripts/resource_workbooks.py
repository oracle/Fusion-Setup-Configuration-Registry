"""Generate technical Learning/Location workbooks using the existing Learning writer.

Metadata, sample rows, XLSX-to-DAT checks and publishing remain Core-owned.
This adapter performs no uploads, source patches or Core global replacements.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
from pathlib import Path
import sys
import tempfile

AREA = Path(__file__).resolve().parents[2]
ROOT = next(parent for parent in AREA.parents if (parent / "core").is_dir())
sys.path.insert(0, str(AREA / "scripts"))
sys.path.insert(0, str(ROOT / "core/data-loader/scripts"))
import instructor_workbook as writer
import generate_sample_dat as samples
import data_loader_metadata as metadata
import rest_sample_data

SUPPORTED_OBJECTS = {"Location", "learningInstructors"}


def write_attribute_details(schema, output, product_metadata):
    """Use Core's exact attribute rows/headers with Learning's existing serializer."""
    core = writer.core
    names, _ = core._plan_sheet_names(schema)
    sheets = []
    for section in schema.sections:
        details = {metadata.normalize_attribute_name(str(a.get("AttributeName") or "")): a
                   for a in schema.attributes.get(section.discriminator, ()) if a.get("AttributeName")}
        rows = [core.ATTRIBUTE_DETAILS_HEADERS]
        rows.extend(tuple(str(value) for value in core._attribute_details_row(
            section, name, details.get(name), product_metadata.get(section.discriminator, {}).get(name)))
            for name in section.attribute_names
            if not metadata.is_source_reference_attribute(name) and not metadata.is_standard_who_column(name))
        sheets.append(core._Sheet(title=names[section.discriminator], state="visible", rows=tuple(rows)))
    writer._write_workbook(sheets, output)


def generate(business_object, output_dir, properties, *, target, environment,
             auth_options=None, getter=metadata.get_json, byte_getter=metadata.get_bytes):
    if business_object not in SUPPORTED_OBJECTS:
        raise ValueError("This adapter supports Location dependency and Instructor technical workbooks only")
    config = learning_security.checked_config(metadata.read_config(Path(properties), **(auth_options or {})))
    if config["host"].rstrip("/") != target.rstrip("/") or config["environment"] != environment:
        raise ValueError("Workbook target differs from the selected environment")
    schema = metadata.load_business_object_schema(business_object, config, allow_aliases=False,
        sample_attribute_lookup=True, allow_attribute_schema_fallback=True, getter=getter, byte_getter=byte_getter)
    if schema.discriminator != business_object:
        raise ValueError("Workbook schema does not match the exact registered object")
    common = dict(operation="create", omit_standard_who_columns=True,
                  blank_fallback_children=True, include_data_loader_action=True, getter=getter)
    rows, _, _, _ = samples.render_sample(schema, config, include_all_template_attributes=True, **common)
    key_rows, _, _, _ = samples.render_sample(schema, config, key_fields_only=True, **common)
    product_metadata = rest_sample_data.product_attribute_metadata(config, business_object,
        tuple(section.discriminator for section in schema.sections), getter=getter)
    destination = Path(output_dir).expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    names = (business_object + ".xlsx", business_object + "_attribute-details.xlsx", business_object + "_key-fields.xlsx")
    with tempfile.TemporaryDirectory(prefix="learning-workbooks-", dir=destination.parent) as temporary:
        stage = Path(temporary)
        write_attribute_details(schema, stage / names[1], product_metadata)
        writer.write_sample_workbook(schema, rows, stage / names[0])
        writer.write_sample_workbook(schema, key_rows, stage / names[2])
        for name in (names[0], names[2]):
            _, sections = writer.xlsx_to_dat(stage / name, root_discriminator=business_object,
                section_discriminators=tuple(section.discriminator for section in schema.sections),
                object_type=schema.object_type)
            metadata.validate_source_sections(sections, schema)
        # Use Core's transactional publish only after all three workbooks validate.
        destination.mkdir(parents=True, exist_ok=True)
        samples._publish_sample_batch([(stage / name, destination / name) for name in names], destination)
    return {"businessObject": business_object, "environment": environment, "target": target,
            "files": [str(destination / name) for name in names],
            "sections": [section.discriminator for section in schema.sections],
            "writer": "learning_resource_workbook", "uploaded": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business_object", choices=sorted(SUPPORTED_OBJECTS))
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--target", required=True)
    parser.add_argument("--environment", required=True)
    metadata.add_oauth_arguments(parser)
    args = parser.parse_args(argv)
    try:
        result = generate(args.business_object, args.output_dir, args.properties,
            target=args.target, environment=args.environment, auth_options=metadata.oauth_kwargs(args))
    except (metadata.DataLoadError, ValueError, OSError) as error:
        print(json.dumps({"status": "blocked", "stage": "workbook-generation",
                          "message": str(error), "uploaded": False}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
