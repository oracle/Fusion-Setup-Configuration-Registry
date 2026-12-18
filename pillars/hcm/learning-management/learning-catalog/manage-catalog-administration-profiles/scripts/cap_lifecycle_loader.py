"""Disposable-only CAP lifecycle qualification through shared Data Loader.

General lifecycle cutover remains disabled. The explicit user qualification
waiver covers queue-time protection uncertainty, never current eligibility,
artifact approval, transport authorization, or successful completion.
"""
from __future__ import annotations

import argparse
import copy
import io
import json
from pathlib import Path
import sys
import zipfile

import cap_create_handoff as common
import cap_lifecycle as native
import cap_lifecycle_inspection as inspection
import cap_lifecycle_loader_validation as candidate_validation
import cap_lifecycle_policy as policy
import cap_update_submission as submission

ROUTE = "cap-disposable-lifecycle-loader-v1"
NODES = ("CAP-LQ-INPUT", "CAP-LQ-OBSERVE", "CAP-LQ-DESIGN", "CAP-LQ-ARTIFACT", "CAP-LQ-READY")
WARNING = ("Disposable-only qualification explicitly authorized by the user. "
           "Queue-time provider/usage protection remains unverified; this test "
           "does not qualify general rollout, concurrency safety or migration.")


def qualification(request, authorization, observed=None):
    inspection.request_read(request)
    policy.require(not request.get("destination_number"), "Migration is outside disposable qualification")
    policy.require(isinstance(authorization, dict)
        and authorization.get("kind") == "disposable_lifecycle_qualification"
        and authorization.get("allowReadinessOverride") is True
        and authorization.get("disposable") is True
        and authorization.get("generalRolloutApproved") is False
        and authorization.get("queueTimeProtectionVerified") is False
        and isinstance(authorization.get("userAuthorization"), str)
        and authorization["userAuthorization"].strip(), "Explicit scoped user qualification waiver required")
    for key in ("number", "expected_id", "expected_name", "host", "environment"):
        policy.require(isinstance(request.get(key), str) and request[key]
                       and authorization.get(key) == request[key], "Qualification target identity differs")
    policy.require(authorization.get("operations") == ["deactivate", "activate", "delete"],
                   "Only the three disposable lifecycle operations are supported")
    if observed is not None:
        value = observed["baseline"]
        policy.require(value.get("learningCatalogProfileNumber") == authorization["number"]
            and value.get("learningCatalogProfileId") == authorization["expected_id"]
            and value.get("name") == authorization["expected_name"]
            and value.get("isSystemDefault") == "N"
            and "providerNamesList" in value and value["providerNamesList"] in (None, ""),
            "Disposable target is default, provider-linked, missing provider observation or changed")


def graph():
    task = common.cap_workflow.shared_plan()["task"]
    nodes = {n["id"]: n for n in task["nodes"]}
    current = nodes["CAP-SELECT"]["transitions"].get("lifecycle_loader_qualification")
    for expected in NODES:
        policy.require(current == expected, "Disposable loader graph is missing or stale")
        current = nodes[expected]["transitions"].get("passed")
    policy.require(nodes[NODES[-1]]["action_type"] == "terminal", "Qualification terminal required")


def archive_check(content, candidate):
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        policy.require(archive.namelist() == ["learningCatalogProfiles.dat"] and archive.testzip() is None,
                       "Exactly one valid root lifecycle DAT required")
        return candidate_validation.validate_candidate_dat(archive.read("learningCatalogProfiles.dat"), candidate)


def context(project, authorization, loader):
    run_config = common.project_run_config(project, create=True)
    run_id = loader.metadata.read_run_id(run_config)
    evidence = {"environment": {"name": authorization["environment"], "host": authorization["host"]},
                "runbook": {"status": "active", "runID": run_id,
                    "projectStateRef": str((project / "state/project-state.json").relative_to(common.REPO))}}
    config, run_id, binding = common._project_context(project, evidence, loader, run_config_path=run_config)
    return config, run_id, binding, run_config


