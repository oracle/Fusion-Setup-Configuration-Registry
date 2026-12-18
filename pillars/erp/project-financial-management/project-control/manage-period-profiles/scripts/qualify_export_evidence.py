#!/usr/bin/env python3
"""Qualify retained shared-export evidence locally; never call Fusion or renew its age."""
import argparse
from artifact_io import write_private_bytes, read_private_bytes, read_private_text
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from validate_import import TASK, read_archive, require

REPOSITORY = Path(__file__).resolve().parents[6]


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode()
    ).hexdigest()


def inside(path, root):
    path, root = Path(path).absolute(), Path(root).absolute()
    require(root.resolve() == root and '..' not in root.parts,
            "SYMLINK_PATH_UNSUPPORTED")
    require(
        ".." not in path.parts and path.resolve().is_relative_to(root.resolve()),
        "PATH_OUTSIDE_ACTIVE_PROJECT",
    )
    for part in (path, *path.parents):
        require(not part.is_symlink(), "SYMLINK_PATH_UNSUPPORTED")
        if part.resolve() == root.resolve():
            break
    return path.resolve()


def package_hash(package):
    # Core strips UTF-8 BOMs from captured text. Bind the same decoded native values.
    return digest(
        {
            name: content.decode("utf-8-sig")
            for name, content in package["members"].items()
        }
    )


def check_qualification(bundle, evidence, *, now=None):
    """Consume an owning-workflow qualification bound to these independent inputs."""
    now = now or datetime.now(timezone.utc)
    require(
        isinstance(bundle, dict) and bundle.get("taskCode") == TASK,
        "EXPORT_QUALIFICATION_REQUIRED",
    )
    require(
        bundle.get("environment") == evidence["environment"]
        and bundle.get("projectId") == evidence["project_id"],
        "EXPORT_QUALIFICATION_TARGET_MISMATCH",
    )
    require(
        bundle.get("requestSha256") == digest(evidence["request"]),
        "EXPORT_QUALIFICATION_REQUEST_MISMATCH",
    )
    require(
        bundle.get("basis") == "shared_export_download_log_and_native_checks",
        "EXPORT_QUALIFICATION_BASIS_REQUIRED",
    )
    qualified = datetime.fromisoformat(bundle["qualifiedAt"])
    require(
        qualified.tzinfo is not None and qualified <= now,
        "EXPORT_QUALIFICATION_TIME_INVALID",
    )
    records = bundle.get("exports")
    require(
        isinstance(records, dict) and set(records) == {"template", "baseline"},
        "EXPORT_QUALIFICATION_REQUIRED",
    )
    for role, record in records.items():
        require(
            isinstance(record, dict)
            and record.get("taskCode") == TASK
            and record.get("environment") == evidence["environment"]
            and record.get("status") == "COMPLETED"
            and isinstance(record.get("processId"), str)
            and bool(re.fullmatch(r"[0-9]+", record["processId"]))
            and record.get("templateOnly") is (role == "template")
            and type(record.get("criteriaCount")) is int
            and record["criteriaCount"] == 0
            and record.get("retrieved") == "FileContent",
            "EXPORT_QUALIFICATION_SCOPE_INVALID",
        )
        captured = datetime.fromisoformat(record["capturedAt"])
        require(
            captured.tzinfo is not None
            and captured <= qualified
            and type(record.get("maxAgeSeconds")) is int
            and record["maxAgeSeconds"] > 0
            and 0 <= (now - captured).total_seconds() <= record["maxAgeSeconds"],
            "EXPORT_QUALIFICATION_EXPIRED_OR_FUTURE",
        )
        require(
            record.get("zipSha256") == evidence["zip_hashes"][role]
            and record.get("nativeSha256") == package_hash(evidence[role]),
            "EXPORT_QUALIFICATION_HASH_MISMATCH",
        )
        require(
            bool(re.fullmatch(r"[0-9a-f]{64}", record.get("downloadLogSha256", ""))),
            "EXPORT_QUALIFICATION_LOG_REQUIRED",
        )
    return {
        role: {
            key: record[key]
            for key in ("processId", "capturedAt", "zipSha256", "nativeSha256")
        }
        for role, record in records.items()
    }


