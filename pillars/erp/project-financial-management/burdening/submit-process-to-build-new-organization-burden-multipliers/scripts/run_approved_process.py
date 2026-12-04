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
from contextlib import contextmanager
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS"
TASK_NAME = "Submit Process to Build New Organization Burden Multipliers"
TASK_FOLDER = "burdening/submit-process-to-build-new-organization-burden-multipliers"
JOB = "JobDefinition://oracle/apps/ess/projects/foundation/setup/burdenRates/BuildNewOrganizationMultipliersJob"
FIXED = {"jobDefinitionId": JOB, "application": "FscmEss", "product": "PJF"}


class HandoffFailure(RuntimeError):
    def __init__(self, recovery):
        super().__init__("ESS handoff stopped; preserve receipts and reconcile without resubmission")
        self.recovery = recovery


class FrameworkFailure(RuntimeError):
    def __init__(self, failure_class):
        super().__init__("Framework operation failed; retain acceptance and reconcile")
        self.failure_class = failure_class if failure_class in {
            "fusion_api_error", "transport_or_environment", "authorization_or_privilege",
            "auth_expired_or_invalid", "input_validation", "artifact_persistence"
        } else "transport_or_environment"


class LookupFailure(ValueError):
    def __init__(self, matches):
        super().__init__("Organization identity is missing or ambiguous")
        self.matches = matches


class LookupDiagnostic(ValueError):
    """Only task-owned messages and scalar status facts may leave the lookup."""

    def __init__(self, stage, failure_class, message, **facts):
        super().__init__(message)
        self.diagnostic = {
            "status": "BLOCKED", "task_code": TASK_CODE, "stage": stage,
            "failure_class": failure_class, "message": message,
            "submission_attempted": False, **facts,
            "next_action": "Diagnose this lookup stage; no automatic retry or job submission",
        }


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
    object_value(payload, "payload", keys=set(FIXED) | {"requestParameters"},
                 required=set(FIXED) | {"requestParameters"})
    if any(payload[k] != value for k, value in FIXED.items()):
        raise ValueError("Only the fixed task job/application/product are supported")
    parameters = payload["requestParameters"]
    if not isinstance(parameters, list) or len(parameters) != 2:
        raise ValueError("Exactly two ordered organization arguments are required")
    for index, parameter in enumerate(parameters, 1):
        object_value(parameter, "argument", keys={"name", "paramType", "value"},
                     required={"name", "paramType", "value"})
        if parameter["name"] != "submit.argument" + str(index) or parameter["paramType"] != "STRING":
            raise ValueError("Organization arguments require ordered STRING parameters")
    identifier, name = parameters[0]["value"], parameters[1]["value"]
    if not isinstance(identifier, str) or not re.fullmatch(r"[1-9][0-9]{0,17}", identifier):
        raise ValueError("OrganizationId must be a canonical positive string with at most18digits")
    if not isinstance(name, str) or not name.strip() or len(name) > 240:
        raise ValueError("OrganizationName must be nonblank and at most240characters")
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


def resolve_organization(properties_file, project_id, output, *, name=None, organization_id=None,
                         rest_preflight_file=None):
    progress = {"stage": "lookup_preflight"}
    try:
        return _resolve_organization(properties_file, project_id, output, name=name,
                                     organization_id=organization_id,
                                     rest_preflight_file=rest_preflight_file, progress=progress)
    except LookupFailure:
        raise
    except Exception as error:
        if isinstance(error, LookupDiagnostic):
            failure = error
        else:
            stage = progress["stage"]
            failure_class = ("input_validation" if stage == "lookup_preflight" else
                             "artifact_persistence" if isinstance(error, OSError) else
                             "catalog_or_metadata_mismatch" if stage == "lookup_response" else
                             "transport_or_environment")
            safe_preflight_messages = {
                "An organization name or ID is required", "Invalid organization name",
                "Invalid organization ID", "Invalid properties syntax",
                "Duplicate or empty target identity",
                "Configured environment and restBaseUrl are required",
                "Configured target must be a trusted HTTPS origin",
                "A selected non-template project identity is required",
                "Selected project must already exist inside the project workspace",
                "Selected project artifacts must already exist",
                "Active workflow REST preflight evidence is required",
                "Task artifact must be inside the selected project artifacts",
                "REST preflight evidence must bind the selected target and workflow source",
                "Workflow-selected REST framework version is missing or invalid",
                "A distinct unused output is required", "Output directory must already exist",
            }
            message = str(error) if stage == "lookup_preflight" and str(error) in safe_preflight_messages else (
                "Lookup stopped during " + stage + "; exception type: " + type(error).__name__)
            failure = LookupDiagnostic(stage, failure_class, message)
        # Only persist after output containment/freshness checks have passed.
        # Never copy exception text, stderr, response bodies or credentials.
        if "output" in progress:
            try:
                write_json(progress["output"], failure.diagnostic)
            except OSError:
                failure.diagnostic["diagnostic_persistence_failed"] = True
        raise failure from None


