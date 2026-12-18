"""Prepare one community parent using shared conversion, preflight and Task Hook.

No approve, upload, initiate or status operation is exposed. The saved resolution
is checked for freshness and then repeated; it is not trusted as a certificate.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

import community_create_resolver as resolver

REPO = resolver.REPO


def require(condition, message):
    if not condition:
        raise resolver.ResolutionError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def inside(path, root):
    return Path(path).resolve().is_relative_to(Path(root).resolve())


def shared(name, path):
    if path in ('core/data-loader/task-validator/scripts/task_rule_execution.py',
                'core/data-loader/task-hook/scripts/task_hook.py'):
        common = REPO / 'pillars/hcm/learning-management/learning-management-common/scripts'
        if str(common) not in sys.path:
            sys.path.insert(0, str(common))
        import learning_core
        return (learning_core.task_rules() if path.endswith('/task_rule_execution.py')
                else learning_core.task_hook_module())
    directory = str((REPO / path).parent)
    if directory not in sys.path:
        sys.path.insert(0, directory)
    return resolver.module(name, path)


def source_fingerprint(slug):
    paths = list((resolver.AREA / slug / "ora-resource").glob("*"))
    paths += list((resolver.AREA / "scripts").glob("*.py"))
    paths += [resolver.AREA / "references/community-create-contract.md", resolver.AREA / slug / "SKILL.md"]
    return resolver.fingerprint({str(p.relative_to(REPO)): digest(p) for p in paths if p.is_file()})


def verify_resolution(result, request, reads):
    now = datetime.now(timezone.utc)
    try:
        start, end = (datetime.fromisoformat(result[k]) for k in ("checked_at", "expires_at"))
        current = start.tzinfo and end.tzinfo and start <= now < end
    except (ValueError, KeyError, TypeError):
        current = False
    require(current, "Resolution is stale; repeat read-only validation.")
    require(result.get("full_request_ready") is True and result.get("status") == "ready_for_preparation"
            and not result.get("blockers") and not result.get("unresolved_inputs"), "Full request is not ready for preparation.")
    require(result.get("request_fingerprint") == resolver.fingerprint(request)
            and result.get("contract_fingerprint") == resolver.contract_fingerprint()
            and result.get("host") == reads.host and result.get("environment") == reads.environment
            and result.get("runbook_ref") == reads.runbook_ref, "Request, source contract or target binding changed.")


def run_preflight(source, envelope, run_config, timeout):
    command = [sys.executable, str(REPO / "core/data-loader/scripts/upload_and_initiate.py"), str(source),
               "--task-routed", "--preflight-envelope-output", str(envelope), "--run-config", str(run_config),
               "--token-cache", "auto"]
    try:
        result = subprocess.run(command, cwd=REPO, capture_output=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        raise resolver.ResolutionError("Shared read-only preflight timed out; no load was submitted.") from None
    require(result.returncode == 1 and envelope.is_file(), "Shared preflight did not return an approval-required envelope.")


def prepare(*, request_path, resolution_path, context_path, project_root, output_dir, owner_evidence=None, timeout=180):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and community_update_session.evaluate in the same interactive session. Saved previews cannot authorize execution.')
    project = Path(project_root).resolve(strict=True)
    require(inside(project, REPO / "project"), "Preparation requires a repository project.")
    inputs = [Path(p).resolve(strict=True) for p in (request_path, resolution_path, context_path)]
    if owner_evidence:
        inputs.append(Path(owner_evidence).resolve(strict=True))
    require(all(inside(p, project) for p in inputs), "All retained preparation inputs must belong to the selected project.")
    output = Path(output_dir).resolve()
    require(inside(output, project) and not output.exists(), "Use a new preparation directory inside the project.")
    require(type(timeout) is int and 1 <= timeout <= 600, "Preflight timeout must be between 1 and 600 seconds.")
    request, prior, context = map(read_json, inputs[:3])
    reads = resolver.SharedReads(project)
    verify_resolution(prior, request, reads)
    slug, _, _ = resolver.normalize(request)
    task_name, task_code, _ = resolver.TASKS[slug]
    tasks = [t for t in context.get("tasks", []) if t.get("task_code") == task_code and t.get("task_name") == task_name]
    require(len(tasks) == 1, "Task context must select exactly one matching community task.")
    task = tasks[0]
    require((REPO / task.get("skill_path", "")).resolve() in (resolver.AREA / slug, resolver.AREA / slug / "SKILL.md"),
            "Task context skill does not match selected subtype.")
    sequence = task.get("sequence")
    require(type(sequence) is int and sequence > 0, "Task sequence must be positive.")
    plan_module = shared("community_preparation_planner", "pillars/hcm/learning-management/learning-management-common/scripts/rule_execution_plan.py")
    plan = plan_module.build_plan(resolver.AREA, task_name)
    require(plan.get("validation", {}).get("status") == "ready", "Task registry is stale or blocked.")
    frozen = {p: digest(p) for p in inputs}
    source_sha = source_fingerprint(slug)
    current = resolver.validate(request, reads, read_json(inputs[3]) if owner_evidence else None)
    verify_resolution(current, request, reads)
    require(current["resolved_fields"] == prior["resolved_fields"], "Resolved payload changed; review fresh validation first.")
    def loader_identity(result):
        return next(c["evidence"] for c in result["checks"] if c["check"] == "loader_create" and c["status"] == "passed")
    require(loader_identity(current) == loader_identity(prior), "Registered loader metadata changed; repeat validation.")
    guard = shared("community_preparation_guard", "core/runbook/scripts/runbook_guard.py")
    binding = guard.require_project_runbook(project)
    require(guard.server_identity(reads.host) == binding["serverUrl"], "Run Book server differs from validation target.")
    run_id = binding["workerJourneyId"]
    require(isinstance(run_id, str) and run_id.isascii() and run_id.isdecimal() and int(run_id) > 0, "Invalid Run Book identity.")
    loader = shared("community_preparation_loader", "core/data-loader/scripts/upload_and_initiate.py")
    hook = shared("community_preparation_hook", "core/data-loader/task-hook/scripts/task_hook.py")
    hook_plan = hook.data_load(inputs[2], task_name, sequence, False)
    require(hook_plan["taskValidation"].get("taskValidationStatus") == "ready", "Task Hook validation route is unavailable.")
    fields = {**current["resolved_fields"], "RestAction": "POST"}
    require("communitySummary" not in fields and "AccessPermissionId" not in fields, "Unsupported parent field.")
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(fields)
    writer.writerow(fields.values())
    csv_bytes = buffer.getvalue().encode("utf-8")
    # Use the established core serializer; unsupported pipes/newlines fail without changing text.
    dat = loader._csv_to_dat(Path("learningCommunities.csv"), csv_bytes, discriminator="learningCommunities")
    output.mkdir(parents=True, mode=0o700)
    source = output / "learningCommunities.dat"
    source.write_bytes(dat)
    config = output / "run.properties"
    config.write_text("runID=" + run_id + "\n", encoding="utf-8")
    envelope = output / "shared-preflight.json"
    run_preflight(source, envelope, config, timeout)
    preflight = loader.load_preflight_envelope(envelope)
    require(preflight.get("taskRouted") is True and preflight.get("mappingComplete") is True, "Shared preflight is incomplete.")
    require(preflight.get("host") == reads.host and preflight.get("environment") == reads.environment
            and preflight.get("runID") == run_id, "Preflight target or Run Book changed.")
    artifact = Path(preflight.get("approvedArtifactPath", "")).resolve()
    require(inside(artifact, output) and artifact.is_file() and digest(artifact) == preflight.get("archiveSha256"),
            "Shared immutable artifact is missing or changed.")
    # Compare exact archive bytes produced by the shared serializer, including no extra child rows.
    require(loader.prepare_archive(source).content == artifact.read_bytes(), "Shared artifact differs from the one-parent POST payload.")
    frozen.update({source: digest(source), config: digest(config), envelope: digest(envelope), artifact: digest(artifact)})
    def unchanged():
        require(all(digest(p) == sha for p, sha in frozen.items()) and source_fingerprint(slug) == source_sha,
                "Preparation inputs changed; fresh validation is required.")
        require(guard.require_project_runbook(project) == binding, "Project Run Book changed during preparation.")
        verify_resolution(current, request, resolver.SharedReads(project))
    results = []
    for resource in hook_plan["taskValidation"]["ruleResources"]:
        results.append({"source": resource["file"], "status": "passed", "changes": [],
                        "issues": [{"severity": "info", "message": "Bounded parent preparation only; child/UI mutation rules not applicable."}]
                                  + [{"severity": "warning", "message": w} for w in current["warnings"]]})
    final = {"archiveSha256": digest(artifact), "archivePath": str(artifact), "businessObject": "learningCommunities",
             "restAction": "POST", "taskCode": task_code, "environment": reads.environment, "host": reads.host,
             "runID": run_id, "intendedFields": fields, "resolution": current, "sourceFingerprint": source_sha,
             "inputDigests": {str(p): sha for p, sha in frozen.items()}, "writeEligible": False}
    unchanged()
    preview = hook.build_data_load_preview({"taskContextPath": str(inputs[2]), "taskName": task_name, "sequence": sequence,
                                           "finalData": final, "ruleResults": results})
    unchanged()
    result = {"status": "awaiting_exact_load_approval", "approval": None, "write_eligible": False,
              "preview": preview["preview"], "archivePath": str(artifact), "archiveSha256": digest(artifact),
              "sharedPreflightPath": str(envelope)}
    destination = output / "community-create-preview.json"
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"status": result["status"], "previewPath": str(destination), "write_eligible": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("request", "resolution", "context", "project-root", "output-dir"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--owner-evidence", type=Path)
    args = parser.parse_args()
    try:
        result = prepare(request_path=args.request, resolution_path=args.resolution, context_path=args.context,
                         project_root=args.project_root, output_dir=args.output_dir, owner_evidence=args.owner_evidence)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, KeyError):
        print(json.dumps({"status": "blocked", "message": "Preparation failed its contract; inspect retained inputs and shared preflight.", "write_eligible": False}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
