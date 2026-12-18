"""Read-only HCM Data Role scope assessment for Learning Resources."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request


def _items(value):
    if isinstance(value, dict):
        for key in ("items", "result", "securityProfiles", "SecurityProfiles"):
            if isinstance(value.get(key), list):
                return value[key]
    return value if isinstance(value, list) else []


def _value(record, *names):
    for name in names:
        value = record.get(name) if isinstance(record, dict) else None
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def _mapping_types(payload):
    values = set()
    def walk(value):
        if isinstance(value, dict):
            candidate = _value(value, "SecurityProfileType", "securityProfileType", "ProfileType", "profileType")
            if candidate:
                values.add(candidate)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(payload)
    return values


def _assigned_types(payload):
    values = set()
    def walk(value):
        if isinstance(value, dict):
            profile_id = _value(value, "SecurityProfileId", "securityProfileId", "ProfileId", "profileId")
            profile_type = _value(value, "SecurityProfileType", "securityProfileType", "ProfileType", "profileType")
            if profile_id and profile_type:
                values.add(profile_type)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(payload)
    return values


def assess_existing_access(*, role_access, resource_type, affected_row_ids,
                           required_profile_types, row_visibility, api, now=None):
    """Assess already-provisioned roles and profiles; performs no mutation."""
    timestamp = (now or datetime.now(timezone.utc)).isoformat().replace("+00:00", "Z")
    base = {"schemaVersion": 1, "target": role_access.get("target"),
            "principal": role_access.get("principal"), "resourceType": resource_type,
            "affectedRowIds": list(dict.fromkeys(affected_row_ids)),
            "requiredPrivileges": role_access.get("requiredPrivileges", []),
            "grantedPrivileges": role_access.get("grantedPrivileges", []),
            "requiredSecurityProfileTypes": list(dict.fromkeys(required_profile_types)),
            "roleEvidence": [], "securityProfileScopeResults": [],
            "rowVisibility": [], "evidenceTimestamp": timestamp,
            "evidenceReferences": [], "mutationAuthorized": False}
    if role_access.get("outcome") != "satisfied":
        return {**base, "outcome": role_access.get("outcome", "unverified"),
                "diagnostics": ["functional_privileges_not_satisfied"],
                "nextAction": role_access.get("nextAction", "Resolve functional privileges first")}

    compliant = []
    for assigned in role_access.get("assignedRoles", []):
        code = assigned.get("roleCode", "")
        try:
            candidates = api.resolve_role(code)
        except PermissionError as exc:
            label = "authentication_failed" if str(exc) == "401" else "authorization_denied"
            return {**base, "outcome": "unverified", "diagnostics": [label],
                    "nextAction": "Grant read access or refresh authentication, then reassess"}
        exact = [r for r in candidates if _value(r, "RoleCode", "roleCode").casefold() == code.casefold()
                 and _value(r, "ActiveFlag", "activeFlag").lower() in {"true", "y", "1"}]
        if len(exact) != 1:
            base["roleEvidence"].append({"roleCode": code, "resolution": "unverified"})
            continue
        role_id = _value(exact[0], "RoleId", "roleId")
        if not role_id:
            base["roleEvidence"].append({"roleCode": code, "resolution": "unverified"})
            continue
        mappings = api.get_profile_mappings(role_id)
        assignments = api.get_data_role_profiles(role_id)
        allowed, assigned_types = _mapping_types(mappings), _assigned_types(assignments)
        required = set(required_profile_types)
        missing = sorted(required - assigned_types)
        base["roleEvidence"].append({"roleCode": code, "resolution": "exact_active"})
        base["securityProfileScopeResults"].append(
            {"roleCode": code, "applicableTypes": sorted(allowed),
             "assignedTypes": sorted(assigned_types), "missingTypes": missing,
             "compliant": not missing})
        if not missing:
            compliant.append(code)

    visibility_ok = True
    for row_id in base["affectedRowIds"]:
        evidence = row_visibility.get(row_id, {}) if isinstance(row_visibility, dict) else {}
        required = resource_type == "learningInstructors" or bool(evidence.get("required", False))
        resolved = evidence.get("resolved") is True and evidence.get("source") == "workersLov"
        status = "satisfied" if resolved else "not_applicable" if not required else "missing"
        base["rowVisibility"].append({"rowId": row_id, "status": status,
                                      "source": evidence.get("source", "none")})
        visibility_ok &= status != "missing"

    if not compliant:
        outcome, next_action, diagnostics = "missing", "Route to the separately approved Data Role remediation workflow", ["security_profile_scope_missing"]
    elif not visibility_ok:
        outcome, next_action, diagnostics = "missing", "Resolve each required person through a fresh row-specific workersLov lookup", ["row_person_visibility_missing"]
    else:
        outcome, next_action, diagnostics = "satisfied", "Return composite evidence to Learning Resources", []
    base["compliantRoleCodes"] = compliant
    base["evidenceReferences"] = [{"type": "roles_lov"}, {"type": "security_profile_mapping_action"},
                                  {"type": "hcm_data_role_profile_readback"},
                                  {"type": "user_role_assignment", "source": "scim"}]
    return {**base, "outcome": outcome, "diagnostics": diagnostics, "nextAction": next_action}


class FusionApi:
    def __init__(self, props, token, auth, target, timeout):
        self.props, self.token, self.auth, self.target, self.timeout = props, token, auth, target, timeout

    def request(self, method, path, query=None, body=None, action=False):
        # This client assesses existing access; it never grants or changes it.
        # The one POST is a query action, not a security-profile mutation.
        mapping_read = (method == "POST" and action and not query
                        and path == "/hcmRestApi/resources/latest/hcmDataRoles/action/getSecurityProfileMappingsForRole"
                        and isinstance(body, dict) and set(body) == {"roleId"})
        if not ((method == "GET" and body is None and not action) or mapping_read):
            raise ValueError("Security assessment permits only GET and the declared profile-mapping read action")
        url = self.target + path + (("?" + urllib.parse.urlencode(query)) if query else "")
        self.auth.require_authorized_rest_url(self.props, url)
        headers = {"Authorization": "Bearer " + self.token, "Accept": "application/json",
                   "REST-Framework-Version": "9"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/vnd.oracle.adf.action+json" if action else "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self.auth.authorized_urlopen(self.props, request, timeout=self.timeout) as response:
                return json.loads(response.read())
        except Exception as exc:
            if getattr(exc, "code", None) in (401, 403):
                raise PermissionError(str(exc.code)) from exc
            raise

    def resolve_role(self, code):
        return _items(self.request("GET", "/hcmRestApi/resources/latest/rolesLOV",
                                   {"q": "RoleCode='" + code.replace("'", "''") + "'", "onlyData": "true"}))

    def get_profile_mappings(self, role_id):
        return self.request("POST", "/hcmRestApi/resources/latest/hcmDataRoles/action/getSecurityProfileMappingsForRole",
                            body={"roleId": role_id}, action=True)

    def get_data_role_profiles(self, role_id):
        return self.request("GET", "/hcmRestApi/resources/latest/hcmDataRoles",
                            {"q": "RoleId=" + role_id, "expand": "securityProfiles", "onlyData": "true"})
