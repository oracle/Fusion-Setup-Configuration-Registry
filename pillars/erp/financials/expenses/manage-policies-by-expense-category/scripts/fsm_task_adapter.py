#!/usr/bin/env python3
"""Policies by Expense Category offline protocol and metadata extensions."""

from __future__ import annotations

from importlib.machinery import SourceFileLoader
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from artifact_publication import publish_files as _publish_artifact_files, publish_json as _publish_artifact_json

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree



task_dir = Path(__file__).resolve().parents[1]
provider = task_dir.parent / 'scripts/fsm_package_contract.py'
if not provider.is_file() or provider.resolve() != provider:
    raise ImportError('The contained Expenses FSM runtime is required.')
SourceFileLoader(__name__, str(provider)).exec_module(sys.modules[__name__])


def _write_json(path: Path, value: Any) -> None:
    _publish_artifact_json(path, value, sort_keys=True, ensure_ascii=False)


def _validate_report_output(args: argparse.Namespace) -> None:
    """A diagnostic must never replace an input or another command output."""
    report = args.report
    if report is None:
        return
    protected = [value.resolve() for name, value in vars(args).items()
                 if name != "report" and isinstance(value, Path)]
    if report.resolve() in protected:
        raise AdapterError("Report path overlaps an input or another output.")
    if report.exists() or report.is_symlink():
        raise AdapterError("Report destination must be new and must not be a symlink.")


def _write_report(path: Path, value: Any) -> None:
    _publish_artifact_json(path, value, sort_keys=True, ensure_ascii=False)


def _sequence_checked_objects(root, contract, object_contracts):
    """Scope collisions to this task's source-registered transform objects.

    The package also carries one metadata-only definition owned by a different
    task. Preserve and validate it, but do not invent a second transform object.
    """
    profile = _read_json(Path(__file__).resolve().parents[1]/'references/policy-package-metadata.json')
    registered = profile.get('taskBusinessObjects', [])
    aliases = profile.get('metadataOnlyAliases', {})
    names = {entity['name'] for entity in contract['package']['entities']}
    if (not isinstance(registered, list) or len(set(registered)) != len(registered)
            or not isinstance(aliases, dict) or set(registered) & set(aliases)
            or set(registered) | set(aliases) != names
            or profile.get('xmlFileByEntity') != _node_sequence_policy(contract)):
        raise AdapterError('Reviewed task transform-object/alias registration required.')
    selected = [_metadata_fields(node).get('BusinessObjectShortName', '').strip() for node in root.iter()
                if node.tag.rsplit('}', 1)[-1] == 'MigrationProcessMigrationObjectCSVMetadataVORow']
    if len(selected) != len(set(selected)) or set(selected) != set(registered):
        raise AdapterError('Task migration-object registrations differ from the reviewed source.')
    for alias, canonical in aliases.items():
        if (canonical not in registered
                or profile['xmlFileByEntity'][alias] != profile['xmlFileByEntity'][canonical]
                or object_contracts.get(alias) != object_contracts.get(canonical)):
            raise AdapterError('Metadata-only alias differs from its reviewed XML node: '+alias)
    return set(registered)


def _read_package(path: Path, contract: dict[str, Any]) -> PackageData:
    return read_package(path, contract, _sequence_checked_objects)


