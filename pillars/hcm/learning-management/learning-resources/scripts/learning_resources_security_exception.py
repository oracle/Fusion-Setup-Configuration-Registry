"""Explicit local scope-preflight exception; never authentication or Fusion authorization."""
from datetime import datetime, timezone

WARNING = ("WARNING: Bypassing the Learning Resources data-scope preflight is not the intended route. "
           "Access remains unverified and Fusion may reject the operation. This does not bypass login, "
           "Fusion permissions, person/Set/DFF validation, or the separate creation approval.")


def apply_exception(result, context, assessment, evidence_root, decision, *, now=None):
    # Imported lazily to keep this temporary policy removable independently.
    from foundation_assessment import require, fields, identity, timestamp, verify_evidence, load_json, text
    from pathlib import Path
    fields(decision, "schemaVersion runId target requestFingerprint rowIds principal evidenceRef acceptedAt warning acknowledged decisionReference", "security bypass decision")
    identity(decision, context)
    require(decision["acknowledged"] is True and decision["warning"] == WARNING,
            "Explicit acknowledgement of the security bypass warning is required")
    require(text(decision["decisionReference"]), "Missing user decision reference")
    current = now or datetime.now(timezone.utc)
    require(timestamp(context["observedAfter"]) <= timestamp(decision["acceptedAt"]) <= current,
            "Stale bypass decision")
    rows = decision["rowIds"]
    require(isinstance(rows, list) and rows and all(text(r) for r in rows) and len(set(rows)) == len(rows), "Invalid bypass rows")
    paths = verify_evidence([decision["evidenceRef"]], Path(evidence_root).resolve())
    evidence = load_json(paths[0])
    require(evidence.get("evidenceType") == "learning_resources_access_assessment"
            and evidence.get("target") == context["target"]
            and set(evidence.get("rowIds", [])) == set(rows), "Bypass evidence scope mismatch")
    require(evidence.get("principal") == decision["principal"]
            and isinstance(decision["principal"], dict)
            and text(decision["principal"].get("userName"))
            and decision["principal"].get("active") is True
            and evidence.get("privilegeOutcome") == "satisfied", "Login and functional privileges cannot be bypassed")
    require(timestamp(context["observedAfter"]) <= timestamp(evidence["evidenceTimestamp"]) <= timestamp(decision["acceptedAt"]), "Bypass requires current evidence followed by a user decision")
    allowed = {"security_profile_scope_not_satisfied", "fresh_readback_incomplete",
               "scope:profile_readback_empty", "scope:profile_readback_incomplete",
               "scope:profile_mapping_unverified", "scope:scope_role_resolution_unverified",
               "scope:assigned_scope_role_selection_required", "scope:security_profile_scope_missing"}
    diagnostics = set(evidence.get("diagnostics", []))
    require(evidence.get("outcome") in {"blocked", "unverified"}
            and "security_profile_scope_not_satisfied" in diagnostics and diagnostics <= allowed,
            "Only a local scope-preflight gap can be bypassed; auth, denied reads and other failures cannot")
    observations = [o for o in assessment["observations"] if o["dependency"] == "functional_access"
                    and set(o["rowIds"]) == set(rows) and o["evidenceRefs"] == [decision["evidenceRef"]]]
    require(len(observations) == 1, "Bypass must reference the actual unresolved access observation")
    require(observations[0]["outcome"] == evidence["outcome"], "Bypass observation outcome mismatch")
    require(all(r["resourceType"] == evidence.get("resourceType") for r in context["rows"] if r["rowId"] in rows), "Bypass resource type mismatch")
    waived = [i for i in result["issues"] if i["dependency"] == "functional_access"
              and i["scope"] == observations[0]["scope"] and i["rowId"] in rows]
    require({i["rowId"] for i in waived} == set(rows), "Bypass does not match unresolved security checks")
    remaining = [i for i in result["issues"] if i not in waived]
    blocked = {i["rowId"] for i in remaining}
    order = [r["rowId"] for r in context["rows"]]
    return {**result, "status": "blocked" if blocked else "assessed_with_bypass",
            "issues": remaining, "bypassedChecks": [{**i, "outcome": "bypassed", "originalOutcome": i["outcome"]} for i in waived],
            "securityBypassDecision": decision, "warnings": [WARNING],
            "eligibleRowIds": [r for r in order if r not in blocked],
            "blockedRowIds": [r for r in order if r in blocked],
            "executionAuthorized": False, "businessReadinessVerified": False}