def _resolve_organization(properties_file, project_id, output, *, name=None, organization_id=None,
                          rest_preflight_file=None, progress):
    """Resolve identity through the supported REST CLI with quoted exact filters."""
    if name is None and organization_id is None:
        raise ValueError("An organization name or ID is required")
    if name is not None and (not isinstance(name, str) or not name.strip() or len(name) > 240):
        raise ValueError("Invalid organization name")
    if organization_id is not None:
        if isinstance(organization_id, bool) or not re.fullmatch(r"[1-9][0-9]{0,17}", str(organization_id)):
            raise ValueError("Invalid organization ID")
        organization_id = int(organization_id)
    props = target(properties_file)
    artifacts = project_artifacts(project_id)
    if rest_preflight_file is None:
        raise ValueError("Active workflow REST preflight evidence is required")
    evidence_path = artifact_path(rest_preflight_file, artifacts)
    evidence = read_json(evidence_path)
    if (evidence.get("environment") != props["environment"]
            or evidence.get("restBaseUrl") != props["restBaseUrl"]
            or not isinstance(evidence.get("evidence_reference"), str)
            or not evidence["evidence_reference"].strip()):
        raise ValueError("REST preflight evidence must bind the selected target and workflow source")
    version = evidence.get("rest_framework_version")
    if isinstance(version, bool) or not re.fullmatch(r"[1-9][0-9]*", str(version)):
        raise ValueError("Workflow-selected REST framework version is missing or invalid")
    version = str(version)
    out = fresh_output(output, artifacts, [properties_file, evidence_path])
    progress["output"] = out
    progress["stage"] = "lookup_storage"
    offset, pages, matches = 0, 0, set()
    with tempfile.TemporaryDirectory(prefix="organization-lookup-", dir=artifacts) as temporary:
        raw = Path(temporary) / "page.json"
        raw.touch(mode=0o600)
        while True:
            query = "ClassificationCode='PA_EXPENDITURE_ORG' and Status='A'"
            if name is not None:
                query += " and OrganizationName='" + name.replace("'", "''") + "'"
            if organization_id is not None:
                query += " and OrganizationId=" + str(organization_id)
            command = [sys.executable, "-B", str(ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"),
                "/fscmRestApi/resources/11.13.18.05/projectClassifiedOrganizationsLOV",
                "--properties", str(Path(properties_file).resolve()), "--method", "GET",
                "--header", "REST-Framework-Version=" + version,
                "--query", "q=" + query, "--query", "limit=500", "--query", "offset=" + str(offset),
                "--query", "onlyData=true", "--query",
                "fields=OrganizationId,OrganizationName,OrganizationClassificationId,ClassificationCode,Status",
                "--token-cache", "auto", "--no-open-browser", "--output", str(raw)]
            if target(properties_file) != props:
                raise ValueError("Configured target changed before lookup")
            raw.write_text("")
            progress["stage"] = "lookup_request"
            try:
                process = subprocess.run(command, capture_output=True, timeout=420, check=False)
            except subprocess.TimeoutExpired:
                raise LookupDiagnostic("lookup_request", "process_timeout",
                    "Core organization lookup exceeded the 420-second command timeout", timeout_seconds=420) from None
            if target(properties_file) != props:
                raise LookupDiagnostic("lookup_request", "input_validation",
                    "Configured target changed during organization lookup")
            if process.returncode != 0:
                stderr = getattr(process, "stderr", b"") or b""
                if isinstance(stderr, bytes):
                    stderr = stderr.decode("utf-8", errors="replace")
                # Core's documented CLI error prefix; retain only the numeric
                # status, never the URL, headers, error body or arbitrary text.
                match = re.search(r"(?m)^Error: HTTP ([45][0-9]{2}) calling ", stderr)
                status = int(match.group(1)) if match else None
                category = ("auth_expired_or_invalid" if status == 401 else
                            "authorization_or_privilege" if status == 403 else
                            "fusion_api_error" if status else "transport_or_environment")
                raise LookupDiagnostic("lookup_request", category,
                    "Core organization lookup failed" + (" with HTTP " + str(status) if status else
                    "; no HTTP status was available from Core"),
                    core_exit_code=process.returncode, http_status=status)
            progress["stage"] = "lookup_response"
            try:
                page = read_json(raw, service_response=True)
            except (ValueError, UnicodeError):
                raise LookupDiagnostic("lookup_response", "catalog_or_metadata_mismatch",
                    "Core lookup output is not a valid JSON object") from None
            if (not isinstance(page.get("items"), list) or type(page.get("hasMore")) is not bool
                    or type(page.get("offset")) is not int or page["offset"] != offset
                    or type(page.get("limit")) is not int or page["limit"] <= 0):
                raise LookupDiagnostic("lookup_response", "catalog_or_metadata_mismatch",
                    "Lookup page requires items array, hasMore boolean, matching offset and positive limit")
            pages += 1
            for item in page["items"]:
                object_value(item, "organization", required={"OrganizationId", "OrganizationName", "ClassificationCode", "Status"})
                identifier, exact_name = item["OrganizationId"], item["OrganizationName"]
                if (isinstance(identifier, bool) or not re.fullmatch(r"[1-9][0-9]{0,17}", str(identifier))
                        or not isinstance(exact_name, str) or not exact_name.strip() or len(exact_name) > 240):
                    raise LookupDiagnostic("lookup_response", "catalog_or_metadata_mismatch",
                        "Lookup row has an invalid organization ID or name")
                if (item["ClassificationCode"] == "PA_EXPENDITURE_ORG" and item["Status"] == "A"
                        and (name is None or exact_name == name)
                        and (organization_id is None or int(identifier) == organization_id)):
                    matches.add((int(identifier), exact_name))
            if not page["hasMore"]:
                break
            if not page["items"]:
                raise LookupDiagnostic("lookup_response", "catalog_or_metadata_mismatch",
                    "Lookup page reports hasMore=true but contains no items")
            offset += page["limit"]
    if len(matches) != 1:
        raise LookupFailure(len(matches))
    identifier, exact_name = matches.pop()
    result = {"status": "identity_resolved", "environment": props["environment"],
              "restBaseUrl": props["restBaseUrl"], "OrganizationId": str(identifier),
              "OrganizationName": exact_name, "ClassificationCode": "PA_EXPENDITURE_ORG",
              "Status": "A", "pages_read": pages, "distinct_matches": 1,
              "rest_preflight": {"rest_framework_version": version,
                  "evidence_reference": evidence["evidence_reference"], "artifact": str(evidence_path)}}
    progress["stage"] = "lookup_persistence"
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
        yield result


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
        with framework_command(properties_file, props, artifacts, payload=payload) as result:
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


def safe_error_details(status: dict, *, secrets=()) -> dict:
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



def resume(receipt_file, properties_file, output, *, wait_seconds=None, poll_interval=None):
    receipt = read_json(receipt_file)
    props = target(properties_file)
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
    try:
        with framework_command(properties_file, props, artifacts, request_id=request_id,
                               wait=wait, interval=interval) as framework:
            execution = object_value(framework.get("execution_result"), "framework execution")
            status = object_value(execution.get("status_payload"), "framework status")
            stage = "identity_verification"
            if (execution.get("submitted") is not False
                    or positive(execution.get("requestId"), "tracked requestId") != request_id
                    or str(status.get("requestId")) != str(request_id)
                    or isinstance(status.get("requestId"), bool)
                    or status.get("jobDefinitionId") != JOB):
                raise ValueError("Status belongs to another request/job or omits identity")
            # Keep Core's classification unchanged and retain only status facts.
            safe = {k: status[k] for k in ("requestId", "jobDefinitionId", "state", "cause",
                    "processPhase", "completedTime", "elapsedTime", "ecid")
                    if k in status and isinstance(status[k], (str, int, bool, type(None)))}
            summary = object_value(execution.get("status"), "framework status summary")
            diagnostics = object_value(framework.get("diagnostics"), "framework diagnostics")
            result = {
                "execution_result": {"submitted": False, "requestId": request_id,
                    "terminal": execution["terminal"], "success": execution["success"],
                    "status_payload": safe,
                    "status": {k: v for k, v in summary.items()
                               if k in {"requestId", "state", "cause", "processPhase", "completedTime",
                                        "elapsedTime", "terminal", "success", "ecid"}}},
                "diagnostics": {k: diagnostics[k] for k in ("wait_seconds", "poll_interval", "timed_out_waiting")
                                if k in diagnostics},
                "audit_summary": {"environment": props["environment"], "task_code": TASK_CODE,
                    "jobDefinitionId": JOB, "requestId": request_id,
                    "accepted_receipt": str(source), "attempt_file": str(ledger)}}
            result["diagnostics"]["job_error_reported"] = any(
                status.get(k) for k in ("errorType", "errorWarningMessage", "errorWarningDetail"))
            result["diagnostics"]["job_error_details"] = safe_error_details(status)
        stage = "output_persistence"
        write_json(out, result)
        return result
    except Exception as error:
        raise HandoffFailure({"task_code": TASK_CODE, "environment": props["environment"],
                              "jobDefinitionId": JOB, "requestId": request_id,
                              "stage": stage, "failure_class":
                              "artifact_persistence" if stage == "output_persistence" else
                              error.failure_class if isinstance(error, FrameworkFailure) else
                              "verification_failed" if stage == "identity_verification" else
                              "transport_or_environment", "next_action":
                              "Keep acceptance; resume the same request after read-only diagnosis; never submit"}) from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    lookup = modes.add_parser("resolve", help="Read-only active expenditure organization lookup through Core REST CLI")
    lookup.add_argument("--organization-name")
    lookup.add_argument("--organization-id")
    lookup.add_argument("--rest-preflight-file", required=True,
                        help="Target-bound REST version evidence prepared under the task skill's selection policy; required even when using its reviewed fallback")
    lookup.add_argument("--project-id", required=True)
    lookup.add_argument("--properties", required=True)
    lookup.add_argument("--output", required=True)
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
        if args.mode == "resolve":
            result = resolve_organization(args.properties, args.project_id, args.output,
                                          name=args.organization_name, organization_id=args.organization_id,
                                          rest_preflight_file=args.rest_preflight_file)
        elif args.mode == "preview":
            result = preview(args.payload_file, args.properties, args.project_id, args.output)
        elif args.mode == "submit":
            result = submit(args.delegation_file, args.properties, args.output)
        else:
            result = resume(args.receipt, args.properties, args.output,
                            wait_seconds=args.wait_seconds, poll_interval=args.poll_interval)
        print(json.dumps({"task_code": TASK_CODE, "status":
                         result.get("status", "tracked"), "requestId":
                         result.get("requestId", result.get("execution_result", {}).get("requestId"))}))
        if args.mode == "resume":
            if result["diagnostics"]["timed_out_waiting"]:
                return 3
            if result["execution_result"]["terminal"] and not result["execution_result"]["success"]:
                return 4
        return 0
    except HandoffFailure as error:
        # The operation already validated this destination. Preserve a safe
        # failure artifact when possible, without overwriting a partial receipt.
        try:
            if not Path(args.output).exists():
                write_json(Path(args.output), error.recovery)
        except OSError:
            pass
        print(json.dumps(error.recovery), file=sys.stderr)
        return 1
    except LookupDiagnostic as error:
        print(json.dumps(error.diagnostic), file=sys.stderr)
        return 1
    except LookupFailure as error:
        print(json.dumps({"status": "MISSING" if error.matches == 0 else "AMBIGUOUS",
                          "stage": "organization_lookup", "failure_class": "input_validation",
                          "distinct_matches": error.matches,
                          "next_action": "Check the exact expenditure organization name and ID"}), file=sys.stderr)
        return 1
    except Exception:
        print("Task preflight stopped; no new submission authorized; inspect bindings and artifacts", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
