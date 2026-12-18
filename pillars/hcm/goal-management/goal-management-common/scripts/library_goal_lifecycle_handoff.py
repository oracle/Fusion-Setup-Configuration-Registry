"""Validate the lifecycle follow-up record before a Library Goal task handoff.

This is a local, read-only guard. It does not authorize or perform activation.
"""

import argparse
import json
from pathlib import Path


def prepare_create_operations(*, type_code, source_status_intent, create_status,
                              identity_finalization_required,
                              downstream_requires_active=False,
                              activation_choice="pending"):
    """Prepare nested library-create scope before plan review; no I/O or approval.

    Status/capability inputs come from the selected provider's validated plan.
    Optional activation remains a choice, never an approved pending mutation.
    Existing approved plans must use normal plan review rather than replacement.
    """
    if type_code not in {"PERFORMANCE", "DEVELOPMENT"}:
        raise ValueError("type_code must be PERFORMANCE or DEVELOPMENT")
    if source_status_intent not in {"omitted", "active", "inactive"}:
        raise ValueError("source_status_intent must be omitted, active, or inactive")
    if create_status not in {"I", "A"}:
        raise ValueError("Verified provider create status is required")
    if (type(identity_finalization_required) is not bool
            or type(downstream_requires_active) is not bool):
        raise ValueError("Verified identity and dependency flags must be boolean")
    if activation_choice not in {"pending", "activate", "retain_inactive"}:
        raise ValueError("Invalid activation choice")
    required_active = source_status_intent == "active" or downstream_requires_active
    if source_status_intent == "inactive":
        if required_active or activation_choice == "activate" or create_status != "I":
            raise ValueError("Explicit inactive intent conflicts with active outcome; clarify before preview")
        activation_choice = "retain_inactive"
    if required_active and activation_choice == "retain_inactive":
        raise ValueError("Required active outcome conflicts with retaining inactive; clarify before preview")
    if identity_finalization_required and create_status != "I":
        raise ValueError("Staged identity finalization requires inactive creation")
    activate = required_active or activation_choice == "activate"
    if create_status == "A" and activation_choice == "retain_inactive":
        raise ValueError("Provider create status conflicts with retaining inactive")
    activities = ["Create library goal and verify successful-create correlation"]
    if identity_finalization_required:
        activities.append("Finalize External ID only if blank; verify approved identity")
    if activate and create_status == "I":
        activities.append("Activate verified library goal and verify active status")
    activities.append("Verify final business fields, identity and lifecycle; review task completion")
    return {
        "type_code": type_code,
        "source_status_intent": source_status_intent,
        "downstream_requires_active": downstream_requires_active,
        "activation_choice": "activate" if activate else activation_choice,
        "activation_optional": (create_status == "I" and not activate
                                and activation_choice == "pending"),
        "operations": [{"sequence": index, "activity": activity}
                       for index, activity in enumerate(activities, start=1)],
    }


def validate_handoff(record):
    if record.get("source_status_intent") not in {"omitted", "active", "inactive"}:
        raise ValueError("source_status_intent must be omitted, active, or inactive")
    goals = record.get("verified_creates")
    if not isinstance(goals, list) or not goals:
        raise ValueError("verified_creates must contain at least one newly created goal")
    expected_type = record.get("type_code")
    if expected_type not in {"PERFORMANCE", "DEVELOPMENT"}:
        raise ValueError("type_code must be PERFORMANCE or DEVELOPMENT")
    identities = set()
    for goal in goals:
        goal_id = goal.get("GoalId")
        external_id = goal.get("GoalExternalId")
        if goal_id is None or not isinstance(external_id, str) or not external_id.strip():
            raise ValueError("Verified GoalId and nonblank GoalExternalId are required")
        expected_id = goal.get("approved_external_id", str(goal_id))
        if external_id != expected_id:
            raise ValueError("External ID must match approved identity intent")
        if goal.get("TypeCode") != expected_type:
            raise ValueError("verified goal type does not match the task")
        if goal.get("StatusCode") not in {"I", "A"}:
            raise ValueError("each created goal needs a verified lifecycle status")
        if goal.get("verification_result") != "passed" or not goal.get("created_in_this_run"):
            raise ValueError("only verified successful creates from this run are eligible")
        if not goal.get("GoalName") or not goal.get("verification_ref"):
            raise ValueError("goal name and verification evidence are required")
        identity = (goal["TypeCode"], goal["GoalName"])
        if identity in identities:
            raise ValueError("duplicate exact goal identity")
        identities.add(identity)

    inactive = [goal for goal in goals if goal["StatusCode"] == "I"]
    if record["source_status_intent"] == "inactive" and len(inactive) != len(goals):
        raise ValueError("Explicit inactive intent requires every created goal to remain inactive")
    intent = record["source_status_intent"]
    required_active = intent == "active" or bool(record.get("downstream_requires_active"))
    if intent == "inactive" and record.get("downstream_requires_active"):
        raise ValueError("explicit inactive intent conflicts with active dependency")
    if inactive and intent == "omitted":
        if record.get("activation_choice") not in {"pending", "activate", "retain_inactive"}:
            raise ValueError("omitted status requires an explicit activation-choice record")
        if not record.get("handoff_choice_text"):
            raise ValueError("handoff must offer activation or retaining inactive")
        if record["activation_choice"] == "pending" and not all(
            term in record["handoff_choice_text"].lower() for term in ("activate", "inactive")
        ):
            raise ValueError("pending choice must present both lifecycle options")
    if required_active and inactive and record.get("activation_choice") == "retain_inactive":
        raise ValueError("required active outcome cannot be retained inactive")
    unresolved_optional_choice = bool(
        inactive and intent == "omitted"
        and record.get("activation_choice") != "retain_inactive"
    )
    staged = record.get("native_identity_finalization")
    if staged is not None:
        from library_goal_native_identity import validate
        validate(staged)
        if staged.get("stage") != "verified_complete":
            raise ValueError("Native identity finalization must be verified before handoff")
        if staged["binding"]["type_code"] != expected_type or staged.get("observed_ids") != {
            goal["GoalName"]: str(goal["GoalId"]) for goal in goals
        }:
            raise ValueError("Native finalization scope differs from lifecycle handoff")
    return {
        "creation_complete": True,
        "lifecycle_ready": not (required_active and inactive or unresolved_optional_choice),
        "activation_follow_up": unresolved_optional_choice,
        "verified_goal_count": len(goals),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="Persisted task lifecycle follow-up JSON")
    args = parser.parse_args()
    result = validate_handoff(json.loads(args.record.read_text(encoding="utf-8")))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
