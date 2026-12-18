"""Prepare a narrow FSCR HDL External ID follow-up; no external operations."""
from __future__ import annotations

from library_goal_create_payload import verify_created_goal


def prepare_fscr_repair(*, expected, observed, load_evidence, capability,
                        environment, evidence_ref):
    """Return one PATCH row only for a verified inactive omitted-ID create.

    Core Data Loader still owns capture, preview, approval and upload. The
    owning Goal Library task must confirm these inputs from current Core status,
    registered-object metadata and a fresh exact Library Goal read.
    """
    if (not isinstance(expected, dict) or "GoalExternalId" in expected
            or not isinstance(observed, dict) or not isinstance(load_evidence, dict)
            or not isinstance(capability, dict) or not evidence_ref):
        raise ValueError("Verified omitted-ID create and current capability required")
    if (load_evidence.get("source") != "core.data-loader"
            or load_evidence.get("environment") != environment
            or load_evidence.get("status") != "Succeeded"
            or type(load_evidence.get("loaded_count")) is not int
            or load_evidence["loaded_count"] != 1
            or type(load_evidence.get("failed_count")) is not int
            or load_evidence["failed_count"] != 0
            or not str(load_evidence.get("request_id", "")).isdigit()
            or not isinstance(load_evidence.get("successful_goal_ids"), list)
            or len(load_evidence["successful_goal_ids"]) != 1
            or not load_evidence.get("evidence_ref")):
        raise ValueError("One completed Core create is required")
    if (capability.get("environment") != environment
            or capability.get("businessObject") != "libraryGoals"
            or capability.get("objectType") != "ADF_REST"
            or capability.get("operation") != "update"
            or capability.get("updateSupported") is not True
            or capability.get("section") != "libraryGoals"
            or capability.get("keyAttribute") != "GoalId"
            or capability.get("externalIdAttribute") != "GoalExternalId"
            or capability.get("actionAttribute") != "RestAction"
            or capability.get("actionValue") != "PATCH"
            or type(capability.get("externalIdMaxLength")) is not int):
        raise ValueError("Current registered FSCR HDL update contract required")
    goal_id = observed.get("GoalId")
    if (not str(goal_id).isdigit() or int(goal_id) < 1
            or str(goal_id) != str(load_evidence["successful_goal_ids"][0])
            or observed.get("StatusCode") != "I"
            or observed.get("TypeCode") not in {"PERFORMANCE", "DEVELOPMENT"}
            or expected.get("TypeCode") != observed["TypeCode"]
            or len(str(goal_id)) > capability["externalIdMaxLength"]):
        raise ValueError("Exact inactive goal identity does not support repair")
    mismatches = [item for item in verify_created_goal(expected, observed)
                  if item["field"] != "GoalExternalId"]
    if mismatches:
        raise ValueError("Created business values differ: " + ", ".join(item["field"] for item in mismatches))
    if observed.get("GoalExternalId") not in (None, ""):
        raise ValueError("Existing nonblank External ID must be preserved")
    return {
        "provider": "fscr_hdl", "stage": "repair_prepared",
        "environment": environment, "goal_id": str(goal_id),
        "create_request_id": str(load_evidence["request_id"]),
        "load_evidence_ref": load_evidence["evidence_ref"],
        "owner_evidence_ref": evidence_ref,
        "business_object": "libraryGoals", "section": "libraryGoals",
        "next_rows": [{"RestAction": "PATCH", "GoalId": str(goal_id),
                       "GoalExternalId": str(goal_id)}],
        "create_replay_allowed": False,
    }
