"""Local proposal gates and post-save ESS handoff; no network or submission."""
from __future__ import annotations

import copy
import hashlib
import json
import re


RECONCILE_JOB = {
    "job_definition_name": "ReconcileLearningOrgJob",
    "job_package_name": "/oracle/apps/ess/hcm/engagement/videoshare",
    "description": "Processes the learning organization and reconciles the participants list.",
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def intake_participant_choices(intake, decisions=None):
    """Count supplied rules, not resolved people; never treat unresolved as empty."""
    decisions = decisions or {}
    choices = []
    for root in intake["roots"]:
        ref = root["row_ref"]
        count = sum(row.get("parent_ref") == ref and row.get("role") == "participantCriteria"
                    for row in intake.get("members", []))
        count += sum(row.get("parent_ref") == ref for field in ("analysis_criteria", "unresolved_participant_criteria")
                     for row in intake.get(field, []))
        choices.append(participant_choice(ref, root["values"]["RestAction"], count, decisions.get(ref)))
    return choices


def title_uniqueness(roots, target, evidence=None):
    """Check target-bound title-validation receipts from the selected lookup.

    The title GET adapter records its conservative comparison policy and complete
    accessible collection scope. It does not prove global database uniqueness.
    A partial tenant search cannot produce a passing receipt.
    """
    checked = []
    for root in roots:
        values = root["values"]
        if values.get("RestAction") == "PATCH" and "title" not in values:
            continue
        title = values.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("A proposed create or title update requires a nonblank title.")
        receipt = (evidence or {}).get(root["row_ref"], {})
        identity = {field: values[field] for field in ("learningOrganizationId", "learningOrganizationNumber") if field in values}
        if (not target or receipt.get("target") != target or receipt.get("title") != title
                or receipt.get("operation") != values.get("RestAction")
                or receipt.get("existing_identity", {}) != identity
                or receipt.get("complete") is not True or not receipt.get("source_ref")
                or not receipt.get("product_rules_ref") or not receipt.get("checked_at")
                or receipt.get("proposal_sha256") != digest(roots)):
            raise ValueError(f"Group {root['row_ref']}: title uniqueness is not verified. Run the title GET adapter for complete target-bound lookup evidence; an optional title hint is insufficient.")
        if type(receipt.get("conflict_count")) is not int or receipt["conflict_count"] < 0:
            raise ValueError("Title validation requires an authoritative conflict count.")
        if receipt["conflict_count"]:
            raise ValueError(f"Group {root['row_ref']}: duplicate title under the recorded comparison policy; correct the title or explicitly revise the requested operation.")
        checked.append(root["row_ref"])
    return checked


def participant_choice(root_ref, operation, participant_count, decision=None):
    """A choice is explicit user intent, retained by the workflow per input root."""
    if decision not in {None, "add_participants", "create_without_participants", "cancel"}:
        raise ValueError("Unknown participant decision.")
    if decision == "cancel":
        return {"root_ref": root_ref, "status": "cancelled"}
    if operation == "PATCH":
        return {"root_ref": root_ref, "status": "preserve_existing_participants"}
    if operation != "POST" or type(participant_count) is not int or participant_count < 0:
        raise ValueError("Supply a valid operation and count of supplied participant criteria.")
    if participant_count:
        if decision == "create_without_participants":
            raise ValueError("Participant rows are supplied; explicitly exclude them and review the revised proposal first.")
        return {"root_ref": root_ref, "status": "participants_supplied"}
    if decision == "create_without_participants":
        return {"root_ref": root_ref, "status": "explicitly_empty"}
    return {"root_ref": root_ref, "status": "participants_required" if decision == "add_participants" else "decision_required",
            "question": "No participants were provided. Would you like to add them now or create this user group without participants? You can add participants later.",
            "choices": ["add_participants", "create_without_participants", "cancel"]}


RECONCILE_PAYLOAD = {
    "jobDefinitionId": "JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ReconcileLearningOrgJob",
    "application": "EarHcmEss",
    "requestParameters": [],
    "retries": 0,
}


def reconciliation_tracking(status):
    """Classify Core ESS status without submitting or equating ESS with membership."""
    if not isinstance(status, dict) or status.get('jobDefinitionId') != RECONCILE_PAYLOAD['jobDefinitionId']:
        raise ValueError('Require Core status for the exact User Groups reconciliation job.')
    warning = status.get('errorWarningMessage') or ''
    match = re.fullmatch(r'\s*(?:Warning:\s*)?Deferring to already running Job:\s*([1-9][0-9]*)\s*', warning)
    if match:
        existing = match.group(1)
        if existing == str(status.get('requestId')):
            raise ValueError('Reconciliation cannot defer to itself.')
        return {'status': 'resume_tracking', 'request_id': existing,
                'superseded_request_id': str(status['requestId']),
                'submit_new_job': False, 'membership_verified': False}
    if status.get('terminal') is not True:
        return {'status': 'pending', 'request_id': str(status['requestId']),
                'submit_new_job': False, 'membership_verified': False}
    return {'status': 'verify_membership' if status.get('success') is True else 'failed',
            'request_id': str(status['requestId']), 'submit_new_job': False,
            'membership_verified': False}


def reconciliation_preview(target, operation_ref, setup_artifact_sha256, operation):
    """Bind follow-up approval before setup; server-generated group ID is not needed."""
    if (not isinstance(target, dict) or not target.get("origin") or not target.get("environment")
            or not isinstance(operation_ref, str) or not operation_ref
            or not isinstance(setup_artifact_sha256, str) or len(setup_artifact_sha256) != 64
            or any(c not in "0123456789abcdef" for c in setup_artifact_sha256)
            or operation not in {"POST", "PATCH", "CRITERIA_DELETE"}):
        raise ValueError("Require target, stable operation reference, immutable setup artifact SHA256 and POST/PATCH/CRITERIA_DELETE.")
    proposal = {"target": copy.deepcopy(target), "operation_ref": operation_ref,
                "setup_artifact_sha256": setup_artifact_sha256, "operation": operation,
                "request_payload": copy.deepcopy(RECONCILE_PAYLOAD),
                "trigger": "successful_save_with_manager_or_participant_criteria",
                "scope": "job_default_scope_not_single_group",
                "execution_options": {"wait_seconds": 1800, "poll_interval_seconds": 30}}
    return {"proposal": proposal, "proposal_sha256": digest(proposal)}


def reconciliation_handoff(saved, *, approval=None, existing_request_id=None, submission_state=None, stopped=False):
    """Plan one automatic post-save core submission, or resume its retained request.

    The workflow supplies complete readback counts for BOTH criteria roles, not
    only rows from the submitted spreadsheet. This helper performs no network I/O.
    """
    result = {"status": "blocked", "setup_status": saved.get("status"),
              "processing_status": "not_run", "next_skill": "core.fusion-api.ess-job-submitter"}
    if stopped:
        return {**result, "status": "deferred", "reason": "User stopped checks and remaining follow-ups; retain any server request."}
    target = saved.get("target")
    if (saved.get("status") != "succeeded" or saved.get("readback_verified") is not True
            or saved.get("operation") not in {"POST", "PATCH", "CRITERIA_DELETE"}
            or not isinstance(target, dict) or not target.get("origin") or not target.get("environment")
            or not saved.get("learningOrganizationId") or not saved.get("operation_ref")):
        return {**result, "reason": "Verify successful create/update/criteria removal and readback before processing."}
    # CRITERIA_DELETE is a task operation on a surviving group, never root DELETE.
    if saved.get("operation") == "CRITERIA_DELETE" and saved.get("removed_criteria_verified") is not True:
        return {**result, "reason": "Verify requested criteria are absent and unaffected criteria are preserved before processing."}
    # Request IDs must come from this target/operation's retained core receipt.
    if existing_request_id is not None:
        if not isinstance(existing_request_id, str) or not existing_request_id.isdecimal():
            raise ValueError("Existing ESS request ID must be decimal text.")
        return {**result, "status": "resume_tracking", "processing_status": "unverified",
                "request_id": existing_request_id, "target": target,
                "reason": "Track the retained request; never submit a replacement."}
    if submission_state not in {None, "not_submitted"}:
        return {**result, "reason": "Submission intent or uncertain/finished request exists; reconcile its receipt, do not resubmit."}
    counts = saved.get("criteria_counts")
    if (saved.get("criteria_readback_complete") is not True or not isinstance(counts, dict)
            or set(counts) != {"managerCriteria", "participantCriteria"}
            or any(type(value) is not int or value < 0 for value in counts.values())):
        return {**result, "reason": "Read back both associated criteria roles completely; missing counts are not zero."}
    if not any(counts.values()):
        return {**result, "status": "not_applicable", "reason": "No manager or participant criteria are associated with the saved group."}
    try:
        preview = reconciliation_preview(target, saved["operation_ref"], saved.get("setup_artifact_sha256"), saved["operation"])
    except ValueError as exc:
        return {**result, "reason": str(exc)}
    if approval is None:
        return {**result, **preview, "status": "approval_required",
                "reason": "Include this exact follow-up in the setup approval; request it now only if omitted or changed."}
    if approval == {"decision": "decline"}:
        return {**result, "status": "deferred", "reason": "Setup is saved; processing was declined."}
    if approval != {"decision": "approve", "proposal_sha256": preview["proposal_sha256"]}:
        return {**result, "reason": "Approval does not match target, setup artifact, operation and ESS request."}
    payload = preview["proposal"]["request_payload"]
    envelope = {"contract_version": "1.0", "stage": "approved_submission",
                "task": {"task_name": "Manage User Groups", "task_code": "CUSTOM_MANAGE_USER_GROUPS"},
                "fusion_environment_context": target,
                "execution_options": preview["proposal"]["execution_options"],
                "approval": {"explicit_submission_approval": True, "approved_payload_sha256": digest(payload)},
                "job_contract": {"job_definition_id": payload["jobDefinitionId"], "application": payload["application"]},
                "request_payload": payload,
                "audit_context": {"group_id": saved["learningOrganizationId"], "operation_ref": saved["operation_ref"],
                                  "setup_artifact_sha256": saved["setup_artifact_sha256"],
                                  "criteria_counts": counts, "scope": preview["proposal"]["scope"],
                                  "proposal_sha256": preview["proposal_sha256"]}}
    return {**result, "status": "ready_for_core_submission", "ess_delegation_contract": envelope}