def _requirements(
    contract: dict[str, Any], blueprint: dict[str, Any]
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    number = 1
    entities = _entity_map(contract) if contract.get("package") else {}
    for operation in blueprint["operations"]:
        entity = entities.get(operation["entity"], {})
        target_key_text = json.dumps(
            operation["targetKey"],
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        base = {
            "operationId": operation["id"],
            "entity": operation["entity"],
            "targetKey": operation["targetKey"],
        }
        result.append(
            {
                "id": f"REQ-{number:03d}",
                "kind": "target",
                "requirement": (
                    f"{operation['action']} exactly one {operation['entity']} record "
                    f"identified by {target_key_text}"
                ),
                **base,
            }
        )
        number += 1
        for field in sorted(operation["values"]):
            value = str(operation["values"][field])
            non_persisted = entity.get("nonPersistedFields", {}).get(field)
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": (
                        "candidate_context"
                        if operation["action"] == "create" and non_persisted
                        else "value"
                    ),
                    "requirement": (
                        f"Serialize {operation['entity']}.{field}={value} as derived create context; "
                        "the fresh export may leave it blank"
                        if operation["action"] == "create" and non_persisted
                        else f"Persist {operation['entity']}.{field}={value}"
                    ),
                    "field": field,
                    "requestedValue": value,
                    **base,
                }
            )
            number += 1
        # A create has no pre-existing target row whose values can be preserved.
        # Unspecified fields are governed by the explicit create values and the
        # package schema; only updates need a target-level preservation check.
        if (
            operation["action"] == "update"
            and operation.get("preserveOtherValues", True)
        ):
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": "preserve_target",
                    "requirement": "Preserve every other non-audit value on the target record",
                    **base,
                }
            )
            number += 1
        if operation.get("preserveUnspecifiedRows", True):
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": "preserve_rows",
                    "requirement": "Preserve every unspecified record and non-audit value",
                    **base,
                }
            )
            number += 1
    return result


def _protocol_manifest(
    contract: dict[str, Any],
    package_path: Path,
    environment: str,
    base_url: str,
    template_only: bool,
) -> dict[str, Any]:
    package = _read_package(package_path, contract)
    populated = [
        entity["member"]
        for entity in contract["package"]["entities"]
        if package.rows[entity["name"]]
    ]
    return {
        "environment": environment,
        "baseUrl": base_url,
        "taskName": contract["task"]["name"],
        "taskCode": contract["task"]["code"],
        "status": package.metadata["ProcessStatus"],
        "templateOnly": template_only,
        "release": package.metadata["ProcessRelease"],
        "processId": package.metadata["ESSRequestId"],
        "schemaFingerprint": _schema_fingerprint(contract, package),
        "selectedTaskCodes": [contract["task"]["code"]],
        "definedTaskCodes": [contract["task"]["code"]],
        "members": package.member_names,
        "headers": {
            entity["member"]: package.headers[entity["name"]]
            for entity in contract["package"]["entities"]
        },
        "populatedMembers": populated,
        "unrelatedPopulatedMembers": [],
    }


def normalized_manifest(contract, path, environment, base_url, template_only):
    return _policy_call('manifest', contract, path, environment, base_url, template_only)


def _policy_call(name, contract, *args):
    import policy_adapter
    try:
        return getattr(policy_adapter, name)(globals(), contract, *args)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise AdapterError(str(exc), issues=getattr(exc, 'issues', None)) from exc


def normalize_design(contract, baseline, request, design):
    return _policy_call('normalize', contract, baseline, request, design)


def build_candidate(contract, template, baseline, blueprint, requirements, output):
    return _policy_call('build', contract, template, baseline, blueprint, requirements, output)


def validate_candidate(contract, template, baseline, blueprint, requirements, candidate):
    return _policy_call('validate', contract, template, baseline, blueprint, requirements, candidate)


def determinism_check(contract, template, baseline, blueprint, requirements):
    return _policy_call('determinism', contract, template, baseline, blueprint, requirements)


def reconcile(contract, baseline, candidate, blueprint, requirements, export, historical_proof=None):
    return _policy_call('reconcile', contract, baseline, candidate, blueprint, requirements, export, historical_proof)


def make_rollback(contract, *args):
    return _policy_call('rollback', contract, *args)


