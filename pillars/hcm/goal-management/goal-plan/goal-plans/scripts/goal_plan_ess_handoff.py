#!/usr/bin/env python3
"""Goal Management recovery state around the unchanged Core ESS CLI.

Invoke only after the Goal Plans workflow has verified readiness and approval.
Reuse the same run directory on every continuation; never create a new run to
recover an uncertain submission. This module does not implement an ESS client.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlparse
from runpy import run_path

load_repo_module = run_path(str(
    Path(__file__).resolve().parents[3] / "goal-management-common/scripts/repository_module.py"
))["load_repo_module"]

ROOT = Path(__file__).resolve().parents[6]
CORE = ROOT / "core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py"
LEGACY_HANDOFF_BLOB = "0a179b298fedae2aa61801cad73cea6b10482a5c"
REVIEWED_CORE_SOURCE_SHA256 = "797a652347e987b0d7fa6170c2be5195033e74a6a6b0a2dcf0b1eaa2b1c421ee"


def read_json(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    """Publish a complete local record atomically, flushing before publication."""
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(value, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def digest_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_pre_dispatch_clearance(*, run_dir, binding, clearance):
    """Accept only the reviewed legacy cache rejection, before any ESS POST.

    The redacted Core result alone cannot establish whether an HTTP request was
    sent.  This branch additionally checks the exact old handoff source, the
    rejected cache path, a matching read-only reconciliation, and a new approval.
    """
    if not isinstance(clearance, dict) or set(clearance) != {
        "reason", "environment", "payload_sha256", "original_result_sha256",
        "reconciliation_sha256", "legacy_handoff_blob", "core_source_sha256", "approval_ref",
    }:
        raise ValueError("Complete pre-dispatch clearance is required")
    if (clearance["reason"] != "legacy_repository_token_cache_rejected_before_http"
            or clearance["environment"] != binding["environment"]
            or clearance["payload_sha256"] != binding["payload_sha256"]
            or clearance["legacy_handoff_blob"] != LEGACY_HANDOFF_BLOB
            or clearance["core_source_sha256"] != REVIEWED_CORE_SOURCE_SHA256
            or digest_file(CORE) != REVIEWED_CORE_SOURCE_SHA256
            or not isinstance(clearance["approval_ref"], str)
            or not clearance["approval_ref"].strip()):
        raise ValueError("Pre-dispatch clearance binding or approval is invalid")
    original = run_dir / "submission-result.json"
    reconciliation = run_dir / "reconciliation.json"
    if (not original.is_file() or not reconciliation.is_file()
            or clearance["original_result_sha256"] != digest_file(original)
            or clearance["reconciliation_sha256"] != digest_file(reconciliation)
            or (run_dir / "checkpoint.json").exists()):
        raise ValueError("Original result or read-only reconciliation differs")
    result = read_json(original)
    execution = result.get("execution_result", {})
    diagnostics = result.get("diagnostics", {})
    audit = result.get("audit_summary", {})
    if (execution.get("submitted") is not False or execution.get("requestId") is not None
            or execution.get("submit_response") is not None
            or diagnostics.get("message") != "ESS submitter failed before a request ID was available (ValueError)."
            or audit.get("rest_host") != binding["environment"]):
        raise ValueError("Original Core result does not prove the reviewed failure shape")
    recent = read_json(reconciliation)
    if (recent.get("environment") != binding["environment"]
            or recent.get("jobDefinitionId") != "JobDefinition://oracle/apps/ess/hcm/goals/core/ScheduleProcessJobDef"
            or recent.get("recent_requests") != []
            or recent.get("read_only") is not True
            or recent.get("lookup_window_minutes") != 30):
        raise ValueError("Read-only ESS reconciliation is incomplete")
    try:
        observed_at = datetime.fromisoformat(recent["observed_at"].replace("Z", "+00:00"))
        original_at = datetime.fromtimestamp(original.stat().st_mtime, timezone.utc)
        covered = 0 <= (observed_at - original_at).total_seconds() <= 30 * 60
    except (KeyError, TypeError, ValueError):
        covered = False
    if not covered:
        raise ValueError("Read-only ESS lookup did not cover the original attempt")
    prior = subprocess.run(["git", "show", LEGACY_HANDOFF_BLOB],
                           cwd=ROOT, capture_output=True, text=True, check=False)
    if (prior.returncode or subprocess.run(["git", "hash-object", "--stdin"], input=prior.stdout,
                                            capture_output=True, text=True, check=False).stdout.strip() != LEGACY_HANDOFF_BLOB
            or 'default=ROOT / ".fusionaim_token.json"' not in prior.stdout):
        raise ValueError("Reviewed legacy handoff source is unavailable or changed")
    sys.path.insert(0, str(ROOT / "core/auth/fusion-oauth-authentication/scripts"))
    _fscr_fusion_auth = load_repo_module("core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
    read_properties = _fscr_fusion_auth.read_properties
    token_cache_path = _fscr_fusion_auth.token_cache_path
    props = read_properties(ROOT / "core/auth/fusionEnv.properties")
    if urlparse(props["restBaseUrl"]).netloc != binding["environment"]:
        raise ValueError("Current Core environment differs from clearance")
    try:
        token_cache_path(props, str(ROOT / ".fusionaim_token.json"))
    except ValueError as error:
        if "outside the repository" not in str(error):
            raise ValueError("Legacy cache rejection is not the reviewed pre-HTTP failure") from error
    else:
        raise ValueError("Legacy cache path is no longer rejected before HTTP")
    return {"reason": clearance["reason"], "approval_ref": clearance["approval_ref"],
            "original_result_sha256": clearance["original_result_sha256"],
            "reconciliation_sha256": clearance["reconciliation_sha256"]}


def handoff(*, payload, environment, run_dir, properties, token_cache,
            approved=False, wait_seconds=300, runner=subprocess.run,
            recovery_clearance=None, recovery_approved=False):
    if not approved:
        raise ValueError("Explicit workflow approval is required")
    if not 0 <= wait_seconds <= 3600:
        raise ValueError("Monitoring window must be between 0 and 3600 seconds")
    if payload.get("jobDefinitionId") != "JobDefinition://oracle/apps/ess/hcm/goals/core/ScheduleProcessJobDef":
        raise ValueError("Only the Goal Management ESS job is supported")
    params = {p["name"]: p.get("value") for p in payload.get("requestParameters", [])}
    if params.get("submit.argument1") != "ASSIGN_GOAL_PLANS":
        raise ValueError("Only Assign Goal Plans is supported")
    # Include the effective CLI override in the digest and saved payload.
    payload = dict(payload, retries=0)
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    binding = {"environment": environment, "payload_sha256": digest}
    run_dir = Path(run_dir).resolve()
    if not run_dir.is_relative_to((ROOT / "project").resolve()):
        raise ValueError("Recovery artifacts must be under this repository's project directory")
    if str(token_cache) != "auto" and Path(token_cache).expanduser().resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("OAuth token cache must be outside the repository; use Core's managed auto cache")
    run_dir.mkdir(parents=True, exist_ok=True)
    with (run_dir / "handoff.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {"status": "LOCAL_EXECUTION_PENDING"}
        attempt = run_dir / "attempt.json"
        checkpoint = run_dir / "checkpoint.json"
        output = run_dir / "submission-result.json"
        request = run_dir / "request.json"
        recovery_attempt = run_dir / "recovery-attempt.json"
        recovery_output = run_dir / "recovery-submission-result.json"
        recovery_checkpoint = run_dir / "recovery-checkpoint.json"
        if recovery_checkpoint.exists() and not recovery_attempt.exists():
            raise ValueError("Orphaned recovery checkpoint")
        if recovery_output.exists() and not recovery_attempt.exists():
            raise ValueError("Orphaned recovery submission result")
        if recovery_attempt.exists():
            recovered_claim = read_json(recovery_attempt)
            if any(recovered_claim.get(k) != v for k, v in binding.items()):
                raise ValueError("Recovery attempt binding mismatch")
        base = [sys.executable, str(CORE), "--properties", str(properties),
                "--token-cache", str(token_cache), "--no-open-browser"]
        if attempt.exists():
            if read_json(attempt) != binding:
                raise ValueError("Existing attempt environment or payload differs; submission prohibited")
            if read_json(request) != payload:
                raise ValueError("Existing request payload differs; submission prohibited")
        else:
            if recovery_clearance is not None or recovery_approved:
                raise ValueError("Recovery is only for an existing failed attempt")
            if (checkpoint.exists() or output.exists() or request.exists()
                    or recovery_attempt.exists() or recovery_output.exists() or recovery_checkpoint.exists()):
                raise ValueError("Orphaned recovery artifacts; submission prohibited")
            save(request, payload)
            save(attempt, binding)
            # From this point, any failure is uncertain and must never replay POST.
            runner(base + ["--payload-file", str(request), "--submit-only", "--retries", "0",
                           "--output", str(output)], check=False)
        if recovery_checkpoint.exists():
            if checkpoint.exists():
                raise ValueError("Conflicting original and recovery checkpoints")
            accepted = read_json(recovery_checkpoint)
            if any(accepted.get(k) != v for k, v in binding.items()):
                raise ValueError("Recovery checkpoint binding mismatch")
            request_id = accepted.get("request_id")
        elif checkpoint.exists():
            accepted = read_json(checkpoint)
            if any(accepted.get(k) != v for k, v in binding.items()):
                raise ValueError("Checkpoint binding mismatch")
            request_id = accepted.get("request_id")
        else:
            try:
                result = read_json(output)
                request_id = result["execution_result"]["requestId"]
                if result["execution_result"].get("submitted") is not True or result["audit_summary"].get("rest_host") != environment:
                    raise ValueError("Submission result binding mismatch")
            except (OSError, ValueError, KeyError, TypeError):
                if recovery_attempt.exists():
                    if recovery_output.exists():
                        try:
                            recovered = read_json(recovery_output)
                            request_id = recovered["execution_result"]["requestId"]
                            if (recovered["execution_result"].get("submitted") is not True
                                    or recovered["audit_summary"].get("rest_host") != environment):
                                raise ValueError("Recovery submission result binding mismatch")
                        except (OSError, ValueError, KeyError, TypeError):
                            return {"status": "UNKNOWN_AFTER_SUBMISSION", **binding}
                    else:
                        return {"status": "UNKNOWN_AFTER_SUBMISSION", **binding}
                elif recovery_clearance is not None and recovery_approved:
                    proof = verify_pre_dispatch_clearance(run_dir=run_dir, binding=binding,
                                                          clearance=recovery_clearance)
                    save(recovery_attempt, {**binding, **proof})
                    # The recovery claim is durable before the sole corrected POST.
                    runner(base + ["--payload-file", str(request), "--submit-only", "--retries", "0",
                                   "--output", str(recovery_output)], check=False)
                    try:
                        recovered = read_json(recovery_output)
                        request_id = recovered["execution_result"]["requestId"]
                        if (recovered["execution_result"].get("submitted") is not True
                                or recovered["audit_summary"].get("rest_host") != environment):
                            raise ValueError("Recovery submission result binding mismatch")
                    except (OSError, ValueError, KeyError, TypeError):
                        return {"status": "UNKNOWN_AFTER_SUBMISSION", **binding}
                else:
                    return {"status": "UNKNOWN_AFTER_SUBMISSION", **binding}
        if type(request_id) is not int or request_id <= 0:
            return {"status": "UNKNOWN_AFTER_SUBMISSION", **binding}
        if recovery_attempt.exists():
            if not recovery_checkpoint.exists():
                save(recovery_checkpoint, {**binding, "request_id": request_id})
        else:
            save(checkpoint, {**binding, "request_id": request_id})
        execution = run_dir / "execution-result.json"
        process = runner(base + ["--request-id", str(request_id), "--wait-seconds", str(wait_seconds),
                                 "--output", str(execution)], check=False)
        # A terminal ESS result still requires the existing assignee reconciliation.
        return {"status": "ASSIGNMENT_SUBMITTED", "request_id": request_id,
                "monitor_exit_code": process.returncode, "execution_result": str(execution),
                "business_verification_required": True}


def run_core_once(command, *, check=False):
    """Keep Core's request and diagnostics while disabling POST replay on auth errors."""
    if "--submit-only" not in command:
        return subprocess.run(command, check=check)
    core = load_repo_module("core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py")

    original_argv = sys.argv
    try:
        sys.argv = command[1:]
        args = core.parse_args()
    finally:
        sys.argv = original_argv
    properties = core.read_properties(Path(args.properties))
    try:
        core.require_props(properties, ["environment", "restBaseUrl"])
        result = core.run_with_token(properties, core.get_token(properties, args), args)
    except Exception as exc:
        core.write_result(core.build_failure_result(properties, exc), args.output)
        return subprocess.CompletedProcess(command, 1)
    core.write_result(result, args.output)
    return subprocess.CompletedProcess(command, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--payload-file", required=True, type=Path)
    parser.add_argument("--assignment-evidence-file", required=True, type=Path)
    parser.add_argument("--approval-file", required=True, type=Path)
    parser.add_argument("--verify-only", action="store_true", help="Validate the approval without dispatching")
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--environment", required=True, help="Approved Fusion REST host")
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    parser.add_argument("--token-cache", default="auto", help="Core-managed cache or an external private cache path")
    parser.add_argument("--approved", action="store_true")
    parser.add_argument("--recovery-clearance-file", type=Path)
    parser.add_argument("--recovery-approved", action="store_true")
    parser.add_argument("--wait-seconds", type=int, default=300)
    args = parser.parse_args()
    # Reuse Core's configuration parser, without performing authentication here.
    sys.path.insert(0, str(CORE.parent))
    read_properties = load_repo_module(
        "core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py"
    ).read_properties
    properties = read_properties(args.properties)
    environment = urlparse(properties["restBaseUrl"]).netloc
    if not environment or environment != args.environment:
        raise ValueError("Configured environment differs from approved environment")
    from goal_plan_runtime import verify_assignment_handoff

    approved = verify_assignment_handoff(
        environment=environment, target_origin=properties["restBaseUrl"],
        assignment_evidence=read_json(args.assignment_evidence_file),
        request_payload=read_json(args.payload_file),
        execution_options={"retries": 0, "wait_seconds": args.wait_seconds,
                           "recovery": args.recovery_approved,
                           "run_dir": str(args.run_dir.resolve())},
        approved_digest=read_json(args.approval_file)["approved_digest"],
    )
    if args.verify_only:
        return 0
    result = handoff(payload=approved["request_payload"], environment=approved["environment"],
                     run_dir=args.run_dir, properties=args.properties, token_cache=args.token_cache,
                     approved=args.approved, wait_seconds=args.wait_seconds, runner=run_core_once,
                     recovery_clearance=read_json(args.recovery_clearance_file) if args.recovery_clearance_file else None,
                     recovery_approved=args.recovery_approved)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "ASSIGNMENT_SUBMITTED" else 3


if __name__ == "__main__":
    raise SystemExit(main())
