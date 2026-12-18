"""Read-only Fusion principal and functional-privilege assessment.

The module intentionally exposes an injectable ``assess`` function for offline
tests.  The CLI uses the repository OAuth helper and never returns identifiers,
tokens, report rows, or other users in its evidence object.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request
import zipfile


SCHEMA_VERSION = 1
DELIVERED_ROLE = "ORA_WLF_LEARNING_SPECIALIST_JOB"
DEFAULT_PRIVILEGES = (
    "WLF_MANAGE_TRAINING_RESOURCES",
    "WLF_MANAGE_TRAINING_RESOURCES_DATA",
)
MAX_REPORT_BYTES = 25 * 1024 * 1024
MAX_REPORT_MEMBERS = 100


class AssessmentFailure(RuntimeError):
    def __init__(self, code, message, *, outcome="unverified"):
        super().__init__(message)
        self.code, self.outcome = code, outcome


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _role(record):
    code = next((record.get(k) for k in ("name", "roleName", "RoleCode", "code", "value")
                 if isinstance(record.get(k), str) and record.get(k).strip()), "")
    display = next((record.get(k) for k in ("display", "displayName", "RoleName")
                    if isinstance(record.get(k), str) and record.get(k).strip()), code)
    return {"roleCode": code.strip(), "roleName": display.strip()}


def _items(payload):
    for key in ("Resources", "items"):
        value = payload.get(key) if isinstance(payload, dict) else None
        if isinstance(value, list):
            return value
    return []


def _active(value):
    return value is True or (isinstance(value, str) and value.strip().lower() == "true")


def parse_audit_report(path, username, required_privileges):
    """Return privilege matches from a bounded CSV or ZIP audit export."""
    report = Path(path)
    if not report.is_file():
        raise AssessmentFailure("audit_report_unreadable", "The audit report is unavailable")
    blobs = []
    if report.suffix.lower() == ".csv":
        if report.stat().st_size > MAX_REPORT_BYTES:
            raise AssessmentFailure("audit_report_too_large", "The audit report exceeds the size limit")
        blobs.append(report.read_bytes())
    elif report.suffix.lower() == ".zip":
        try:
            with zipfile.ZipFile(report) as archive:
                members = [m for m in archive.infolist() if not m.is_dir() and m.filename.lower().endswith(".csv")]
                if not members or len(members) > MAX_REPORT_MEMBERS:
                    raise AssessmentFailure("audit_report_invalid", "The audit archive has no usable bounded CSV set")
                if any(Path(m.filename).is_absolute() or ".." in Path(m.filename).parts for m in members):
                    raise AssessmentFailure("audit_report_unsafe", "The audit archive contains an unsafe member path")
                if sum(m.file_size for m in members) > MAX_REPORT_BYTES:
                    raise AssessmentFailure("audit_report_too_large", "The audit report exceeds the size limit")
                blobs = [archive.read(m) for m in members]
        except zipfile.BadZipFile as exc:
            raise AssessmentFailure("audit_report_invalid", "The audit archive is malformed") from exc
    else:
        raise AssessmentFailure("audit_report_invalid", "Provide a current User and Role Access Audit CSV or ZIP")

    wanted_user = username.casefold()
    wanted = {p.casefold(): p for p in required_privileges}
    user_seen, found = False, set()
    for blob in blobs:
        text = blob.decode("utf-8-sig", errors="replace")
        for row in csv.reader(io.StringIO(text)):
            cells = {cell.strip().casefold() for cell in row if cell.strip()}
            row_has_user = wanted_user in cells
            user_seen |= row_has_user
            if row_has_user:
                found.update(wanted[cell] for cell in cells if cell in wanted)
    if not user_seen:
        raise AssessmentFailure("audit_principal_unverified", "The audit evidence does not identify the executing user")
    return found


def assess(*, target, username, required_privileges, resource_type, affected_row_ids,
           request_json, audit_report=None, now=None):
    observed = (now or datetime.now(timezone.utc)).isoformat().replace("+00:00", "Z")
    required = list(dict.fromkeys(required_privileges))
    base = {"schemaVersion": SCHEMA_VERSION, "target": target, "resourceType": resource_type,
            "affectedRowIds": list(dict.fromkeys(affected_row_ids)), "evidenceTimestamp": observed,
            "requiredPrivileges": required, "grantedPrivileges": [], "assignedRoles": [],
            "principal": None, "evidenceReferences": [], "diagnostics": []}
    if not username or not username.strip():
        return {**base, "outcome": "unverified", "diagnostics": ["principal_input_required"],
                "nextAction": "Ask once for the exact username used to sign in to this Fusion environment"}
    username = username.strip()
    query = {"filter": f'userName eq "{username}"', "attributes": "userName,active,roles", "count": "2"}
    try:
        payload = request_json("GET", "/hcmRestApi/scim/Users", query=query)
    except AssessmentFailure as exc:
        return {**base, "outcome": exc.outcome, "diagnostics": [exc.code], "nextAction": str(exc)}
    matches = [item for item in _items(payload)
               if str(item.get("userName", "")).casefold() == username.casefold() and _active(item.get("active"))]
    if len(matches) != 1:
        code = "principal_not_found" if not matches else "principal_ambiguous"
        return {**base, "outcome": "unverified", "diagnostics": [code],
                "nextAction": "Resolve exactly one active Fusion user for the executing username"}
    user = matches[0]
    roles = [_role(role) for role in user.get("roles", []) if isinstance(role, dict)]
    roles = [role for role in roles if role["roleCode"]]
    base.update(principal={"userName": username, "active": True}, assignedRoles=roles,
                evidenceReferences=[{"type": "scim_user_roles", "resource": "/hcmRestApi/scim/Users"}])
    role_codes = {role["roleCode"].casefold() for role in roles}
    if DELIVERED_ROLE.casefold() in role_codes and set(required) <= set(DEFAULT_PRIVILEGES):
        return {**base, "grantedPrivileges": required, "privilegeEvidenceSource": "delivered_role",
                "outcome": "satisfied", "nextAction": "Run the HCM Data Role existing-scope assessment"}
    if not audit_report:
        return {**base, "privilegeEvidenceSource": "none", "outcome": "unverified",
                "diagnostics": ["custom_role_audit_required"],
                "nextAction": "Provide a current User and Role Access Audit export for the assigned custom role"}
    try:
        granted = parse_audit_report(audit_report, username, required)
    except AssessmentFailure as exc:
        return {**base, "privilegeEvidenceSource": "audit_report", "outcome": exc.outcome,
                "diagnostics": [exc.code], "nextAction": str(exc)}
    missing = [p for p in required if p not in granted]
    outcome = "missing" if missing else "satisfied"
    return {**base, "grantedPrivileges": [p for p in required if p in granted],
            "privilegeEvidenceSource": "audit_report", "missingPrivileges": missing,
            "evidenceReferences": base["evidenceReferences"] + [{"type": "user_role_access_audit"}],
            "outcome": outcome,
            "nextAction": ("Route privilege remediation for: " + ", ".join(missing)) if missing
                          else "Run the HCM Data Role existing-scope assessment"}
