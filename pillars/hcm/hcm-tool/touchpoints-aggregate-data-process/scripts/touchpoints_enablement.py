"""Common Touchpoints enablement prerequisite; shared provider owns every write."""
from touchpoints_feedback_profiles import (
    BASE, PROVIDER, ProfileReadClient, profile_baseline, refresh_profiles,
)

CODE = "ORA_HRE_ENABLE_TOUCHPOINTS"
KEY = "touchpoints_enablement"
EVIDENCE = "touchpoints_enablement_evidence"
SOURCE = "pillars/hcm/hcm-tool/touchpoints-aggregate-data-process/references/touchpoints-enablement.md"


def baseline(state, attested):
    outcomes = state.get("task_outcomes", {})
    if not isinstance(outcomes, dict) or not isinstance(outcomes.get(KEY, {}), dict):
        raise ValueError("Invalid Touchpoints enablement outcome")
    # A failed refresh/write invalidates a previous Y receipt for continuation.
    source = {**state, EVIDENCE: {}} if outcomes.get(KEY, {}).get("issue") else state
    return profile_baseline(source, attested, codes=(CODE,), evidence_key=EVIDENCE)


def profile_administration_only(plan, state):
    """Reads and direct enable/disable operations must not depend on themselves."""
    requirements = state.get("task_requirements", {})
    request = requirements.get("profiles", {}) if isinstance(requirements, dict) else {}
    if not isinstance(request, dict):
        raise ValueError("Profile requirements must be an object")
    disable = request.get("code") == CODE and request.get("requested_value") == "N"
    if disable and plan["scope"]["selected_tasks"] != ["profiles"]:
        raise ValueError("Disabling Touchpoints conflicts with selected setup/execution tasks")
    return plan["scope"]["selected_tasks"] == ["profiles"] and (
        request.get("code") == CODE and request.get("requested_value") in ("Y", "N")
        or request.get("operation") in ("read", "status"))


def prerequisite(state, attested, consumers):
    result = baseline(state, attested)
    if result["satisfied"] and KEY not in state.get("runbook", {}).get("bindings", {}):
        return None
    return {
        "key": KEY, "name": "Enable Oracle Touchpoints", "owner_skill_id": PROVIDER,
        "execution_route": "profile-provider", "source_reference": SOURCE,
        "required_by": sorted(consumers),
        "disposition": "completed" if result["satisfied"] else "configure",
        "evidence": result["evidence"] if result["satisfied"] else {},
        # The global HR catalog association keeps this identity distinct from
        # Feedback's Performance Management profile task in the same Run Book.
        "catalog_identity": {"task_code": "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES",
                             "task_name": "Manage Administrator Profile Values",
                             "offering": "Global Human Resources", "functional_area": "Global Human Resources Common"},
        "requirements": {"level": "SITE", "desired_values": {CODE: "Y"},
                         "current_values": result["current_values"], "evidence": result["evidence"],
                         "read_before_preview": True, "mutate_only_non_y": True,
                         "read_required_before_mutation": not result["verified"],
                         "exact_write_approval_required": True, "readback_required": True,
                         "read_handoff": [{"profile_code": CODE, "method": "GET",
                                           "definition_path": BASE + CODE,
                                           "site_path": BASE + CODE + "/child/siteProfileOptionValues"}]},
    }


def refresh(state, client, reference):
    result = refresh_profiles(state, client, reference, codes=(CODE,), evidence_key=EVIDENCE)
    if KEY in result.get("task_outcomes", {}):
        result["task_outcomes"][KEY].pop("issue", None)
    return result


def main():
    import argparse
    import json
    from pathlib import Path
    from touchpoints_workflow import evaluate
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--live-read", action="store_true", help="Declared provider GET step only")
    parser.add_argument("--base-url")
    parser.add_argument("--reference")
    args = parser.parse_args()
    try:
        state = json.loads(args.input.read_text())
        plan = evaluate(state)
        if args.live_read:
            if state.get("run_status") in ("stopped", "paused", "abandoned"):
                raise ValueError("Stopped run cannot access tenant")
            if not args.base_url or state["environment"].rstrip("/") != args.base_url.rstrip("/"):
                raise ValueError("Profile read requires exact state environment URL")
            if not args.reference:
                raise ValueError("Provider verification reference is required")
            state = refresh(state, ProfileReadClient(args.base_url, codes=(CODE,)), args.reference)
            plan = evaluate(state)
        print(json.dumps({"state": state, "plan": plan, "external_writes": False}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "technical_failure", "user_action_required": False,
                          "message": "Touchpoints enablement check failed; reconcile provider evidence and target"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
