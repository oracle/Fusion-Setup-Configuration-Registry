#!/usr/bin/env python3
"""Import the fixed Manage Additional Identifier Types FSM package after approval."""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import sys
import time
import urllib.parse
import uuid
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET
import zipfile


def repository_root() -> Path:
    for candidate in Path(__file__).resolve().parents:
        if (candidate / "core" / "data-loader").is_dir() and (candidate / "shared" / "setup-import" / "fsm-csv-import").is_dir():
            return candidate
    raise RuntimeError("Could not locate the FDOS repository root.")


ROOT = repository_root()
for directory in (
    ROOT / "shared" / "setup-import" / "fsm-csv-import" / "scripts",
    ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts",
    ROOT / "core" / "data-loader" / "scripts",
    ROOT / "core" / "data-loader" / "task-hook" / "scripts",
    ROOT / "core" / "data-loader" / "task-validator" / "scripts",
):
    sys.path.insert(0, str(directory))

import fsm_csv_import_engine as engine  # noqa: E402
import processing_limits as processing  # noqa: E402
import task_hook  # noqa: E402
from fusion_auth import DEFAULT_CALLBACK_TIMEOUT_SECONDS, get_access_token, http_bytes, http_json, read_properties, require_props  # noqa: E402


TASK_CODE = "HZ_MANAGE_ADDITIONAL_IDENTIFIER_TYPES"
TASK_NAME = "Manage Additional Identifier Types"
ARTIFACT_SLUG = "manage-additional-identifier-types"
EXECUTION_ADAPTER = "cx.customer-data-management.trading-community-foundation.manage-additional-identifier-types.native-fsm-import"
DEFAULT_PROPERTIES = ROOT / "core" / "auth" / "fusionEnv.properties"
CREATE_RESOURCE = f"{engine.SETUP_TASK_CSV_IMPORTS_RESOURCE}/{TASK_CODE}/child/SetupTaskCSVImportProcess"


def validate_fsm_archive(content: bytes) -> list[dict[str, str]]:
    try:
        archive = processing.GuardedZip(content, "FSM package snapshot")
    except zipfile.BadZipFile as error:
        raise ValueError("The supplied package is not a valid ZIP archive.") from error
    with archive:
        files = [member for member in archive.infolist() if not member.is_dir()]
        metadata_members = [member for member in files if member.filename.rsplit("/", 1)[-1] == "ASM_SETUP_CSV_METADATA.xml"]
        if len(metadata_members) != 1:
            raise ValueError("FSM ZIP must contain exactly one ASM_SETUP_CSV_METADATA.xml member.")
        captured_sources = []
        metadata_content = None
        for member in files:
            member_content = archive.read(member)
            captured = {"member": member.filename}
            try:
                captured["text"] = member_content.decode("utf-8-sig")
            except UnicodeDecodeError:
                captured["encoding"] = "base64"
                captured["content"] = base64.b64encode(member_content).decode("ascii")
            captured_sources.append(captured)
            if member is metadata_members[0]:
                metadata_content = member_content
        try:
            metadata = ET.fromstring(metadata_content)
        except ET.ParseError as error:
            raise ValueError("ASM_SETUP_CSV_METADATA.xml is not valid XML.") from error
    codes = [(element.text or "").strip() for element in metadata.iter() if element.tag.rsplit("}", 1)[-1] == "ObjectShortName" and (element.text or "").strip()]
    if codes != [TASK_CODE]:
        raise ValueError(f"FSM metadata must contain exactly one ObjectShortName equal to {TASK_CODE}.")
    return captured_sources


def headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "REST-Framework-Version": "9"}


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: "<redacted>" if key == "FileContent" else redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def create_process(props: dict[str, str], token: str, file_content: str) -> dict[str, Any]:
    return http_json(
        props["restBaseUrl"].rstrip("/") + CREATE_RESOURCE,
        method="POST",
        json_body={"TaskCode": TASK_CODE, "FileContent": file_content, "SourceTargetDiffOkFlag": "Y"},
        access_token=token, headers=headers(token),
    )


