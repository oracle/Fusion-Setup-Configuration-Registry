"""Task-bound ESS handoff: one submit attempt, durable acceptance, GET-only resume.

Domain readiness and real human approval remain with the owning skill workflow.
This adapter delegates authentication, submission and polling to the documented
Core ESS command. It never imports framework Python modules.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import subprocess
import tempfile
from urllib.parse import urlsplit
from contextlib import contextmanager
from typing import Any

ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS"
TASK_NAME = "Submit Process to Refresh Resource Breakdown Structure Element Names"
TASK_FOLDER = "project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names"
JOB = "JobDefinition://oracle/apps/ess/projects/foundation/resources/PjfRbsRefreshResourceNames"
FIXED = {"jobDefinitionId": JOB, "application": "FscmEss", "product": "PJF"}


class FrameworkFailure(RuntimeError):
    def __init__(self, failure_class):
        super().__init__("Framework operation failed; retain acceptance and reconcile")
        self.failure_class = failure_class if failure_class in {
            "fusion_api_error", "transport_or_environment", "authorization_or_privilege",
            "auth_expired_or_invalid", "input_validation", "artifact_persistence"
        } else "transport_or_environment"


class HandoffFailure(RuntimeError):
    def __init__(self, recovery):
        super().__init__("ESS handoff stopped; preserve receipts and reconcile without resubmission")
        self.recovery = recovery


def object_value(value, label, *, keys=None, required=()):
    if not isinstance(value, dict) or set(required) - set(value):
        raise ValueError(label + " must contain its required object fields")
    if keys is not None and set(value) - set(keys):
        raise ValueError(label + " has unsupported fields")
    return value


def read_json(path, *, service_response=False):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError("Duplicate JSON property")
            value[key] = item
        return value

    def invalid(_):
        raise ValueError("Non-finite/floating JSON numbers are unsupported")

    value = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs,
                       parse_constant=invalid, parse_float=float if service_response else invalid)
    return object_value(value, "JSON")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def positive(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(label + " must be a positive integer")
    return value


def validate_payload(payload):
    object_value(payload, "payload", keys=set(FIXED), required=set(FIXED))
    if payload != FIXED:
        raise ValueError("Only the fixed parameterless task payload is supported")
    return copy.deepcopy(payload)


def target(properties_file):
    # Only non-secret task identity is read here. OAuth configuration, tokens,
    # authentication and HTTP remain owned by the framework command.
    props = {}
    for raw in Path(properties_file).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError("Invalid properties syntax")
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if key in {"environment", "restBaseUrl"}:
            if key in props or not value:
                raise ValueError("Duplicate or empty target identity")
            props[key] = value
    if set(props) != {"environment", "restBaseUrl"}:
        raise ValueError("Configured environment and restBaseUrl are required")
    parsed = urlsplit(props["restBaseUrl"])
    if (parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password
            or parsed.path not in {"", "/"} or parsed.query or parsed.fragment):
        raise ValueError("Configured target must be a trusted HTTPS origin")
    return props


def project_artifacts(project_id):
    if (not isinstance(project_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", project_id)
            or project_id == "_template"):
        raise ValueError("A selected non-template project identity is required")
    project = (ROOT / "project" / project_id).resolve()
    if not project.is_relative_to((ROOT / "project").resolve()) or not project.is_dir():
        raise ValueError("Selected project must already exist inside the project workspace")
    artifacts = (project / "artifacts").resolve()
    if not artifacts.is_relative_to(project) or not artifacts.is_dir():
        raise ValueError("Selected project artifacts must already exist")
    return artifacts


def artifact_path(path, artifacts):
    candidate = Path(path).resolve()
    if not candidate.is_relative_to(artifacts):
        raise ValueError("Task artifact must be inside the selected project artifacts")
    return candidate


def write_json(path, value, *, replace=False):
    """Exclusive private creation, or atomic replacement of our consumed ledger."""
    temporary = None
    try:
        if replace:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                             prefix=".ess-receipt-", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(value, stream, allow_nan=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        else:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(value, stream, allow_nan=False)
                stream.flush()
                os.fsync(stream.fileno())
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)



def make_ledger_directory(directory, artifacts):
    """Persist each new directory entry before relying on a durable ledger."""
    current = artifacts
    for part in directory.relative_to(artifacts).parts:
        parent, current = current, current / part
        try:
            current.mkdir(mode=0o700)
        except FileExistsError:
            if not current.is_dir():
                raise ValueError("Attempt parent must be a directory")
        descriptor = os.open(parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def validate_delegation(envelope, props):
    object_value(envelope, "delegation", keys={
        "contract_version", "stage", "task", "fusion_environment_context",
        "requested_payload_overrides", "execution_options", "approval", "job_contract",
        "request_payload", "audit_context",
    }, required={"contract_version", "stage", "task", "fusion_environment_context",
                 "execution_options", "approval", "job_contract", "request_payload", "audit_context"})
    if envelope["contract_version"] != "1.0" or envelope["stage"] != "approved_submission":
        raise ValueError("A canonical 1.0 approved_submission is required")
    task = object_value(envelope["task"], "task",
                        keys={"task_code", "task_name"}, required={"task_code", "task_name"})
    if task != {"task_code": TASK_CODE, "task_name": TASK_NAME}:
        raise ValueError("Delegation belongs to another task")
    context = object_value(envelope["fusion_environment_context"], "target")
    if (context.get("environment") != props["environment"]
            or context.get("restBaseUrl") != props["restBaseUrl"]):
        raise ValueError("Delegation target differs from configured target")
    job = object_value(envelope["job_contract"], "job contract",
                       keys={"job_definition_id", "application"}, required={"job_definition_id", "application"})
    if job != {"job_definition_id": JOB, "application": FIXED["application"]}:
        raise ValueError("Job contract does not match the fixed task job")
    options = object_value(envelope["execution_options"], "execution options",
                           keys={"wait_seconds", "poll_interval_seconds"},
                           required={"wait_seconds", "poll_interval_seconds"})
    positive(options["wait_seconds"], "wait_seconds")
    positive(options["poll_interval_seconds"], "poll_interval_seconds")
    payload = validate_payload(envelope["request_payload"])
    approval = object_value(envelope["approval"], "approval",
                            keys={"explicit_submission_approval", "approved_payload_sha256"},
                            required={"explicit_submission_approval", "approved_payload_sha256"})
    if (approval["explicit_submission_approval"] is not True
            or approval["approved_payload_sha256"] != digest(payload)):
        raise ValueError("Exact payload approval is missing or mismatched")
    if "requested_payload_overrides" in envelope:
        overrides = object_value(envelope["requested_payload_overrides"], "overrides")
        if overrides:
            raise ValueError("Separate payload overrides are unsupported")
    audit = object_value(envelope["audit_context"], "audit context")
    if not isinstance(audit.get("approval_reference"), str) or not audit["approval_reference"].strip():
        raise ValueError("Workflow-established approval reference is required")
    artifacts = project_artifacts(audit.get("project_id"))
    identity = digest({"task_code": TASK_CODE, "environment": props["environment"],
                       "restBaseUrl": props["restBaseUrl"],
                       "approval_reference": audit["approval_reference"]})
    ledger = artifacts / "pillars/erp/project-financial-management" / TASK_FOLDER / "ess-attempts" / (identity + ".json")
    if not ledger.resolve().is_relative_to(artifacts):
        raise ValueError("Unsafe attempt directory")
    record = {"receipt_version": "1.0", "task_code": TASK_CODE, "task_name": TASK_NAME,
              "project_id": audit["project_id"], "environment": props["environment"],
              "restBaseUrl": props["restBaseUrl"], "jobDefinitionId": JOB,
              "approval_identity": identity, "payload_sha256": digest(payload),
              "execution_options": copy.deepcopy(options), "attempt_file": str(ledger),
              "status": "submission_outcome_unknown", "requestId": None}
    return payload, record, artifacts, ledger


def fresh_output(output, artifacts, inputs):
    out = artifact_path(output, artifacts)
    if out in {Path(p).resolve() for p in inputs} or out.exists():
        raise ValueError("A distinct unused output is required")
    if not out.parent.is_dir():
        raise ValueError("Output directory must already exist")
    return out


def preview(payload_file, properties_file, project_id, output):
    props = target(properties_file)
    payload = validate_payload(read_json(payload_file))
    artifacts = project_artifacts(project_id)
    source = artifact_path(payload_file, artifacts)
    out = fresh_output(output, artifacts, [source, properties_file])
    result = {"status": "payload_validated", "valid": True, "network_call_made": False,
              "task_code": TASK_CODE, "task_name": TASK_NAME,
              "environment": props["environment"], "restBaseUrl": props["restBaseUrl"],
              "request_payload": payload, "payload_sha256": digest(payload)}
    write_json(out, result)
    return result


@contextmanager
def framework_command(properties_file, props, artifacts, *, payload=None,
                      request_id=None, wait=0, interval=10):
    """Call the supported process boundary once; never retry a command here."""
    if (payload is None) == (request_id is None):
        raise ValueError("Choose exactly one submission or existing request")
    if target(properties_file) != props:
        raise ValueError("Configured target changed before framework dispatch")
    with tempfile.TemporaryDirectory(prefix="ess-command-", dir=artifacts) as temporary:
        folder = Path(temporary)
        output = folder / "result.json"
        output.touch(mode=0o600)
        command = [sys.executable, "-B", str(ROOT / "core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py"),
                   "--properties", str(Path(properties_file).resolve()),
                   "--token-cache", "auto", "--output", str(output)]
        if payload is not None:
            frozen = folder / "request.json"
            write_json(frozen, payload)
            command += ["--payload-file", str(frozen), "--submit-only"]
        else:
            command += ["--request-id", str(positive(request_id, "requestId")),
                        "--wait-seconds", str(wait), "--poll-interval", str(interval), "--full-status"]
        # Authentication can wait for interactive browser login; the process
        # timeout bounds that wait as well as Core's bounded status polling.
        process = subprocess.run(command, capture_output=True, timeout=wait + 420, check=False)
        if target(properties_file) != props:
            raise ValueError("Configured target changed during framework operation; reconcile")
        if not output.stat().st_size:
            raise ValueError("Framework returned no receipt; reconcile without replay")
        result = read_json(output, service_response=True)
        if process.returncode not in ({0} if payload is not None else {0, 3, 4}):
            raise FrameworkFailure(result.get("diagnostics", {}).get("failure_class"))
        audit = object_value(result.get("audit_summary"), "framework audit")
        if (audit.get("environment") != props["environment"]
                or audit.get("rest_host") != urlsplit(props["restBaseUrl"]).netloc):
            raise ValueError("Framework receipt belongs to another target")
        if payload is None:
            execution = object_value(result.get("execution_result"), "framework execution")
            diagnostics = object_value(result.get("diagnostics"), "framework diagnostics")
            if (type(execution.get("terminal")) is not bool
                    or (execution.get("success") is not None and type(execution["success"]) is not bool)
                    or type(diagnostics.get("timed_out_waiting")) is not bool):
                raise ValueError("Incomplete framework classification")
            expected = (3 if diagnostics["timed_out_waiting"] else
                        4 if execution["terminal"] and execution["success"] is False else 0)
            if process.returncode != expected:
                raise ValueError("Framework exit code disagrees with its classification")
        yield result, process.returncode


def submit(delegation_file, properties_file, output):
    # Freeze the envelope and payload once, before any authentication.
    envelope = read_json(delegation_file)
    props = target(properties_file)
    payload, record, artifacts, ledger = validate_delegation(envelope, props)
    source = artifact_path(delegation_file, artifacts)
    out = fresh_output(output, artifacts, [source, properties_file, ledger])
    if ledger.exists():
        raise ValueError("Approval already consumed; resume its request or reconcile")
    make_ledger_directory(ledger.parent, artifacts)
    stage = "attempt_persistence"
    dispatch_attempted = False
    try:
        write_json(ledger, record)
        stage = "submission"
        dispatch_attempted = True
        with framework_command(properties_file, props, artifacts, payload=payload) as (result, _):
            execution = object_value(result.get("execution_result"), "framework execution")
            if execution.get("submitted") is not True:
                raise ValueError("Framework did not confirm acceptance")
            request_id = positive(execution.get("requestId"), "requestId")
            record.update(status="accepted", requestId=request_id)
            stage = "acceptance_persistence"
            write_json(ledger, record, replace=True)
        stage = "output_persistence"
        write_json(out, record)
        return record
    except Exception as error:
        # No exception text, raw response, token or payload enters diagnostics.
        failure = ("artifact_persistence" if stage.endswith("persistence") else
                   error.failure_class if isinstance(error, FrameworkFailure) else "transport_or_environment")
        recovery = {"task_code": TASK_CODE, "environment": props["environment"],
                    "jobDefinitionId": JOB, "requestId": record["requestId"],
                    "stage": stage,
                    "failure_class": failure, "attempt_file": str(ledger),
                    "dispatch_attempted": dispatch_attempted,
                    "submission_state": "accepted" if record["requestId"] else
                        "indeterminate" if stage == "submission" else "not_submitted",
                    "next_action": "Preserve receipts; read-only reconciliation; never replay this approval"}
        raise HandoffFailure(recovery) from None


def safe_error_details(status: dict[str, Any], *, secrets=()) -> dict[str, str]:
    """Allowlist job diagnostic text and redact credential patterns before persistence.

    This is a bounded diagnostic view, not a copy of the response or parameters.
    Callers must still keep diagnostics in private project storage.
    """
    details = {}
    for key in ("causeDescription", "errorType", "errorTypeDescription",
                "errorWarningMessage", "errorWarningDetail"):
        value = status.get(key)
        if not isinstance(value, str) or not value.strip():
            continue
        for secret in secrets:
            if secret:
                value = value.replace(str(secret), "[REDACTED]")
        value = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [REDACTED]", value)
        value = re.sub(r'''(?ix)(\b(?:access_token|refresh_token|id_token|client_secret|password|authorization)\b["']?\s*[:=]\s*)(?:"[^"]*"|'[^']*'|[^\s,;<>]+)''', r"\1[REDACTED]", value)
        value = re.sub(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", "[REDACTED]", value)
        value = re.sub(r"(?is)-----BEGIN [^-]*PRIVATE KEY-----.*?-----END [^-]*PRIVATE KEY-----", "[REDACTED]", value)
        details[key] = value[:8192]
    return details


def tracking_target(properties_file):
    return target(properties_file)


def track_framework_request(properties_file, request_id, wait, interval, artifacts, *, approved_target=None):
    """Use only the supported GET-only Core command for an accepted request."""
    props = approved_target if approved_target is not None else target(properties_file)
    with framework_command(properties_file, props, artifacts, request_id=request_id,
                           wait=wait, interval=interval) as (result, code):
        return result, code


def resume(receipt_file, properties_file, output, *, wait_seconds=None, poll_interval=None):
    receipt = read_json(receipt_file)
    props = tracking_target(properties_file)
    artifacts = project_artifacts(receipt.get("project_id"))
    source = artifact_path(receipt_file, artifacts)
    identity = receipt.get("approval_identity")
    if not isinstance(identity, str) or not re.fullmatch(r"[0-9a-f]{64}", identity):
        raise ValueError("Invalid saved approval identity")
    ledger = artifacts / "pillars/erp/project-financial-management" / TASK_FOLDER / "ess-attempts" / (identity + ".json")
    if (receipt.get("receipt_version") != "1.0" or receipt.get("task_code") != TASK_CODE
            or receipt.get("task_name") != TASK_NAME or receipt.get("jobDefinitionId") != JOB
            or receipt.get("environment") != props["environment"]
            or receipt.get("restBaseUrl") != props["restBaseUrl"]
            or receipt.get("status") != "accepted" or receipt.get("attempt_file") != str(ledger)
            or receipt != read_json(ledger)):
        raise ValueError("Receipt identity, target or authoritative acceptance binding does not match")
    request_id = positive(receipt.get("requestId"), "saved requestId")
    options = object_value(receipt.get("execution_options"), "saved execution options",
                           required={"wait_seconds", "poll_interval_seconds"})
    wait = options["wait_seconds"] if wait_seconds is None else wait_seconds
    interval = options["poll_interval_seconds"] if poll_interval is None else poll_interval
    if isinstance(wait, bool) or not isinstance(wait, int) or wait < 0:
        raise ValueError("Read-only wait_seconds must be nonnegative")
    positive(interval, "poll_interval")
    out = fresh_output(output, artifacts, [source, ledger, properties_file])
    stage = "read_only_tracking"
    evidence = {"request_id_matches": False, "job_definition_present": False,
                "job_binding_source": "accepted_receipt"}
    try:
        framework, code = track_framework_request(properties_file, request_id, wait, interval, artifacts,
                                                  approved_target=props)
        execution = object_value(framework.get("execution_result"), "framework result")
        status = object_value(execution.get("status_payload"), "framework status")
        safe = {k: status[k] for k in ("requestId", "jobDefinitionId", "state", "cause",
                "processPhase", "completedTime", "elapsedTime", "ecid")
                if k in status and isinstance(status[k], (str, int, bool, type(None)))}
        evidence.update(returned_identity=safe,
                        request_id_present=status.get("requestId") is not None,
                        job_definition_present=status.get("jobDefinitionId") is not None)
        stage = "identity_verification"
        evidence["request_id_matches"] = (not isinstance(status.get("requestId"), bool)
            and str(status.get("requestId")) == str(request_id))
        if (not evidence["request_id_matches"] or execution.get("submitted") is not False
                or str(execution.get("requestId")) != str(request_id)):
            raise ValueError("Missing or conflicting returned request identity")
        if status.get("jobDefinitionId") is not None and status["jobDefinitionId"] != JOB:
            raise ValueError("Conflicting returned job identity")
        evidence["job_binding_source"] = "response_and_receipt" if evidence["job_definition_present"] else "accepted_receipt"
        # Preserve Core's classification; report a raw-state disagreement rather than overriding it.
        result = {"execution_result": {"submitted": False, "requestId": request_id,
                    "terminal": execution.get("terminal"), "success": execution.get("success"),
                    "status_payload": safe},
                  "diagnostics": {"timed_out_waiting": code == 3, "framework_exit_code": code,
                    "wait_seconds": wait, "poll_interval": interval,
                    "identity_verification": evidence,
                    "classification_discrepancy": status.get("state") == "SUCCEEDED" and execution.get("success") is not True,
                    "job_error_reported": any(status.get(k) for k in ("errorType", "errorWarningMessage", "errorWarningDetail")),
                    "job_error_details": safe_error_details(status)},
                  "audit_summary": {"task_code": TASK_CODE, "environment": props["environment"],
                    "jobDefinitionId": JOB, "accepted_receipt": str(source), "attempt_file": str(ledger)}}
        stage = "output_persistence"
        write_json(out, result)
        return result
    except Exception as error:
        recovery = {"task_code": TASK_CODE, "environment": props["environment"],
                    "jobDefinitionId": JOB, "requestId": request_id, "stage": stage,
                    "failure_class": "verification_failed" if stage == "identity_verification" else
                        "artifact_persistence" if stage == "output_persistence" else
                        error.failure_class if isinstance(error, FrameworkFailure) else "transport_or_environment",
                    "identity_verification": evidence,
                    "next_action": "Keep acceptance; diagnose the same request; never submit"}
        if stage != "output_persistence":
            try:
                write_json(out, recovery)
            except OSError:
                recovery["diagnostic_persistence_failed"] = True
        raise HandoffFailure(recovery) from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    local = modes.add_parser("preview", help="Local payload validation only; no authentication or Fusion calls")
    local.add_argument("--payload-file", required=True)
    local.add_argument("--project-id", required=True)
    local.add_argument("--properties", required=True)
    local.add_argument("--output", required=True)
    mutation = modes.add_parser("submit", help="One new-submit attempt after exact workflow approval")
    mutation.add_argument("--delegation-file", required=True)
    mutation.add_argument("--properties", required=True)
    mutation.add_argument("--output", required=True)
    tracking = modes.add_parser("resume", help="Read-only tracking of a bound accepted receipt")
    tracking.add_argument("--receipt", required=True)
    tracking.add_argument("--properties", required=True)
    tracking.add_argument("--output", required=True)
    tracking.add_argument("--wait-seconds", type=int)
    tracking.add_argument("--poll-interval", type=int)
    args = parser.parse_args(argv)
    try:
        if args.mode == "preview":
            result = preview(args.payload_file, args.properties, args.project_id, args.output)
        elif args.mode == "submit":
            result = submit(args.delegation_file, args.properties, args.output)
        else:
            result = resume(args.receipt, args.properties, args.output,
                            wait_seconds=args.wait_seconds, poll_interval=args.poll_interval)
        print(json.dumps({"task_code": TASK_CODE, "status":
                         result.get("status", "tracked"), "requestId":
                         result.get("requestId", result.get("execution_result", {}).get("requestId")),
                         "scheduler_state": result.get("execution_result", {}).get("status_payload", {}).get("state"),
                         "classification_discrepancy": result.get("diagnostics", {}).get("classification_discrepancy", False)}))
        if args.mode == "resume":
            if result["diagnostics"]["timed_out_waiting"]:
                return 3
            if result["execution_result"]["terminal"] and not result["execution_result"]["success"]:
                return 4
        return 0
    except HandoffFailure as error:
        try:
            if not Path(args.output).exists():
                write_json(Path(args.output), error.recovery)
        except OSError:
            pass
        print(json.dumps(error.recovery), file=sys.stderr)
        return 1
    except Exception:
        print("Task preflight stopped; no new submission authorized; inspect bindings and artifacts", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
