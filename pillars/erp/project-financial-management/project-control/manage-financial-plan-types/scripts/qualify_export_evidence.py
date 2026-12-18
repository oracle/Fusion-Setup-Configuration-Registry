#!/usr/bin/env python3
"""Bind existing task-export logs and native ZIPs to local reference receipts. No network."""

from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from financial_references import fingerprint
from evidence_io import read_evidence, write_evidence
from validate_import import (
    TASK,
    PROFILE_TASK,
    ContractError,
    archive_sources,
    origin,
    parse_sources,
    require,
)

EXPORTER = "shared.setup-export.task-level-export"
REPOSITORY = Path(__file__).resolve().parents[6]


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def path_alias(path):
    """Windows junctions redirect directories just as symbolic links do."""
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def contained(path, root):
    # Allow system aliases such as macOS /var, but reject aliases inside the selected tree.
    absolute = path.absolute()
    root = Path(root).absolute()
    boundary = next((part.parent for part in (root, *root.parents)
                     if part.name == "project"), root.parent)
    for part in (root, *root.parents):
        require(not path_alias(part), "SYMLINK_PATH_HELD")
        if part == boundary:
            break
    canonical_root = root.resolve()
    try:
        absolute.resolve().relative_to(canonical_root)
    except ValueError:
        raise ContractError("PATH_OUTSIDE_ACTIVE_PROJECT") from None
    for part in [absolute, *absolute.parents]:
        require(not path_alias(part), "SYMLINK_PATH_HELD")
        if part.resolve() == canonical_root:
            break
    return absolute.resolve()


def export_log_record(text, artifact, project, task, template, *, canonical_artifact=None):
    canonical_artifact = canonical_artifact or artifact.resolve(strict=True)
    expected_relative = canonical_artifact.relative_to(project.parent.parent).as_posix()
    # The exporter records native Windows separators. Compare the same path
    # spelling across hosts. The caller has checked the selected artifact for
    # containment and directory aliases; retain its lexical absolute spelling
    # as well as its canonical path (e.g. macOS /var versus /private/var).
    # Never resolve paths taken from the log or accept other aliases/traversal.
    expected_paths = {
        str(artifact.absolute()).replace("\\", "/"),
        str(canonical_artifact).replace("\\", "/"),
        expected_relative,
    }
    hits = []
    for line in text.splitlines():
        cells = [x.strip() for x in line.split("|")[1:-1]]
        if len(cells) != 11 or cells[1] != EXPORTER:
            continue
        notes = cells[-1]
        match = re.fullmatch(
            r"Artifacts: (.+) TaskCode=([^;]+); CriteriaCount=(\d+); "
            r"TemplateOnly=(True|False); ProcessId=(\d+); Retrieved=([^.;]+)\. .*",
            notes,
        )
        if not match:
            continue
        saved, saved_task, criteria, saved_template, process, retrieved = match.groups()
        if saved.replace("\\", "/") not in expected_paths:
            continue
        require(saved_task == task, "EXPORT_LOG_TASK_MISMATCH")
        require(saved_template == str(template), "EXPORT_LOG_MODE_MISMATCH")
        require(criteria == "0", "FILTERED_EXPORT_LOG_HELD")
        require(retrieved == "FileContent", "EXPORT_LOG_NOT_FILECONTENT")
        require(
            artifact.name.endswith("_" + process + ".zip"),
            "EXPORT_LOG_ARTIFACT_PROCESS_MISMATCH",
        )
        try:
            started = datetime.fromisoformat(cells[0].replace("Z", "+00:00"))
        except ValueError:
            raise ContractError("INVALID_EXPORT_LOG_TIME") from None
        require(started.tzinfo is not None, "INVALID_EXPORT_LOG_TIME")
        hits.append(
            dict(
                processId=process, started=started, logLineSha256=sha256(line.encode())
            )
        )
    require(len(hits) == 1, "EXPORT_DOWNLOAD_LOG_MISSING_OR_AMBIGUOUS")
    return hits[0]