def prepare(*, request, authorization_path, mapping_path, task_context_path, project_root, output_dir,
            inspect=inspection.inspect):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and cap_lifecycle_session.start in the same interactive session. Saved previews cannot authorize execution.')
    project = Path(project_root).resolve(strict=True)
    destination = Path(output_dir).resolve()
    paths = [Path(p).resolve(strict=True) for p in (authorization_path, mapping_path, task_context_path)]
    policy.require(all(common._inside(p, project) for p in paths)
                   and common._inside(destination, project) and not destination.exists(),
                   "Use project-owned inputs and a new preparation directory")
    authorization, mapping, task_context = map(common._json, paths)
    qualification(request, authorization)
    graph()
    source_hash = common.source_fingerprint()
    input_hashes = [common._file_digest(p) for p in paths]
    loader, hook = common.shared_loader(), common.shared_hook()
    config, run_id, project_binding, run_config = context(project, authorization, loader)
    observed = inspect(request)
    qualification(request, authorization, observed)
    # Mapping facts retain their runtime-evidence attribution. Determine current
    # lifecycle eligibility from the independent inspection above.
    common._verify_evidence_refs(mapping, project)
    mapping = copy.deepcopy(mapping)
    mapping["baseline"] = observed["baseline"]
    mapping["intendedFields"] = {"status": policy.STATES[request["operation"]]}
    candidate = candidate_validation.build_candidate(request, observed, mapping)
    if candidate["status"] != "candidate_only":
        return candidate
    tasks = [t for t in task_context.get("tasks", []) if t.get("task_code") == common.cap_workflow.CODE]
    policy.require(len(tasks) == 1 and tasks[0].get("task_name") == common.cap_workflow.TASK
                   and type(tasks[0].get("sequence")) is int and tasks[0]["sequence"] > 0,
                   "Exact CAP task context required")
    destination.mkdir(mode=0o700, parents=True)
    dat = destination / "learningCatalogProfiles.dat"
    with dat.open("x") as stream:
        stream.write(candidate["dat"])
    preflight_path = destination / "shared-preflight.json"
    common._run_preflight(dat, preflight_path, 180, run_config_path=run_config)
    preflight = loader.load_preflight_envelope(preflight_path)
    archive = Path(preflight.get("approvedArtifactPath", "")).resolve(strict=True)
    policy.require(common._inside(archive, destination) and preflight.get("taskRouted") is True
        and preflight.get("mappingComplete") is True and preflight.get("sourceType") is None
        and preflight.get("host") == config["host"] and preflight.get("environment") == config["environment"]
        and preflight.get("runID") == run_id
        and common._file_digest(archive) == preflight.get("archiveSha256"), "Preflight context or archive differs")
    archive_check(archive.read_bytes(), candidate)
    # Preflight can take time: refresh through the declared GET route before
    # freezing, never after approval. Any baseline drift requires new preparation.
    latest = inspect(request)
    qualification(request, authorization, latest)
    policy.require(latest["baseline"] == observed["baseline"], "CAP changed during preparation")
    candidate = candidate_validation.build_candidate(request, latest, mapping)
    policy.require(candidate["status"] == "candidate_only", "Lifecycle eligibility changed")
    archive_check(archive.read_bytes(), candidate)
    plan = hook.data_load(paths[2], common.cap_workflow.TASK, tasks[0]["sequence"], True)
    results = []
    for resource in plan["taskValidation"]["ruleResources"]:
        covered = [n["id"] for n in resource["nodes"] if n["id"] in NODES[:-1]]
        overridden = "CAP-LQ-DESIGN" in covered
        results.append({"source": resource["file"],
            "status": "overridden" if overridden else "passed" if covered else "not_applicable",
            "issues": [{"severity": "warning" if overridden else "info",
                        "message": WARNING if overridden else "Evaluated: " + ", ".join(covered)}] if covered else [],
            "changes": []})
    final = {"route": ROUTE, "operation": request["operation"], "request": request,
        "authorization": authorization, "candidate": candidate, "observation": latest,
        "archiveSha256": preflight["archiveSha256"], "archiveName": archive.name,
        "environment": {"name": config["environment"], "host": config["host"]},
        "runbook": {"status": "active", "runID": run_id}, "projectBinding": project_binding,
        "sourceFingerprint": source_hash, "sharedPreflightSha256": common._file_digest(preflight_path),
        "mappingEvidenceSha256": common._digest(mapping), "writeEligible": False,
        "generalRolloutQualified": False, "warning": WARNING}
    policy.require([common._file_digest(p) for p in paths] == input_hashes
        and common.source_fingerprint() == source_hash, "Preparation inputs changed")
    preview = hook.build_data_load_preview({"taskContextPath": str(paths[2]), "taskName": common.cap_workflow.TASK,
        "sequence": tasks[0]["sequence"], "finalData": final, "ruleResults": results,
        "allowReadinessOverride": True})["preview"]
    retained = {"preview": preview, "previewSha256": common._digest(preview),
                "archivePath": str(archive), "sharedPreflightPath": str(preflight_path)}
    output = destination / "lifecycle-loader-preview.json"
    common._save_new(output, retained)
    return {"status": "awaiting_exact_load_approval", "previewPath": str(output),
            "previewSha256": retained["previewSha256"], "archivePath": str(archive),
            "archiveSha256": final["archiveSha256"], "operation": request["operation"],
            "row": candidate["row"], "warning": WARNING}


