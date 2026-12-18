#!/usr/bin/env python3
"""Generate and parse business-friendly Learning Resources XLSX intake files."""

from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Iterable


SKILL = Path(__file__).resolve().parents[1]
AREA = SKILL.parent
ROOT = next(parent for parent in AREA.parents if (parent / "core").is_dir())
if str(AREA / "scripts") not in sys.path:
    sys.path.insert(0, str(AREA / "scripts"))
CORE_SCRIPTS = ROOT / "core" / "data-loader" / "scripts"
if str(CORE_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CORE_SCRIPTS))

import data_loader_metadata as metadata  # noqa: E402
import instructor_workbook as workbook_io  # noqa: E402

SUPPLIER_SCRIPTS = AREA / "manage-training-suppliers" / "scripts"
if str(SUPPLIER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SUPPLIER_SCRIPTS))
import training_supplier_metadata as supplier_metadata  # noqa: E402


PROFILE_PATH = SKILL / "references" / "user-template-profiles.json"
EXAMPLE_SHEET = "Examples - DO NOT UPLOAD"
INSTRUCTOR_VILT_INPUT_KEYS = frozenset({'addViltAccount', 'viltProvider', 'viltIntegrationAccount',
    'viltUsername', 'viltStatus', 'requestMeetingTemplate'})
RESOURCE_ALIASES = {
    "supplier": "supplier",
    "suppliers": "supplier",
    "training-supplier": "supplier",
    "training-suppliers": "supplier",
    "learningtrainingsuppliers": "supplier",
    "classroom": "classroom",
    "classrooms": "classroom",
    "learningclassrooms": "classroom",
    "instructor": "instructor",
    "instructors": "instructor",
    "learninginstructors": "instructor",
}
FORBIDDEN_LABEL_PARTS = (
    "restaction", "resource id", "supplier id", "classroom id", "instructor id",
    "status meaning", "created by", "creation date", "last updated", "attribution",
    "source system owner", "source system id", "audit",
)


class TemplateError(ValueError):
    """A safe, user-correctable template error."""


def _normalized(value: str) -> str:
    return " ".join(str(value or "").strip().casefold().split())


def _resource_key(value: str) -> str:
    key = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    compact = key.replace("-", "")
    resolved = RESOURCE_ALIASES.get(key) or RESOURCE_ALIASES.get(compact)
    if resolved != 'instructor':
        raise TemplateError(f"Unknown Learning Resources template type: {value}")
    return resolved