def qualify_exports(
    project, environment, artifacts, max_age_seconds, *, context=None, now=None,
    recovery_receipts=None,
):
    """Qualify retained local workflow evidence; never authenticate acquisition or renew its age."""
    require(not path_alias(project), "SYMLINK_PATH_HELD")
    project = project.absolute()
    require(project.parent.name == "project", "PROJECT_WORKSPACE_REQUIRED")
    state_path = contained(project / "state/project-state.json", project)
    project = project.resolve(strict=True)
    state_bytes = read_evidence(state_path)
    state = json.loads(state_bytes)
    require(state.get("project_id") == project.name, "PROJECT_IDENTITY_MISMATCH")
    env = origin(environment)
    require(
        origin(state.get("runbook_control", {}).get("server_url")) == env,
        "PROJECT_TARGET_MISMATCH",
    )
    require(
        state.get("runbook_control", {}).get("status") == "active",
        "ACTIVE_RUNBOOK_REQUIRED",
    )
    require(
        type(max_age_seconds) is int and max_age_seconds > 0,
        "EXPLICIT_POSITIVE_FRESHNESS_REQUIRED",
    )
    require(
        set(artifacts)
        in ({"template", "baseline"}, {"template", "baseline", "periodProfiles"}),
        "EXPORT_ARTIFACT_SET_REQUIRED",
    )
    now = now or datetime.now(timezone.utc)
    require(now.tzinfo is not None, "QUALIFICATION_TIMEZONE_REQUIRED")
    recovery_receipts = {} if recovery_receipts is None else recovery_receipts
    require(isinstance(recovery_receipts, dict)
            and set(recovery_receipts) <= set(artifacts), "INVALID_RECOVERY_RECEIPT_ROLES")
    # Retain a safe diagnostic for historical callers without importing a
    # framework internal or accepting an unsupported receipt contract.
    require(not recovery_receipts, "OWNING_EXPORT_WORKFLOW_REQUIRED")
    log_path = contained(
        project / "artifacts/shared/token-usage/current/token-usage-log.md", project
    )
    log_bytes = read_evidence(log_path)
    log_text = log_bytes.decode("utf-8")
    bundle = dict(context or {})
    require(context is None or isinstance(context, dict), "INVALID_REFERENCE_CONTEXT")
    require(
        not bundle.get("environment") or origin(bundle["environment"]) == env,
        "REFERENCE_TARGET_MISMATCH",
    )
    require(isinstance(bundle.get("receipts", {}), dict), "INVALID_EVIDENCE_RECEIPTS")
    bundle["environment"] = env
    bundle["receipts"] = dict(bundle.get("receipts", {}))
    models, audit = {}, []
    for key, selected in artifacts.items():
        path = contained(Path(selected), project / "exports")
        require(path.is_file() and path.suffix == ".zip", "EXPORT_ZIP_REQUIRED")
        content = read_evidence(path)
        sources = archive_sources(content)
        task = PROFILE_TASK if key == "periodProfiles" else TASK
        model = parse_sources(sources, task=task, full=True, environment=env)
        models[key] = model
        record = export_log_record(
            log_text, Path(selected), project, task, key == "template", canonical_artifact=path
        )
        # The exporter logs activity START, not download time. Using that older time is conservative.
        age = (now - record["started"]).total_seconds()
        require(0 <= age <= max_age_seconds, "EXPORT_EVIDENCE_EXPIRED_OR_FUTURE")
        if key == "template":
            require(
                not any(model["tables"].values()),
                "TEMPLATE_MUST_NOT_CONTAIN_SETUP_ROWS",
            )
        bundle["receipts"][key] = dict(
            taskCode=task,
            environment=env,
            status="COMPLETED",
            processId=record["processId"],
            capturedAt=record["started"].isoformat(),
            maxAgeSeconds=max_age_seconds,
            nativeSourcesSha256=fingerprint(sources),
        )
        if key == "periodProfiles":
            bundle[key] = sources
        audit.append(
            dict(
                role=key,
                artifact=path.relative_to(project.parent.parent).as_posix(),
                processId=record["processId"],
                observedZipSha256=sha256(content),
                nativeSourcesSha256=fingerprint(sources),
                release=model["release"],
                timeBasis="export_activity_start_conservative",
                statusSource="native_export_metadata",
                processIdSource="retained_exporter_download_log",
                logLineSha256=record["logLineSha256"],
            )
        )
    require(
        all(
            models["template"][k] == models["baseline"][k]
            for k in ("environment", "release", "schema", "types", "paths", "headers")
        ),
        "TEMPLATE_BASELINE_CONTRACT_MISMATCH",
    )
    if "periodProfiles" in models:
        require(
            models["periodProfiles"]["release"] == models["baseline"]["release"],
            "PROFILE_ENVIRONMENT_OR_RELEASE_MISMATCH",
        )
    bundle["exportQualification"] = dict(
        qualifiedAt=now.isoformat(),
        projectId=project.name,
        evidenceKind="retained_task_export_download_log_and_native_metadata",
        executionLog=log_path.relative_to(project.parent.parent).as_posix(),
        executionLogSha256=sha256(log_bytes),
        projectStateSha256=sha256(state_bytes),
        artifacts=audit,
        acquisitionAuthentication="owning_workflow",
        liveStatusCheck="not_run",
        originalDownloadZipHash="not_retained_by_exporter; observed hashes are qualification-time hashes",
    )
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--environment", required=True)
    for key in ("template", "baseline", "period-profiles", "context", "output"):
        parser.add_argument(
            "--" + key, type=Path, required=key in {"template", "baseline", "output"}
        )
    for key in ("template", "baseline", "period-profiles"):
        parser.add_argument("--" + key + "-recovery-receipt", type=Path)
    parser.add_argument("--max-age-seconds", type=int, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        require(
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id),
            "UNSAFE_PROJECT_ID",
        )
        project = REPOSITORY / "project" / args.project_id
        output = contained(args.output, project / "artifacts")
        require(not output.exists(), "OUTPUT_ALREADY_EXISTS")
        context = None
        if args.context:
            context = json.loads(
                read_evidence(contained(args.context, project / "artifacts"))
            )
        artifacts = dict(template=args.template, baseline=args.baseline)
        if args.period_profiles:
            artifacts["periodProfiles"] = args.period_profiles
        bundle = qualify_exports(
            project, args.environment, artifacts, args.max_age_seconds, context=context,
            recovery_receipts={key: value for key, value in {
                "template": args.template_recovery_receipt,
                "baseline": args.baseline_recovery_receipt,
                "periodProfiles": args.period_profiles_recovery_receipt,
            }.items() if value is not None},
        )
        if not args.dry_run:
            write_evidence(output, (json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode(), parents=True)
        print(
            json.dumps(
                dict(
                    status="qualified",
                    written=not args.dry_run,
                    receiptRoles=list(artifacts),
                    output=str(output),
                )
            )
        )
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(
            json.dumps(
                dict(
                    status="blocked",
                    written=False,
                    failure_class=(
                        "artifact_persistence"
                        if isinstance(error, OSError)
                        else "input_validation"
                    ),
                    code=(
                        str(error)
                        if isinstance(error, ContractError)
                        else "INVALID_LOCAL_EXPORT_EVIDENCE"
                    ),
                )
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
