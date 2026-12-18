#!/usr/bin/env python3
"""Inspect a task FSM package or return its shared acquisition handoff, offline.

This helper never authenticates, exports, imports, executes commands or writes
artifacts. The routed workflow executes the returned shared-provider plan only
after its own prerequisites and approval checks.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path, PurePosixPath
import stat
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from profile_export_xlsx import _read_csv, _select_profile


TASK = "PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE"
PARENT = "PER_DOC_TYPE_SECURITY_PROFILES.csv"
CHILD = "ORA_PER_DOC_TYPE_SEC_PROF_DOC_TYPES.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
PROVIDER = "shared.setup-export.task-level-export"
MAX_PACKAGE_BYTES = 150 * 1024 * 1024
SELECTION_KEY = ("PER_DOC_TYPE_SECURITY_PROFILES.Name", "DocumentTypeName", "LegislationCode")
SELECTION_IDS = ("DocTypeSecProfDocTypeId", "DocTypeSecurityProfileId", "DocumentTypeId")
BATCH_NAME = "DocumentTypeSecurityProfileMigration"
MIGRATION_SERVICE = "oracle.apps.hcm.security.documentTypeSecurityProfileMigrationService.DocumentTypeSecurityProfileMigrationService"
PARENT_NODE = "/DocumentTypeSecurityProfileMigrationVO/DocumentTypeSecurityProfileMigrationVORow"
CHILD_NODE = PARENT_NODE + "/DocumentTypeSecurityProfileDocumentTypeMigrationVO/DocumentTypeSecurityProfileDocumentTypeMigrationVORow"


def _id_state(row: dict, field: str) -> str:
    """Describe the source cell, without treating an empty portable ID as corruption."""
    if field not in row:
        return "column_absent"
    return "present" if row[field].strip() else "not_exported"


def profile_identities(profile: dict, rows: list[dict]) -> dict:
    """Resolve local business identity, not an unverified persistent import key."""
    return {
        "parent_identity": {
            "match_fields": ["Name"], "values": {"Name": profile["Name"]},
            "match_status": "unique",
            "surrogate_id_state": _id_state(profile, "DocTypeSecurityProfileId"),
        },
        "selection_identities": [
            {
                "match_fields": list(SELECTION_KEY),
                "values": {key: row[key] for key in SELECTION_KEY},
                "match_status": "unique",
                "surrogate_id_states": {key: _id_state(row, key) for key in SELECTION_IDS},
                "source_grouping_key": row.get("GroupingKey"),
                "persistent_update_key_verified": False,
            }
            for row in rows
        ],
        "identity_scope": "exact local selection in this package; not a persistent reassociation/removal contract",
        "blank_id_policy": "preserve source blanks; do not synthesize IDs or require them for logical resolution",
    }


def resolve_selection(inspection: dict, document_type: str,
                      legislation_code: str | None = None) -> dict:
    """Select exactly one source row; omitted country never silently means global."""
    if inspection.get("status") != "profile_found":
        raise ValueError("An existing exact profile is required for a selection change")
    if not isinstance(document_type, str) or not document_type.strip():
        raise ValueError("The selected document type is required")
    matches = [row for row in inspection["selection_identities"]
               if row["values"]["DocumentTypeName"] == document_type
               and (legislation_code is None or row["values"]["LegislationCode"] == legislation_code)]
    if len(matches) != 1:
        raise ValueError("Document type and country must resolve to one exact existing selection")
    return matches[0]


def assess_operation(inspection: dict, operation: str, *, document_type: str | None = None,
                     legislation_code: str | None = None, replacement: str | None = None,
                     replacement_legislation: str | None = None,
                     changes: dict | None = None, identity_evidence: dict | None = None,
                     server_url: str | None = None) -> dict:
    """Separate ordinary field updates from key-changing selection operations.

    This is local preparation evidence only. It cannot approve a load or certify
    import behavior from the presence of a GroupingKey or a surrogate ID.
    """
    requested_operation = operation
    # Historical "replace" means changing the reference on the same selection.
    # It must never select an add/delete implementation.
    if operation == "replace-selection":
        operation = "update-selection"
    if operation not in {"update-settings", "update-selection", "delete-selection"}:
        raise ValueError("Unknown FSM operation")
    if operation == "delete-selection":
        return {"operation": operation, "status": "unsupported", "code": "FSM_DELETE_PENDING_MODEL_ER",
                "stage": "operation-validation", "failure_class": "catalog_or_metadata_mismatch",
                "message": "FSM selection deletion requires model-side handling and is pending the open enhancement request; do not generate a deletion import.",
                "mutation_submitted": False, "execution_approved": False, "import_artifact_ready": False}
    if inspection.get("status") != "profile_found" or inspection.get("purpose") != "data":
        raise ValueError("A data package containing the exact existing profile is required")
    result = {
        "operation": operation, "route": "core.data-loader FSM import",
        "requested_operation": requested_operation,
        "requires_current_data_export_binding": True,
        "execution_approved": False, "mutation_submitted": False,
        "surrogate_ids_required_for_logical_resolution": False,
    }
    if operation == "update-settings":
        if document_type is not None or legislation_code is not None or replacement is not None or replacement_legislation is not None:
            raise ValueError("A settings update cannot change selection identity")
        if not isinstance(changes, dict) or not changes or set(changes) - {"enabled", "rule"}:
            raise ValueError("Supply only the requested enabled and/or rule settings")
        if "enabled" in changes and type(changes["enabled"]) is not bool:
            raise ValueError("Enabled must be a boolean")
        if "rule" in changes and changes["rule"] not in {"Include", "Exclude"}:
            raise ValueError("Rule must be Include or Exclude")
        before = {key: inspection[key] for key in ("enabled", "rule", "view_all")}
        after = {**before, **changes}
        result.update(status="no_change" if before == after else "ready_for_package_preparation",
                      code="EXACT_NAME_SETTINGS_UPDATE", parent_identity=inspection["parent_identity"],
                      before=before, after=after, preserve_all_selections=True,
                      live_operation_verified=False)
        return result
    if changes:
        raise ValueError("A selection operation cannot also change profile settings")
    selected = resolve_selection(inspection, document_type, legislation_code)
    result["selected_source_identity"] = selected
    if operation == "update-selection":
        if not isinstance(replacement, str) or not replacement.strip():
            raise ValueError("The replacement document type is required")
        if replacement_legislation is not None and not isinstance(replacement_legislation, str):
            raise ValueError("Replacement legislation must be a string")
        source_values = selected["values"]
        # An unrequested country change is not implied by choosing another type.
        target_legislation = source_values["LegislationCode"] if replacement_legislation is None else replacement_legislation
        result["requested_replacement"] = {"DocumentTypeName": replacement,
                                            "LegislationCode": target_legislation}
        result.update(update_mode="in_place", requires_same_selection_identity=True,
                      row_additions_allowed=False, row_deletions_allowed=False,
                      preserve_all_other_selections=True, preserve_all_profile_settings=True,
                      required_selection_count=len(inspection["selection_identities"]),
                      live_operation_verified=False)
        source_key = tuple(source_values[field] for field in SELECTION_KEY)
        destination_key = (source_values[SELECTION_KEY[0]], replacement, target_legislation)
        if source_key == destination_key:
            result.update(status="no_change", code="SELECTION_ALREADY_MATCHES",
                          import_artifact_ready=False,
                          message="The selected source row already has the requested document type and country; no import is needed after current-state binding.")
            return result
        if any(tuple(row["values"][field] for field in SELECTION_KEY) == destination_key
               for row in inspection["selection_identities"]):
            raise ValueError("The requested document type and country are already selected; an in-place update cannot merge rows or remove the existing selection")
        if identity_evidence is not None:
            from fsm_selection_update import plan_update
            plan, _ = plan_update(Path(inspection["package"]), identity_evidence,
                environment=inspection["environment"], server_url=server_url,
                profile_name=inspection["profile"], document_type=document_type,
                legislation_code=legislation_code, new_document_type=replacement,
                new_legislation_code=target_legislation)
            result.update(plan, status="ready_for_package_preparation", import_artifact_ready=False,
                          code="EXISTING_PK_FSM_UPDATE")
            result["selected_source_identity"] = {**selected, "persistent_update_key_verified": True,
                                                  "selection_pk": plan["selection_pk"]}
            return result
        result.update(code="EXISTING_PK_REQUIRED",
                      message="Fetch the existing record with the declared Core GET workflow and supply its selection/parent PKs. The FSM update uses those PKs to change the same row; export ID blanks alone are insufficient.")
    result.update(status="blocked", failure_class="catalog_or_metadata_mismatch",
                  stage="fsm_operation_contract", import_artifact_ready=False)
    return result


def acquisition_plan(purpose: str) -> dict:
    if purpose not in {"data", "template"}:
        raise ValueError("Purpose must be data or template")
    return {
        "status": "needs_acquisition", "purpose": purpose, "provider": PROVIDER,
        "task_code": TASK, "approval_required": True,
        "adapter": "shared/setup-export/task-level-export/scripts/export_setup_task_csv.py",
        "arguments": ["--task-code", TASK, "--offering-name", "HCM Security",
                      "--functional-area-name", "HCM Security Profile",
                      "--data" if purpose == "data" else "--template-only"],
        "destination": "active project exports directory",
        "next_action": "Run the declared shared acquisition workflow after target, authentication, catalog, workspace and immediate export approval checks; inspect the downloaded FileContent package next.",
    }


def _metadata_text(root: ET.Element, name: str) -> str:
    values = [node.text.strip() for node in root.iter()
              if node.tag.rsplit("}", 1)[-1] == name and node.text and node.text.strip()]
    if len(set(values)) != 1:
        raise ValueError(f"Missing or ambiguous FSM metadata {name}")
    return values[0]


def _validate_native_mapping(metadata: ET.Element, archive: ZipFile) -> None:
    for field, expected in (("ObjectType", "TASK"), ("CreatedByFlow", "TASK_CSV_SERVICE"),
                            ("ProcessType", "EXPORT")):
        if _metadata_text(metadata, field) != expected:
            raise ValueError(f"Unexpected FSM metadata {field}")
    mappings = [node for node in metadata.iter()
                if node.tag.rsplit("}", 1)[-1] == "MigrationProcessBusinessObjectCSVMetadataVORow"]
    if len(mappings) != 2:
        raise ValueError("Expected exactly two task-specific FSM business-object mappings")
    by_name = {_metadata_text(node, "BusinessObjectShortName"): node for node in mappings}
    if set(by_name) != {PARENT[:-4], CHILD[:-4]}:
        raise ValueError("FSM metadata business-object mappings do not match the task CSV members")
    for member, sequence, path in ((PARENT, "1", PARENT_NODE), (CHILD, "2", CHILD_NODE)):
        node = by_name[member[:-4]]
        for field, expected in (("BatchName", BATCH_NAME), ("NodeSequence", sequence), ("XmlNodePath", path)):
            if _metadata_text(node, field) != expected:
                raise ValueError(f"Unexpected {member} metadata {field}")
        attributes = _metadata_text(node, "XmlAttributeList").split(",")
        types = _metadata_text(node, "XmlAttributeTypeList").split(",")
        if len(set(attributes)) != len(attributes) or len(types) != len(attributes) or any(t != "string" for t in types) or any("." in a for a in attributes):
            raise ValueError(f"Invalid {member} FSM attribute/type mapping")
        # _read_csv has already checked size, UTF-8, duplicate headers and row shape.
        headers = next(csv.reader(io.StringIO(archive.read(member).decode("utf-8-sig"))))
        expected_headers = set(attributes) | ({SELECTION_KEY[0]} if member == CHILD else set())
        if set(headers) != expected_headers or not {"ViewInstanceName", "GroupingKey"}.issubset(attributes):
            raise ValueError(f"{member} headers do not match its FSM XML attribute mapping")
    batches = [node for node in metadata.iter()
               if node.tag.rsplit("}", 1)[-1] == "MigrationProcessBatchCSVMetadataVORow"]
    if len(batches) != 1 or _metadata_text(batches[0], "BatchName") != BATCH_NAME or _metadata_text(batches[0], "ServiceName") != MIGRATION_SERVICE:
        raise ValueError("FSM package does not use the task-specific migration service")


def _country_label(row: dict, labels: dict) -> str | None:
    code = row["LegislationCode"]
    supplied = row.get("TerritoryShortName", "").strip()
    global_labels = {"all countries", "global"}
    supplied_is_global = " ".join(supplied.split()).casefold() in global_labels
    if not code:
        if supplied and not supplied_is_global:
            raise ValueError("Global document-type selection has a country-specific label")
        return "All Countries"
    if supplied_is_global:
        raise ValueError("Country-specific document-type selection cannot be labelled global")
    reviewed = labels.get(code)
    if reviewed and " ".join(reviewed.split()).casefold() in global_labels:
        raise ValueError("Reviewed country label cannot make a country-specific selection global")
    if reviewed and supplied and supplied != reviewed:
        raise ValueError("Country code conflicts with its reviewed country label")
    return reviewed or supplied or None


def inspect_package(path: Path | None, environment: str, purpose: str,
                    profile_name: str | None = None, country_labels: dict | None = None,
                    *, _package_bytes: bytes | None = None) -> dict:
    if not environment.strip():
        raise ValueError("The configured environment is required")
    if purpose not in {"data", "template"}:
        raise ValueError("Purpose must be data or template")
    if profile_name and purpose != "data":
        raise ValueError("A profile read requires a data package, not a template")
    if path is not None and path.is_symlink():
        raise ValueError("FSM source must be a regular, non-symlink package")
    if country_labels is not None and (not isinstance(country_labels, dict) or any(
            not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
            for k, v in country_labels.items())):
        raise ValueError("Country labels must be a JSON object of nonblank code/name strings")
    if path is None or not path.exists():
        return acquisition_plan(purpose)
    if not path.is_file():
        raise ValueError("FSM source must be a regular, non-symlink package")
    with ZipFile(io.BytesIO(_package_bytes) if _package_bytes is not None else path) as archive:
        members = archive.infolist()
        names = [entry.filename for entry in members]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate FSM package member")
        if sum(entry.file_size for entry in members) > MAX_PACKAGE_BYTES:
            raise ValueError("FSM package exceeds the uncompressed size limit")
        for name in names:
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts or "\\" in name:
                raise ValueError("Unsafe FSM member path")
        if any(stat.S_ISLNK(entry.external_attr >> 16) for entry in members):
            raise ValueError("FSM package cannot contain symbolic-link members")
        if not {PARENT, CHILD, METADATA}.issubset(names):
            raise ValueError("FSM package is missing required metadata or CSV members")
        if archive.getinfo(METADATA).file_size > 1024 * 1024:
            raise ValueError("FSM metadata exceeds the size limit")
        xml = archive.read(METADATA)
        if b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():
            raise ValueError("FSM metadata cannot contain XML entity declarations")
        metadata = ET.fromstring(xml)
        if _metadata_text(metadata, "ObjectShortName") != TASK:
            raise ValueError("FSM package belongs to a different task")
        if _metadata_text(metadata, "ProcessEnv") != environment:
            raise ValueError("FSM package belongs to a different environment")
        if _metadata_text(metadata, "ProcessStatus").upper() != "COMPLETED":
            raise ValueError("FSM source export is not completed")
        if archive.testzip() is not None:
            raise ValueError("FSM archive contains damaged members")
        parents = _read_csv(archive, PARENT, {"Name", "EnabledFlag", "IncludeExcludeFlag", "ViewAllFlag"})
        children = _read_csv(archive, CHILD, {"PER_DOC_TYPE_SECURITY_PROFILES.Name", "DocumentTypeName", "LegislationCode"})
        _validate_native_mapping(metadata, archive)
        parent_names = {row["Name"] for row in parents}
        if any(row["EnabledFlag"] not in {"Y", "N"} or row["ViewAllFlag"] not in {"Y", "N"}
               or row["IncludeExcludeFlag"] not in {"I", "E"} for row in parents):
            raise ValueError("FSM parent flags are invalid")
        if any(row["PER_DOC_TYPE_SECURITY_PROFILES.Name"] not in parent_names for row in children):
            raise ValueError("FSM child row references a missing profile")
        result = {
            "status": "package_valid", "purpose": purpose, "task_code": TASK,
            "environment": environment, "package": str(path),
            "source_process_date": _metadata_text(metadata, "ProcessDate"),
            "profile_count": len(parents), "selection_count": len(children),
            "current_read_verified": False,
            "freshness": "The workflow must also bind this package to the completed shared export and its requested data/template mode; package metadata alone is not proof of a current read.",
        }
        if purpose == "template" and (parents or children):
            raise ValueError("Template source unexpectedly contains setup rows")
        if profile_name:
            matches = [row for row in parents if row["Name"].casefold() == profile_name.casefold()]
            if not matches:
                result.update(status="not_found_in_package", profile=profile_name, rows=[])
                return result
            profile, rows = _select_profile(archive, profile_name)
            labels = {"US": "United States", **(country_labels or {})}
            rendered = []
            for row in rows:
                country = _country_label(row, labels)
                rendered.append({"document_type": row["DocumentTypeName"], "country": country})
            result.update(status="profile_found", profile=profile["Name"],
                          enabled=profile["EnabledFlag"] == "Y",
                          rule="Include" if profile["IncludeExcludeFlag"] == "I" else "Exclude",
                          view_all=profile["ViewAllFlag"] == "Y", rows=rendered,
                          country_labels_complete=all(r["country"] for r in rendered))
            result.update(profile_identities(profile, rows))
        return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--purpose", choices=("data", "template"), required=True)
    parser.add_argument("--package", type=Path)
    parser.add_argument("--profile-name")
    parser.add_argument("--country-labels-file", type=Path,
                        help="Reviewed local JSON code-to-country-name reference; no live lookup.")
    parser.add_argument("--operation", choices=("update-settings", "update-selection", "replace-selection", "delete-selection"),
                        help="Assess offline. update-selection assesses an in-place change of an existing row; replace-selection is a compatibility alias. Never generate IDs, submit or approve a load.")
    parser.add_argument("--document-type", help="Exact existing selection name.")
    parser.add_argument("--legislation-code", help="Exact selection code; pass an empty string for global scope.")
    parser.add_argument("--replacement-document-type")
    parser.add_argument("--replacement-legislation-code")
    parser.add_argument("--enabled", choices=("Y", "N"))
    parser.add_argument("--rule", choices=("Include", "Exclude"))
    parser.add_argument("--identity-evidence", type=Path,
                        help="Fresh project-local Core GET evidence supplying existing selection/parent PKs.")
    args = parser.parse_args(argv)
    stage = "workspace-validation"
    try:
        project = args.project_root.resolve()
        if not (project / "state/project-state.json").is_file():
            raise ValueError("Active initialized project is missing; use the routed project initializer before package acquisition")
        state = json.loads((project / "state/project-state.json").read_text())
        if not isinstance(state, dict) or state.get("project_id") != project.name:
            raise ValueError("Active project identity does not match its initialized state")
        if args.package and not args.package.resolve().is_relative_to(project / "exports"):
            raise ValueError("Store the FSM source under the active project's exports directory")
        if args.operation == "delete-selection":
            print(json.dumps(assess_operation({}, "delete-selection")))
            return 4
        identity_evidence = None
        if args.identity_evidence:
            if args.identity_evidence.is_symlink() or not args.identity_evidence.resolve().is_relative_to(project / "exports"):
                raise ValueError("GET evidence must be a nonsymlink file under the active project's exports")
            identity_evidence = json.loads(args.identity_evidence.read_text())
        labels = None
        if args.country_labels_file:
            if args.country_labels_file.is_symlink():
                raise ValueError("Country reference cannot be a symlink")
            labels = json.loads(args.country_labels_file.read_text())
        stage = "package-validation"
        result = inspect_package(args.package, args.environment, args.purpose, args.profile_name, labels)
        if args.operation and result["status"] != "needs_acquisition":
            stage = "operation-validation"
            changes = {}
            if args.enabled is not None:
                changes["enabled"] = args.enabled == "Y"
            if args.rule is not None:
                changes["rule"] = args.rule
            result["operation_assessment"] = assess_operation(
                result, args.operation, document_type=args.document_type,
                legislation_code=args.legislation_code, replacement=args.replacement_document_type,
                replacement_legislation=args.replacement_legislation_code, changes=changes,
                identity_evidence=identity_evidence, server_url=state.get("runbook_control", {}).get("server_url"))
        elif not args.operation and any(value is not None for value in (
                args.document_type, args.legislation_code, args.replacement_document_type,
                args.replacement_legislation_code, args.enabled, args.rule, args.identity_evidence)):
            stage = "operation-validation"
            raise ValueError("Change arguments require an explicit --operation")
        print(json.dumps(result, ensure_ascii=False))
        if result.get("operation_assessment", {}).get("status") == "blocked":
            return 4
        return 3 if result["status"] == "needs_acquisition" else 0
    except (ValueError, OSError, BadZipFile, ET.ParseError) as exc:
        print(json.dumps({"status": "blocked", "stage": stage,
                          "failure_class": "catalog_or_metadata_mismatch" if stage == "package-validation" else "input_validation",
                          "message": str(exc), "submitted": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
