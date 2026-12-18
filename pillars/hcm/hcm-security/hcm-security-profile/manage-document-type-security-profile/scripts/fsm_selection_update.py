#!/usr/bin/env python3
"""Prepare a PK-backed, same-row FSM selection update offline. Never submit it."""
from __future__ import annotations

import argparse
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

from fsm_package import CHILD, METADATA, PARENT, TASK, inspect_package
from profile_export_xlsx import _select_profile

MAX_EVIDENCE_AGE_SECONDS = 1800


def identifier(value, label):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not re.fullmatch(r"[0-9]+", str(value)) or int(value) <= 0:
        raise ValueError(f"Missing or invalid {label}; capture the existing primary key with GET")
    return str(value)


def _scope(value):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Legislation code must be a string or null")
    return value


def _odata_text(value):
    """Double apostrophes for an OData string literal without changing other text."""
    return "''".join(value.split("'"))


def validate_evidence(evidence, *, environment, server_url, package_sha256, now=None):
    if not isinstance(evidence, dict) or evidence.get("schema_version") != 1 or evidence.get("task_code") != TASK:
        raise ValueError("Wrong GET evidence schema/task")
    if not isinstance(server_url, str) or not server_url.startswith("https://") or not isinstance(evidence.get("server_url"), str):
        raise ValueError("GET evidence requires the configured HTTPS target")
    if evidence.get("environment") != environment or evidence["server_url"].rstrip("/") != server_url.rstrip("/"):
        raise ValueError("GET evidence belongs to a different target")
    if evidence.get("provider") != "core.fusion-api.rest-api-client" or evidence.get("complete") is not True:
        raise ValueError("Complete Core GET evidence is required")
    if evidence.get("source_package_sha256") != package_sha256:
        raise ValueError("GET evidence is bound to a different FSM source package")
    try:
        observed = datetime.fromisoformat("+00:00".join(evidence["observed_at"].split("Z")))
        if observed.tzinfo is None:
            raise ValueError("missing timezone")
        age = ((now or datetime.now(timezone.utc)) - observed).total_seconds()
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("GET evidence requires an observation timestamp with timezone") from exc
    if age < -60 or age > MAX_EVIDENCE_AGE_SECONDS:
        raise ValueError("GET evidence is stale or future-dated; capture it again")
    requests = evidence.get("requests")
    if not isinstance(requests, list) or not requests or any(
        not isinstance(r, dict) or r.get("method") != "GET" or not isinstance(r.get("endpoint"), str)
        or not isinstance(r.get("response_sha256"), str)
        or not re.fullmatch(r"[0-9a-f]{64}", r["response_sha256"]) for r in requests
    ):
        raise ValueError("GET evidence lacks request/response provenance")
    return evidence


def _serialize(original, headers, rows):
    text = original.decode("utf-8-sig")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\r\n" if "\r\n" in text else "\n")
    writer.writeheader()
    writer.writerows(rows)
    return (b"\xef\xbb\xbf" if original.startswith(b"\xef\xbb\xbf") else b"") + stream.getvalue().encode("utf-8")


