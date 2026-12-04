#!/usr/bin/env python3
"""Inspect the three Dunning entities; all preparation remains unsupported.

Core Data Loader public readers own bounded archive and CSV processing.
This task owns only Dunning identity, metadata, headers and portable keys.
"""
import argparse
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile  # Compatibility attribute for the existing guarded consumer.
from xml.etree import ElementTree

TASK_ROOT = Path(__file__).resolve().parents[1]
TASK_CODE = "IEX_MANAGE_DUNNING_CONFIGURATIONS"
ENTITIES = ("IEX_DUNNING_PLAN", "IEX_DUN_CONF_DETAIL", "IEX_DUNNING_PLAN_TRANSLATION")
SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"


class AdapterError(ValueError):
    pass


def _domain_guard(contract, capability):
    policy = json.loads((TASK_ROOT / "references/runtime-qualification.json").read_text())
    if policy["taskCode"] != TASK_CODE or contract.get("task", {}).get("code") != TASK_CODE:
        raise AdapterError("DUNNING_TASK_IDENTITY_MISMATCH")
    keys = {entity["name"]: entity["keyFields"] for entity in contract["package"]["entities"]}
    if keys != policy["portableKeys"] or set(keys) != set(ENTITIES):
        raise AdapterError("DUNNING_PORTABLE_KEY_CONTRACT_MISMATCH")
    if capability == "identity":
        return
    if policy["executionQualified"] is not True or policy["holds"]:
        raise AdapterError("DUNNING_QUALIFICATION_BLOCKED: " + "; ".join(policy["holds"]))
    registry = json.loads((TASK_ROOT / "ora-resource/ora_rule_registry.json").read_text())
    task = next(item for item in registry["tasks"] if item["task_code"] == TASK_CODE)
    gate = next(node for node in task["nodes"] if node["id"] == "DUN.EXECUTION_BOUNDARY")
    if gate["transitions"] == {"blocked": "DUN.RETURN_ISSUES"}:
        raise AdapterError("DUNNING_EXECUTION_GATE_BLOCKED")


def _load_contract(path):
    if Path(path).resolve() != (TASK_ROOT / "e2e-adapter.json").resolve():
        raise AdapterError("Dunning requires its packaged descriptor")
    value = json.loads(Path(path).read_text())
    if value.get("schemaVersion") not in {SCHEMA_VERSION, "fscr-fsm-task-adapter-v2"}:
        raise AdapterError("Unsupported Dunning descriptor")
    _domain_guard(value, "identity")
    return value


@contextmanager
def _dunning_readers():
    path = TASK_ROOT.parent / "scripts/consumer_security.py"
    try:
        if path.resolve(strict=True) != path or not path.is_file():
            raise AdapterError("Missing or linked Collections parent dependency")
        name = "_dunning_inspection_consumer"
        boot = sys.modules.get(name)
        if boot is None:
            spec = importlib.util.spec_from_file_location(name, path)
            boot = importlib.util.module_from_spec(spec)
            sys.modules[name] = boot
            try:
                spec.loader.exec_module(boot)
            except BaseException:
                sys.modules.pop(name, None)
                raise
        if Path(boot.__file__).resolve() != path or Path(boot.__spec__.origin).resolve() != path:
            raise AdapterError("Unexpected Collections parent origin")
        boot.binding_for("manage-dunning-configurations")
        with boot.native_dependencies("loader") as provider:
            processing = provider("processing_limits")
            with processing.scope():
                yield boot, processing
    except AdapterError:
        raise
    except Exception as error:
        raise AdapterError("Dunning inspection dependency or bounded input failed") from error