def qualify_exports(
    project, environment, artifacts, request, max_age_seconds, *, now=None
):
    """Adapt genuine retained download logs, with conservative activity-start timestamps."""
    now = now or datetime.now(timezone.utc)
    require(
        type(max_age_seconds) is int and max_age_seconds > 0,
        "EXPLICIT_POSITIVE_FRESHNESS_REQUIRED",
    )
    require(set(artifacts) == {"template", "baseline"}, "EXPORT_ARTIFACT_SET_REQUIRED")
    project = Path(project).absolute()
    require(
        project.name != "_template" and not project.is_symlink(),
        "ACTIVE_PROJECT_REQUIRED",
    )
    project = project.resolve(strict=True)
    state = json.loads(
        read_private_text(inside(project / "state/project-state.json", project))
    )
    control = state.get("runbook_control", {})
    require(
        state.get("project_id") == project.name
        and control.get("status") == "active"
        and control.get("server_url", "").rstrip("/") == environment,
        "PROJECT_TARGET_MISMATCH",
    )
    log = read_private_text(inside(
        project / "artifacts/shared/token-usage/current/token-usage-log.md", project
    ))
    bundle = dict(
        taskCode=TASK,
        environment=environment,
        projectId=project.name,
        requestSha256=digest(request),
        qualifiedAt=now.isoformat(),
        basis="shared_export_download_log_and_native_checks",
        exports={},
    )
    packages, zip_hashes = {}, {}
    for role, supplied in artifacts.items():
        path = inside(supplied, project / "exports")
        content = read_private_bytes(path)
        packages[role] = package = read_archive(content, environment=environment)
        zip_hashes[role] = hashlib.sha256(content).hexdigest()
        matches = []
        for line in log.splitlines():
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            if len(cells) != 11 or cells[1] != "shared.setup-export.task-level-export":
                continue
            match = re.fullmatch(
                r"Artifacts: (.+) TaskCode=([^;]+); CriteriaCount=(\d+); "
                r"TemplateOnly=(True|False); ProcessId=(\d+); Retrieved=([^.;]+)\. .*",
                cells[-1],
            )
            if not match:
                continue
            saved, task, criteria, template, process, retrieved = match.groups()
            if saved not in {
                str(path),
                path.relative_to(project.parent.parent).as_posix(),
            }:
                continue
            require(
                task == TASK
                and criteria == "0"
                and template == str(role == "template")
                and retrieved == "FileContent"
                and path.name.endswith("_" + process + ".zip"),
                "EXPORT_DOWNLOAD_SCOPE_MISMATCH",
            )
            matches.append(
                dict(
                    taskCode=task,
                    environment=environment,
                    status="COMPLETED",
                    processId=process,
                    templateOnly=(template == "True"),
                    criteriaCount=0,
                    retrieved=retrieved,
                    capturedAt=datetime.fromisoformat(
                        cells[0].replace("Z", "+00:00")
                    ).isoformat(),
                    maxAgeSeconds=max_age_seconds,
                    zipSha256=zip_hashes[role],
                    nativeSha256=package_hash(package),
                    downloadLogSha256=hashlib.sha256(line.encode()).hexdigest(),
                )
            )
        require(len(matches) == 1, "EXPORT_DOWNLOAD_LOG_MISSING_OR_AMBIGUOUS")
        bundle["exports"][role] = matches[0]
    require(
        not any(packages["template"]["tables"].values()), "TEMPLATE_MUST_BE_HEADER_ONLY"
    )
    require(
        packages["template"]["release"] == packages["baseline"]["release"]
        and packages["template"]["headers"] == packages["baseline"]["headers"],
        "CURRENT_NATIVE_SCHEMA_MISMATCH",
    )
    check_qualification(
        bundle,
        dict(
            environment=environment,
            project_id=project.name,
            request=request,
            zip_hashes=zip_hashes,
            **packages,
        ),
        now=now,
    )
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--environment", required=True)
    for name in ("template", "baseline", "request", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--max-age-seconds", type=int, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        require(
            bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id)),
            "INVALID_PROJECT_ID",
        )
        project = REPOSITORY / "project" / args.project_id
        output = inside(args.output, project / "artifacts")
        require(not output.exists() and output.parent.is_dir(), "NEW_ARTIFACT_REQUIRED")
        request = json.loads(read_private_text(inside(args.request, project / "artifacts")))
        bundle = qualify_exports(
            project,
            args.environment,
            dict(template=args.template, baseline=args.baseline),
            request,
            args.max_age_seconds,
        )
        if not args.dry_run:
            write_private_bytes(output, (json.dumps(bundle, indent=2) + "\n").encode('utf-8'))
        print(json.dumps(dict(status="qualified", written=not args.dry_run)))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        code = (
            str(exc)
            if re.fullmatch(r"[A-Z][A-Z0-9_]{0,100}", str(exc))
            else "EXPORT_QUALIFICATION_FAILED"
        )
        print(
            json.dumps(
                dict(
                    status="blocked",
                    code=code,
                    written=False,
                    failureClass=(
                        "artifact_persistence"
                        if isinstance(exc, OSError)
                        else "input_validation"
                    ),
                )
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