def plan_update(package, evidence, *, environment, server_url, profile_name,
                document_type, legislation_code=None, new_document_type,
                new_legislation_code=None, now=None, _source_bytes=None):
    """Return a scoped native package plan and replacement members, without writes.

    The task-owner contract supplies the REST-to-FSM PK aliases. GroupingKey
    remains the source correlation; the existing selection PK locates the row.
    """
    package = Path(package)
    if not isinstance(new_document_type, str) or not new_document_type.strip():
        raise ValueError("The requested document type is required")
    if package.is_symlink() or not package.is_file():
        raise ValueError("FSM source must be a regular nonsymlink file")
    snapshot = package.read_bytes() if _source_bytes is None else _source_bytes
    inspection = inspect_package(package, environment, "data", profile_name, _package_bytes=snapshot)
    if inspection["status"] != "profile_found":
        raise ValueError("The FSM source must contain one exact existing profile")
    source_hash = hashlib.sha256(snapshot).hexdigest()
    validate_evidence(evidence, environment=environment, server_url=server_url,
                      package_sha256=source_hash, now=now)
    parent = evidence.get("profile", {})
    if not isinstance(parent, dict):
        raise ValueError("GET evidence requires the exact existing profile")
    parent_id = identifier(parent.get("id"), "profile PK")
    if parent.get("name") != profile_name or any(parent.get(k) != inspection[k] for k in ("enabled", "rule", "view_all")):
        raise ValueError("GET profile settings differ from the FSM source; acquire a matching baseline")
    if parent.get("view_all") is not False:
        raise ValueError("Predefined/View All profiles cannot be changed")
    parent_resource = "/hcmRestApi/resources/11.13.18.05/hrDocumentTypeSecurityProfiles"
    type_resource = "/hcmRestApi/resources/11.13.18.05/hrDocumentTypesLOV"
    required_endpoints = {parent_resource, parent_resource + "/" + parent_id,
                          parent_resource + "/" + parent_id + "/child/documentTypes", type_resource}
    if {r["endpoint"] for r in evidence["requests"]} != required_endpoints:
        raise ValueError("GET provenance does not cover the exact profile, complete children and document-type lookup")
    expected_queries = {parent_resource: "Name='" + _odata_text(profile_name) + "'",
                        type_resource: "DocumentType='" + _odata_text(new_document_type) + "'"}
    if any(not isinstance(r.get("query"), dict) or
           (r["endpoint"] in expected_queries and r["query"].get("q") != expected_queries[r["endpoint"]])
           for r in evidence["requests"]):
        raise ValueError("GET provenance selectors differ from this update")
    for field in ("enabled", "view_all"):
        if type(parent.get(field)) is not bool:
            raise ValueError("GET profile flags must be booleans")
    rows = evidence.get("selections")
    if not isinstance(rows, list):
        raise ValueError("Complete existing selections are required")
    by_key, by_id = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("GET selections must be objects")
        sid = identifier(row.get("id"), "selection PK")
        if identifier(row.get("parent_id"), "selection parent PK") != parent_id:
            raise ValueError("Selection belongs to another profile")
        identifier(row.get("document_type_id"), "current document type ID")
        key = (row.get("document_type"), _scope(row.get("legislation_code")))
        if not isinstance(key[0], str) or not key[0].strip() or key in by_key or sid in by_id:
            raise ValueError("Duplicate or invalid GET selection identity")
        by_key[key], by_id[sid] = row, row
    source_keys = {(r["values"]["DocumentTypeName"], r["values"]["LegislationCode"])
                   for r in inspection["selection_identities"]}
    if source_keys != set(by_key):
        raise ValueError("GET selections differ from the FSM source; preserve a complete matching baseline")
    source_matches = [(key, row) for key, row in by_key.items() if key[0] == document_type
                      and (legislation_code is None or key[1] == legislation_code)]
    if len(source_matches) != 1:
        raise ValueError("Existing document type/country must resolve to one selection")
    source_key, selected = source_matches[0]
    new_scope = source_key[1] if new_legislation_code is None else new_legislation_code
    if new_scope != source_key[1]:
        raise ValueError("This updater preserves the existing country; changing country requires a separate explicit contract")
    types = evidence.get("document_types")
    if not isinstance(types, list) or any(not isinstance(r, dict) for r in types):
        raise ValueError("Complete destination document-type GET evidence is required")
    destinations = [r for r in types if r.get("name") == new_document_type
                    and _scope(r.get("legislation_code")) == new_scope]
    if len(destinations) != 1:
        raise ValueError("Destination document type/country must resolve exactly once with GET")
    destination = destinations[0]
    destination_id = identifier(destination.get("id"), "destination document type ID")
    destination_key = (new_document_type, new_scope)
    if destination_key in by_key and by_key[destination_key] is not selected:
        raise ValueError("Destination is already selected; do not merge, add or delete rows")
    if source_key == destination_key:
        if destination_id != identifier(selected["document_type_id"], "current document type ID"):
            raise ValueError("GET document references disagree")
        return {"status": "no_change", "mutation_submitted": False, "import_artifact_ready": False}, {}
    expected = deepcopy(evidence)
    expected.pop("requests", None)
    expected.pop("document_types", None)
    wanted_id = identifier(selected["id"], "selection PK")
    for row in expected["selections"]:
        if identifier(row["id"], "selection PK") == wanted_id:
            row.update(document_type=new_document_type, document_type_id=destination_id)
    with ZipFile(io.BytesIO(snapshot)) as archive:
        profile, children = _select_profile(archive, profile_name)
        parent_headers = next(csv.reader(io.StringIO(archive.read(PARENT).decode("utf-8-sig"))))
        child_headers = next(csv.reader(io.StringIO(archive.read(CHILD).decode("utf-8-sig"))))
        if "DocTypeSecurityProfileId" not in parent_headers or not {"DocTypeSecProfDocTypeId", "DocTypeSecurityProfileId", "DocumentTypeId"}.issubset(child_headers):
            raise ValueError("The native FSM schema lacks the PK update columns")
        if any(n.lower().endswith(".csv") and n not in {PARENT, CHILD} for n in archive.namelist()):
            raise ValueError("Unexpected FSM CSV member; do not import unrelated data")
        if profile["DocTypeSecurityProfileId"] and profile["DocTypeSecurityProfileId"] != parent_id:
            raise ValueError("Exported parent PK conflicts with GET")
        profile["DocTypeSecurityProfileId"] = parent_id
        changed = []
        for child in children:
            key = (child["DocumentTypeName"], child["LegislationCode"])
            current = by_key[key]
            pk_values = {"DocTypeSecProfDocTypeId": identifier(current["id"], "selection PK"),
                         "DocTypeSecurityProfileId": parent_id,
                         "DocumentTypeId": identifier(current["document_type_id"], "current document type ID")}
            for field, value in pk_values.items():
                if child[field] and child[field] != value:
                    raise ValueError(f"Exported {field} conflicts with GET")
            child.update(pk_values)
            if key == source_key:
                child["DocumentTypeName"], child["DocumentTypeId"] = new_document_type, destination_id
                changed.append(child["DocTypeSecProfDocTypeId"])
        if changed != [wanted_id]:
            raise ValueError("The package must update exactly the selected existing PK")
        replacements = {PARENT: _serialize(archive.read(PARENT), parent_headers, [profile]),
                        CHILD: _serialize(archive.read(CHILD), child_headers, children)}
    report = {"status": "ready_for_core_fsm_preview", "task_code": TASK, "environment": environment,
              "profile": profile_name, "route": "core.data-loader FSM import", "operation": "update-selection",
              "update_mode": "in_place", "selection_pk": wanted_id, "parent_pk": parent_id,
              "before_document_type_id": identifier(selected["document_type_id"], "current document type ID"),
              "after_document_type_id": destination_id, "source_sha256": source_hash,
              "identity_evidence_sha256": hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
              "selection_count": len(children), "row_additions": 0, "row_deletions": 0,
              "grouping_keys_preserved": True, "parent_settings_preserved": True,
              "sibling_business_values_preserved": True, "expected_after": expected,
              "mutation_submitted": False, "execution_approved": False, "live_operation_verified": False}
    return report, replacements


