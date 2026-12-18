"""Learning Resources compatibility adapter for read-only data-role assessment.

Call with fresh login-derived role evidence and explicitly selected assigned roles.
The shared provider remains unchanged; profile evidence is never combined across roles.
"""
from pathlib import Path
import importlib.util
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

REPOSITORY = Path(__file__).resolve().parents[5]
_spec = importlib.util.spec_from_file_location(
    "learning_resources_scope_provider",
    Path(__file__).with_name("learning_resources_scope_engine.py"))
provider = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(provider)
FusionApi = provider.FusionApi


def mapping_types(payload):
    """Accept documented list envelopes, rejecting absent/unknown mapping evidence."""
    if isinstance(payload, dict):
        envelopes = [payload[k] for k in ("result", "items", "securityProfiles", "SecurityProfiles") if k in payload]
        if len(envelopes) != 1:
            raise ValueError("profile_mapping_unverified")
        payload = envelopes[0]
    if not isinstance(payload, list):
        raise ValueError("profile_mapping_unverified")
    result = set()
    for item in payload:
        if isinstance(item, str):
            value = item.strip()
        elif isinstance(item, dict):
            value = provider._value(item, "SecurityProfileType", "securityProfileType", "ProfileType", "profileType")
        else:
            value = ""
        if not value:
            raise ValueError("profile_mapping_unverified")
        result.add(value)
    return result


def _complete(payload):
    if isinstance(payload, dict):
        if payload.get("hasMore") not in (None, False):
            return False
        return all(_complete(v) for v in payload.values())
    if isinstance(payload, list):
        return all(_complete(v) for v in payload)
    return True


def assess_existing_access(*, role_access, resource_type, affected_row_ids,
                           required_profile_types=(), row_visibility=None, api,
                           role_codes=(), now=None):
    args = dict(role_access=role_access, resource_type=resource_type,
                affected_row_ids=affected_row_ids, required_profile_types=required_profile_types,
                row_visibility=row_visibility or {}, now=now)
    base = provider.assess_existing_access(**{**args, "role_access": {**role_access, "assignedRoles": []}}, api=api)
    if role_access.get("outcome") != "satisfied":
        return base
    base["evidenceReferences"] = [{"type": "user_role_assignment", "source": "scim"}]
    def observed(kind):
        entry = {"type": kind}
        if entry not in base["evidenceReferences"]:
            base["evidenceReferences"].append(entry)
    assigned = {r.get("roleCode", "").casefold(): r for r in role_access.get("assignedRoles", [])}
    # Delivered resource access is not a mandatory person-profile grant.
    # Contact visibility and reference-data Set access remain independent gates.
    if (resource_type in {"learningTrainingSuppliers", "learningClassrooms", "learningInstructors"} and not role_codes
            and not required_profile_types
            and role_access.get("privilegeEvidenceSource") == "delivered_role"
            and role_access.get("principal", {}).get("active") is True
            and "ora_wlf_learning_specialist_job" in assigned):
        missing_people = any(r["status"] == "missing" for r in base["rowVisibility"])
        # Preserve the supplier evidence contract for existing consumers.
        delivered_kind = "delivered_supplier_access" if resource_type == "learningTrainingSuppliers" else "delivered_resource_access"
        base["securityProfileScopeResults"] = [{
            "roleCode": "ORA_WLF_LEARNING_SPECIALIST_JOB", "compliant": True,
            "basis": "fdd_v7_" + delivered_kind, "applicableTypes": [],
            "assignedTypes": [], "missingTypes": []}]
        base["evidenceReferences"].append({"type": delivered_kind})
        return {**base, "outcome": "missing" if missing_people else "satisfied",
                "diagnostics": ["row_person_visibility_missing"] if missing_people else [],
                "nextAction": "Resolve the instructor or supplied contact through workersLov" if missing_people else
                "Validate permitted resource records, Set access and DFF independently; no additional role grant required"}
    selected = list(dict.fromkeys(c.casefold() for c in role_codes))
    if not selected and "ora_wlf_learning_specialist_job" in assigned:
        selected = ["ora_wlf_learning_specialist_job"]
    def blocked(code):
        return {**base, "outcome": "unverified", "diagnostics": [code],
                "nextAction": "Obtain complete read-only evidence for the logged-in user's assigned data-role scope; do not grant roles or create resources yet"}
    if not selected:
        return blocked("assigned_scope_role_selection_required")
    if any(c not in assigned for c in selected):
        return blocked("scope_role_not_assigned")
    results, blockers = [], []
    for key in selected:
        role = assigned[key]
        try:
            candidates = api.resolve_role(role["roleCode"])
            observed("roles_lov")
            exact = [r for r in candidates if provider._value(r, "RoleCode", "roleCode").casefold() == key
                     and provider._value(r, "ActiveFlag", "activeFlag").lower() in {"true", "y", "1"}]
            if len(exact) != 1 or not provider._value(exact[0], "RoleId", "roleId"):
                raise ValueError("scope_role_resolution_unverified")
            role_id = provider._value(exact[0], "RoleId", "roleId")
            applicable = mapping_types(api.get_profile_mappings(role_id))
            observed("security_profile_mapping_action")
            base["roleEvidence"].append({"roleCode": role["roleCode"], "resolution": "exact_active"})
            required = applicable | set(required_profile_types)
            base["requiredSecurityProfileTypes"] = sorted(set(base["requiredSecurityProfileTypes"]) | required)
            profiles = api.get_data_role_profiles(role_id)
            observed("hcm_data_role_profile_readback")
            if not isinstance(profiles, dict) or not isinstance(profiles.get("items"), list) or not _complete(profiles):
                raise ValueError("profile_readback_incomplete")
            if required and not profiles["items"]:
                base["securityProfileScopeResults"].append({"roleCode": role["roleCode"],
                    "applicableTypes": sorted(applicable), "assignedTypes": [], "missingTypes": [],
                    "compliant": False, "diagnostic": "profile_readback_empty"})
                raise ValueError("profile_readback_empty")
            class Snapshot:
                def resolve_role(self, code): return exact
                def get_profile_mappings(self, rid):
                    return {"result": [{"SecurityProfileType": t} for t in sorted(applicable)]}
                def get_data_role_profiles(self, rid): return profiles
            result = provider.assess_existing_access(**{**args,
                "role_access": {**role_access, "assignedRoles": [role]},
                "required_profile_types": sorted(required)}, api=Snapshot())
            results.append(result)
        except ValueError as exc:
            known = {"profile_mapping_unverified", "scope_role_resolution_unverified", "profile_readback_incomplete", "profile_readback_empty"}
            blockers.append(str(exc) if str(exc) in known else "scope_response_invalid")
        except Exception as exc:
            status = getattr(exc, "code", None)
            if isinstance(exc, PermissionError) and str(exc) in {"401", "403"}:
                status = int(str(exc))
            blockers.append("authentication_failed_http_401" if status == 401 else
                            "authorization_denied_http_403" if status == 403 else "scope_request_failed")
    for result in results:
        if result["outcome"] == "satisfied":
            return result
    if blockers:
        result = blocked(blockers[0])
        result["diagnostics"] = sorted(set(blockers))
        return result
    if results:
        result = results[0]
        result["securityProfileScopeResults"] = [s for r in results for s in r["securityProfileScopeResults"]]
        result["roleEvidence"] = [s for r in results for s in r["roleEvidence"]]
        return result
    return blocked("scope_evidence_unverified")


