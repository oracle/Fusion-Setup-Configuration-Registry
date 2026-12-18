#!/usr/bin/env python3
"""Capture existing profile/selection PKs through the Core GET-only REST CLI.

This adapter has no authentication or HTTP implementation. Its evidence is an
input to offline FSM preparation; it never uploads, imports or mutates Fusion.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from fsm_package import TASK, inspect_package


ROOT = Path(__file__).resolve().parents[6]
PROPERTIES = ROOT / "core/auth/fusionEnv.properties"
REST_CLIENT = ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
BASE = "/hcmRestApi/resources/11.13.18.05/"
PARENT_RESOURCE = BASE + "hrDocumentTypeSecurityProfiles"
DOCUMENT_TYPES = BASE + "hrDocumentTypesLOV"
PROVIDER = "core.fusion-api.rest-api-client"
MAX_PAGES = 100
PAGE_SIZE = 100
MAX_RESPONSE_BYTES = 10 * 1024 * 1024


class IdentityReadError(ValueError):
    def __init__(self, message, failure_class="input_validation"):
        super().__init__(message)
        self.failure_class = failure_class


def read_target_config() -> dict:
    """Read only the non-secret target identity from the fixed trusted config."""
    selected = {}
    for line in PROPERTIES.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key in {"environment", "restBaseUrl"}:
            if key in selected:
                raise IdentityReadError("Trusted configuration has duplicate target identity fields")
            selected[key] = value.strip()
    return selected


def _numeric_id(value, label):
    if type(value) is int and value > 0:
        return str(value)
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value):
        return value
    raise IdentityReadError(f"{label} must be a positive integral ID, never a float or boolean")


def _name(value, label):
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
        raise IdentityReadError(f"{label} must be a nonblank exact name without control characters")
    return value


def _odata_text(value):
    """Double apostrophes for an OData string literal without changing other text."""
    return "''".join(value.split("'"))


def _scope(row):
    if "LegislationCode" not in row:
        raise IdentityReadError("GET record is missing its country-scope field")
    code = row.get("LegislationCode")
    if code is None:
        code = ""
    if not isinstance(code, str) or code != code.strip():
        raise IdentityReadError("LegislationCode must be an exact code or blank global scope")
    country = row.get("CountryName")
    if country is not None and not isinstance(country, str):
        raise IdentityReadError("CountryName must be a country label or null global scope")
    normalized_country = " ".join((country or "").split()).casefold()
    if not code:
        if normalized_country not in {"", "global", "all countries"}:
            raise IdentityReadError("Global selection has a country-specific country label")
        return "", "All Countries"
    if not isinstance(country, str) or not country.strip():
        raise IdentityReadError("A country-specific record has no country label")
    if normalized_country in {"global", "all countries"}:
        raise IdentityReadError("A country-specific record cannot be labelled global")
    return code, country


def _target_identity(config):
    """Keep only public target identity for comparisons, never other properties."""
    if not isinstance(config, dict) or not isinstance(config.get("environment"), str) or not config["environment"]:
        raise IdentityReadError("Trusted configuration requires its environment identity")
    server = config.get("restBaseUrl", "")
    if not isinstance(server, str) or not re.fullmatch(r"https://[A-Za-z0-9][A-Za-z0-9.-]*(?::[0-9]{1,5})?/?", server):
        raise IdentityReadError("Trusted Fusion server must be a plain HTTPS origin")
    return config["environment"], server.rstrip("/")


def _endpoint_allowed(endpoint):
    return endpoint in {PARENT_RESOURCE, DOCUMENT_TYPES} or re.fullmatch(
        re.escape(PARENT_RESOURCE) + r"/[1-9][0-9]*(?:/child/documentTypes)?", endpoint) is not None


def read_core_get(endpoint, query, target_identity, *, runner=None):
    """Delegate one fixed GET through Core's public REST CLI boundary."""
    if not _endpoint_allowed(endpoint):
        raise IdentityReadError("GET endpoint is outside this task's declared identity resources")
    try:
        if _target_identity(read_target_config()) != target_identity:
            raise IdentityReadError("Trusted target configuration changed before Core GET")
    except IdentityReadError:
        raise
    except (OSError, ValueError):
        raise IdentityReadError("Core GET configuration or destination is invalid") from None

    command = [
        sys.executable,
        "-B",
        str(REST_CLIENT),
        endpoint,
        "--method",
        "GET",
        "--raw",
        "--timeout",
        "60",
        "--callback-timeout",
        "1",
        "--token-cache",
        "auto",
        "--properties",
        str(PROPERTIES),
        "--no-open-browser",
    ]
    for key, value in query.items():
        command.extend(["--query", f"{key}={value}"])

    runner = runner or subprocess.run
    try:
        completed = runner(
            command,
            capture_output=True,
            text=True,
            timeout=65,
            check=False,
            cwd=str(ROOT),
            stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        raise IdentityReadError("Core identity GET timed out; no mutation was submitted", "process_timeout") from None
    if completed.returncode:
        # Core diagnostics can contain provider response details. Use them only
        # to classify the failure and never copy them into this skill's output.
        diagnostic = str(getattr(completed, "stderr", "")).casefold()
        if "403" in diagnostic:
            failure_class = "authorization_or_privilege"
        elif any(marker in diagnostic for marker in ("401", "token", "oauth", "trust", "login", "authorization")):
            failure_class = "auth_expired_or_invalid"
        elif any(marker in diagnostic for marker in ("http", "fusion")):
            failure_class = "fusion_api_error"
        else:
            failure_class = "transport_or_environment"
        raise IdentityReadError(
            "Core identity GET failed; inspect Core diagnostics without exposing provider response data",
            failure_class,
        )
    text = completed.stdout
    if not isinstance(text, str) or len(text.encode("utf-8")) > MAX_RESPONSE_BYTES:
        raise IdentityReadError("Core identity GET returned an invalid or oversized response", "fusion_api_error")
    return text


def capture_identity(project_root, environment, package, profile_name, new_document_type, output,
                     *, reader=None, config_reader=None, now=None) -> dict:
    """Write one immutable, project-bound identity receipt; injectable I/O is for tests."""
    reader = reader or read_core_get
    config_reader = config_reader or read_target_config
    requested_name = _name(profile_name, "Profile name")
    new_document_type = _name(new_document_type, "New document type")
    project = Path(project_root).resolve(strict=True)
    state_path = project / "state/project-state.json"
    if not state_path.is_file() or state_path.is_symlink():
        raise IdentityReadError("An initialized active project is required")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if (not isinstance(state, dict) or state.get("project_id") != project.name
            or not isinstance(state.get("runbook_control"), dict)
            or state["runbook_control"].get("status") != "active"):
        raise IdentityReadError("Project identity and an active Run Book are required")
    exports = project / "exports"
    if not exports.is_dir() or exports.resolve() != exports:
        raise IdentityReadError("The initialized project's exports directory must be local")
    source = Path(package)
    destination = Path(output)
    if source.is_symlink() or destination.is_symlink():
        raise IdentityReadError("Evidence and source paths cannot be symbolic links")
    source = source.resolve()
    destination = destination.resolve()
    if not source.is_relative_to(exports) or not destination.is_relative_to(exports):
        raise IdentityReadError("Source and evidence must remain under this project's exports directory")
    if not source.is_file() or destination.suffix.lower() != ".json":
        raise IdentityReadError("An existing source package and JSON evidence destination are required")
    if destination.exists():
        raise IdentityReadError("Evidence destination already exists; use a new immutable path", "artifact_persistence")
    initial_source = source.read_bytes()
    source_sha256 = hashlib.sha256(initial_source).hexdigest()
    inspection = inspect_package(source, environment, "data", requested_name)
    if inspection.get("status") != "profile_found":
        raise IdentityReadError("The exact existing profile is missing from the supplied FSM source")
    target_identity = _target_identity(config_reader())
    if target_identity[0] != environment:
        raise IdentityReadError("Requested target does not match the trusted configured environment")
    server = target_identity[1]
    runbook_server = state["runbook_control"].get("server_url")
    if not isinstance(runbook_server, str) or runbook_server.rstrip("/") != server:
        raise IdentityReadError("Active Run Book target does not match the trusted configured server")
    requests = []

    def require_unchanged_target():
        if _target_identity(config_reader()) != target_identity:
            raise IdentityReadError("Trusted target configuration changed during identity capture")

    def get(endpoint, query=None):
        if not _endpoint_allowed(endpoint):
            raise IdentityReadError("GET endpoint is outside this task's declared identity resources")
        require_unchanged_target()
        query = dict(query or {})
        text = reader(endpoint, query, target_identity)
        if not isinstance(text, str) or len(text.encode("utf-8")) > MAX_RESPONSE_BYTES:
            raise IdentityReadError("Core identity GET returned an invalid or oversized response", "fusion_api_error")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise IdentityReadError("Core identity GET did not return JSON", "fusion_api_error") from exc
        if not isinstance(data, dict):
            raise IdentityReadError("Core identity GET must return one JSON object", "fusion_api_error")
        requests.append({"method": "GET", "endpoint": endpoint, "query": query,
                         "response_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()})
        return data

    def pages(endpoint, query=None):
        offset, records = 0, []
        for _ in range(MAX_PAGES):
            data = get(endpoint, {**(query or {}), "limit": str(PAGE_SIZE), "offset": str(offset)})
            batch = data.get("items")
            if (not isinstance(batch, list) or any(not isinstance(item, dict) for item in batch)
                    or type(data.get("hasMore")) is not bool
                    or ("offset" in data and (type(data["offset"]) is not int or data["offset"] != offset))):
                raise IdentityReadError("Core identity GET returned malformed pagination", "fusion_api_error")
            records.extend(batch)
            if not data["hasMore"]:
                return records
            if not batch:
                raise IdentityReadError("Core identity GET pagination did not advance", "fusion_api_error")
            offset += len(batch)
        raise IdentityReadError("Core identity GET exceeded its page bound; completeness is unverified", "process_timeout")

    quoted_name = _odata_text(requested_name)
    candidates = [row for row in pages(PARENT_RESOURCE, {"q": f"Name='{quoted_name}'"})
                  if row.get("Name") == requested_name]
    if len(candidates) != 1:
        raise IdentityReadError("Profile search must resolve to one exact existing profile")
    parent_key = _numeric_id(candidates[0].get("DocumentTypeSecurityProfileId"), "Profile PK")
    parent = get(PARENT_RESOURCE + "/" + parent_key)
    if (parent.get("Name") != requested_name
            or _numeric_id(parent.get("DocumentTypeSecurityProfileId"), "Profile PK") != parent_key):
        raise IdentityReadError("Profile item does not match its exact search identity")
    if type(parent.get("EnabledFlag")) is not bool or type(parent.get("ViewAllFlag")) is not bool or parent.get("IncludeExclude") not in {"I", "E"}:
        raise IdentityReadError("Profile settings do not match the observed GET field contract")
    selections, child_ids, child_keys = [], set(), set()
    for row in pages(PARENT_RESOURCE + "/" + parent_key + "/child/documentTypes"):
        child_id = _numeric_id(row.get("DocumentTypeSecurityProfileDocumentTypeId"), "Selection PK")
        selection_parent_key = _numeric_id(row.get("DocumentTypeSecurityProfileId"), "Selection parent FK")
        name = _name(row.get("DocumentType"), "Selected document type")
        code, country = _scope(row)
        if selection_parent_key != parent_key or child_id in child_ids or (name, code) in child_keys:
            raise IdentityReadError("Selection identities are duplicate or reference a different profile")
        child_ids.add(child_id)
        child_keys.add((name, code))
        selections.append({"id": child_id, "parent_id": selection_parent_key,
                           "document_type_id": _numeric_id(row.get("DocumentTypeId"), "Document type PK"),
                           "document_type": name, "legislation_code": code, "country": country})
    quoted_type = _odata_text(new_document_type)
    destinations, type_ids, type_keys = [], set(), set()
    for row in pages(DOCUMENT_TYPES, {"q": f"DocumentType='{quoted_type}'"}):
        if row.get("DocumentType") != new_document_type:
            continue
        type_id = _numeric_id(row.get("DocumentTypeId"), "Destination document type PK")
        code, country = _scope(row)
        if type_id in type_ids or code in type_keys:
            raise IdentityReadError("Destination document type and country are ambiguous")
        type_ids.add(type_id)
        type_keys.add(code)
        destinations.append({"id": type_id, "name": new_document_type,
                             "legislation_code": code, "country": country})
    if not destinations:
        raise IdentityReadError("Destination lookup has no exact document type match")
    if source.read_bytes() != initial_source:
        raise IdentityReadError("Source package changed during identity capture; acquire new evidence")
    require_unchanged_target()
    observed = now() if now else datetime.now(timezone.utc)
    if not isinstance(observed, datetime) or observed.tzinfo is None:
        raise IdentityReadError("Observation time must be timezone-aware")
    evidence = {"schema_version": 1, "task_code": TASK, "environment": environment,
                "server_url": server.rstrip("/"), "observed_at": observed.isoformat(), "complete": True,
                "source_package_sha256": source_sha256,
                "profile": {"id": parent_key, "name": requested_name, "enabled": parent["EnabledFlag"],
                            "view_all": parent["ViewAllFlag"],
                            "rule": "Include" if parent["IncludeExclude"] == "I" else "Exclude"},
                "selections": selections, "document_types": destinations,
                "requests": requests, "provider": PROVIDER}
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.parent.resolve().is_relative_to(exports):
            raise IdentityReadError("Evidence directory no longer belongs to the project", "artifact_persistence")
        with destination.open("x", encoding="utf-8") as handle:
            json.dump(evidence, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    except OSError as exc:
        raise IdentityReadError("Could not persist new identity evidence without overwriting existing artifacts", "artifact_persistence") from exc
    return evidence


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("project-root", "environment", "package", "profile-name", "new-document-type", "output"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args(argv)
    try:
        capture_identity(args.project_root, args.environment, args.package, args.profile_name,
                         args.new_document_type, args.output)
        print(json.dumps({"status": "identity_evidence_captured", "evidence": args.output,
                          "provider": PROVIDER, "submitted": False}))
        return 0
    except (IdentityReadError, OSError, ValueError) as exc:
        message = str(exc) if isinstance(exc, IdentityReadError) else "Identity capture failed local input or persistence validation"
        print(json.dumps({"status": "blocked", "message": message,
                          "failure_class": getattr(exc, "failure_class", "input_validation"), "submitted": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
