"""Process outcomes for the ABO CLI; these never authorize a workflow transition."""
from typing import Any, Mapping


UNCERTAIN = {
    "unknown", "indeterminate", "cpq_indeterminate", "cpq_possibly_submitted",
    "adaptive_search_indeterminate", "adaptive_search_possibly_submitted",
    "adaptive_initialization_indeterminate", "adaptive_initialization_possibly_submitted",
    "prerequisite_update_indeterminate", "dispatch_indeterminate",
    "adaptive_possibly_submitted", "initialization_possibly_submitted",
}
FAILED = {
    "failed", "blocked", "error", "cpq_not_completed", "cpq_preflight_failed",
    "cpq_verification_failed", "adaptive_search_failed",
    "adaptive_search_not_eligible_for_ess", "adaptive_initialization_failed",
    "adaptive_initialization_preparation_failed", "adaptive_preparation_failed",
    "adaptive_preparation_preparation_failed", "preparation_failed",
    "prerequisite_update_verification_failed", "prerequisite_update_verification_blocked",
    "prerequisite_update_final_preflight_blocked", "blocked_before_adaptive_search_publish",
}
STOPPED = {
    "cancelled", "expired", "stopped", "monitoring_timeout",
    "adaptive_search_monitoring_timeout", "adaptive_preparation_cancelled",
    "adaptive_preparation_expired", "adaptive_initialization_cancelled",
    "adaptive_initialization_expired", "adaptive_initialization_consumed",
}
WAITING = {
    "pending", "incomplete", "in_progress", "submitted", "approval_required",
    "handoff_required", "reserved", "cpq_submitted", "cpq_completed",
    "cpq_workbook_handoff", "cpq_core_handoff", "adaptive_load_submitted",
    "adaptive_workbook_handoff", "adaptive_load_validation_required",
    "initialization_workbook_handoff", "initialization_load_validation_required",
    "validation_required", "awaiting_approval",
    "adaptive_initialization_required", "adaptive_initialization_submitted",
    "awaiting_cpq_preparation_approval", "awaiting_adaptive_preparation_approval",
    "awaiting_adaptive_initialization_approval", "awaiting_adaptive_search_approval",
    "awaiting_adaptive_monitoring_choice", "awaiting_ess_approval",
    "adaptive_search_monitoring", "adaptive_search_manual", "ess_pending_or_failed",
    "waiting_for_adaptive_search_publish", "adaptive_search_succeeded_ess_submission_required",
    "requires_process_selection", "requires_prerequisite_update",
    "requires_cpq_abo_prerequisite_update", "requires_subscription_coverage_prerequisite_update",
    "ready_for_cpq_write_route", "requires_abo_delta_action_library_function_recovery",
}
SUCCEEDED = {"completed", "succeeded", "success", "verified", "ready", "already_configured"}


def command_outcome(result: Mapping[str, Any], *, command: str) -> tuple[str, int]:
    """Classify only declared result fields, never presentation text or arbitrary children.

    Persisted handoffs and pending results are continuations. An uncertain
    submission requires reconciliation; no exit status authorizes retrying it.
    """
    statuses = {str(result.get(key, "")).casefold() for key in ("status", "workflow_status")}
    observations = [result]
    observations.extend(result[key] for key in ("ess_sync", "adaptive_search", "initialization_status")
                        if isinstance(result.get(key), Mapping))
    observed_states = {str(value.get("state", "")).casefold() for value in observations}
    observed_states.add(str(result.get("data_loader_status", "")).casefold())
    handoff = result.get("core_data_loader_handoff")
    approved_handoff = (
        command == "submit-data-load" and result.get("status") == "handoff_required"
        and isinstance(handoff, Mapping)
        and handoff.get("kind") == "submit_approved_persisted_load"
        and result.get("workflow_status") in {
            "cpq_possibly_submitted", "adaptive_possibly_submitted", "initialization_possibly_submitted"
        }
    )
    # 26.10 reserves the submission before returning Core's approved-ZIP handoff.
    # Only that command's immediate handoff is expected; resume cannot replay it.
    if (statuses & UNCERTAIN and not approved_handoff) or observed_states & UNCERTAIN:
        return "reconciliation_required", 1
    if statuses & FAILED or observed_states & {"failed", "error", "cancelled", "canceled"}:
        return "failed", 1
    for value in observations:
        if value.get("terminal") is True:
            success = (value.get("success") is True or
                       (value.get("state") == "SUCCEEDED" and value.get("eligible_for_ess") is not False))
            if not success:
                return "failed", 1
    if statuses & STOPPED:
        if command.startswith("cancel-") and ("cancelled" in statuses or any(
                state.endswith("_cancelled") for state in statuses)):
            return "succeeded", 0
        return "stopped", 1
    # Persisted Core Data Loader handoffs remain continuations. Earlier failure
    # evidence has already taken precedence.
    if "core_data_loader_handoff" in result:
        return "waiting", 0
    if statuses & WAITING:
        return "waiting", 0
    if statuses & SUCCEEDED:
        return "succeeded", 0
    return "reconciliation_required", 1


def with_command_outcome(result: Mapping[str, Any], *, command: str) -> dict[str, Any]:
    outcome, exit_code = command_outcome(result, command=command)
    return {**result, "command_outcome": outcome, "command_exit_code": exit_code,
            "automatic_retry_allowed": False}