def load_profiles(path: Path = PROFILE_PATH) -> dict[str, dict[str, Any]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemplateError(f"Unable to read template profiles: {exc}") from exc
    if payload.get("schemaVersion") != "1.0" or not isinstance(payload.get("profiles"), dict):
        raise TemplateError("Template profile contract must use schemaVersion 1.0 and contain profiles.")
    profiles = payload["profiles"]
    for name, profile in profiles.items():
        _validate_profile(name, profile)
    return profiles


def _validate_profile(name: str, profile: dict[str, Any]) -> None:
    required = ("resource", "worksheet", "outputFile", "fields")
    missing = [field for field in required if not profile.get(field)]
    if missing:
        raise TemplateError(f"Profile {name} is missing: {', '.join(missing)}")
    if not str(profile["outputFile"]).endswith(".xlsx"):
        raise TemplateError(f"Profile {name} outputFile must be an XLSX filename.")
    fields = profile["fields"]
    if not isinstance(fields, list) or not fields:
        raise TemplateError(f"Profile {name} must declare at least one field.")
    _validate_fields(fields, name)
    if profile['resource'] != 'learningInstructors' and any(f.get('workflowInput') for f in fields):
        raise TemplateError('VILT workflow fields belong to instructor intake only')


def _validate_fields(fields: Iterable[dict[str, Any]], scope: str) -> None:
    keys: set[str] = set()
    labels: set[str] = set()
    for field in fields:
        for required in ("key", "label", "classification", "valueType"):
            if not str(field.get(required) or "").strip():
                raise TemplateError(f"{scope} field is missing {required}.")
        if field.get('workflowInput') is True:
            if (field['key'] not in INSTRUCTOR_VILT_INPUT_KEYS or field['classification'] != 'optional'
                    or 'targetAttribute' in field):
                raise TemplateError('Only declared optional VILT intake fields may omit a loader target')
        elif not str(field.get('targetAttribute') or '').strip():
            raise TemplateError(f'{scope} field is missing targetAttribute.')
        if field["classification"] not in {"required", "optional", "conditional"}:
            raise TemplateError(f"{scope} field {field['label']} has an invalid classification.")
        if field["valueType"] not in {"string", "whole-number", "reference"}:
            raise TemplateError(f"{scope} field {field['label']} has an invalid valueType.")
        if field["valueType"] == "reference" and not str(field.get("resolver") or "").strip():
            raise TemplateError(f"{scope} reference field {field['label']} has no resolver.")
        key, label = _normalized(str(field["key"])), _normalized(str(field["label"]))
        if key in keys or label in labels:
            raise TemplateError(f"{scope} contains a duplicate key or label: {field['label']}")
        if any(part in label for part in FORBIDDEN_LABEL_PARTS) or label == "restaction":
            raise TemplateError(f"{scope} exposes a forbidden system field: {field['label']}")
        keys.add(key)
        labels.add(label)
        if field["classification"] == "conditional":
            if not isinstance(field.get("requiredWhenApplicable"), bool):
                raise TemplateError(f"Conditional field {field['label']} requires boolean requiredWhenApplicable.")
            kind = field.get("conditionKind")
            if kind not in {"set", "dff"} or not field.get("evidenceRef"):
                raise TemplateError(f"Conditional field {field['label']} lacks applicability evidence.")
            if kind == "dff" and (not field.get("context") or not field.get("segment")):
                raise TemplateError(f"DFF field {field['label']} lacks context or segment evidence.")


def load_conditional_fields(path: Path | None, resource: str) -> list[dict[str, Any]]:
    if path is None:
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemplateError(f"Unable to read conditional-field evidence: {exc}") from exc
    if payload.get("resource") != resource or not isinstance(payload.get("fields"), list):
        raise TemplateError("Conditional-field evidence must name the selected resource and contain fields.")
    fields = []
    for supplied in payload["fields"]:
        field = dict(supplied)
        field["classification"] = "conditional"
        if field.get("requiredWhenApplicable") and not str(field.get("label", "")).rstrip().endswith("*"):
            field["label"] = str(field["label"]).rstrip() + " *"
        fields.append(field)
    _validate_fields(fields, "conditional fields")
    return fields


def effective_fields(profile: dict[str, Any], conditional: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    conditional = list(conditional)
    if profile['resource'] == 'learningInstructors':
        # Ownership is selected in the skill and bound internally, never entered in Excel.
        conditional = [f for f in conditional if f.get('conditionKind') != 'set']
    if profile["resource"] == "learningInstructors" and conditional:
        conditional = [dict(field, executionStage='blocked_mapping',
                            label=str(field['label']).rstrip(' *')+' (mapping pending)'+
                            (' *' if field.get('requiredWhenApplicable') else ''))
                       if field.get('conditionKind') == 'dff' else dict(field)
                       for field in conditional]
    fields = [dict(field) for field in profile["fields"]] + [dict(field) for field in conditional]
    _validate_fields(fields, str(profile["resource"]))
    return fields


def _schema_attributes(schema: metadata.BusinessObjectSchema) -> set[str]:
    names: set[str] = set()
    for section in schema.sections:
        names.update(section.attribute_names)
    return names


def load_attribute_evidence(
    profile: dict[str, Any], evidence_path: Path | None, config_path: Path,
    auth_options: dict[str, Any] | None = None,
) -> set[str]:
    if evidence_path is not None:
        try:
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise TemplateError(f"Unable to read live-schema evidence: {exc}") from exc
        if evidence.get("businessObject") != profile["resource"] or not isinstance(evidence.get("attributes"), list):
            raise TemplateError("Live-schema evidence does not match the selected business object.")
        return {str(value) for value in evidence["attributes"] if str(value)}
    try:
        config = learning_security.checked_config(metadata.read_config(config_path, **(auth_options or {})))
        if profile["resource"] == "learningTrainingSuppliers":
            schema = supplier_metadata.load_schema(config)
        else:
            schema = metadata.load_business_object_schema(
                profile["resource"], config, allow_aliases=False,
                allow_attribute_schema_fallback=True,
            )
    except metadata.DataLoadError as exc:
        raise TemplateError(f"Live Data Loader metadata validation failed: {exc}") from exc
    return _schema_attributes(schema)


def validate_live_targets(fields: Iterable[dict[str, Any]], live_attributes: set[str]) -> None:
    mapped = []
    for field in fields:
        if field.get('workflowInput') is True:
            continue  # Separate workflow intake; never a root REST/loader field.
        if field.get('executionStage') == 'blocked_mapping':
            if field.get('classification') != 'conditional' or not field.get('evidenceRef'):
                raise TemplateError('Conditional intake requires discovered field evidence')
            continue  # October 6 intake behavior; this never enables a loader mapping.
        mapped.append(str(field['targetAttribute']))
    missing = sorted(set(mapped) - live_attributes)
    if missing:
        raise TemplateError("Live Data Loader metadata does not expose mapped attribute(s): " + ", ".join(missing))


def _view_schema(worksheet: str) -> metadata.BusinessObjectSchema:
    section = metadata.TemplateSection(worksheet, ())
    return metadata.BusinessObjectSchema("", worksheet, worksheet, "", "", (section,), {}, {})


def _select_bundled_writer_runtime() -> None:
    """Point the shared writer at its existing Windows node.exe when needed."""
    if os.environ.get("DATA_LOADER_ARTIFACT_NODE"):
        return
    candidate = (
        Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime"
        / "dependencies" / "node" / "bin" / "node.exe"
    )
    if candidate.is_file():
        os.environ["DATA_LOADER_ARTIFACT_NODE"] = str(candidate)


def write_template(profile: dict[str, Any], fields: list[dict[str, Any]], output_dir: Path,
                   sample_references=None) -> Path:
    _select_bundled_writer_runtime()
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / profile["outputFile"]
    labels = tuple(str(field["label"]) for field in fields)
    references = sample_references or {}
    examples = {"supplierName": "SAMPLE Training Supplier", "title": "SAMPLE Classroom",
                "description": "Synthetic example for testing only", "capacity": "20",
                'addViltAccount': 'Yes', 'viltProvider': 'Configured provider name',
                'viltIntegrationAccount': 'Configured integration account name or number',
                'viltUsername': 'instructor@example.test', 'viltStatus': 'Active',
                'requestMeetingTemplate': 'Yes'}
    if profile['resource'] == 'learningInstructors':
        examples.update(person='SAMPLE Instructor', trainingSupplier='SAMPLE Training Supplier')
    example_row = tuple(str(references.get(field["key"], examples.get(field["key"], ""))) for field in fields)
    sections = tuple(metadata.TemplateSection(name, ()) for name in (profile["worksheet"], EXAMPLE_SHEET))
    schema = metadata.BusinessObjectSchema("", profile["worksheet"], profile["worksheet"], "", "", sections, {}, {})
    workbook_io.write_sample_workbook(
        schema,
        {str(profile["worksheet"]): (labels, None), EXAMPLE_SHEET: (labels, example_row)},
        output_path,
    )
    return output_path.resolve()


def generate_template(
    resource: str, output_dir: Path, *, schema_evidence: Path | None = None,
    conditional_fields: Path | None = None, config_path: Path = metadata.DEFAULT_CONFIG,
    auth_options: dict[str, Any] | None = None, sample_references=None,
    set_filtering: bool | None = None,
) -> dict[str, Any]:
    started = time.monotonic()
    profile = load_profiles()[_resource_key(resource)]
    conditional = load_conditional_fields(conditional_fields, profile["resource"])
    live_attributes = load_attribute_evidence(profile, schema_evidence, config_path, auth_options)
    if profile['resource'] == 'learningInstructors':
        conditional = [f for f in conditional if f.get('conditionKind') != 'set']
        if set_filtering is True and 'setId' not in live_attributes:
            raise TemplateError('Set filtering is enabled, but live Data Loader metadata has no verified Set mapping')
    elif set_filtering is False:
        conditional = [field for field in conditional if field.get('conditionKind') != 'set']
    elif set_filtering is True:
        set_fields = [field for field in conditional if field.get('conditionKind') == 'set']
        if len(set_fields) > 1:
            raise TemplateError('Ambiguous Set field mapping')
        if set_fields:
            set_fields[0]['requiredWhenApplicable'] = True
            set_fields[0]['label'] = set_fields[0]['label'].rstrip(' *') + ' *'
        else:
            if 'setId' not in live_attributes:
                raise TemplateError('Set filtering is enabled, but live Data Loader metadata has no verified Set mapping')
            conditional.append({'key': 'set', 'label': 'Set *', 'classification': 'conditional', 'valueType': 'reference',
                'resolver': 'resolve_learning_resource_set', 'targetAttribute': 'setId',
                'conditionKind': 'set', 'evidenceRef': 'assessment:set_filtering', 'requiredWhenApplicable': True})
    fields = effective_fields(profile, conditional)
    metadata_elapsed = time.monotonic() - started
    validate_live_targets(fields, live_attributes)
    output = write_template(profile, fields, output_dir, sample_references)
    return {
        "schemaVersion": "1.0", "resource": profile["resource"],
        "fileName": output.name, "outputPath": str(output),
        "worksheet": profile["worksheet"], "columns": [field["label"] for field in fields],
        "fieldRequirements": [
            {
                "label": field["label"],
                "classification": field["classification"],
                "required": _required(field),
            }
            for field in fields
        ],
        "requiredMarker": "* = Required",
        "customerFacing": True, "uploaded": False,
        **({'setInput': 'skill_selection', 'setColumnIncluded': False,
            'viltInput': 'separate_workflow_intake'} if profile['resource'] == 'learningInstructors' else {}),
        "timings": {"metadataSeconds": round(metadata_elapsed, 3),
                    "workbookSeconds": round(time.monotonic() - started - metadata_elapsed, 3)},
        "intake": {"modes": ["chat", "excel"],
                   "required": [f["label"] for f in fields if _required(f)],
                   "optional": [f["label"] for f in fields if not _required(f)],
                   "delivery": "Present this template link and the missing required/optional inputs together. Reuse already supplied answers."},
    }


def generate_intake_template(resource: str, output_dir: Path) -> dict[str, Any]:
    """Create a blank business-input sheet without tenant reads or readiness claims."""
    profile = dict(load_profiles()[_resource_key(resource)])
    profile["outputFile"] = profile["outputFile"].replace("_Input.xlsx", "_Intake.xlsx")
    fields = effective_fields(profile, [])
    output = write_template(profile, fields, output_dir)
    return {
        "schemaVersion": "1.0", "resource": profile["resource"],
        "fileName": output.name, "outputPath": str(output),
        "worksheet": profile["worksheet"],
        "columns": [field["label"] for field in fields],
        "fieldRequirements": [{"label": field["label"],
                               "classification": field["classification"],
                               "required": _required(field)} for field in fields],
        "requiredMarker": "* = Required", "customerFacing": True,
        "stage": "intake", "tenantValidated": False, "executionAuthorized": False,
        "uploaded": False,
        "notice": "Business-input template only. Security, live schema, Set and DFF validation are pending; additional fields may be required.",
    }


def _required(field: dict[str, Any]) -> bool:
    return field["classification"] == "required" or (
        field["classification"] == "conditional" and field.get("requiredWhenApplicable") is True
    )


def _convert_value(field: dict[str, Any], raw: str, row_number: int) -> Any:
    value = "" if raw is None else str(raw).strip()
    if not value:
        return None
    if field["valueType"] == "whole-number":
        if not re.fullmatch(r"[0-9]+", value):
            raise TemplateError(f"Row {row_number} field {field['label']} must be a whole number.")
        return int(value)
    return value


def parse_template(
    resource: str, input_path: Path, *, conditional_fields: Path | None = None
) -> dict[str, Any]:
    profile = load_profiles()[_resource_key(resource)]
    try:
        parsed = workbook_io._read_workbook(input_path)  # Reuse the core hardened XLSX reader.
    except metadata.DataLoadError as exc:
        raise TemplateError(str(exc)) from exc
    visible = [sheet for sheet in parsed.sheets if sheet.state == "visible" and sheet.title != EXAMPLE_SHEET]
    if len(visible) != 1 or visible[0].title != profile["worksheet"]:
        raise TemplateError(f"Friendly workbook must contain exactly one visible worksheet named {profile['worksheet']}.")
    rows = visible[0].rows
    if not rows:
        raise TemplateError("Friendly workbook has no header row.")
    fields = effective_fields(
        profile, load_conditional_fields(conditional_fields, profile["resource"])
    )
    expected = {_normalized(field["label"]): field for field in fields}
    header = tuple(str(value).strip() for value in rows[0])
    normalized_header = tuple(_normalized(value) for value in header)
    if any(not value for value in normalized_header):
        raise TemplateError("Friendly workbook contains a blank header.")
    if len(set(normalized_header)) != len(normalized_header):
        raise TemplateError("Friendly workbook contains duplicate columns.")
    unknown = [header[index] for index, value in enumerate(normalized_header) if value not in expected]
    if profile['resource'] == 'learningInstructors' and any(_normalized(h).rstrip(' *') == 'set' for h in unknown):
        raise TemplateError('Set is selected in the skill; use the current workbook without a Set column.')
    if unknown:
        raise TemplateError("Friendly workbook contains unsupported column(s): " + ", ".join(unknown))
    required_labels = {
        _normalized(field["label"]) for field in fields if _required(field)
    }
    missing_headers = sorted(required_labels - set(normalized_header))
    if missing_headers:
        raise TemplateError("Friendly workbook is missing required column(s): " + ", ".join(missing_headers))
    output_rows: list[dict[str, Any]] = []
    for row_number, source_row in enumerate(rows[1:], start=2):
        if any(str(value).strip() for value in source_row[len(header):] if value is not None):
            raise TemplateError(f"Row {row_number} contains values without a column header; add a supported header or correct the row.")
        values = tuple((list(source_row) + [""] * len(header))[:len(header)])
        if not any(str(value or "").strip() for value in values):
            continue
        normalized_values: dict[str, Any] = {}
        for index, label in enumerate(normalized_header):
            field = expected[label]
            converted = _convert_value(field, values[index], row_number)
            if converted is not None:
                normalized_values[field["key"]] = converted
        missing_values = [
            field["label"] for field in fields
            if _required(field) and field["key"] not in normalized_values
        ]
        if missing_values:
            raise TemplateError(f"Row {row_number} is missing required value(s): " + ", ".join(missing_values))
        output_rows.append({"rowNumber": row_number, "values": normalized_values})
    if not output_rows:
        raise TemplateError("Friendly workbook contains no populated data rows.")
    return {
        "schemaVersion": "1.0", "resource": profile["resource"],
        "source": {"type": "friendly-xlsx", "fileName": input_path.name},
        "rows": output_rows,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    intake = subparsers.add_parser("generate-intake-template", help="Generate a blank offline sheet when asking for business input; no creation readiness.")
    intake.add_argument("--resource", required=True)
    intake.add_argument("--output-dir", type=Path, required=True)
    generate = subparsers.add_parser("generate-template", help="Generate one validated business-friendly XLSX template.")
    generate.add_argument("--resource", required=True)
    generate.add_argument("--output-dir", type=Path, required=True)
    generate.add_argument("--schema-evidence", type=Path)
    generate.add_argument("--conditional-fields", type=Path)
    generate.add_argument("--sample-references", type=Path,
                          help="Current-run verified reference labels and evidence; no invented people or locations")
    import prerequisite_gate
    prerequisite_gate.add_arguments(generate)
    metadata.add_oauth_arguments(generate)
    parse = subparsers.add_parser("parse-template", help="Parse a completed business-friendly XLSX template.")
    parse.add_argument("--resource", required=True)
    parse.add_argument("--input", type=Path, required=True)
    parse.add_argument("--output", type=Path)
    parse.add_argument("--conditional-fields", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "generate-intake-template":
            result = generate_intake_template(args.resource, args.output_dir)
        elif args.command == "generate-template":
            import prerequisite_gate
            resource_name = load_profiles()[_resource_key(args.resource)]["resource"]
            prerequisite_gate.from_args(args, resource_name)
            context = prerequisite_gate.foundation.load_json(args.context)
            assessment = prerequisite_gate.foundation.load_json(args.assessment)
            evaluated = prerequisite_gate.foundation.evaluate(context, assessment, args.evidence_root)
            row_ids = {row['rowId'] for row in context['rows'] if row['resourceType'] == resource_name}
            decisions = [item for item in evaluated['setFilteringDecisions'] if row_ids.intersection(item['rowIds'])]
            enabled = {item['enabled'] for item in decisions}
            if len(enabled) != 1 or None in enabled or not row_ids <= set().union(*(set(item['rowIds']) for item in decisions)):
                raise TemplateError('Refresh the shared two-profile Set assessment before template generation')
            set_filtering = enabled.pop()
            references = {}
            if args.sample_references:
                import foundation_assessment as foundation
                sample = foundation.load_json(args.sample_references)
                context = foundation.load_json(args.context)
                foundation.identity(sample, context)
                profile = load_profiles()[_resource_key(args.resource)]
                foundation.require(sample.get("resourceType") == profile["resource"], "Sample resource mismatch")
                from datetime import datetime, timezone
                foundation.require(foundation.timestamp(context["observedAfter"]) <=
                                   foundation.timestamp(sample.get("observedAt")) <= datetime.now(timezone.utc),
                                   "Stale sample references")
                foundation.require(sample.get("evidenceRefs"), "Sample references need provider evidence")
                foundation.verify_evidence(sample["evidenceRefs"], Path(args.evidence_root).resolve())
                references = sample.get("values")
                reference_keys = {f["key"] for f in profile["fields"] if f["valueType"] == "reference"}
                foundation.require(isinstance(references, dict) and set(references) <= reference_keys
                                   and all(foundation.text(v) for v in references.values()),
                                   "Samples accept only supported reference labels")
            result = generate_template(
                args.resource, args.output_dir, schema_evidence=args.schema_evidence,
                conditional_fields=args.conditional_fields, config_path=args.properties,
                auth_options=metadata.oauth_kwargs(args), sample_references=references, set_filtering=set_filtering,
            )
        else:
            result = parse_template(
                args.resource, args.input, conditional_fields=args.conditional_fields
            )
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "blocked", "stage": args.command, "message": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
