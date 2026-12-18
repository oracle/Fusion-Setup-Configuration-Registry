#!/usr/bin/env python3
"""Preview and deploy an approved SRC ZIP through ERP Data Insights, WCC and ESS."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from deployment_journal import Journal
from ess_status import load_core
import ess_outcome
import identity_binding
from identity_binding import profile_digest
import rule_zip
import rule_plan
import security_guidance
from runtime_safety import ROOT, import_helper, reject_links, write_artifact
from src_service import ENDPOINT, PhaseError, SrcClient, WccClient, auth_args, correlation, opaque_id, positive_id, strong_etag
from workflow_selection import originating_task_manifest, supported_task

TASK = Path(__file__).resolve().parents[1]
DEFAULT_PROPERTIES = ROOT / "core/auth/fusionEnv.properties"
RUNBOOK = ROOT / "core/runbook/scripts"
SRC_ROUTE = "erp-data-insights-src"
EFFECT = "Apply the complete rule ZIP, replacing the selected workflow's existing rules."
APPROVAL_INSTRUCTION = (
    "Approve this exact ZIP deployment and explicitly confirm that the selected operator "
    "has the listed role or configuration privileges and the required BOSS policies "
    "in the target environment."
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_object(path):
    response = json.loads(reject_links(path).read_text(encoding="utf-8"))
    if not isinstance(response, dict):
        raise ValueError("Expected a JSON object")
    return response


def inside(path, root):
    path = reject_links(path)
    if not path.is_relative_to(root):
        raise ValueError("Use the declared project workspace location")
    return path


def profile(path, runbook, environment):
    auth = import_helper("fusion_auth", ROOT / "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
    guard = import_helper("runbook_guard", RUNBOOK / "runbook_guard.py")
    props = auth.read_properties(reject_links(path))
    auth.require_props(props, ["environment", "restBaseUrl", "clientId", "scope", "erp_scope"])
    origin = urlsplit(props["restBaseUrl"])
    if (props["environment"] != environment or origin.scheme != "https" or origin.path.rstrip("/")
            or guard.server_identity(props["restBaseUrl"]) != runbook["serverUrl"]):
        raise ValueError("The project Run Book and enrolled Fusion environment must match")
    auth.request_context(props)
    return props


def task_rule_plan(args):
    guard = import_helper("runbook_guard", RUNBOOK / "runbook_guard.py")
    task_context = import_helper("task_context", RUNBOOK / "task_context.py")
    service = import_helper("task_rule_execution", RUNBOOK / "task_rule_execution.py")
    context = reject_links(args.task_context)
    binding = guard.runbook_from_task_context(context)
    caller = task_context.resolve_task_context(context, args.task_name, args.sequence)
    manifest = originating_task_manifest(caller["task_code"])
    if manifest is not None:
        caller_skill = caller["skill_path"]
        if not caller_skill or reject_links(ROOT / caller_skill) != ROOT / manifest:
            raise ValueError("The SRC caller must be bound to its registered task skill")
        plan = service.resolve_task_rules(repository_root=ROOT, skill_path=str(TASK), task_name=rule_plan.NAME)
        plan.update(taskCode=caller["task_code"], taskName=caller["task_name"],
                    skillPath=manifest.as_posix(), sequence=caller["sequence"],
                    executionRoute=SRC_ROUTE)
        return binding, plan, service
    plan = service.resolve_task_rules_from_context(
        repository_root=ROOT, task_context_path=context, task_name=args.task_name, sequence=args.sequence)
    return binding, plan, service


def preview(args):
    binding, resolved, task_rules = task_rule_plan(args)
    project = Path(binding["projectRoot"])
    task_code = resolved["taskCode"]
    props = profile(args.properties, binding, args.environment)
    identity_binding.require_subject(props, args.expected_subject)
    source = inside(args.local_zip, project / "exports")
    handoff = read_object(inside(args.handoff, project / "artifacts"))
    contract = read_object(inside(args.template_contract, project / "artifacts"))
    evidence = read_object(inside(args.zip_validation, project / "artifacts"))
    workflow = args.workflow_code
    if (handoff.get("status") != "ready_for_upload_plan"
            or not supported_task(workflow, task_code)
            or handoff.get("fsmTaskCode") != task_code
            or evidence.get("fsmTaskCode") != task_code
            or handoff.get("workflowCode") != workflow or evidence.get("workflowCode") != workflow
            or handoff.get("environment") != args.environment or evidence.get("environment") != args.environment
            or handoff.get("local_rule_zip") != str(source)
            or handoff.get("profileSha256") != evidence.get("profileSha256")
            or handoff.get("entryMode") != evidence.get("entryMode")
            or handoff.get("entryMode") not in {"sop", "prepared-zip"}
            or not handoff.get("readinessEvidenceSha256")
            or evidence.get("status") != "validated" or evidence.get("embeddedIdentityVerified") is not True
            or "placeholderTestException" in contract or "placeholderTestException" in evidence):
        raise ValueError("Require a reviewed SRC ZIP handoff for the selected registered task and environment")
    validation = rule_zip.validate(source, contract, args.environment, workflow, evidence["reviewer"])
    if (validation["zip_sha256"] != handoff.get("zip_sha256")
            or any(validation.get(key) != evidence.get(key)
                   for key in ("zip_sha256", "size", "templateVersion", "recoveryPlanSha256"))):
        raise ValueError("The exact ZIP or its validation evidence changed")
    if handoff["entryMode"] == "prepared-zip":
        inspected = rule_zip.inspect_prepared(source, args.environment, workflow, evidence["reviewer"])
        if inspected["zipSha256"] != validation["zip_sha256"]:
            raise ValueError("ZIP changed during prepared ZIP validation")
    if args.wait_seconds < 1 or args.poll_interval < 1:
        raise ValueError("Use positive ESS polling settings")
    rules = rule_plan.build()
    results = json.loads(inside(args.rule_results, project / "artifacts").read_text(encoding="utf-8"))
    reviewed_rules = task_rules._validate_rule_results(resolved, results)
    if any(result["status"] == "overridden" for result in reviewed_rules):
        raise ValueError("Resolve blocked task rules before SRC deployment")
    rule_sources = {resource["path"]: hashlib.sha256(reject_links(ROOT / resource["path"]).read_bytes()).hexdigest()
                    for resource in resolved["ruleResources"]}
    return {
        "route": SRC_ROUTE, "environment": args.environment,
        "serviceUrl": props["restBaseUrl"].rstrip("/") + ENDPOINT, "effect": EFFECT,
        "workflowCode": workflow, "workflowId": args.workflow_id, "taskCode": task_code,
        "runbook": binding, "zip": str(source), "zip_sha256": validation["zip_sha256"],
        "size": validation["size"], "templateVersion": validation["templateVersion"],
        "handoffFingerprint": digest(handoff), "profileFingerprint": profile_digest(props),
        "rulesFingerprint": digest([rules["sourceHashes"], rule_sources, reviewed_rules]),
        "expected_subject": args.expected_subject, "comments": args.comments,
        "waitSeconds": args.wait_seconds, "pollInterval": args.poll_interval,
    }, props


def ess_payload(plan, upload_id, workflow_id):
    contract = read_object(TASK / "examples/ess-contract.json")
    values = (str(upload_id), str(workflow_id), plan["comments"])
    return {"jobDefinitionId": contract["job_definition_id"],
            "application": contract["application"], "product": contract["product"],
            "requestParameters": [
                {"name": item["name"], "paramType": item["paramType"], "value": value}
                for item, value in zip(contract["parameters"], values, strict=True)
            ]}


def run_deployment(plan, props, journal, src, wcc, ess):
    source = Path(plan["zip"])
    approved_hash = plan["zip_sha256"]
    state = {k: plan[k] for k in ("environment", "workflowCode", "taskCode", "zip_sha256", "expected_subject")}
    state.update(approvedWorkflowId=plan["workflowId"], fsmTaskCode=plan["taskCode"], runbook=plan["runbook"],
                 profileFingerprint=plan["profileFingerprint"], plan_sha256=digest(plan),
                 stage="deployment", status="preflight")
    token = None
    submitted = None
    last_outcome = None

    def save(stage, status, **fields):
        state.update(stage=stage, status=status, **fields)
        journal.save(state)

    def check_zip():
        if rule_zip.bounded_zip_digest(source, check_ancestors=True) != approved_hash:
            raise ValueError("Approved ZIP bytes changed")

    def phase(phase_name, **fields):
        save(phase_name, "dispatch_pending")
        response = src.call(phase_name, **fields)
        ids = correlation(response)
        for key, value in ids.items():
            state.setdefault(key, value)
        save(phase_name, "response_received", last_phase_ids=ids)
        return response

    def progress(result):
        nonlocal last_outcome
        last_outcome = result["ess_outcome"]
        save("ess-monitoring", "submitted", ess_outcome=last_outcome)
        print(json.dumps({"progress": last_outcome}), file=sys.stderr, flush=True)

    def poll():
        return ess_outcome.monitor(ess, props, token, state["requestId"],
            wait_seconds=plan["waitSeconds"], poll_interval=plan["pollInterval"],
            submitted=True, progress=progress,
            refresh_token=lambda: identity_binding.acquire(props, auth_args(), plan["expected_subject"],
                                                            provider=ess.get_token, force_login=True))

    try:
        check_zip()
        prepared = phase("prepare-upload", workflowCode=plan["workflowCode"],
                         fileName=source.name, size=plan["size"])
        upload_id = positive_id(prepared.get("uploadId"))
        workflow_id = positive_id(prepared.get("workflowId"))
        document = opaque_id(prepared.get("documentId"))
        if plan["workflowId"] is not None and workflow_id != plan["workflowId"]:
            raise ValueError("Resolved SRC workflow ID differs from the approved workflow")
        save("wcc-upload", "dispatch_pending")
        name, version = wcc.upload(source, approved_hash, prepared)
        save("wcc-upload", "verified", content_name=name, content_version=version)
        completed = phase("complete-upload", uploadId=upload_id, documentId=document,
                          name=name, version=version)
        if (positive_id(completed.get("uploadId")) != upload_id
                or positive_id(completed.get("workflowId")) != workflow_id
                or opaque_id(completed.get("documentId")) != document):
            raise ValueError("SRC completion IDs differ from preparation")
        attachment = opaque_id(completed.get("attachmentId"))
        etag = strong_etag(completed.get("etag"))
        save("wcc-download", "verification_pending", attachmentId=attachment, etag=etag)
        wcc.verify(name, approved_hash, completed)
        check_zip()
        save("wcc-download", "verified", attachment_verified=True)
        payload = ess_payload(plan, upload_id, workflow_id)
        ess.validate_request_payload(payload)
        token = identity_binding.acquire(props, auth_args(), plan["expected_subject"], provider=ess.get_token)
        save("ess-submission", "dispatch_pending", ess_dispatch="unknown")
        submitted = ess.submit_job_request(props, token, payload, timeout=60)
        request_id = positive_id(ess.extract_request_id(submitted.body, submitted.headers))
        save("ess-submission", "submitted", requestId=request_id, ess_dispatch="accepted")
        recorded = phase("record-submission", uploadId=upload_id, requestIdentifier=request_id, etag=etag)
        if (positive_id(recorded.get("uploadId")) != upload_id
                or positive_id(recorded.get("requestIdentifier")) != request_id):
            raise ValueError("SRC did not verify the accepted ESS request ID on the same upload")
        save("record-submission", "verified", upload_correlation="verified")
        save("ess-monitoring", "submitted")
        result = poll()
        state.update(execution_result=ess_outcome.safe_execution(result["execution_result"]),
                     ess_outcome=result["ess_outcome"], diagnostics=result["diagnostics"])
        status = result["ess_outcome"]["status"]
        save("ess-monitoring", status)
        code = 4 if status in ("failed", "cancelled") else 3 if status == "submitted" else 0
        return state, code
    except (RuntimeError, ValueError, OSError, KeyError, TypeError) as error:
        if isinstance(error, PhaseError):
            state["phase_failure"] = error.evidence
            for key in ("workflowId", "uploadId", "documentId", "attachmentId", "requestIdentifier"):
                if key in error.evidence:
                    state.setdefault(key, error.evidence[key])
        dispatch_state = state.get("status")
        state.update(status="blocked", dispatch_state=dispatch_state,
                     failure_class=getattr(error, "failure_class",
                         "input_validation" if isinstance(error, (ValueError, KeyError, TypeError)) else
                         "artifact_persistence" if isinstance(error, OSError) else "transport_or_environment"),
                     recommended_action="Reconcile the saved phase and IDs before retrying any write.")
        if state.get("requestId"):
            state["recommended_action"] = "Track the accepted ESS request by ID and reconcile upload metadata. Do not resubmit."
        if last_outcome:
            state["ess_outcome"] = last_outcome
        state["security_troubleshooting"] = security_guidance.troubleshooting(state)
        try:
            journal.save(state)
        except (RuntimeError, ValueError, OSError):
            state["failure_class"] = "artifact_persistence"
        return state, 1


def invalidate(args, run, props, binding):
    upload_id = positive_id(run.get("uploadId"))
    request_id = run.get("requestId")
    outcome = run.get("execution_result") or {}
    failure = run.get("phase_failure") or {}
    pre_ess_failure = (run.get("status") == "blocked" and not run.get("ess_dispatch")
                       and not request_id and not run.get("requestIdentifier") and failure.get("httpStatus") != 409)
    terminal_failure = (run.get("status") in {"failed", "cancelled"}
                        and run.get("ess_dispatch") == "accepted" and request_id
                        and run.get("requestIdentifier") == outcome.get("requestId") == request_id
                        and run.get("upload_correlation") == "verified"
                        and outcome.get("terminal") is True and outcome.get("success") is False)
    if (not (pre_ess_failure or terminal_failure) or run.get("failure_class") == "artifact_persistence"
            or (run.get("dispatch_state") == "dispatch_pending"
                and not failure.get("httpStatus"))
            or (run.get("approvedWorkflowId") is not None and run.get("workflowId") != run["approvedWorkflowId"])
            or run.get("runbook") != binding or run.get("profileFingerprint") != profile_digest(props)):
        raise ValueError("Require a known failed upload without a pending or accepted ESS submission")
    plan = {"phase": "invalidate-upload", "environment": run["environment"], "uploadId": upload_id,
            "sourceCheckpoint": digest(run), "profileFingerprint": profile_digest(props), "runbook": binding}
    if terminal_failure:
        plan["requestId"] = positive_id(request_id)
    fingerprint = digest(plan)
    if not args.approved_plan_sha256:
        return {"status": "approval_required", "plan": plan, "plan_sha256": fingerprint}, 0
    if args.approved_plan_sha256 != fingerprint:
        raise ValueError("Invalidation requires approval for this exact run and upload")
    journal = Journal(inside(args.checkpoint, Path(binding["projectRoot"]) / "state/runs").parent.with_name(
        "src-invalidate-" + str(upload_id) + "-" + fingerprint[:16]))
    state = {**plan, "stage": "invalidate-upload", "status": "dispatch_pending"}
    journal.save(state)
    try:
        result = SrcClient(props, run.get("expected_subject")).call("invalidate-upload", uploadId=upload_id)
        if (positive_id(result.get("uploadId")) != upload_id
                or result.get("uploadStatus", {}).get("lookupCode") != "ORA_FUN_ERROR"):
            raise ValueError("SRC did not confirm the error status")
        state.update(status="invalidated", uploadStatus={"lookupCode": "ORA_FUN_ERROR"})
        journal.save(state)
        return state, 0
    except (RuntimeError, ValueError, OSError, TypeError, AttributeError) as error:
        state["status"] = "blocked"
        state["recommended_action"] = "Reconcile the upload status before any retry."
        if isinstance(error, PhaseError):
            state["phase_failure"] = error.evidence
        journal.save(state)
        return state, 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate-zip")
    plan_rules = commands.add_parser("plan-rules", help="Resolve ordered task-rule sources locally")
    deploy = commands.add_parser("deploy", help="Preview by default; execute with the exact approved plan fingerprint")
    cleanup = commands.add_parser("invalidate-upload", help="Preview or explicitly approve a failed-upload status update")
    for command in (validate, deploy):
        command.add_argument("--local-zip", type=Path, required=True)
        command.add_argument("--template-contract", type=Path, required=True)
        command.add_argument("--workflow-code", required=True)
        command.add_argument("--environment", required=True)
    validate.add_argument("--reviewer", required=True)
    for name in ("handoff", "zip-validation", "rule-results"):
        deploy.add_argument("--" + name, type=Path, required=True)
    for command in (plan_rules, deploy):
        command.add_argument("--task-context", type=Path, required=True)
        command.add_argument("--task-name", required=True)
        command.add_argument("--sequence", type=positive_id, required=True)
    deploy.add_argument("--workflow-id", type=positive_id, help="Optional cross-check when the workflow ID is already verified")
    deploy.add_argument("--comments", default="")
    deploy.add_argument("--expected-subject")
    deploy.add_argument("--wait-seconds", type=int, default=300)
    deploy.add_argument("--poll-interval", type=int, default=10)
    deploy.add_argument("--confirm-required-access", action="store_true",
                        help="The user confirmed required access in the exact deployment approval")
    cleanup.add_argument("--checkpoint", type=Path, required=True)
    cleanup.add_argument("--task-context", type=Path, required=True)
    for command in (deploy, cleanup):
        command.add_argument("--properties", type=Path, default=DEFAULT_PROPERTIES)
        command.add_argument("--approved-plan-sha256")
    args = parser.parse_args(argv)
    try:
        if args.command == "validate-zip":
            result, code = rule_zip.validate(args.local_zip, read_object(args.template_contract),
                args.environment, args.workflow_code, args.reviewer), 0
        elif args.command == "plan-rules":
            _, task_rules, _ = task_rule_plan(args)
            result, code = {"status": "planned", "taskRules": task_rules}, 0
        elif args.command == "invalidate-upload":
            guard = import_helper("runbook_guard", RUNBOOK / "runbook_guard.py")
            binding = guard.runbook_from_task_context(reject_links(args.task_context))
            checkpoint = inside(args.checkpoint, Path(binding["projectRoot"]) / "state/runs")
            if checkpoint.name != "checkpoint.json" or not checkpoint.parent.name.startswith("src-deployment-"):
                raise ValueError("Require the checkpoint of the original SRC deployment")
            run = read_object(checkpoint)
            result, code = invalidate(args, run, profile(args.properties, binding, run["environment"]), binding)
        else:
            plan, props = preview(args)
            fingerprint = digest(plan)
            if args.approved_plan_sha256 is None:
                result, code = {"status": "approval_required", "plan": plan, "plan_sha256": fingerprint,
                                "approval_instruction": APPROVAL_INSTRUCTION}, 0
            elif args.approved_plan_sha256 != fingerprint:
                raise ValueError("Deployment approval must match the exact ZIP, workflow, target and operation")
            elif not args.confirm_required_access:
                raise ValueError(APPROVAL_INSTRUCTION)
            else:
                src = SrcClient(props, plan["expected_subject"])
                wcc = WccClient(props, plan["expected_subject"])
                ess = load_core()
                # Do not permit a changed wait interval or comments to replay an approved artifact.
                run_key = digest({k: plan[k] for k in ("runbook", "workflowCode", "zip_sha256")})
                journal = Journal(Path(plan["runbook"]["projectRoot"]) / "state/runs" / ("src-deployment-" + run_key))
                write_artifact(journal.path / "approval.json", json.dumps({
                    "approved": True, "plan_sha256": fingerprint, "environment": plan["environment"],
                    "workflowCode": plan["workflowCode"], "zip_sha256": plan["zip_sha256"],
                    "handoffFingerprint": plan["handoffFingerprint"], "required_access_confirmed": True,
                }, indent=2))
                journal.save({"stage": "deployment", "status": "approved", "plan_sha256": fingerprint,
                              "environment": plan["environment"], "workflowCode": plan["workflowCode"],
                              "zip_sha256": plan["zip_sha256"]})
                result, code = run_deployment(plan, props, journal, src, wcc, ess)
                result = {**result, "checkpoint": str(journal.path / "checkpoint.json")}
    except (ValueError, RuntimeError, OSError, KeyError, TypeError) as error:
        message = str(error) if isinstance(error, ValueError) else "SRC could not start or persist this operation"
        result, code = {"status": "blocked", "message": message}, 1
    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