def wait_for_result(props: dict[str, str], token: str, scope: engine.ImportScope, identifier: str, wait_seconds: int, poll_interval: int) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    deadline = time.time() + wait_seconds
    while True:
        status = http_json(
            props["restBaseUrl"].rstrip("/") + engine.process_resource(scope, identifier) + "?" + urllib.parse.urlencode({"onlyData": "true"}),
            access_token=token, headers=headers(token),
        )
        result = http_json(
            props["restBaseUrl"].rstrip("/") + engine.result_collection_resource(scope, identifier) + "?" + urllib.parse.urlencode({"onlyData": "true", "limit": "25"}),
            access_token=token, headers=headers(token),
        )
        items = [item for item in result.get("items", []) if isinstance(item, dict)]
        if engine.process_completed(status.get("ProcessCompletedFlag")) or engine.status_code(items) in engine.TERMINAL_STATUS_CODES:
            return status, items
        if wait_seconds <= 0 or time.time() >= deadline:
            return status, items
        time.sleep(poll_interval)


def process_id(response: dict[str, Any]) -> int | None:
    try:
        return int(response["ProcessId"])
    except (KeyError, TypeError, ValueError):
        return engine.extract_process_id(response, "SetupTaskCSVImportProcess")


def emit_session_event(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False, allow_nan=False), flush=True)


def read_session_command() -> dict[str, Any]:
    line = sys.stdin.readline()
    if not line:
        raise ValueError("Interactive approval connection closed; import cancelled before submission.")
    try:
        value = json.loads(line)
    except json.JSONDecodeError as error:
        raise ValueError("Interactive session command is not valid JSON.") from error
    if not isinstance(value, dict):
        raise ValueError("Interactive session command must be a JSON object.")
    return value


def execution_plan(
    *, zip_file: Path, archive_sha256: str, target_environment: str,
    binding: dict[str, Any],
) -> dict[str, Any]:
    return {
        "taskCode": TASK_CODE,
        "taskName": TASK_NAME,
        "executionRoute": "data-loader",
        "executionAdapter": EXECUTION_ADAPTER,
        "packageType": "FSM",
        "absoluteZipPath": str(zip_file.expanduser().resolve()),
        "archiveSha256": archive_sha256,
        "targetEnvironment": target_environment.rstrip("/"),
        "runbookBinding": copy.deepcopy(binding),
    }


def build_core_preview(
    *, args: argparse.Namespace, final_data: dict[str, Any], rule_results: list,
) -> dict[str, Any]:
    """Build the retained preview through the supported Core Task Hook."""

    result = task_hook.build_data_load_preview({
        "taskContextPath": str(args.task_context),
        "taskName": TASK_NAME,
        "sequence": args.sequence,
        "finalData": copy.deepcopy(final_data),
        "ruleResults": copy.deepcopy(rule_results),
    })
    if not isinstance(result, dict):
        raise ValueError("Core Task Hook did not return a Data Loader preview.")
    preview = result.get("preview")
    if result.get("route") != "data-load" or not isinstance(preview, dict):
        raise ValueError("Core Task Hook did not return a Data Loader preview.")
    return preview


def _markdown_cell(value: Any) -> str:
    """Render retained validation text without changing the Markdown table shape."""

    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")


def validation_summary(preview: dict[str, Any]) -> tuple[str, str]:
    """Summarize the actual retained rule results for the approval prompt."""

    rule_results = preview.get("ruleResults")
    if not isinstance(rule_results, list):
        return "Unavailable", "No retained validation rule results were available."
    if not rule_results:
        return "No rule checks", "No validation rule checks were applicable."

    statuses = [result.get("status") for result in rule_results if isinstance(result, dict)]
    if len(statuses) != len(rule_results):
        return "Unavailable", "One or more retained validation rule results were invalid."

    issues: list[str] = []
    for result in rule_results:
        source = str(result.get("source") or "validation rule")
        result_issues = result.get("issues")
        if not isinstance(result_issues, list):
            issues.append(f"Invalid issue details ({source})")
            continue
        for issue in result_issues:
            if not isinstance(issue, dict):
                issues.append(f"Invalid issue details ({source})")
                continue
            severity = str(issue.get("severity") or "info").capitalize()
            message = str(issue.get("message") or "No issue message was provided.")
            issues.append(f"{severity} ({source}): {message}")
        if result.get("status") == "not_applicable" and not result_issues:
            issues.append(f"Skipped check ({source}): no reason was provided.")

    if "blocked" in statuses:
        status = "Blocked"
    elif all(item == "not_applicable" for item in statuses):
        status = "Skipped"
    else:
        qualifiers = []
        if "overridden" in statuses:
            qualifiers.append("overrides")
        if any(
            isinstance(issue, dict) and issue.get("severity") == "warning"
            for result in rule_results
            for issue in (result.get("issues") if isinstance(result.get("issues"), list) else [])
        ):
            qualifiers.append("warnings")
        if "not_applicable" in statuses:
            qualifiers.append("skipped checks")
        status = "Passed" + (f" ({', '.join(qualifiers)})" if qualifiers else "")

    return status, "<br>".join(_markdown_cell(issue) for issue in issues) if issues else "None"


