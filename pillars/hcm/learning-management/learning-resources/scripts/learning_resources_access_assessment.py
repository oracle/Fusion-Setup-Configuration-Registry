"""Compose the two read-only access assessors into foundation evidence."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


REQUIRED_PRIVILEGES = {"WLF_MANAGE_TRAINING_RESOURCES", "WLF_MANAGE_TRAINING_RESOURCES_DATA"}
RESOURCES = {"learningTrainingSuppliers", "learningClassrooms", "learningInstructors"}


def _time(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Evidence timestamp must be a nonblank string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Evidence timestamp requires a timezone")
    return parsed


def compose(role_access, data_role_access, *, target, resource_type, row_ids, observed_after=None, now=None):
    now = now or datetime.now(timezone.utc)
    rows = list(dict.fromkeys(row_ids))
    reasons = []
    if resource_type not in RESOURCES:
        reasons.append("unsupported_resource_type")
    if role_access.get("target", "").rstrip("/") != target.rstrip("/") or data_role_access.get("target", "").rstrip("/") != target.rstrip("/"):
        reasons.append("target_mismatch")
    if role_access.get("principal") != data_role_access.get("principal") or not role_access.get("principal"):
        reasons.append("principal_mismatch")
    if set(role_access.get("requiredPrivileges", [])) != REQUIRED_PRIVILEGES:
        reasons.append("required_privilege_set_mismatch")
    if role_access.get("outcome") != "satisfied":
        reasons.append("functional_privileges_not_satisfied")
    if data_role_access.get("outcome") != "satisfied":
        reasons.append("security_profile_scope_not_satisfied")
        reasons.extend("scope:" + str(d) for d in data_role_access.get("diagnostics", []))
    if role_access.get("resourceType") != resource_type or data_role_access.get("resourceType") != resource_type:
        reasons.append("resource_type_mismatch")
    if set(role_access.get("affectedRowIds", [])) != set(rows):
        reasons.append("functional_row_scope_mismatch")
    if set(data_role_access.get("affectedRowIds", [])) != set(rows):
        reasons.append("row_scope_mismatch")
    timestamps = []
    for evidence in (role_access, data_role_access):
        try:
            timestamps.append(_time(evidence["evidenceTimestamp"]))
        except (KeyError, TypeError, ValueError):
            reasons.append("invalid_evidence_timestamp")
    cutoff = None
    if observed_after is None:
        reasons.append("evidence_cutoff_required")
    else:
        try:
            cutoff = _time(observed_after)
            if cutoff > now:
                reasons.append("invalid_evidence_cutoff")
        except (AttributeError, TypeError, ValueError):
            reasons.append("invalid_evidence_cutoff")
    if timestamps and (any(t > now for t in timestamps) or (cutoff and any(t < cutoff for t in timestamps))):
        reasons.append("stale_or_future_evidence")
    required_refs = {ref.get("type") for ref in data_role_access.get("evidenceReferences", []) if isinstance(ref, dict)}
    delivered_kind = "delivered_supplier_access" if resource_type == "learningTrainingSuppliers" else "delivered_resource_access"
    delivered_resource = (resource_type in RESOURCES
        and role_access.get("privilegeEvidenceSource") == "delivered_role"
        and role_access.get("principal", {}).get("active") is True
        and any(r.get("roleCode", "").casefold() == "ora_wlf_learning_specialist_job" for r in role_access.get("assignedRoles", []))
        and {"user_role_assignment", delivered_kind} <= required_refs
        and any(s.get("basis") == "fdd_v7_" + delivered_kind and s.get("compliant") is True
                for s in data_role_access.get("securityProfileScopeResults", [])))
    if not delivered_resource and not {"user_role_assignment", "security_profile_mapping_action", "hcm_data_role_profile_readback"} <= required_refs:
        reasons.append("fresh_readback_incomplete")
    if resource_type == "learningInstructors":
        visible_rows = {r.get("rowId") for r in data_role_access.get("rowVisibility", [])
                        if r.get("status") == "satisfied" and r.get("source") == "workersLov"}
        if not set(rows) <= visible_rows:
            reasons.append("instructor_person_visibility_not_satisfied")
    outcome = "satisfied" if not reasons else ("blocked" if any("not_satisfied" in r for r in reasons) else "unverified")
    # A composite is only as fresh as its oldest component (v1 shape unchanged).
    observed = min(timestamps).isoformat().replace("+00:00", "Z") if timestamps else now.isoformat().replace("+00:00", "Z")
    return {"schemaVersion": 1, "evidenceType": "learning_resources_access_assessment",
            "target": target, "resourceType": resource_type, "rowIds": rows,
            "principal": role_access.get("principal"),
            "requiredPrivileges": sorted(REQUIRED_PRIVILEGES),
            "privilegeOutcome": role_access.get("outcome", "unverified"),
            "scopeOutcome": data_role_access.get("outcome", "unverified"),
            "personVisibility": data_role_access.get("rowVisibility", []),
            "assignedRoleEvidence": role_access.get("assignedRoles", []),
            "securityProfileScopeResults": data_role_access.get("securityProfileScopeResults", []),
            "outcome": outcome, "diagnostics": sorted(set(reasons)), "evidenceTimestamp": observed,
            "nextAction": "Continue foundation assessment" if outcome == "satisfied" else
                          data_role_access.get("nextAction") or role_access.get("nextAction") or "Reassess access"}


def observation(evidence, evidence_path):
    content = Path(evidence_path).read_bytes()
    outcome = evidence["outcome"]
    return {"dependency": "functional_access", "scope": "learning-resource-management",
            "mandatory": True, "applicable": True if outcome == "satisfied" else None,
            "provider": "learning_resources_access_assessment", "target": evidence["target"],
            "observedAt": evidence["evidenceTimestamp"], "rowIds": evidence["rowIds"],
            "evidenceRefs": [{"path": Path(evidence_path).name,
                              "sha256": hashlib.sha256(content).hexdigest()}],
            "outcome": outcome, "reason": "Composite privilege and HCM Data Role assessment",
            "nextAction": evidence["nextAction"] if outcome != "satisfied" else ""}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role-access-evidence", required=True)
    parser.add_argument("--data-role-evidence", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--resource-type", required=True, choices=sorted(RESOURCES))
    parser.add_argument("--row-id", action="append", required=True)
    parser.add_argument("--observed-after", required=True, help="Current assessment start, before collecting either component")
    parser.add_argument("--output", required=True)
    parser.add_argument("--observation-output")
    args = parser.parse_args(argv)
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8-sig"))
    result = compose(load(args.role_access_evidence), load(args.data_role_evidence), target=args.target,
                     resource_type=args.resource_type, row_ids=args.row_id,
                     observed_after=args.observed_after)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.observation_output:
        Path(args.observation_output).write_text(json.dumps(observation(result, output), indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["outcome"] == "satisfied" else 1


if __name__ == "__main__":
    raise SystemExit(main())
