"""Shared effective-access evidence checks; no transport or task orchestration."""
from catalog_access import result, validate_envelope

def audit_check(request, evidence, requirement, resource, operation, now=None):
    """Loader permission is independent of catalog REST permissions/metadata."""
    unknown = lambda: result(requirement, "unverified", "hcm-security effective-access audit",
                              "Obtain exact operator, service and action evidence from the security owner")
    if not validate_envelope(request, evidence, now):
        return unknown()
    if evidence.get("identity") != {"userName": request["principal"], "source": "verified_oauth_subject"}:
        return unknown()
    audit = evidence.get("access_audit", {})
    if (not isinstance(audit, dict) or audit.get("owner") != "hcm-security"
            or not isinstance(audit.get("report_reference"), str) or not audit["report_reference"].strip()
            or not isinstance(audit.get("rows"), list)):
        return unknown()
    if any(not isinstance(r, dict) or not all(isinstance(r.get(k), str) and r[k].strip()
               for k in ("userName", "resource", "operation")) or r.get("decision") not in ("allow", "deny")
           for r in audit["rows"]):
        return unknown()
    rows = [r for r in audit.get("rows", []) if isinstance(r, dict)
            and r.get("userName") == request["principal"] and r.get("resource") == resource
            and r.get("operation") == operation]
    decisions = {r.get("decision") for r in rows}
    if "deny" in decisions:
        return result(requirement, "missing", audit["report_reference"], "Resolve explicit denial with the security owner")
    if decisions == {"allow"}:
        return result(requirement, "satisfied", audit["report_reference"], "Retain separate task and scope checks")
    return unknown()