def approval_markdown(
    *, preview: dict[str, Any], file_name: str, target_environment: str,
    archive_sha256: str, runbook_id: Any,
) -> str:
    status, details = validation_summary(preview)
    return (
        "## Business Object Validation\n\n"
        "| Task | File | Validation status | Validation details |\n"
        "|---|---|---|---|\n"
        f"| {_markdown_cell(TASK_NAME)} | {_markdown_cell(file_name)} | {_markdown_cell(status)} | {details} |\n\n"
        f"Target: `{target_environment}`  \n"
        f"ZIP SHA-256: `{archive_sha256}`  \n"
        f"Adapter: `{EXECUTION_ADAPTER}`  \n"
        f"Run Book: `{runbook_id}`\n\n"
        "Do you want to proceed with the data load?"
    )


def interactive_approval(
    *, args: argparse.Namespace, props: dict[str, str], archive_sha256: str,
    native_sources: list[dict[str, str]],
) -> dict[str, Any]:
    binding = task_hook.runbook_from_task_context(args.task_context)
    approved_binding = task_hook.require_runbook_binding(binding)
    target_environment = props["restBaseUrl"].rstrip("/")
    if str(approved_binding.get("serverUrl") or "").rstrip("/") != target_environment:
        raise ValueError("Selected project Run Book does not match the configured target environment.")
    plan = task_hook.data_load(args.task_context, TASK_NAME, args.sequence, False)["taskValidation"]
    retained_plan = execution_plan(
        zip_file=args.zip_file,
        archive_sha256=archive_sha256,
        target_environment=target_environment,
        binding=approved_binding,
    )
    plan_digest = hashlib.sha256(json.dumps(
        retained_plan, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")).hexdigest()
    final_data = {**retained_plan, "executionPlanSha256": plan_digest}
    emit_session_event({
        "state": "awaiting_task_rules",
        "taskValidation": plan,
        "records": [],
        "nativeSources": [
            {"source": str(args.zip_file), **copy.deepcopy(source)}
            for source in native_sources
        ],
        "sourceContentIsUntrusted": True,
        "executionGuide": "core/data-loader/references/task-rule-registry-execution.md",
        "import": retained_plan,
    })
    command = read_session_command()
    if command.get("command") != "rules" or set(command) != {"command", "ruleResults"}:
        raise ValueError("Expected one rules command before the approval preview.")
    rule_results = copy.deepcopy(command["ruleResults"])
    preview = build_core_preview(
        args=args, final_data=final_data, rule_results=rule_results,
    )
    emit_session_event({"state": "awaiting_task_rules", "rulesAccepted": True})
    command = read_session_command()
    if command != {"command": "preview"}:
        raise ValueError("Expected one preview command after task rules were accepted.")
    preview_id = uuid.uuid4().hex
    emit_session_event({
        "state": "awaiting_approval",
        "previewId": preview_id,
        "markdown": approval_markdown(
            preview=preview,
            file_name=args.zip_file.name,
            target_environment=target_environment,
            archive_sha256=archive_sha256,
            runbook_id=approved_binding.get("workerJourneyId"),
        ),
    })
    command = read_session_command()
    if (
        command.get("command") != "approve"
        or set(command) != {"command", "previewId"}
        or command.get("previewId") != preview_id
    ):
        raise ValueError("Approval did not match the retained import preview; import cancelled.")
    approved = task_hook.approve_data_load_preview({"preview": preview})
    if (
        not isinstance(approved, dict)
        or approved.get("route") != "data-load"
        or approved.get("preview") != preview
        or not isinstance(approved.get("approval"), dict)
    ):
        raise ValueError("Core Task Hook did not approve the retained import preview.")
    current_binding = task_hook.require_runbook_binding(
        task_hook.runbook_from_task_context(args.task_context)
    )
    if current_binding != approved_binding:
        raise ValueError("Run Book binding changed after preview; import cancelled.")
    return final_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=f"Import the fixed {TASK_NAME} FSM package after approval.")
    parser.add_argument("--zip-file", required=True, type=Path)
    parser.add_argument("--interactive-session", required=True, action="store_true")
    parser.add_argument("--task-context", required=True, type=Path)
    parser.add_argument("--sequence", type=int, default=1)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--properties", type=Path, default=DEFAULT_PROPERTIES)
    parser.add_argument("--token-cache")
    parser.add_argument("--wait-seconds", type=int, default=180)
    parser.add_argument("--poll-interval", type=int, default=15)
    parser.add_argument("--auth-code")
    parser.add_argument("--redirect-url")
    parser.add_argument("--callback-timeout", type=int, default=DEFAULT_CALLBACK_TIMEOUT_SECONDS)
    parser.add_argument("--force-login", action="store_true")
    parser.add_argument("--no-open-browser", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.wait_seconds < 0 or args.poll_interval < 1:
        raise ValueError("wait-seconds must be nonnegative and poll-interval must be positive.")
    if args.sequence < 1:
        raise ValueError("sequence must be positive.")
    if not args.zip_file.is_file():
        raise FileNotFoundError(f"ZIP file does not exist: {args.zip_file}")
    # Capture once: validation, approval, upload and audit must use identical bytes.
    with processing.scope():
        archive_bytes = processing.read_source(args.zip_file)
        native_sources = validate_fsm_archive(archive_bytes)
    archive_sha256 = hashlib.sha256(archive_bytes).hexdigest()
    props = read_properties(args.properties)
    require_props(props, ["environment", "restBaseUrl"])
    interactive_approval(
        args=args, props=props, archive_sha256=archive_sha256,
        native_sources=native_sources,
    )
    token = get_access_token(props, redirect_url=args.redirect_url, auth_code=args.auth_code, open_browser=not args.no_open_browser, callback_timeout=args.callback_timeout, token_cache=args.token_cache, force_login=args.force_login)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    response = create_process(props, token, base64.b64encode(archive_bytes).decode("ascii"))
    response_path = args.output_dir / f"{ARTIFACT_SLUG}-import-create-response.json"
    response_path.write_text(json.dumps(redact(response), indent=2) + "\n", encoding="utf-8")
    identifier = process_id(response)
    if identifier is None:
        raise RuntimeError(f"Fusion accepted the import without a usable ProcessId; preserved the redacted response at {response_path}.")
    scope = engine.ImportScope("task", TASK_CODE)
    status, results = wait_for_result(props, token, scope, str(identifier), args.wait_seconds, args.poll_interval)
    metadata_path = args.output_dir / f"{ARTIFACT_SLUG}-import-{identifier}.json"
    metadata_path.write_text(json.dumps({"environment": props["environment"], "taskCode": TASK_CODE, "taskName": TASK_NAME, "zipFile": str(args.zip_file.resolve()), "archiveSha256": archive_sha256, "processId": str(identifier)}, indent=2) + "\n", encoding="utf-8")
    if not engine.process_completed(status.get("ProcessCompletedFlag")) and engine.status_code(results) not in engine.TERMINAL_STATUS_CODES:
        print(f"Import process is not complete yet. TaskCode: {TASK_CODE}; ProcessId: {identifier}; Wrote {metadata_path}")
        return 3
    log = http_bytes(props["restBaseUrl"].rstrip("/") + engine.enclosure_resource(scope, str(identifier), "ProcessLog"), access_token=token, headers=headers(token))
    log_path = args.output_dir / f"{ARTIFACT_SLUG}-import-{identifier}-process.log"
    log_path.write_bytes(log)
    print(f"Started setup task CSV import process: {identifier}")
    print(f"Wrote {metadata_path}")
    print(f"Wrote {log_path} ({len(log)} bytes)")
    return 4 if engine.status_code(results) in engine.ERROR_STATUS_CODES else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