def _bool_arg(value: str) -> bool:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise argparse.ArgumentTypeError("Expected true or false.")


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--contract", type=Path, default=_default_contract_path())
    parser.add_argument("--report", type=Path)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    manifest = sub.add_parser("manifest", help="Normalize one exact-task source ZIP.")
    _add_common(manifest)
    manifest.add_argument("--package", type=Path, required=True)
    manifest.add_argument("--environment", required=True)
    manifest.add_argument("--base-url", required=True)
    manifest.add_argument("--template-only", type=_bool_arg, required=True)

    normalize = sub.add_parser("normalize", help="Validate a Codex-normalized business design.")
    _add_common(normalize)
    normalize.add_argument("--baseline", type=Path, required=True)
    normalize.add_argument("--request", type=Path, required=True)
    normalize.add_argument("--design", type=Path, required=True)
    normalize.add_argument("--blueprint-output", type=Path, required=True)
    normalize.add_argument("--preview-output", type=Path, required=True)
    normalize.add_argument("--requirements-output", type=Path, required=True)

    for name in ("build", "validate", "determinism"):
        command = sub.add_parser(name)
        _add_common(command)
        command.add_argument("--template", type=Path, required=True)
        command.add_argument("--baseline", type=Path, required=True)
        command.add_argument("--blueprint", type=Path, required=True)
        command.add_argument("--requirements", type=Path, required=True)
        if name == "build":
            command.add_argument("--output", type=Path, required=True)
        elif name == "validate":
            command.add_argument("--package", type=Path, required=True)

    rollback = sub.add_parser("rollback", help="Build a narrow rollback for a validated update.")
    _add_common(rollback)
    rollback.add_argument("--template", type=Path, required=True)
    rollback.add_argument("--before", type=Path, required=True)
    rollback.add_argument("--current", type=Path, required=True)
    rollback.add_argument("--forward-blueprint", type=Path, required=True)
    rollback.add_argument("--blueprint-output", type=Path, required=True)
    rollback.add_argument("--requirements-output", type=Path, required=True)
    rollback.add_argument("--output", type=Path, required=True)

    reconcile_parser = sub.add_parser("reconcile")
    _add_common(reconcile_parser)
    reconcile_parser.add_argument("--baseline", type=Path, required=True)
    reconcile_parser.add_argument("--candidate", type=Path, required=True)
    reconcile_parser.add_argument("--blueprint", type=Path, required=True)
    reconcile_parser.add_argument("--requirements", type=Path, required=True)
    reconcile_parser.add_argument("--export", type=Path, required=True)
    reconcile_parser.add_argument("--historical-proof", type=Path,
                                  help="Read-only original validated-preparation proof; never usable for candidate generation or import.")
    return parser.parse_args(argv)


def _command_succeeded(command: str, result: dict[str, Any]) -> bool:
    if command == "manifest":
        return result.get("status") == "COMPLETED"
    return result.get("status", "PASS") == "PASS"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report_ready = False
    try:
        _validate_report_output(args)
        report_ready = args.report is not None
        contract = _load_contract(args.contract)
        if args.command == "manifest":
            result = normalized_manifest(
                contract,
                args.package,
                args.environment,
                args.base_url,
                args.template_only,
            )
        elif args.command == "normalize":
            blueprint, preview, requirements = normalize_design(
                contract, args.baseline, args.request, args.design
            )
            _write_json(args.blueprint_output, blueprint)
            _write_json(args.preview_output, preview)
            _write_json(args.requirements_output, requirements)
            result = preview
        elif args.command == "build":
            result = build_candidate(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
                args.output,
            )
        elif args.command == "validate":
            result = validate_candidate(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
                args.package,
            )
        elif args.command == "determinism":
            result = determinism_check(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
            )
        elif args.command == "rollback":
            result = make_rollback(
                contract,
                args.template,
                args.before,
                args.current,
                args.forward_blueprint,
                args.blueprint_output,
                args.requirements_output,
                args.output,
            )
        elif args.command == "reconcile":
            result = reconcile(
                contract,
                args.baseline,
                args.candidate,
                args.blueprint,
                args.requirements,
                args.export,
                args.historical_proof,
            )
        else:
            raise AdapterError(f"Unknown command {args.command!r}.")
        if args.report:
            report_ready = False
            _write_report(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except (AdapterError, OSError) as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if getattr(exc, "issues", None):
            failure['issues'] = exc.issues
        if report_ready:
            try:
                _write_report(args.report, failure)
            except OSError:
                failure["errors"].append({"code": "REPORT_PERSISTENCE_ERROR",
                                          "message": "Report was not published; no existing destination was replaced."})
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