def frozen(path, project, digest, loader, *, require_preflight=True):
    path = Path(path).resolve(strict=True)
    policy.require(common._inside(path, project), "Preview outside project")
    retained = common._json(path)
    preview = retained["preview"]
    policy.require(policy.sha(digest) and digest == retained["previewSha256"] == common._digest(preview),
                   "Exact approved preview digest required")
    final = preview["finalData"]
    policy.require(final.get("route") == ROUTE and preview.get("taskCode") == common.cap_workflow.CODE
        and preview.get("executionRoute") == "data-loader" and final.get("writeEligible") is False,
        "Not a disposable lifecycle Data Loader preview")
    qualification(final["request"], final["authorization"], final["observation"])
    policy.require(final["operation"] == final["request"]["operation"] == final["candidate"]["operation"]
        and final["candidate"]["profile_number"] == final["request"]["number"]
        and final["candidate"]["environment"] == final["environment"], "Frozen operation or target differs")
    archive = Path(retained["archivePath"]).resolve(strict=True)
    policy.require(common._inside(archive, path.parent) and archive.name == final["archiveName"]
        and common._file_digest(archive) == final["archiveSha256"], "Approved archive changed")
    archive_check(archive.read_bytes(), final["candidate"])
    config, run_id, binding, run_config = context(project, final["authorization"], loader)
    policy.require(binding == final["projectBinding"] and run_id == final["runbook"]["runID"],
                   "Project or Run Book changed")
    preflight_path = Path(retained["sharedPreflightPath"]).resolve()
    if require_preflight:
        policy.require(common._inside(preflight_path, path.parent)
            and common._file_digest(preflight_path) == final["sharedPreflightSha256"], "Preflight changed")
        preflight = loader.load_preflight_envelope(preflight_path)
        policy.require(preflight.get("taskRouted") is True and preflight.get("mappingComplete") is True
            and preflight.get("sourceType") is None and Path(preflight["approvedArtifactPath"]).resolve() == archive
            and preflight.get("archiveSha256") == final["archiveSha256"] and preflight.get("runID") == run_id
            and preflight.get("host") == config["host"] and preflight.get("environment") == config["environment"],
            "Frozen preflight binding differs")
    return retained, final, archive, preflight_path, run_config


def run_paths(project, final):
    # Share the native lifecycle profile lock; a transport change must not
    # bypass an unresolved lifecycle attempt.
    marker = {"observation": final["observation"], "request": final["request"],
              "approval_instance": common._digest(final)[:32]}
    return native.run_paths(project, marker)