def prepare_update(package, evidence, *, output_zip=None, dry_run=False, **kwargs):
    package = Path(package)
    if package.is_symlink() or not package.is_file():
        raise ValueError("FSM source must be a regular nonsymlink file")
    snapshot = package.read_bytes()
    report, replacements = plan_update(package, evidence, _source_bytes=snapshot, **kwargs)
    if package.read_bytes() != snapshot:
        raise ValueError("FSM source changed during planning; capture new evidence")
    if report["status"] == "no_change" or dry_run:
        return {**report, "dry_run": dry_run}
    if output_zip is None:
        raise ValueError("An output ZIP path is required")
    target = Path(output_zip)
    if target.exists() or target.is_symlink():
        raise ValueError("Output already exists; never overwrite an import artifact")
    target.parent.mkdir(parents=True, exist_ok=True)
    output = target.open("xb")
    owned_inode = target.stat().st_ino
    try:
        with output, ZipFile(output, "w") as dest, ZipFile(io.BytesIO(snapshot)) as source:
            for member in source.infolist():
                dest.writestr(member, replacements.get(member.filename, source.read(member)))
        with ZipFile(target) as result, ZipFile(io.BytesIO(snapshot)) as source:
            if result.testzip() is not None or result.read(METADATA) != source.read(METADATA):
                raise ValueError("Prepared FSM metadata/integrity verification failed")
            if any(result.read(name) != data for name, data in replacements.items()):
                raise ValueError("Prepared FSM rows differ from the validated PK plan")
        if package.read_bytes() != snapshot:
            raise ValueError("FSM source changed during preparation; output discarded")
    except Exception:
        if target.is_file() and target.stat().st_ino == owned_inode:
            target.unlink()
        raise
    return {**report, "package": str(target), "package_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "import_artifact_ready": True}


def verify_update(expected_after, current, *, now=None):
    """Compare a fresh GET with the frozen plan, including persistent row identity."""
    validate_evidence(current, environment=expected_after["environment"],
                      server_url=expected_after["server_url"],
                      package_sha256=expected_after["source_package_sha256"], now=now)
    expected_rows, current_rows = {}, {}
    for data, target in ((expected_after, expected_rows), (current, current_rows)):
        if not isinstance(data.get("profile"), dict) or not isinstance(data.get("selections"), list):
            raise ValueError("Complete profile/selection evidence is required for verification")
        parent_id = identifier(data["profile"].get("id"), "verification profile PK")
        for row in data["selections"]:
            if not isinstance(row, dict) or identifier(row.get("parent_id"), "verification parent FK") != parent_id:
                raise ValueError("Verification selection belongs to another profile")
            sid = identifier(row.get("id"), "verification selection PK")
            if sid in target:
                raise ValueError("Duplicate verification selection PK")
            target[sid] = {**row, "id": sid, "parent_id": parent_id,
                           "document_type_id": identifier(row.get("document_type_id"), "verification document type PK")}
    checks = {"profile_identity_and_settings": expected_after["profile"] == current["profile"],
              "same_selection_pks": set(expected_rows) == set(current_rows),
              "all_reference_and_sibling_values": expected_rows == current_rows}
    return {"status": "verified" if all(checks.values()) else "mismatch", "checks": checks,
            "selection_count": len(current_rows), "mutation_submitted": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--identity-evidence", type=Path, required=True)
    parser.add_argument("--profile-name", required=True)
    parser.add_argument("--document-type", required=True)
    parser.add_argument("--legislation-code")
    parser.add_argument("--new-document-type", required=True)
    parser.add_argument("--new-legislation-code")
    parser.add_argument("--output-zip", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        project = args.project_root.resolve()
        state = json.loads((project / "state/project-state.json").read_text())
        if state.get("project_id") != project.name or state.get("runbook_control", {}).get("status") != "active":
            raise ValueError("An initialized project and active Run Book are required")
        for path in (args.package, args.identity_evidence, args.output_zip):
            if path.is_symlink() or not path.resolve().is_relative_to(project / "exports"):
                raise ValueError("FSM source, GET evidence and output must be nonsymlink paths under the active project's exports")
        result = prepare_update(args.package, json.loads(args.identity_evidence.read_text()),
            output_zip=args.output_zip, dry_run=args.dry_run, environment=args.environment,
            server_url=state["runbook_control"]["server_url"], profile_name=args.profile_name,
            document_type=args.document_type, legislation_code=args.legislation_code,
            new_document_type=args.new_document_type, new_legislation_code=args.new_legislation_code)
        print(json.dumps(result))
        return 0
    except (ValueError, OSError, KeyError, TypeError, BadZipFile) as exc:
        print(json.dumps({"status": "blocked", "stage": "pk_fsm_update_preparation",
                          "failure_class": "input_validation", "message": str(exc), "mutation_submitted": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
