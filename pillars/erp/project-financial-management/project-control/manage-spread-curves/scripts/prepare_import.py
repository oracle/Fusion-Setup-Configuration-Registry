"""Prepare custom Spread Curve batches native FSM archive offline, before source capture."""

from __future__ import annotations

import argparse
from artifact_io import PlanningEvidence, write_private_bytes, read_private_bytes, read_private_text
import csv
import io
import json
from pathlib import Path
import zipfile

from validate_import import (
    PARENT,
    TRANSLATION,
    LINK,
    META,
    MAX_BYTES,
    ContractError,
    read_package,
    normalize_request_rows,
    validate_package,
    batch_issues,
)


def prepare_archive(template, baseline, request, *, environment):
    """Merge an explicit delta into captured export bytes; do not write or submit."""
    if (
        not isinstance(request, dict)
        or set(request) - {"operation", "rows", "references", "parentDescriptionLanguage"}
        or not isinstance(request.get("operation"), str)
        or request["operation"] not in {"create", "update"}
    ):
        raise ContractError(
            "Request accepts operation=create/update, rows, optional reference response evidence and an explicit parentDescriptionLanguage for update text intent; other operations/options are held."
        )
    if "references" in request and not isinstance(request["references"], dict):
        raise ContractError("Request references must be an object.")
    schema = read_package(template, environment=environment, full_headers=True)
    before = read_package(baseline, environment=environment, full_headers=True)
    if schema["release"] != before["release"] or schema["headers"] != before["headers"]:
        raise ContractError(
            "Current template and populated baseline must have the same native release and ordered headers."
        )
    operation = request["operation"]
    delta, transforms, issues = normalize_request_rows(
        request.get("rows"), operation, baseline=before,
        references=request.get("references"), environment=environment,
        parent_description_language=request.get("parentDescriptionLanguage"))
    issues += batch_issues(delta, operation)
    if issues and len(delta[PARENT]) == 1 and any(i["code"] == "BATCH_COLUMN_MASK" for i in issues):
        raise ContractError("Translation deltas in one CSV must use identical columns; separate differing masks to avoid implicit blank writes.")
    if issues:
        return None, {"status": "blocked", "issues": issues, "changes": [],
                      "serverValidation": "not_run", "transformations": transforms}
    prepared = {PARENT: [], TRANSLATION: []}
    for member in prepared:
        for row in delta.get(member, []):
            if operation == "create":
                full = {field: "" for field in schema["headers"][member]}
                full.update(row)
                prepared[member].append(full)
            else:
                prepared[member].append(dict(row))
    if operation == "update":
        selected_headers = {}
        for member, values in prepared.items():
            fields = set(values[0]) if values else set(schema["headers"][member])
            selected_headers[member] = [f for f in schema["headers"][member] if f in fields]
        schema = {**schema, "headers": selected_headers}
    proposed = {**schema, "rows": prepared}
    result = validate_package(
        proposed,
        operation=operation,
        baseline=before,
        references=request.get("references"),
        requested_rows=request.get("rows"),
        parent_description_language=request.get("parentDescriptionLanguage"),
    )
    result["transformations"] = transforms
    if result["status"] == "blocked":
        return None, result
    buffer = io.BytesIO()
    native_bytes = 0
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        # Reuse exact ASM bytes and current template order; no generated IDs/metadata.
        for member in (META, PARENT, TRANSLATION):
            if member == META:
                data = schema["metadata"]
            else:
                text = io.StringIO(newline="")
                writer = csv.DictWriter(
                    text, fieldnames=schema["headers"][member], lineterminator="\r\n"
                )
                writer.writeheader()
                writer.writerows(proposed["rows"][member])
                data = text.getvalue().encode("utf-8")
            native_bytes += len(data)
            if native_bytes > MAX_BYTES:
                raise ContractError("Generated native package exceeds the supported 32 MiB limit.")
            entry = zipfile.ZipInfo(member, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o600 << 16
            archive.writestr(entry, data)
    if buffer.tell() > MAX_BYTES:
        raise ContractError("Generated archive exceeds the supported 32 MiB limit.")
    return buffer.getvalue(), result


def _output(path, project_root):
    """Check canonical containment in the explicitly selected project before I/O."""
    project, path = Path(project_root).absolute(), Path(path).absolute()
    if project.resolve() != project:
        raise ContractError("Selected project must not use symbolic links.")
    if ".." in project.parts or ".." in path.parts:
        raise ContractError("Output/project paths must not contain parent traversal.")
    if (
        project.parent.name != "project"
        or project.name == "_template"
        or not project.is_dir()
    ):
        raise ContractError("Select an existing implementation project workspace.")
    if project.is_symlink() or project.parent.is_symlink():
        raise ContractError("Selected project must not use symbolic links.")
    state = project / "state/project-state.json"
    if state.is_symlink() or state.parent.is_symlink():
        raise ContractError("Project state must not use symbolic links.")
    project_state = json.loads(read_private_text(state))
    if not isinstance(project_state, dict) or project_state.get("project_id") != project.name:
        raise ContractError(
            "Selected project state identity does not match the workspace."
        )
    canonical_project = project.resolve()
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(canonical_project)
    except ValueError:
        raise ContractError("Output must remain inside the selected project.") from None
    if (
        len(relative.parts) < 2
        or relative.parts[0] not in {"artifacts", "exports"}
        or path.suffix.lower() != ".zip"
    ):
        raise ContractError(
            "Output must be a new ZIP under the selected project artifacts/exports."
        )
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ContractError(
                "Output and project ancestors must not be symbolic links."
            )
        if part.resolve() == canonical_project:
            break
    if resolved.exists():
        raise ContractError("Output already exists; choose a new artifact path.")
    if not resolved.parent.is_dir():
        raise ContractError(
            "Create/select the project artifact directory before preparation."
        )
    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument(
        "--environment", required=True, help="Selected HTTPS Fusion origin"
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--project-root",
        type=Path,
        required=True,
        help="Selected existing project; output is confined to its artifacts/exports directories.",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        with PlanningEvidence(args.project_root, "PJO_MANAGE_SPREAD_CURVES") as evidence:
            snapshots = evidence.snapshot({'baseline': args.baseline, 'request': args.request, 'template': args.template})
            output = evidence.output(args.output)
            inputs = [
                args.template.resolve(),
                args.baseline.resolve(),
                args.request.resolve(),
            ]
            if output.resolve() in inputs:
                raise ContractError("Output must not replace an input artifact.")
            request = json.loads(snapshots['request'].decode('utf-8'))
            content, result = prepare_archive(
                snapshots['template'],
                snapshots['baseline'],
                request,
                environment=args.environment,
            )
            if content is not None and not args.dry_run:
                # Keep the validated directory held through exclusive persistence.
                evidence.write(output, content)
            result["artifactWritten"] = content is not None and not args.dry_run
            result["dryRun"] = args.dry_run
    except (
        ContractError,
        OSError,
        json.JSONDecodeError,
        ValueError,
        TypeError,
        OverflowError,
    ) as exc:
        result = {
            "status": "blocked",
            "issues": [
                {
                    "code": "PREPARATION",
                    "message": str(exc) if isinstance(exc,ContractError) else "PLANNING_INPUT_OR_ARTIFACT_FAILURE",
                    "failureClass": (
                        "artifact_persistence"
                        if isinstance(exc, OSError)
                        else getattr(exc, "failure_class", "input_validation")
                    ),
                    "blocking": True,
                }
            ],
            "artifactWritten": False,
            "serverValidation": "not_run",
        }
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
