#!/usr/bin/env python3
"""Prepare one LE create from an exact-identifier, verified zero-row FSM export.

Offline only. Keep raw current data and template schema separate; never amend
the downloaded current export or invent a persisted party/profile record.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import fsm_task_adapter as adapter


TASK_CODE = "ORA_ZX_MANAGE_PARTY_TAX_PROFILES"
ENTITY = "ZX_LEGAL_ENTITY_TAX_PROFILE"
MEMBER = ENTITY + ".csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
EMPTY_WARNING = "Column information was not available to generate the file " + MEMBER + "."


def read_export(path: Path) -> tuple[dict[str, bytes], list[zipfile.ZipInfo], ET.Element]:
    with zipfile.ZipFile(io.BytesIO(adapter._read_bytes(path))) as archive:
        infos = adapter._safe_zip_infos(archive)
        if len({i.filename for i in infos}) != len(infos):
            raise adapter.AdapterError("Duplicate ZIP members in source export.")
        total = 0
        for info in infos:
            adapter._safe_member_name(info.filename)
            total += info.file_size
            if (info.is_dir() or info.flag_bits & 1 or info.file_size > adapter.MAX_MEMBER_BYTES
                    or total > adapter.MAX_TOTAL_BYTES
                    or info.file_size / max(info.compress_size, 1) > adapter.MAX_COMPRESSION_RATIO):
                raise adapter.AdapterError("Unsafe source export member: " + info.filename)
        content = {i.filename: archive.read(i) for i in infos}
    if METADATA not in content:
        raise adapter.AdapterError("Source export lacks task metadata.")
    return content, infos, ET.fromstring(content[METADATA])


def text(root: ET.Element, name: str) -> str:
    return adapter._first_xml_text(root, name)


def log_text(path: Path) -> str:
    value = adapter._read_bytes(path).decode("utf-8-sig")
    try:
        decoded = json.loads(value)
    except ValueError:
        decoded = None
    if isinstance(decoded, str):
        value = decoded
    return value.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\t", "\t").replace("\\/", "/")


def verify_absence(template: Path, current: Path, process_log: Path,
                   identifier: str, environment: str) -> dict:
    if not identifier.strip() or not environment.strip():
        raise adapter.AdapterError("Ask for the missing legal entity identifier or target environment before preparation.")
    schema, _, schema_root = read_export(template)
    data, _, root = read_export(current)
    for r in (schema_root, root):
        if text(r, "ObjectShortName") != TASK_CODE:
            raise adapter.AdapterError("Export task identity does not match Manage Party Tax Profiles.")
        if text(r, "ProcessType").upper() != "EXPORT":
            raise adapter.AdapterError("Current data and template must both identify an FSM EXPORT process.")
        if text(r, "ProcessEnv").casefold() != environment.casefold():
            raise adapter.AdapterError("Source environment does not match the requested target.")
    if not text(root, "ProcessRelease") or text(root, "ProcessRelease") != text(schema_root, "ProcessRelease"):
        raise adapter.AdapterError("Current export and template releases differ or are missing.")
    if text(schema_root, "ProcessStatus") != "COMPLETED":
        raise adapter.AdapterError("Template export did not complete successfully.")
    if text(root, "ProcessStatus") not in {"COMPLETED", "COMPLETED_WARNINGS"}:
        raise adapter.AdapterError("A failed or unfinished export cannot establish absence.")
    if MEMBER not in schema:
        raise adapter.AdapterError("Matched template lacks the LE CSV schema.")
    template_headers, template_rows = adapter._decode_csv(schema[MEMBER], MEMBER)
    if template_rows:
        raise adapter.AdapterError("The source template contains data rows.")

    scopes = []
    for row in root.iter():
        if row.tag.rsplit("}", 1)[-1] != "MigrationProcessScopeValueCSVMetadataVORow":
            continue
        if text(row, "BusinessObjectShortName") == ENTITY:
            scopes.append((text(row, "ScopeValueBoAttributeId"), text(row, "ScopeValueBoAttributeValue")))
    identifiers = [v for k, v in scopes if k == "LegalEntityIdentifier"]
    if identifiers != [identifier]:
        raise adapter.AdapterError("Returned scope must contain exactly the requested LegalEntityIdentifier.")
    # TaxQuickSetupFlag is a seeded task/UI mode parameter, not a stored PTP
    # attribute. Do not misclassify its presence as an extra row predicate.
    if any(k not in {"LegalEntityIdentifier", "TaxQuickSetupFlag"} for k, _ in scopes):
        raise adapter.AdapterError("Unreviewed additional LE scope criteria require coverage review.")
    if MEMBER in data:
        headers, rows = adapter._decode_csv(data[MEMBER], MEMBER)
        if headers != template_headers:
            raise adapter.AdapterError("Current LE CSV headers differ from the matched template.")
        if rows:
            raise adapter.AdapterError("LE profile rows were returned; review and skip existing profiles before creation.")
        source_object = adapter._metadata_object_contracts(root, {ENTITY}).get(ENTITY)
        template_object = adapter._metadata_object_contracts(schema_root, {ENTITY}).get(ENTITY)
        if source_object is None or template_object is None:
            raise adapter.AdapterError("Current/template metadata lacks the LE object definition.")
        if any(source_object[key] != template_object[key] for key in ("nodePath", "nodeSequence")):
            raise adapter.AdapterError("Current/template LE metadata path or sequence differs.")
        if set(source_object["types"]) != set(template_object["types"]):
            raise adapter.AdapterError("Current/template LE metadata attributes differ.")
        for field, source_type in source_object["types"].items():
            template_type = template_object["types"][field]
            if source_type and template_type and source_type != template_type:
                raise adapter.AdapterError("Current/template LE metadata type differs for " + field + ".")

    log = log_text(process_log)
    request_ids = re.findall(r"^Request ID:\s*([\d,]+)\.", log, re.M)
    if not request_ids or request_ids[-1].replace(",", "") != text(root, "ESSRequestId"):
        raise adapter.AdapterError("Process log does not match the export's ESS request.")
    final = re.findall(r"^Request ID:[^\n]*?Status:\s*([^.\n]+)", log, re.M)
    if not final or final[-1].strip().casefold() not in {"completed successfully", "completed", "completed with warnings"}:
        raise adapter.AdapterError("Process log lacks a successful terminal outcome.")
    failed = re.findall(r"^Total Objects Failed:\s*([\d,]+)", log, re.M)
    if not failed or int(failed[-1].replace(",", "")) != 0:
        raise adapter.AdapterError("Export log reports failed objects or lacks the failure summary.")
    blocks = [b for b in re.split(r"(?m)^Business object:", log)
              if b.lstrip().startswith("Legal Entity Tax Profile.")]
    if not blocks:
        raise adapter.AdapterError("Process log lacks the LE profile object result.")
    for block in blocks:
        match = re.match(r"\s*Legal Entity Tax Profile\. Status: ([^.]+)\. Status details:[ \t]*([^\n]*)", block)
        if not match:
            raise adapter.AdapterError("Unrecognized LE object result in process log.")
        status, detail = (part.strip() for part in match.groups())
        if status == "Completed with warnings":
            if detail != EMPTY_WARNING:
                raise adapter.AdapterError("LE export has a warning other than the verified empty-result schema warning.")
        elif status != "Completed successfully" or detail:
            raise adapter.AdapterError("LE export did not complete cleanly for absence verification.")
    details = re.findall(
        r"Detail Object: LegalEntityTaxProfile\. Status: Completed successfully\. Status Details: "
        r"A total of ([\d,]+) rows were processed\. ([\d,]+) rows of them failed and ([\d,]+) rows completed with warnings",
        "\n".join(blocks),
    )
    if not details or any(int(n.replace(",", "")) for result in details for n in result):
        raise adapter.AdapterError("LE detail result must explicitly confirm zero processed, failed and warning rows.")
    if MEMBER not in data and not any(EMPTY_WARNING in block for block in blocks):
        raise adapter.AdapterError("Missing LE CSV without the verified zero-row schema warning.")
    return {
        "status": "ABSENT", "taskCode": TASK_CODE, "environment": text(root, "ProcessEnv"),
        "release": text(root, "ProcessRelease"), "legalEntityIdentifier": identifier,
        "essRequestId": text(root, "ESSRequestId"), "processedRows": 0,
        "currentExportSha256": adapter._sha256_path(current),
        "processLogSha256": adapter._sha256_path(process_log),
        "templateSha256": adapter._sha256_path(template),
        "metadataSource": "matched template, preserved unchanged",
        "baselineKind": "verified empty identifier scope; template supplies schema only",
        "owningPartyResolution": "FSM import resolves LegalEntityIdentifier; unresolved LE is skipped with its warning",
    }


def prepare(template: Path, current: Path, process_log: Path, identifier: str,
            environment: str, work_dir: Path, output: Path, *,
            customer_trn_default_flag: str | None = None,
            rounding_level_code: str | None = None, rounding_rule_code: str | None = None,
            inclusive_tax_flag: str | None = None) -> dict:
    evidence = verify_absence(template, current, process_log, identifier, environment)
    adapter._validate_new_outputs([output, work_dir], [template, current, process_log])
    work_dir = adapter._new_run_directory(work_dir)
    contract = adapter._load_contract(adapter._default_contract_path())
    entity = next(e for e in contract["package"]["entities"] if e["name"] == ENTITY)
    assignment_flag = adapter._normalize_field_value(entity, "CustomerTrnDefaultFlag", customer_trn_default_flag, "LE-PTP-CREATE-1")
    adapter._validate_field_value(entity, "CustomerTrnDefaultFlag", assignment_flag, "LE-PTP-CREATE-1")
    values = {"CustomerTrnDefaultFlag": assignment_flag}
    # Codes are resolved by the workflow's target lookup preflight. This offline
    # helper preserves them and applies source shape checks, not lookup membership.
    for field, value in (("RoundingLevelCode", rounding_level_code),
                         ("RoundingRuleCode", rounding_rule_code),
                         ("InclusiveTaxFlag", inclusive_tax_flag)):
        if value is None or (isinstance(value, str) and not value.strip()):
            continue
        normalized = adapter._normalize_field_value(entity, field,
                    value.strip() if isinstance(value, str) else value, "LE-PTP-CREATE-1")
        adapter._validate_field_value(entity, field, normalized, "LE-PTP-CREATE-1")
        values[field] = normalized
    content, infos, schema_root = read_export(template)
    objects = adapter._metadata_object_contracts(schema_root)
    type_bindings = []
    for package_entity in contract["package"]["entities"]:
        actual = objects.get(package_entity["name"])
        if actual is None:
            raise adapter.AdapterError("Template lacks object metadata for " + package_entity["name"] + ".")
        for field, actual_type in actual["types"].items():
            if field not in package_entity["headers"]:
                raise adapter.AdapterError("Template contains an unknown metadata attribute: " + field)
            if not package_entity["types"].get(field, "") and actual_type:
                if actual_type not in {"string", "date", "dateTime", "int", "long", "decimal", "boolean"}:
                    raise adapter.AdapterError("Unsupported template primitive type: " + actual_type)
                package_entity["types"][field] = actual_type
                type_bindings.append({"entity": package_entity["name"], "field": field, "type": actual_type})
    names = {METADATA} | {entity["member"] for entity in contract["package"]["entities"]}
    scoped_schema = work_dir / "scoped-template.zip"
    schema_buffer = io.BytesIO()
    with zipfile.ZipFile(schema_buffer, "w") as archive:
        for info in infos:
            if info.filename in names:
                headers, rows = ([], []) if info.filename == METADATA else adapter._decode_csv(content[info.filename], info.filename)
                if rows:
                    raise adapter.AdapterError("Task-owned template member unexpectedly contains data.")
                archive.writestr(info, content[info.filename])
    adapter._write_new_bytes(scoped_schema, schema_buffer.getvalue())
    # Bind only previously unknown types from the genuine matched template.
    # _read_package still rejects changes to known types, paths and sequences.
    schema_package = adapter._read_package(scoped_schema, contract)
    contract["package"]["schemaFingerprint"] = adapter._schema_fingerprint(contract, schema_package)
    runtime_contract = work_dir / "runtime-contract.json"
    adapter._write_json(runtime_contract, contract)
    adapter._write_json(work_dir / "schema-type-bindings.json", type_bindings)
    # This is a verified empty *logical* baseline, not a repaired current ZIP.
    # Keep raw exports untouched and bind the independent absence evidence into
    # the blueprint. The genuine template metadata is needed for CSV import.
    request = work_dir / "request.txt"
    adapter._write_new_bytes(request, ("Create Party Tax Profile if absent for LegalEntityIdentifier " + identifier + ".\n").encode("utf-8"))
    design = work_dir / "design.json"
    adapter._write_json(design, {
        "operations": [{"id": "LE-PTP-CREATE-1", "action": "create", "entity": ENTITY,
                        "targetKey": {"LegalEntityIdentifier": identifier}, "values": values}],
        "resolvedScope": {"absenceEvidence": evidence},
        "prerequisites": [{"entity": ENTITY, "field": "LegalEntityIdentifier", "resolver": "resolve_legal_entity_at_import",
                           "status": "deferred_to_fsm_import", "evidence": evidence["owningPartyResolution"]}],
    })
    blueprint, preview, requirements = adapter.normalize_design(contract, scoped_schema, request, design)
    blueprint_path, requirement_path = work_dir / "blueprint.json", work_dir / "requirements.json"
    adapter._write_json(blueprint_path, blueprint)
    adapter._write_json(requirement_path, requirements)
    result = adapter.build_candidate(contract, scoped_schema, scoped_schema, blueprint_path, requirement_path, output)
    with zipfile.ZipFile(io.BytesIO(adapter._read_bytes(output))) as archive:
        for entity in contract["package"]["entities"]:
            _, rows = adapter._decode_csv(archive.read(entity["member"]), entity["member"])
            if len(rows) != (1 if entity["name"] == ENTITY else 0):
                raise adapter.AdapterError("Candidate contains data beyond the single requested LE create.")
            if entity["name"] == ENTITY and rows[0].get("PartyTypeCode") != "FIRST_PARTY":
                raise adapter.AdapterError("LE create must serialize the fixed FIRST_PARTY discriminator.")
            if entity["name"] == ENTITY:
                for field, expected in blueprint["operations"][0]["values"].items():
                    if rows[0].get(field) != str(expected):
                        raise adapter.AdapterError("LE create did not preserve effective input " + field + ".")
    result["absenceEvidence"] = evidence
    result["runtimeContractPath"] = str(runtime_contract.resolve())
    result["schemaTypeBindings"] = type_bindings
    adapter._write_json(work_dir / "absence-evidence.json", evidence)
    adapter._write_json(work_dir / "preview.json", preview)
    adapter._write_json(work_dir / "validation.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("template", "current", "process-log", "work-dir", "output"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--legal-entity-identifier", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--customer-trn-default-flag", choices=("Y", "N"), default="N")
    parser.add_argument("--rounding-level-code", help="Canonical code validated through ZX_ROUNDING_LEVEL; omitted/null/blank uses HEADER")
    parser.add_argument("--rounding-rule-code", help="Canonical code validated through ZX_ROUNDING_RULE; omitted/null/blank uses NEAREST")
    parser.add_argument("--inclusive-tax-flag", help="Canonical code validated through ZX_INCLUSIVE_TAX; no default")
    parser.add_argument('--workspace-root', type=Path, help='Constrain generated files to the selected project workspace.')
    args = parser.parse_args()
    workspace_root = vars(args).pop('workspace_root')
    with adapter.output_boundary(workspace_root):
        return execute_command(args)


def execute_command(args):
    try:
        result = prepare(args.template, args.current, args.process_log,
                         args.legal_entity_identifier, args.environment, args.work_dir, args.output,
                         customer_trn_default_flag=args.customer_trn_default_flag,
                         rounding_level_code=args.rounding_level_code,
                         rounding_rule_code=args.rounding_rule_code,
                         inclusive_tax_flag=args.inclusive_tax_flag)
    except (adapter.AdapterError, OSError, ET.ParseError, zipfile.BadZipFile) as exc:
        print(json.dumps({"status": "FAIL", "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
