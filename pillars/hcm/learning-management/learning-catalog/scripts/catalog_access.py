"""Catalog-local access assessment. Evidence is not a write authorization.

No transport, role grants, login, or arbitrary privilege inference lives here.
Delivered-role mappings belong to each task's reviewed access contract.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path

AREA = Path(__file__).resolve().parents[1]
TASKS = frozenset({"manage-categories", "manage-courses", "manage-events", "manage-learning-paths",
                   "manage-official-communities", "manage-self-paced-learning", "manage-topics"})
MAX_AGE = timedelta(minutes=15)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contract(task):
    if task not in TASKS:
        raise ValueError("Unsupported Learning Catalog task")
    return json.loads((AREA / task / "references/access-contract.json").read_text(encoding="utf-8"))


def binding(request):
    """Bind all business values, selected rows and context, not only a title."""
    required = ("environment", "host", "principal", "task", "operation", "runbook_ref")
    if any(not isinstance(request.get(k), str) or not request[k].strip() for k in required):
        raise ValueError("Exact environment, host, principal, task, operation and Run Book required")
    contract(request["task"])
    return {**{k: request[k] for k in required}, "request_fingerprint": fingerprint(request)}


def result(requirement, status, source, next_action, **facts):
    return {"requirement": requirement, "status": status, "source": source,
            "next_action": next_action, **facts}


def validate_envelope(request, evidence, now=None):
    """Check provenance/binding; does not authenticate a user-supplied report."""
    now = now or datetime.now(timezone.utc)
    if not isinstance(evidence, dict):
        return False
    try:
        start = datetime.fromisoformat(evidence["checked_at"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(evidence["expires_at"].replace("Z", "+00:00"))
        return (evidence.get("binding") == binding(request)
                and bool(start.tzinfo and end.tzinfo)
                and start <= now < end <= start + MAX_AGE
                and now - start <= MAX_AGE)
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def assess_access(request, evidence=None, now=None):
    policy = contract(request["task"])
    source = str(AREA / request["task"] / "references/access-contract.json")
    unknown = lambda why: result("functional_access", "unverified", source, why)
    if request["operation"] not in policy["operations"]:
        return result("functional_access", "unsupported", source, "Use a task-supported operation")
    if not validate_envelope(request, evidence, now):
        return unknown("Access evidence is missing, stale or bound to another request; collect current principal/target/request-bound evidence")
    identity = evidence.get("identity", {})
    if (not isinstance(identity, dict) or identity.get("userName") != request["principal"]
            or identity.get("source") != "verified_oauth_subject"):
        return unknown("Identity evidence is unverified; verify the signed-in principal before interpreting any audit")
    # Prefer explicit operation evidence, including denials, over role inference.
    # These are independently obtained audit rows, not caller-supplied verified flags.
    audit = evidence.get("access_audit", {})
    if audit:
        if (not isinstance(audit, dict) or audit.get("owner") != "hcm-security" or not audit.get("report_reference")
                or not isinstance(audit.get("rows"), list)):
            return unknown("Obtain an attributable HCM security audit with exact resource/action rows")
        rows = [r for r in audit["rows"] if isinstance(r, dict)
                and r.get("userName") == request["principal"]
                and r.get("resource") == policy["resource"]
                and r.get("operation") == request["operation"]]
        if any(r.get("decision") == "deny" for r in rows):
            return result("functional_access", "missing", audit["report_reference"],
                          "Route the explicit denial to the security owner; do not grant roles here")
        if rows and all(r.get("decision") == "allow" for r in rows):
            scoped = policy.get("all_items_privileges", []) + policy.get("default_cap_privileges", [])
            privileges = [r["privilege"] for r in rows if r.get("privilege") in scoped]
            return result("functional_access", "satisfied", audit["report_reference"],
                          "Assess data scope and loader access separately", basis="effective_access_audit",
                          privilege=privileges[0] if privileges else None, checked_at=evidence["checked_at"])
        if rows:
            return unknown("Audit result is indeterminate")
    identity = evidence.get("identity", {})
    scim = evidence.get("scim", {})
    if (not isinstance(scim, dict) or identity.get("userName") != request["principal"]
            or identity.get("source") != "verified_oauth_subject"
            or scim.get("resource") != "/hcmRestApi/scim/Users"
            or scim.get("userName") != request["principal"]
            or scim.get("active") is not True or scim.get("complete") is not True
            or not isinstance(scim.get("roles"), list)):
        return unknown("Role evidence is unavailable or incomplete; verify the signed-in identity and complete exact-user SCIM role read")
    role_codes = set(x for x in scim["roles"] if isinstance(x, str))
    for grant in policy["delivered_roles"]:
        if (grant["role"] in role_codes and request["operation"] in grant["operations"]
                and ("association_operations" not in grant or request.get("association_operation") in grant["association_operations"])):
            return result("functional_access", "satisfied", grant["source"],
                          "Assess data scope and loader access separately", basis="delivered_role",
                          role=grant["role"], privilege=grant["privilege"],
                          checked_at=evidence["checked_at"])
    if not policy["delivered_roles"]:
        return unknown("Implementation mapping gap: this task has no documented delivered-role mappings; access is unverified, not denied. Route mapping review to the task owner or use existing attributable effective-access evidence")
    if not any(request["operation"] in grant["operations"] for grant in policy["delivered_roles"]):
        return unknown("This operation has no automatic delivered-role mapping; retain its operation-specific gates and obtain attributable effective-access evidence from the security owner")
    return unknown("Complete role evidence has no supported match for this operation; effective access remains unverified. The security owner must resolve custom-role or inherited access; do not infer denial")


def assess_scope(request, access, cap=None, object_access=None, now=None):
    """Only raw current CAP/object facts; readability never supplies membership."""
    policy = contract(request["task"])
    if access.get("status") != "satisfied":
        return result("object_scope", "unverified", "functional access", "Resolve functional access first")
    if (object_access and validate_envelope(request, object_access, now)
            and object_access.get("owner") == "hcm-security" and object_access.get("report_reference")
            and object_access.get("object_key") == request.get("object_key") and request.get("object_key")
            and object_access.get("operation") == request["operation"] and object_access.get("decision") == "deny"):
        return result("object_scope", "missing", object_access["report_reference"], "Resolve explicit object-scope denial")
    if request["operation"] == "create" and policy["scope"] == "creator":
        return result("object_scope", "satisfied", policy["scope_source"],
                      "Verify attempted creator-manager assignment after creation", basis="new_object")
    if access.get("privilege") in policy.get("all_items_privileges", []):
        return result("object_scope", "satisfied", access["source"], "Keep learner access separate", basis="all_items")
    if policy["scope"] == "cap" and cap:
        if (cap.get("complete") is True and cap.get("active") is True
                and cap.get("number") == request.get("cap_number")
                and validate_envelope(request, cap, now)):
            if cap.get("isSystemDefault") is True and access.get("privilege") in policy.get("default_cap_privileges", []):
                return result("object_scope", "satisfied", policy["scope_source"],
                              "Keep learner access separate", basis="default_cap")
            if request["principal"] in cap.get("contributors", []):
                return result("object_scope", "satisfied", cap.get("source", "CAP contributor read"),
                              "Keep learner access separate", basis="contributor")
    community_subtypes = {"manage-official-communities": "ORA_OFFICIAL_COMMUNITY",
                          "manage-topics": "ORA_TOPIC_COMMUNITY", "manage-categories": "ORA_CATEGORY_COMMUNITY"}
    association_change = (request.get("association_operation") in ("add", "remove", "feature")
                       and request.get("operation") == ("topic_relationship" if request.get("task") == "manage-categories" else "catalog_relationship")
                       and bool(request.get("target_key")))
    expected_manager_source = "CanManageLearningItemUtil.canManage" if association_change else "CommunitiesSecurityUtil.canManageCommunity"
    if (request["task"] in community_subtypes and (request["operation"] == "update" or association_change)
            and access.get("privilege") == "ORA_WLF_MANAGE_CATALOG_LEARNING_COMMUNITY"
            and object_access and validate_envelope(request, object_access, now)
            and (object_access.get("community_subtype") == community_subtypes[request["task"]]
                 or not association_change and request["task"] == "manage-official-communities" and "community_subtype" not in object_access)
            and object_access.get("owner") == "learning-catalog.community-manager"
            and object_access.get("source") == expected_manager_source
            and object_access.get("object_key") == request.get("object_key") and request.get("object_key")
            and object_access.get("principal") == request["principal"]
            and object_access.get("operation") == request["operation"]
            and (not association_change or object_access.get("target_key") == request["target_key"])
            and object_access.get("identity_source") == "exact_scim_worker"
            and object_access.get("complete") is True):
        person = object_access.get("person_id")
        rows = object_access.get("manager_rows", [])
        if (isinstance(person, str) and person and isinstance(rows, list)
                and any(isinstance(row, dict) and str(row.get("userAccessPersonId")) == person
                        and row.get("userAccessType") == "ORA_CMNTY_MANAGER"
                        and row.get("userAccessStatus") == "ORA_ASSN_REC_ACTIVE" for row in rows)):
            return result("object_scope", "satisfied", object_access["source"],
                          "Retain exact current principal and active manager evidence", basis="community_manager")
    if (object_access and validate_envelope(request, object_access, now)
            and object_access.get("owner") == "hcm-security"
            and object_access.get("report_reference")
            and object_access.get("object_key") == request.get("object_key")
            and bool(request.get("object_key"))
            and object_access.get("operation") == request["operation"]):
        decision = object_access.get("decision")
        if decision in ("allow", "deny"):
            return result("object_scope", "satisfied" if decision == "allow" else "missing",
                          object_access["report_reference"], "Retain exact object and operation scope")
    return result("object_scope", "unverified", policy["scope_source"],
                  ("Verify the current user has community-management privilege and active manager membership, or exact object-management evidence"
                   if request["task"] == "manage-official-communities" else
                   "Obtain exact CAP contribution or object-management evidence; a readable item is insufficient"))
