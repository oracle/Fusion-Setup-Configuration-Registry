"""Existing-parent ORA_PERSON Data Loader preparation and exact approval handoff.

No private transport. Shared services own schema, ZIP, Task Hook and submission.
All person-bearing artifacts remain in private storage outside the repository.
Combined new-parent creation is not enabled by this branch.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security


import argparse
import json
import os
import cap_platform as platform_support
from pathlib import Path
import subprocess
import sys
import time

import cap_contributors as intake
import cap_contributor_loader_validation as validation
import cap_create_handoff as common
import cap_create_submission as recovery
import cap_direct_person as person
import cap_workflow as workflow

require = person.require
NODES = ("CAP-SELECT", "CAP-PDL-INPUT", "CAP-PDL-OBSERVE", "CAP-PDL-DESIGN")
ROUTE = "cap-person-loader-existing-v1"


def request_rows(request):
    require(isinstance(request, dict) and set(request) <= {
        "mode", "number", "environment", "host", "confirmed_host", "headers", "people"},
        "Only existing-parent person additions are supported")
    people = request.get("people")
    require(isinstance(people, list) and 1 <= len(people) <= validation.MAX_PEOPLE,
            "Supply one to twenty selected people")
    base = {k: v for k, v in request.items() if k != "people"}
    workflow.validate_read_request(base)
    require(base.get("mode") == "exact" and "number" in base, "An existing CAP number is required")
    rows = [{**base, "person": value} for value in people]
    for row in rows:
        person.ready(row)
    task = workflow.shared_plan()["task"]
    nodes = {node["id"]: node for node in task["nodes"]}
    current = nodes["CAP-SELECT"]["transitions"].get("person_load")
    for node in (*NODES[1:], "CAP-PDL-READY"):
        require(current == node and node in nodes, "Contributor Data Loader graph is unavailable")
        current = nodes[node]["transitions"].get("passed")
    require(nodes["CAP-PDL-READY"]["action_type"] == "terminal", "Preparation must terminate before approval")
    return base, rows


def csv_request(request, path, kind="personNumber"):
    """Explicit additive CSV intake; never a native file-source conversion."""
    require(isinstance(request, dict) and "people" not in request,
            "Choose CSV intake or explicit people, not both")
    require(kind == "personNumber",
            "Email CSV resolution is unavailable; supply personNumber CSV")
    source = person.private_file(path)
    with source.open("rb") as stream:
        content = stream.read(1048577)
    parsed = intake.parse_csv(content, kind)
    require(parsed["status"] == "syntax_valid", "CSV must be nonempty with no invalid rows")
    require(parsed["unique_identifiers"] <= validation.MAX_PEOPLE,
            "CSV intake supports at most twenty unique person numbers; no automatic splitting")
    return {**request, "people": [{"kind": "person_number", "value": value}
                                  for value in parsed["identifiers"]]}, intake.summarize(parsed)


def privilege_check(value, read):
    require(isinstance(value, dict) and value.get("environment") == {"name": read["environment"], "host": read["host"]}
            and value.get("operation") == "add_person" and value.get("enforcement") == "core.data-loader"
            and value.get("status") in {"assessed", "verified"} and value.get("knownDenial") is False
            and type(value.get("grantsVerified")) is bool and value.get("personSelectionAssessed") is True
            and isinstance(value.get("source"), str) and value["source"].strip(),
            "Attributed CAP, person-selection, UCM and loader privilege assessment required")
    require(value["status"] != "verified" or value["grantsVerified"] is True,
            "Verified privileges require grant evidence, not successful GETs")


def preflight(source, envelope, run_config):
    # Restrict permissions from file creation, not after a shared artifact exists.
    result = subprocess.run([sys.executable, str(common.REPO / "core/data-loader/scripts/upload_and_initiate.py"),
        str(source), "--task-routed", "--preflight-envelope-output", str(envelope),
        "--run-config", str(run_config), "--token-cache", "auto"],
        cwd=common.REPO, capture_output=True, timeout=180, check=False, umask=0o077)
    require(result.returncode == 1 and envelope.is_file(),
            "Shared preflight failed; no upload requested; raw personal diagnostics withheld")


def prepare(request, *, project_root, task_context, private_output, privileges, retry_of=None, contributors_csv=None, csv_kind="personNumber"):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and cap_contributor_session.evaluate in the same interactive session. Saved previews cannot authorize execution.')
    start = time.monotonic()
    csv_summary = None
    if contributors_csv is not None:
        request, csv_summary = csv_request(request, contributors_csv, csv_kind)
    read, rows = request_rows(request)
    project, binding = person.binding(project_root, read)
    privilege_check(privileges, read)
    retry = None
    if retry_of is not None:
        import cap_contributor_retry
        retry = cap_contributor_retry.reconcile(retry_of, project=project, read=read, privileges=privileges)
    fingerprint = common.source_fingerprint()
    context = Path(task_context).resolve(strict=True)
    require(common._inside(context, project), "Task context must belong to this project")
    tasks = [task for task in common._json(context).get("tasks", [])
             if task.get("task_code") == workflow.CODE and task.get("task_name") == workflow.TASK]
    require(len(tasks) == 1 and type(tasks[0].get("sequence")) is int and tasks[0]["sequence"] > 0,
            "Exactly one selected CAP task is required")
    require((common.REPO / tasks[0].get("skill_path", "")).resolve() in {common.SKILL, common.SKILL / "SKILL.md"},
            "Task context points to a different skill")
    context_hash = common._file_digest(context)
    loader, hook = common.shared_loader(), common.shared_hook()
    config = learning_security.checked_config(loader.metadata.read_config(token_cache="auto"))
    require(config["environment"] == read["environment"] and config["host"] == read["host"], "Loader target mismatch")
    schema = loader.metadata.load_business_object_schema(validation.ROOT, config,
        allow_aliases=False, allow_attribute_schema_fallback=False)
    contract = validation.qualify_schema(schema)
    observations = []
    for row in rows:
        require(time.monotonic() - start < 600, "Contributor preparation deadline reached")
        observed = person.inspect(row)
        require(observed["status"] in {"no_op", "ready_for_preparation"},
                "Person selection unresolved; use the existing private person-discovery workflow")
        if observations:
            require(all(observed[key] == observations[0][key] for key in ("baseline", "criteria", "canonicalKey")),
                    "Parent or criteria changed during preparation")
        observations.append(observed)
    selected = list(dict.fromkeys(o["person"]["PersonId"] for o in observations))
    new_ids = list(dict.fromkeys(o["person"]["PersonId"] for o in observations if o["status"] != "no_op"))
    if not new_ids:
        return {"status": "no_op", "selectedCount": len(selected), "writeEligible": False,
                **({"csvIntake": csv_summary} if csv_summary else {})}
    data = validation.build_dat(read["number"], observations[0]["canonicalKey"], new_ids, schema)
    output = person.private_path(private_output)
    require(output.parent.is_dir() and platform_support.owned(output.parent, private=True) and not output.exists(),
            "Use a new directory beneath owner-only private storage")
    platform_support.mkdir_private(output)
    source = output / "learningCatalogProfiles.dat"
    with os.fdopen(platform_support.open_file(source, os.O_WRONLY | os.O_CREAT | os.O_EXCL, private=True), "wb") as stream:
        os.chmod(source, 0o600)
        stream.write(data)
    require(source.read_bytes() == data, "DAT persistence failed")
    run_config = common.project_run_config(project, create=True)
    envelope = output / "shared-preflight.json"
    preflight(source, envelope, run_config)
    person.private_file(envelope)
    frozen = loader.load_preflight_envelope(envelope)
    require(frozen.get("taskRouted") is True and frozen.get("mappingComplete") is True
            and frozen.get("host") == read["host"] and frozen.get("environment") == read["environment"]
            and frozen.get("runID") == loader.metadata.read_run_id(run_config), "Shared preflight context mismatch")
    archive = person.private_file(frozen.get("approvedArtifactPath", ""))
    require(archive.parent == output and common._file_digest(archive) == frozen.get("archiveSha256"),
            "Immutable ZIP path or hash mismatch")
    # Shared preflight packages the submitted bytes; compare its actual retained member.
    import zipfile
    with zipfile.ZipFile(archive) as bundle:
        require(bundle.namelist() == [source.name], "Unexpected ZIP members")
        validation.validate_dat(bundle.read(source.name), read["number"], observations[0]["canonicalKey"], new_ids, schema)
    plan = hook.data_load(context, workflow.TASK, tasks[0]["sequence"], False)
    results = []
    evaluated = set()
    for resource in plan["taskValidation"]["ruleResources"]:
        covered = [node["id"] for node in resource["nodes"] if node["id"] in NODES]
        evaluated.update(covered)
        results.append({"source": resource["file"], "status": "passed" if covered else "not_applicable",
                        "issues": [{"severity": "info", "message": "Evaluated: " + ", ".join(covered)}] if covered else [],
                        "changes": []})
    require(evaluated == set(NODES), "Shared Task Hook did not include every evaluated contributor node")
    final = {"route": ROUTE, "operation": "add_person", "writeEligible": False,
             "environment": {"name": read["environment"], "host": read["host"]}, "request": read,
             "archiveSha256": frozen["archiveSha256"], "bindingHash": binding,
             "sourceFingerprint": fingerprint, "contextSha256": context_hash,
             "preflightSha256": common._file_digest(envelope), "inputs": {"number": read["number"], "personIds": new_ids},
             "observations": observations, "contract": contract, "privileges": privileges,
             "runConfigSha256": common._file_digest(run_config), "runID": frozen["runID"],
             "processingVerified": False, "membershipVerified": False}
    if csv_summary is not None:
        final["csvIntake"] = csv_summary
    if retry is not None:
        final["retry"] = retry
        cap_contributor_retry.validate(final, project)
    preview = hook.build_data_load_preview({"taskContextPath": str(context), "taskName": workflow.TASK,
        "sequence": tasks[0]["sequence"], "finalData": final, "ruleResults": results})["preview"]
    require(person.binding(project, read)[1] == binding and common.source_fingerprint() == fingerprint
            and common._file_digest(context) == context_hash and common._file_digest(archive) == frozen["archiveSha256"]
            and common._file_digest(envelope) == final["preflightSha256"] and source.read_bytes() == data,
            "Preparation inputs changed")
    retained = {"preview": preview, "previewSha256": common._digest(preview), "archivePath": str(archive),
                "sharedPreflightPath": str(envelope)}
    preview_path = output / "cap-person-loader-preview.json"
    common._save_new(preview_path, retained)
    return {"status": "awaiting_exact_load_approval", "previewPath": str(preview_path),
            "previewSha256": retained["previewSha256"], "archiveSha256": frozen["archiveSha256"],
            **({"csvIntake": csv_summary} if csv_summary else {}),
            "rowCount": len(new_ids), "noOpCount": len(selected) - len(new_ids), "writeEligible": False,
            "warning": "Criterion creation is not completed processing, effective membership or a role grant"}


def submit(*, preview_path, project_root, approved_preview_sha256, approve_upload=False):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and cap_contributor_session.evaluate in the same interactive session. Saved previews cannot authorize execution.')
    require(approve_upload is True, "Exact-load approval required")
    path = person.private_file(preview_path)
    retained = common._json(path)
    preview = retained.get("preview", {})
    require(common._digest(preview) == retained.get("previewSha256") == approved_preview_sha256,
            "Exact preview approval mismatch")
    final = preview.get("finalData", {})
    require(final.get("route") == ROUTE and final.get("operation") == "add_person"
            and final.get("writeEligible") is False and preview.get("executionRoute") == "data-loader"
            and preview.get("taskCode") == workflow.CODE and preview.get("taskName") == workflow.TASK,
            "Wrong operation or approval route")
    project, binding = person.binding(project_root, final["request"])
    workflow.configured_context(final["request"])
    require(binding == final["bindingHash"], "Project binding changed")
    run_config = common.project_run_config(project)
    require(common._file_digest(run_config) == final["runConfigSha256"], "Run Book configuration changed")
    loader, hook = common.shared_loader(), common.shared_hook()
    archive = person.private_file(retained["archivePath"])
    envelope = person.private_file(retained["sharedPreflightPath"])
    require(archive.parent == envelope.parent == path.parent
            and common._file_digest(archive) == final["archiveSha256"]
            and common._file_digest(envelope) == final["preflightSha256"], "Approved artifacts changed")
    frozen = loader.load_preflight_envelope(envelope)
    require(frozen.get("archiveSha256") == final["archiveSha256"] and frozen.get("taskRouted") is True
            and frozen.get("mappingComplete") is True and frozen.get("sourceType") is None
            and frozen.get("host") == final["environment"]["host"]
            and frozen.get("environment") == final["environment"]["name"]
            and frozen.get("runID") == final["runID"]
            and Path(frozen.get("approvedArtifactPath", "")).resolve() == archive, "Frozen shared context mismatch")
    results = preview.get("ruleResults", [])
    require(results and all(r.get("status") in {"passed", "not_applicable"} for r in results)
            and any(r.get("status") == "passed" for r in results), "Task validation must pass without overrides")
    run_dir = project / "state/runs/cap-person-loader"
    run_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    keys = [common._digest({"target": final["environment"], "operation": "add_person",
                           "number": final["inputs"]["number"], "personId": pid})
            for pid in sorted(final["inputs"]["personIds"])]
    markers = [run_dir / (key + ".attempt.json") for key in keys]
    if final.get("retry") is not None:
        import cap_contributor_retry
        require(final.get("sourceFingerprint") == common.source_fingerprint(), "Retry implementation changed; reprepare")
        privilege_check(final["privileges"], final["request"])
        cap_contributor_retry.validate(final, project, inspect_current=True)
        # Reserve the whole original scope, including already-present/no-op rows.
        # Exclusive creation fails closed on concurrent, reordered or subset retries.
        markers = [run_dir / (key + ".retry.attempt.json")
                   for key in sorted(final["retry"]["markerHashes"])]
    else:
        require(all(not marker.exists() for marker in markers), "An attempt exists; reconcile before any retry")
        require(all(not (run_dir / (key + ".retry.attempt.json")).exists() for key in keys),
                "A controlled retry attempt exists")
    approved = hook.approve_data_load_preview({"preview": preview})
    checked = hook.verify_approved_data_load_archive(approved, archive)
    task_envelope = path.parent / "approved-task-envelope.json"
    recovery._save_exclusive(task_envelope, checked["taskValidationEnvelope"])
    recovery._save_exclusive(path.parent / "approval-audit.json", approved)
    for marker in markers:
        recovery._save_exclusive(marker, {"status": "attempt_started", "operation": "add_person",
            "archiveSha256": final["archiveSha256"], "previewSha256": approved_preview_sha256,
            "recordedAt": person.base.now_utc().isoformat(), "retryAllowed": False,
            **({"retryOf": final["retry"]["priorPreviewSha256"]} if final.get("retry") else {})})
    # No original source/metadata/reference re-read after approval; shared frozen
    # submission owns authentication and all network calls. Marker survives errors.
    try:
        result = loader.upload_approved_preflight(envelope, task_validation_envelope=task_envelope,
            run_config_path=run_config, auth_options={"token_cache": "auto"})
    except BaseException as exc:
        try:
            recovery._save_exclusive(path.parent / "submission-error.json", {
                "status": "failed_or_uncertain", "retryAllowed": False,
                "ContentId": recovery._safe_external_id(getattr(exc, "content_id", None))})
        except OSError:
            pass  # Durable person/parent markers still block all replay.
        raise person.base.BatchError("Submission failed or is uncertain; do not repeat; reconcile retained attempt", "Fusion API") from None
    receipt = path.parent / "initiation-receipt.json"
    try:
        recovery._save_exclusive(receipt, {"status": "submitted", "RequestId": recovery._safe_external_id(result.get("RequestId")),
            "ContentId": recovery._safe_external_id(result.get("ContentId")), "processingVerified": False})
    except OSError:
        return {"status": "submitted", "result": result, "warning": "Receipt persistence failed; do not resubmit"}
    # Shared contract retires working envelopes only after accepted initiation.
    # Keep a private immutable approval audit and durable anti-replay markers.
    warning = None
    try:
        envelope.unlink()
        task_envelope.unlink()
    except OSError:
        warning = "Approval retirement incomplete; do not resubmit"
    return {"status": "submitted", "result": result, "receiptPath": str(receipt),
            "processingVerified": False, "warning": warning}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "submit", "verify"))
    parser.add_argument("--request", type=Path)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--task-context", type=Path)
    parser.add_argument("--private-output", type=Path)
    parser.add_argument("--privileges", type=Path)
    parser.add_argument("--contributors-csv", type=Path, help="Private personNumber CSV; additive individual intake")
    parser.add_argument("--csv-kind", choices=("personNumber", "email"), default="personNumber")
    parser.add_argument("--retry-of", type=Path, help="Prior private contributor preview; reconciles one fully failed load")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--approved-preview-sha256")
    parser.add_argument("--approve-upload", action="store_true")
    parser.add_argument("--execute-read", action="store_true")
    args = parser.parse_args(argv)
    try:
        require(args.contributors_csv is None or args.action == "prepare",
                "CSV is accepted only during preparation, never after approval")
        require(args.csv_kind == "personNumber", "Email CSV resolver is unavailable")
        if args.action == "submit":
            require(args.preview is not None, "Private exact preview required")
            result = submit(preview_path=args.preview, project_root=args.project_root,
                approved_preview_sha256=args.approved_preview_sha256, approve_upload=args.approve_upload)
            if result.get("warning"):
                print(result["warning"], file=sys.stderr)
            print(common.shared_loader().data_loader_report.render_initiation_report(result["result"]))
            return 0
        require(args.execute_read, "Explicit routed read authorization required")
        if args.action == "verify":
            import cap_contributor_verification
            retained = common._json(person.private_file(args.preview))
            require(common._digest(retained["preview"]) == retained["previewSha256"], "Preview integrity mismatch")
            result = cap_contributor_verification.observe(retained, project_root=args.project_root)
        else:
            result = prepare(common._json(person.private_file(args.request)), project_root=args.project_root,
                task_context=args.task_context, private_output=args.private_output,
                privileges=common._json(person.private_file(args.privileges)), retry_of=args.retry_of,
                contributors_csv=args.contributors_csv, csv_kind=args.csv_kind)
    except Exception:
        if args.action == "submit":
            print("Contributor submission blocked, failed or uncertain. Inspect retained attempt and private evidence; do not retry.")
        else:
            print("Contributor read/preparation incomplete; no upload requested. Inspect private evidence; do not bypass validation.")
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
