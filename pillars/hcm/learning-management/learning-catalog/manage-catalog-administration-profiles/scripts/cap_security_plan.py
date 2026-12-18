"""Offline contributor security assessment; no reads, authentication or grants.

Evidence is attributed to the selected security workflow, not independently
verified by this helper. Unknown access never becomes a missing assignment.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import sys

import cap_environment

SCOPED_DUTY = "ORA_WLF_LEARNING_CATALOG_MANAGEMENT_DUTY"
ALL_ITEMS_DUTY = "ORA_WLF_LEARNING_CATALOG_ALL_ITEMS_MANAGEMENT_DUTY"
CAP_PRIVILEGE = "WLF_MANAGE_CATALOG_ADMINISTRATION_PROFILE_PRIV"
COMMON_SKILL = "common.security-console.bulk-user-role-provisioning"
SCHEMA = "cap-security-plan-v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def shape(value, required, optional=()):
    require(isinstance(value, dict) and set(required) <= value.keys()
            and not value.keys() - set(required) - set(optional), "Invalid security input fields")


def reference(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,79}", value),
            "Short pseudonymous reference required")
    return value


def code(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,199}", value),
            "Exact safe security code required")
    return value


def codes(value):
    require(isinstance(value, list) and len(value) <= 2000, "Bounded security code list required")
    values = [code(item) for item in value]
    require(len(values) == len(set(values)), "Duplicate security codes")
    return set(values)


def target(value):
    shape(value, {"name", "host"})
    bound = cap_environment.identity(value["name"], value["host"])
    return {"name": value["name"], "host": bound["target_origin"]}


def clock(now=None):
    now = now or datetime.now(timezone.utc)
    require(isinstance(now, datetime) and now.tzinfo is not None, "Timezone-aware clock required")
    return now


def timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Timezone-aware evidence timestamp required") from None
    require(parsed.tzinfo is not None, "Timezone-aware evidence timestamp required")
    return parsed


def attributed(evidence, bound, now, max_age, account_ref=None):
    require(target(evidence.get("target")) == bound, "Security evidence target mismatch")
    reference(evidence.get("source_ref"))
    if account_ref is not None:
        require(evidence.get("account_ref") == account_ref, "Security evidence account mismatch")
    age = (now - timestamp(evidence.get("observed_at"))).total_seconds()
    return 0 <= age <= max_age


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def assess(request, *, now=None):
    """Return a sanitized, non-executable plan from qualified supplied evidence.

    Inputs contain aliases and role codes only. Resolve usernames and person
    numbers privately at handoff. A truth flag or digest is never live proof.
    """
    shape(request, {"choice", "target", "proposal_id", "revision", "scope_refs", "accounts"}, {"max_age_seconds"})
    require(request["choice"] in {"cap_only", "cap_and_security"}, "Explicit security choice required")
    bound, now = target(request["target"]), clock(now)
    reference(request["proposal_id"])
    require(isinstance(request["scope_refs"], list) and 1 <= len(request["scope_refs"]) <= 100,
            "Explicit bounded proposal scopes required")
    all_scopes = sorted(reference(scope) for scope in request["scope_refs"])
    require(len(set(all_scopes)) == len(all_scopes), "Duplicate proposal scopes")
    require(type(request["revision"]) is int and request["revision"] >= 1, "Positive proposal revision required")
    max_age = request.get("max_age_seconds", 3600)
    require(type(max_age) is int and 1 <= max_age <= 3600, "Security evidence age must be 1..3600 seconds")
    require(isinstance(request["accounts"], list) and len(request["accounts"]) <= 100,
            "At most 100 explicit accounts per security plan")
    result = {"schema": SCHEMA, "choice": request["choice"], "target": bound,
              "proposal_id": request["proposal_id"], "revision": request["revision"], "scope_refs": all_scopes,
              "request_sha256": digest(request), "assessed_at": now.isoformat(),
              "accounts": [], "assignments": [], "blockers": [], "write_eligible": False,
              "evidence_origin": "caller_attributed_not_independently_executed",
              "handoff_skill": COMMON_SKILL, "side_effects": []}
    # No contributor-security evidence is a prerequisite of CAP-only setup.
    if request["choice"] == "cap_only":
        result.update(status="not_requested", counts={"accounts": 0, "existing": 0,
                      "missing": 0, "blocked": 0, "overbroad": 0})
        return result
    require(request["accounts"], "Explicit contributor accounts required for security assessment")
    seen = set()
    for account in request["accounts"]:
        shape(account, {"account_ref", "scope_refs", "access", "identity", "security", "role"},
              {"required_capabilities", "override_requested"})
        alias = reference(account["account_ref"])
        require(alias not in seen, "Combine a repeated account's CAP scopes before assessment")
        seen.add(alias)
        scopes = account["scope_refs"]
        require(isinstance(scopes, list) and 1 <= len(scopes) <= 100, "Explicit bounded CAP scopes required")
        scopes = sorted(reference(scope) for scope in scopes)
        require(len(set(scopes)) == len(scopes), "Duplicate CAP scope references")
        require(set(scopes) <= set(all_scopes), "Account scopes must belong to the proposal")
        access = account["access"]
        require(access in {"scoped", "all_items"}, "Supported Learning access scope required")
        require(access != "all_items" or account.get("override_requested") is True,
                "Unrestricted access requires an explicit request")
        required = codes(account.get("required_capabilities", []))
        duty = SCOPED_DUTY if access == "scoped" else ALL_ITEMS_DUTY
        row = {"account_ref": alias, "scope_refs": scopes, "required_duty": duty,
               "required_capabilities": sorted(required), "status": "unknown", "reason": "identity_unverified"}
        result["accounts"].append(row)
        identity = account["identity"]
        if identity is None:
            continue
        shape(identity, {"target", "account_ref", "source_ref", "observed_at", "identity_verified", "status", "identity_sha256"})
        require(isinstance(identity["identity_sha256"], str)
                and re.fullmatch(r"[a-f0-9]{64}", identity["identity_sha256"]), "Resolved identity digest required")
        fresh = attributed(identity, bound, now, max_age, alias)
        if not fresh or identity["identity_verified"] is not True or identity["status"] != "resolved_active":
            continue
        security = account["security"]
        row["reason"] = "effective_access_unverified"
        if security is None:
            continue
        shape(security, {"target", "account_ref", "source_ref", "observed_at", "identity_verified",
                         "complete", "effective_duties", "effective_capabilities", "effective_role_codes", "identity_sha256"})
        require(security["identity_sha256"] == identity["identity_sha256"], "Effective access identity mismatch")
        fresh = attributed(security, bound, now, max_age, alias)
        duties, capabilities, roles = (codes(security[key]) for key in
                                      ("effective_duties", "effective_capabilities", "effective_role_codes"))
        if not fresh or security["identity_verified"] is not True or security["complete"] is not True:
            continue
        if access == "scoped" and ALL_ITEMS_DUTY in duties:
            row.update(status="overbroad", reason="existing_unrestricted_access_requires_design_review")
            continue
        if duty in duties and required <= capabilities:
            row.update(status="existing", reason="required_effective_access_present")
            continue
        role = account["role"]
        row["reason"] = "assignable_role_unqualified"
        if role is None:
            continue
        shape(role, {"target", "source_ref", "observed_at", "role_code", "role_type", "assignable",
                     "approved", "approval_ref", "scope", "inheritance_complete", "duties", "capabilities"})
        fresh = attributed(role, bound, now, max_age)
        role_code = code(role["role_code"])
        reference(role["approval_ref"])
        role_duties, role_caps = codes(role["duties"]), codes(role["capabilities"])
        if (not fresh or role["role_type"] not in {"job", "data"} or role["assignable"] is not True
                or role["approved"] is not True or role["inheritance_complete"] is not True
                or role["scope"] != access or duty not in role_duties or not required <= role_caps
                or role_code.endswith("_DUTY")
                or (access == "scoped" and ALL_ITEMS_DUTY in role_duties)):
            continue
        if role_code in roles:
            row["reason"] = "assigned_role_and_effective_access_evidence_conflict"
            continue
        row.update(status="missing", reason="qualified_missing_assignment", role_code=role_code)
        result["assignments"].append({"account_ref": alias, "role_code": role_code,
                                      "required_duty": duty, "scope_refs": scopes})
    for row in result["accounts"]:
        if row["status"] in {"unknown", "overbroad"}:
            result["blockers"].append({"account_ref": row["account_ref"], "reason": row["reason"],
                "failure_class": "catalog_mismatch" if row["reason"] in {
                    "assignable_role_unqualified", "assigned_role_and_effective_access_evidence_conflict",
                    "existing_unrestricted_access_requires_design_review"} else "input_validation",
                "next_action": "Resolve the account/access evidence or qualify the approved role through the selected security workflow."})
    result["counts"] = {"accounts": len(seen), **{state: sum(row["status"] == state for row in result["accounts"])
                                                for state in ("existing", "missing", "overbroad")},
                        "blocked": len(result["blockers"])}
    result["status"] = ("blocked" if result["blockers"] else "ready_for_handoff"
                        if result["assignments"] else "no_assignments_required")
    result["next_step"] = ("Resolve the listed security blockers; CAP-only remains a separate choice."
                           if result["blockers"] else "Prepare only the missing assignments for the Common security workflow."
                           if result["assignments"] else "No security import is needed; verify the requested contributor access separately.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-stdin", required=True, action="store_true")
    parser.parse_args()
    try:
        result = assess(json.load(sys.stdin))
    except (ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({"status": "invalid_input", "failure_class": "input_validation",
                          "write_eligible": False, "side_effects": []}))
        return 2
    print(json.dumps(result, indent=2))
    return 2 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