def _read_package(path, contract):
    _domain_guard(contract, "identity")
    if contract.get("capabilities", {}).get("identity", {}).get("status") != "ready":
        raise AdapterError("DUNNING_IDENTITY_NOT_QUALIFIED")
    entities = contract["package"]["entities"]
    metadata_member = contract["package"]["metadataMember"]
    expected = {metadata_member, *(entity["member"] for entity in entities)}
    rows, headers, objects = {}, {}, {}
    with _dunning_readers() as (boot, processing):
        path, before = boot.input_identity(path)
        content = processing.read_source(path)
        with processing.GuardedZip(content, str(path)) as archive:
            names = archive.namelist()
            if len(names) != len(expected) or set(names) != expected:
                raise AdapterError("Dunning ZIP members differ from the exact task contract")
            raw_metadata = archive.read(metadata_member)
            # No document entity expansion is part of Dunning metadata inspection.
            probe = raw_metadata.replace(b"\0", b"").upper()
            if b"<!DOCTYPE" in probe or b"<!ENTITY" in probe:
                raise AdapterError("Dunning metadata declarations are forbidden")
            root = ElementTree.fromstring(raw_metadata)
            def field(node, name):
                values = [item.text or "" for item in node.iter()
                          if item.tag.rsplit("}", 1)[-1] == name]
                if len(values) != 1:
                    raise AdapterError("Dunning metadata field is missing or duplicated: " + name)
                return values[0].strip()
            metadata = {name: field(root, name) for name in
                        ("ObjectShortName", "ProcessStatus", "ProcessRelease", "ESSRequestId")}
            if metadata["ObjectShortName"] != TASK_CODE:
                raise AdapterError("Dunning ObjectShortName mismatch")
            if metadata["ProcessStatus"] not in {"COMPLETED", "COMPLETED_WARNINGS"}:
                raise AdapterError("Dunning source export is not successful")
            for node in root.iter():
                if node.tag.rsplit("}", 1)[-1] != "MigrationProcessBusinessObjectCSVMetadataVORow":
                    continue
                name = field(node, "BusinessObjectShortName")
                if name not in ENTITIES or name in objects:
                    raise AdapterError("Unexpected or duplicate Dunning metadata entity")
                attributes = field(node, "XmlAttributeList").split(",")
                types = field(node, "XmlAttributeTypeList").split(",")
                if len(attributes) != len(types) or len(set(attributes)) != len(attributes):
                    raise AdapterError("Invalid Dunning attribute metadata")
                sequence = field(node, "NodeSequence")
                if not sequence.isdecimal() or int(sequence) < 1:
                    raise AdapterError("Dunning node sequence must be a positive integer")
                objects[name] = {"nodePath": field(node, "XmlNodePath"),
                                 "nodeSequence": sequence, "types": dict(zip(attributes, types))}
            if set(objects) != set(ENTITIES):
                raise AdapterError("Dunning metadata entity inventory mismatch")
            for entity in entities:
                name, member = entity["name"], entity["member"]
                info = objects[name]
                if info["nodePath"] != entity["nodePath"]:
                    raise AdapterError("Dunning metadata node path mismatch")
                for attribute, datatype in info["types"].items():
                    if attribute not in entity["types"] or entity["types"][attribute] != datatype:
                        raise AdapterError("Dunning attribute type mismatch")
                if contract["package"].get("nodeSequencePolicy", {}).get("mode") != "export-local":
                    if info["nodeSequence"] != str(entity["nodeSequence"]):
                        raise AdapterError("Dunning metadata node sequence mismatch")
                table = list(processing.csv_rows(archive.read(member), member))
                if not table or table[0] != entity["headers"]:
                    raise AdapterError("Dunning CSV headers differ from the task contract")
                headers[name], rows[name], seen = table[0], [], set()
                nullable = set(entity.get("nullableKeyFields", {}))
                for values in table[1:]:
                    if len(values) != len(table[0]):
                        raise AdapterError("Dunning CSV row must preserve every field and trailing blanks")
                    row = dict(zip(table[0], values))
                    key = tuple(row[field] for field in entity["keyFields"])
                    if any(not value and field not in nullable for field, value in zip(entity["keyFields"], key)):
                        raise AdapterError("Dunning row has a blank portable key")
                    if key in seen:
                        raise AdapterError("Dunning CSV contains duplicate portable keys")
                    seen.add(key)
                    rows[name].append(row)
        if boot.input_identity(path) != (path, before):
            raise AdapterError("Dunning source changed during inspection")
    return SimpleNamespace(rows=rows, headers=headers, metadata=metadata,
                           object_contracts=objects, member_names=names,
                           archive_sha256=hashlib.sha256(content).hexdigest())