def submit(*, preview_path, project_root, approved_digest, approve=False):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and cap_lifecycle_session.start in the same interactive session. Saved previews cannot authorize execution.')
    policy.require(approve is True, "Explicit exact-load approval required")
    project = Path(project_root).resolve(strict=True)
    loader, hook = common.shared_loader(), common.shared_hook()
    retained, final, archive, preflight, run_config = frozen(preview_path, project, approved_digest, loader)
    lock, attempt, receipt = run_paths(project, final)
    with native.profile_guard(lock):
        policy.require(not lock.exists() and not attempt.exists() and not receipt.exists(),
                       "Existing lifecycle attempt must be reconciled; never replay")
        approved = hook.approve_data_load_preview({"preview": retained["preview"]})
        checked = hook.verify_approved_data_load_archive(approved, archive)
        envelope = Path(preview_path).parent / "approved-task-envelope.json"
        common._save_new(envelope, checked["taskValidationEnvelope"])
        frozen(preview_path, project, approved_digest, loader)
        marker = {"route": ROUTE, "previewSha256": approved_digest, "archiveSha256": final["archiveSha256"],
                  "operation": final["operation"], "status": "attempt_started", "retryAllowed": False}
        submission._save_exclusive(lock, marker)
        submission._save_exclusive(attempt, marker)
        try:
            result = loader.upload_approved_preflight(preflight, task_validation_envelope=envelope,
                run_config_path=run_config, auth_options={"token_cache": "auto"})
        except BaseException as exc:
            stage = getattr(exc, "stage", None)
            error = {**marker, "status": "failed_or_uncertain",
                "stage": stage if stage in {"approval", "task-validation", "ucm-upload", "data-load-initiation", "authentication"} else "shared-submission",
                "environment": final["environment"],
                "ContentId": submission._safe_external_id(getattr(exc, "content_id", None)),
                "recommendedAction": "Reconcile this attempt; do not replay or release the profile lock."}
            http_status = getattr(exc, "http_status", None)
            if type(http_status) is int and 100 <= http_status <= 599:
                error.update(httpStatus=http_status,
                    failureClass="auth/authz" if http_status in (401, 403) else "Fusion API")
            else:
                error["failureClass"] = "transport/environment"
            error["message"] = "timeout" if isinstance(exc, TimeoutError) else "Shared submission failed; effects may be uncertain"
            try:
                submission._save_exclusive(receipt, error)
            except (OSError, ValueError):
                pass  # Durable lock and attempt still prevent blind replay.
            raise
        record = {**marker, "status": "submitted", "RequestId": submission._safe_external_id(result.get("RequestId")),
                  "ContentId": submission._safe_external_id(result.get("ContentId")), "archiveName": final["archiveName"]}
        try:
            submission._save_exclusive(receipt, record)
        except (OSError, ValueError):
            return {"status": "submitted", "result": result, "warning": "Receipt persistence failed; lock retained, do not resubmit"}
        for internal in (preflight, envelope):
            try:
                internal.unlink()
            except OSError:
                pass
        return {"status": "submitted", "result": result, "receiptPath": str(receipt)}


def load_succeeded(status, receipt, final):
    """Require correlation, terminal row counts and complete error retrieval."""
    sets = status.get("dataSets", [])
    if str(status.get("RequestId")) != str(receipt.get("RequestId")) or len(sets) != 1:
        return False
    row = sets[0]
    if (str(row.get("DataSetRequestId")) != str(receipt.get("RequestId"))
            or row.get("UcmContentId") != receipt.get("ContentId")
            or row.get("DataSetName") != final["archiveName"]
            or row.get("DataSetStatus") != "ORA_SUCCESS"):
        return False
    for field, expected in (("ObjectTotalCount", 1), ("ObjectLoadedCount", 1),
                            ("ObjectErrorCount", 0), ("ImportErrorCount", 0),
                            ("LineErrorCount", 0), ("UnprocessedCount", 0)):
        if str(row.get(field)) != str(expected):
            return False
    return all(status.get(field) in ([], 0) for field in
               ("errorCount", "dataSetErrors", "nonFsmErrorLogs", "nonFsmErrorLogErrors"))


def readback_matches(final, observed):
    if observed.get("environment") != final["environment"]:
        return False
    if observed.get("absent"):
        return final["operation"] == "delete" and observed.get("number_sha256") == policy.digest(final["request"]["number"])
    before = final["observation"]["baseline"]
    after = observed.get("baseline", {})
    fields = (*policy.PRESERVED, "learningCatalogProfileId", "providerNamesList")
    return (after.get("status") == policy.STATES[final["operation"]]
            and all(key in before and key in after and before[key] == after[key] for key in fields))