def selected_properties(path, environment, auth):
    """Select a complete block without mixing credentials across environments."""
    blocks = []
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError("Invalid environment properties line")
        key, value = (part.strip() for part in line.split("=", 1))
        if key == "environment":
            blocks.append({})
        if not blocks:
            raise ValueError("Properties must begin with an environment declaration")
        if key in blocks[-1]:
            raise ValueError("Duplicate property in environment block")
        blocks[-1][key] = value
    matches = [block for block in blocks if not environment or block.get("environment") == environment]
    if len(matches) != 1:
        raise ValueError("Select exactly one configured environment with --environment")
    props = learning_security.checked_properties(matches[0])
    auth.require_props(props, ["environment", "restBaseUrl", "scope"])
    return props


def main(argv=None):
    """Read fresh functional and scope evidence using the same verified login."""
    import argparse
    import json
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import learning_resources_role_access as roles
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resource-type", required=True, choices=("learningTrainingSuppliers", "learningClassrooms", "learningInstructors"))
    parser.add_argument("--row-id", action="append", required=True)
    parser.add_argument("--role-code", action="append", default=[])
    parser.add_argument("--audit-report")
    parser.add_argument("--row-visibility", help="Fresh row-specific workersLov evidence JSON file")
    parser.add_argument("--contact-row-id", action="append", default=[], help="Every normalized supplier/classroom row with a supplied contact")
    parser.add_argument("--no-open-browser", action="store_true")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--properties", type=Path, default=REPOSITORY / "core/auth/fusionEnv.properties")
    parser.add_argument("--environment", help="Exact environment block; required for multi-environment files")
    parser.add_argument("--token-cache", help="Optional environment-bound OAuth cache path")
    args = parser.parse_args(argv)
    _, auth = roles._load_runtime()
    try:
        props = selected_properties(args.properties, args.environment, auth)
    except ValueError as exc:
        parser.error(str(exc))
    auth.require_props(props, ["restBaseUrl", "scope"])
    target = props["restBaseUrl"].rstrip("/")
    token = auth.get_access_token(props, token_cache=args.token_cache, open_browser=not args.no_open_browser)
    try:
        principal = roles.identity.resolve_authenticated_principal(props, token, timeout=args.timeout)
    except roles.identity.PrincipalResolutionError as exc:
        print(json.dumps({"outcome": "unverified", "diagnostics": [exc.code], "nextAction": str(exc)}))
        return 1
    api = FusionApi(props, token, auth, target, args.timeout)
    def request(method, path, **kwargs):
        try:
            return api.request(method, path, **kwargs)
        except Exception as exc:
            raise roles.safe_request_failure(exc) from exc
    role_access = roles.assess(target=target, username=principal["userName"],
        required_privileges=roles.DEFAULT_PRIVILEGES, resource_type=args.resource_type,
        affected_row_ids=args.row_id, request_json=request, audit_report=args.audit_report)
    visibility = json.loads(Path(args.row_visibility).read_text(encoding="utf-8-sig")) if args.row_visibility else {}
    if not set(args.contact_row_id) <= set(args.row_id):
        parser.error("Contact rows must belong to the current request")
    for row in args.contact_row_id:
        visibility[row] = {**visibility.get(row, {}), "required": True}
    scope = assess_existing_access(role_access=role_access, resource_type=args.resource_type,
        affected_row_ids=args.row_id, api=api, role_codes=args.role_code,
        row_visibility=visibility)
    print(json.dumps({"roleAccess": role_access, "dataRoleAccess": scope}, indent=2))
    return 0 if scope["outcome"] == "satisfied" else 1


if __name__ == "__main__":
    raise SystemExit(main())