def normalized_manifest(contract, package_path, environment, base_url, template_only):
    package = _read_package(package_path, contract)
    populated = [entity["member"] for entity in contract["package"]["entities"]
                 if package.rows[entity["name"]]]
    if template_only and populated:
        raise AdapterError("Template-only source contains data rows")
    fingerprint = {"taskCode": TASK_CODE, "objectShortName": TASK_CODE,
        "metadataMember": contract["package"]["metadataMember"], "entities": [
        {"name": entity["name"], "member": entity["member"],
         "nodePath": package.object_contracts[entity["name"]]["nodePath"],
         "headers": package.headers[entity["name"]],
         "types": [package.object_contracts[entity["name"]]["types"].get(field, "")
                   for field in package.headers[entity["name"]]]}
        for entity in sorted(contract["package"]["entities"], key=lambda item: item["member"])]}
    return {"environment": environment, "baseUrl": base_url,
        "taskName": contract["task"]["name"], "taskCode": TASK_CODE,
        "status": package.metadata["ProcessStatus"], "templateOnly": template_only,
        "release": package.metadata["ProcessRelease"], "processId": package.metadata["ESSRequestId"],
        "schemaFingerprint": hashlib.sha256(json.dumps(fingerprint, sort_keys=True,
            separators=(",", ":"), ensure_ascii=False).encode()).hexdigest(),
        "selectedTaskCodes": [TASK_CODE], "definedTaskCodes": [TASK_CODE],
        "members": package.member_names, "headers": {
            entity["member"]: package.headers[entity["name"]] for entity in contract["package"]["entities"]},
        "populatedMembers": populated, "unrelatedPopulatedMembers": []}


def _unsupported_preparation(contract, *args, **kwargs):
    _domain_guard(contract, "preparation")
    raise AdapterError("DUNNING_PREPARATION_NOT_IMPLEMENTED")


normalize_design = build_candidate = validate_candidate = _unsupported_preparation
determinism_check = reconcile = make_rollback = _unsupported_preparation


def _write_candidate(*args, **kwargs):
    raise AdapterError("DUNNING_PREPARATION_NOT_IMPLEMENTED")


def _write_json(path, value):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
    except OSError as error:
        raise AdapterError("Cannot create new Dunning report") from error


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("manifest", "normalize", "build", "validate", "determinism", "rollback", "reconcile"):
        item = sub.add_parser(command)
        item.add_argument("--contract", type=Path, default=TASK_ROOT / "e2e-adapter.json")
        item.add_argument("--report", type=Path)
        if command == "manifest":
            item.add_argument("--package", type=Path, required=True)
            item.add_argument("--environment", required=True)
            item.add_argument("--base-url", required=True)
            item.add_argument("--template-only", choices=("true", "false"), required=True)
        else:
            fields = {
                "normalize": ("baseline", "request", "design", "blueprint-output", "preview-output", "requirements-output"),
                "build": ("template", "baseline", "blueprint", "requirements", "output"),
                "validate": ("template", "baseline", "blueprint", "requirements", "package"),
                "determinism": ("template", "baseline", "blueprint", "requirements"),
                "rollback": ("template", "before", "current", "forward-blueprint", "blueprint-output", "requirements-output", "output"),
                "reconcile": ("baseline", "candidate", "blueprint", "requirements", "export")}[command]
            for name in fields:
                item.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "manifest":
        args.template_only = args.template_only == "true"
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        contract = _load_contract(args.contract)
        if args.command != "manifest":
            _unsupported_preparation(contract)
        result = normalized_manifest(contract, args.package, args.environment, args.base_url, args.template_only)
        if args.report:
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] == "COMPLETED" else 2
    except (AdapterError, OSError, ValueError) as error:
        result = {"schemaVersion": SCHEMA_VERSION, "status": "FAIL",
                  "errors": [{"code": "ADAPTER_ERROR", "message": str(error)}]}
        if args.report:
            try:
                _write_json(args.report, result)
            except AdapterError:
                pass
        print(json.dumps(result, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