def verify(*, preview_path, project_root, inspect=inspection.inspect, status_getter=None):
    project = Path(project_root).resolve(strict=True)
    retained = common._json(Path(preview_path))
    _, final, _, _, _ = frozen(preview_path, project, retained["previewSha256"],
                              common.shared_loader(), require_preflight=False)
    lock, attempt, receipt_path = run_paths(project, final)
    receipt = common._json(receipt_path)
    policy.require(receipt.get("status") == "submitted" and receipt.get("route") == ROUTE
        and receipt.get("previewSha256") == retained["previewSha256"]
        and receipt.get("archiveSha256") == final["archiveSha256"]
        and receipt.get("RequestId") and receipt.get("ContentId"), "No correlated submitted load to verify")
    if status_getter is None:
        monitor = common._shared_module("cap_lifecycle_loader_monitor", "core/data-loader/scripts/get_data_load_info.py")
        status_getter = monitor.get_data_load_info
    status = status_getter(receipt["RequestId"])
    result = {"route": ROUTE, "status": "unverified", "operation": final["operation"],
              "RequestId": receipt["RequestId"], "loaderCompletionVerified": load_succeeded(status, receipt, final),
              "readbackVerified": False, "generalRolloutQualified": False, "processingComplete": False}
    if result["loaderCompletionVerified"]:
        request = {k: v for k, v in final["request"].items() if k != "expected_state"}
        observed = inspect(request, branch="lifecycle_verify", allow_absent=final["operation"] == "delete")
        result["readbackVerified"] = readback_matches(final, observed)
        result["processingStatus"] = observed.get("baseline", {}).get("processingStatus")
        result["observedState"] = observed.get("baseline", {}).get("status", "not_accessible" if observed.get("absent") else None)
        if result["readbackVerified"]:
            result["status"] = "verified_disposable_operation"
    directory = Path(preview_path).parent
    observed_at = policy.utc().strftime("%Y%m%dT%H%M%S%f")
    output = directory / ("verification-" + observed_at + ".json")
    proof = {**result, "observedAt": observed_at,
             "previewSha256": retained["previewSha256"], "archiveSha256": final["archiveSha256"],
             "environment": final["environment"], "loaderStatus": status}
    if result["loaderCompletionVerified"]:
        proof["readback"] = observed
    common._save_new(output, proof)
    result["verificationPath"] = str(output)
    if result["status"] == "verified_disposable_operation":
        # Keep the first successful proof at a stable location. Pending reads
        # cannot prevent completion from being retained or overwrite success.
        completed = directory / "lifecycle-loader-verification.json"
        if not completed.exists():
            common._save_new(completed, proof)
        with native.profile_guard(lock):
            if lock.exists():
                marker = common._json(lock)
                policy.require(marker.get("route") == ROUTE and marker.get("previewSha256") == retained["previewSha256"],
                               "Another lifecycle attempt owns the lock")
                lock.unlink()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "submit", "verify"))
    parser.add_argument("--project-root", required=True, type=Path)
    for key in ("request", "authorization", "mapping", "task-context", "output-dir", "preview"):
        parser.add_argument("--" + key, type=Path)
    parser.add_argument("--approved-digest")
    parser.add_argument("--approve-upload", action="store_true")
    args = parser.parse_args()
    try:
        if args.operation == "prepare":
            result = prepare(request=common._json(args.request), authorization_path=args.authorization,
                mapping_path=args.mapping, task_context_path=args.task_context, project_root=args.project_root,
                output_dir=args.output_dir)
            print(json.dumps(result, indent=2))
        elif args.operation == "submit":
            result = submit(preview_path=args.preview, project_root=args.project_root,
                approved_digest=args.approved_digest, approve=args.approve_upload)
            if result.get("warning"):
                print(result["warning"], file=sys.stderr)
            print(common.shared_loader().data_loader_report.render_initiation_report(result["result"]))
        else:
            print(json.dumps(verify(preview_path=args.preview, project_root=args.project_root), indent=2))
        return 0
    except Exception as exc:
        # Never print arbitrary transport exceptions, credentials or response bodies.
        print(json.dumps({"status": "blocked_or_uncertain", "message": str(exc) if isinstance(exc, policy.LifecycleError)
                          else "Lifecycle loader preparation/submission failed; retain attempt evidence, do not retry."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
