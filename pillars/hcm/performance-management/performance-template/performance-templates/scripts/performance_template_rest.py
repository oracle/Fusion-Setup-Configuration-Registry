#!/usr/bin/env python3
"""Preview and execute read-only Performance Templates REST requests; use FSM for writes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from runpy import run_path
import sys
from typing import Any, Sequence
from urllib.parse import quote, unquote, urlparse


TASK_ROOT = Path(__file__).resolve().parents[1]
FSCR_ROOT = Path(__file__).resolve().parents[6]
CONTRACT_PATH = TASK_ROOT / "ora-resource" / "ora_rest_execution.json"

load_repo_module = run_path(str(
    FSCR_ROOT / "pillars/hcm/goal-management/goal-management-common/scripts/repository_module.py"
))["load_repo_module"]
_auth = load_repo_module("core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
_rest = load_repo_module("core/fusion-api/rest-api-client/scripts/rest_client_common.py")
FusionHttpError = _auth.FusionHttpError
get_access_token = _auth.get_access_token
read_properties = _auth.read_properties
require_props = _auth.require_props
build_url = _rest.build_url
request_bytes = _rest.request_bytes


class ContractError(ValueError):
    """The requested operation is outside the declared safe contract."""


def read_object(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ContractError(f"{label} is unavailable or invalid JSON: {path}") from error
    if not isinstance(value, dict):
        raise ContractError(f"{label} must be a JSON object: {path}")
    return value


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_digest(path: Path) -> str:
    try:
        return digest_bytes(path.read_bytes())
    except OSError as error:
        raise ContractError(f"Required file could not be read: {path}") from error


def stable_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def preview_digest(preview: dict[str, Any]) -> str:
    material = dict(preview)
    material.pop("preview_sha256", None)
    return digest_bytes(stable_bytes(material))


def describe_root(describe: dict[str, Any]) -> dict[str, Any]:
    if "metadata" in describe:
        metadata = describe.get("metadata")
        if (
            describe.get("classification") != "read_only_metadata"
            or describe.get("route") != "template_describe"
            or not isinstance(metadata, dict)
            or describe.get("response_sha256") != digest_bytes(stable_bytes(metadata))
        ):
            raise ContractError("Wrapped Describe metadata record is invalid or not the declared template route.")
        describe = metadata
    try:
        root = describe["Resources"]["talentPerformanceTemplates"]
    except (KeyError, TypeError) as error:
        raise ContractError("Describe does not contain Resources.talentPerformanceTemplates.") from error
    if not isinstance(root, dict):
        raise ContractError("Performance Templates Describe root must be an object.")
    return root


def describe_node(root: dict[str, Any], scope: str) -> dict[str, Any]:
    parts = scope.split("/")
    if not parts or parts[0] != "template":
        raise ContractError(f"Unsupported scope: {scope}")
    node = root
    for part in parts[1:]:
        children = node.get("children", {})
        if not isinstance(children, dict) or not isinstance(children.get(part), dict):
            raise ContractError(f"Describe is missing scope: {scope}")
        node = children[part]
    return node


def target_action(node: dict[str, Any], level: str, name: str) -> dict[str, Any]:
    container = node.get(level, {})
    actions = container.get("actions", []) if isinstance(container, dict) else []
    matches = [item for item in actions if isinstance(item, dict) and item.get("name") == name]
    if len(matches) != 1:
        raise ContractError(f"Target Describe does not declare exactly one {level} action {name}.")
    return matches[0]


def required_string(mapping: dict[str, Any], key: str, label: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{label} requires a nonblank {key}.")
    return value.strip()


def render_path(template: str, identifiers: dict[str, Any], required: list[str]) -> str:
    path = template
    for key in required:
        value = required_string(identifiers, key, "Request identifiers")
        path = path.replace("{" + key + "}", quote(value, safe=""))
    if "{" in path or "}" in path:
        raise ContractError("The declared path contains an unresolved identifier.")
    return path


def validate_payload(
    action: dict[str, Any], operation: str, payload: dict[str, Any]
) -> None:
    if operation in {"list", "get"}:
        if payload:
            raise ContractError(f"{operation} does not accept a request payload.")
        return
    parameters = {
        item.get("name"): item for item in action.get("parameters", [])
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    unknown = sorted(set(payload) - set(parameters))
    if unknown:
        raise ContractError("Custom action payload contains undeclared fields: " + ", ".join(unknown))
    missing = sorted(name for name, item in parameters.items() if item.get("mandatory") and name not in payload)
    if missing:
        raise ContractError("Custom action payload is missing required fields: " + ", ".join(missing))


WRITE_BLOCKED = (
    "Performance Template REST writes are disabled. Use the validated FSM CSV "
    "archive workflow through core.data-loader for creation and updates; "
    "unsupported effects must stop without a REST fallback."
)
READ_ACTIONS = frozenset({"getFastFormulaList", "findByAdvancedSearchQuery"})


def read_policy(contract: dict[str, Any], operation: str, action: Any) -> dict[str, Any]:
    # This allowlist is enforced independently of a caller's mutation flag or approval.
    if operation in {"list", "get"} and action is None:
        policy = contract.get("operations", {}).get(operation)
        method = "GET"
    elif operation == "action" and isinstance(action, str) and action in READ_ACTIONS:
        policy = contract.get("custom_actions", {}).get(action)
        method = "POST"
    else:
        raise ContractError(WRITE_BLOCKED)
    if not isinstance(policy, dict) or policy.get("mutation") is not False or policy.get("method") != method:
        raise ContractError("The contract does not declare this read-only operation.")
    return policy


def read_headers(contract: dict[str, Any], method: str) -> dict[str, str]:
    headers = dict(contract["required_headers"])
    headers["Content-Type"] = (
        "application/vnd.oracle.adf.resourceitem+json" if method == "GET"
        else "application/vnd.oracle.adf.action+json"
    )
    return dict(sorted(headers.items()))


def validate_read_request(preview: dict[str, Any], contract: dict[str, Any]) -> None:
    policy = read_policy(contract, preview.get("operation"), preview.get("action"))
    if preview.get("mutation") is not False:
        raise ContractError(WRITE_BLOCKED)
    binding = preview.get("binding")
    resource = contract.get("resources", {}).get(preview.get("scope"))
    if not isinstance(binding, dict) or not isinstance(resource, dict):
        raise ContractError("Read preview has no declared resource or request binding.")
    if binding.get("method") != policy["method"] or binding.get("headers") != read_headers(contract, policy["method"]):
        raise ContractError("Read preview method or headers do not match the read-only contract.")
    path = binding.get("relative_path")
    if not isinstance(path, str):
        raise ContractError("Read preview requires a relative path.")
    pattern = re.escape(resource["collection_path"])
    for identifier in resource["parent_identifiers"]:
        pattern = pattern.replace(re.escape("{" + identifier + "}"), r"[^/]+")
    if preview["operation"] == "get":
        pattern += r"/[^/]+"
    elif preview["operation"] == "action":
        if preview["scope"] != "template":
            raise ContractError("Read-only actions require the template root scope.")
        pattern += "/action/" + re.escape(preview["action"])
    if not re.fullmatch(pattern, path) or any(
        unquote(part) in {".", ".."} or any(c in unquote(part) for c in "/\\?#\x00")
        for part in path.split("/")[1:]
    ):
        raise ContractError("Read preview path does not match its declared resource and operation.")
    if policy["method"] == "GET" and preview.get("body") is not None:
        raise ContractError("GET does not accept a request body.")


def build_preview(spec: dict[str, Any], describe_path: Path) -> dict[str, Any]:
    contract = read_object(CONTRACT_PATH, "REST execution contract")
    operation = required_string(spec, "operation", "Request specification")
    action_name = spec.get("action")
    policy = read_policy(contract, operation, action_name)
    describe = read_object(describe_path, "target Describe")
    root = describe_root(describe)
    environment = required_string(spec, "environment", "Request specification").rstrip("/")
    parsed = urlparse(environment)
    if (parsed.scheme != "https" or not parsed.netloc or parsed.path not in {"", "/"}
            or parsed.username or parsed.password or parsed.query or parsed.fragment):
        raise ContractError("environment must be an HTTPS Fusion origin without a resource path.")
    scope = required_string(spec, "scope", "Request specification")
    resource = contract.get("resources", {}).get(scope)
    if not isinstance(resource, dict):
        raise ContractError(f"The task contract does not declare scope: {scope}")
    node = describe_node(root, scope)
    identifiers, payload, query = (spec.get(key, {}) for key in ("identifiers", "payload", "query"))
    if not all(isinstance(value, dict) for value in (identifiers, payload, query)):
        raise ContractError("identifiers, payload, and query must be JSON objects.")
    expected_ids = list(resource["parent_identifiers"])
    relative_path = render_path(resource["collection_path"], identifiers, expected_ids)
    if operation == "action":
        if scope != "template":
            raise ContractError("Custom actions require scope template and an exact action name.")
        action = target_action(node, "collection", action_name)
        relative_path += "/action/" + action_name
        if action_name == "findByAdvancedSearchQuery":
            validation = contract["custom_action_validation"][action_name]
            rows = payload.get("sort", [])
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise ContractError("Advanced-search sort must be an array of objects.")
            if any(row.get("name") not in validation["allowed_sort_fields"]
                   or row.get("direction") not in validation["allowed_sort_directions"]
                   or set(row) != {"name", "direction"} for row in rows):
                raise ContractError("Advanced-search sort supports only Name, DateFrom, or DateTo with asc or desc direction.")
    else:
        action = target_action(node, policy["level"], "get")
        if operation == "get":
            item_key = resource["item_identifier"]
            expected_ids.append(item_key)
            relative_path += "/" + quote(required_string(identifiers, item_key, "Request identifiers"), safe="")
    if set(identifiers) != set(expected_ids):
        raise ContractError("Request identifiers do not match the declared resource path.")
    method = policy["method"]
    if action.get("method") != method or method not in contract["allowed_methods"]:
        raise ContractError("Contract method and target Describe method do not match an allowed method.")
    validate_payload(action, operation, payload)
    body = json.loads(stable_bytes(payload)) if operation == "action" else None
    wire_body = json.dumps(body).encode("utf-8") if body is not None else b""
    binding = {
        "environment": environment, "method": method, "relative_path": relative_path,
        "query": dict(sorted(query.items())), "headers": read_headers(contract, method),
        "body_sha256": digest_bytes(wire_body) if body is not None else None,
        "describe_sha256": file_digest(describe_path), "contract_sha256": file_digest(CONTRACT_PATH),
    }
    audit_attempt_id = spec.get("audit_attempt_id")
    if audit_attempt_id is not None and (not isinstance(audit_attempt_id, str) or not audit_attempt_id.strip()):
        raise ContractError("audit_attempt_id must be a nonblank string when supplied.")
    preview = {
        "schema_version": "1.0", "task_code": contract["task_code"], "route": contract["route"],
        "scope": scope, "operation": operation, "action": action_name, "mutation": False,
        "binding": binding, "body": body, "request_binding_sha256": digest_bytes(stable_bytes(binding)),
        "approval_status": "not_required", "audit_attempt_id": audit_attempt_id,
    }
    validate_read_request(preview, contract)
    preview["preview_sha256"] = preview_digest(preview)
    return preview


def validate_preview(preview: dict[str, Any]) -> None:
    validate_read_request(preview, read_object(CONTRACT_PATH, "REST execution contract"))
    expected = preview.get("preview_sha256")
    if not isinstance(expected, str) or expected != preview_digest(preview):
        raise ContractError("Preview SHA-256 is missing or does not match the preview bytes.")
    binding = preview.get("binding")
    if not isinstance(binding, dict) or preview.get("request_binding_sha256") != digest_bytes(stable_bytes(binding)):
        raise ContractError("Preview request binding is missing or has changed.")
    if binding.get("contract_sha256") != file_digest(CONTRACT_PATH):
        raise ContractError("The REST execution contract changed after preview.")
    body = preview.get("body")
    wire_body = json.dumps(body).encode("utf-8") if body is not None else b""
    actual_body = digest_bytes(wire_body) if body is not None else None
    if binding.get("body_sha256") != actual_body:
        raise ContractError("The preview body no longer matches its bound digest.")


def execute(
    preview: dict[str, Any], properties_path: Path, token_cache: Path, approval: dict[str, Any] | None = None
) -> dict[str, Any]:
    validate_preview(preview)
    props = read_properties(properties_path)
    require_props(props, ["environment", "restBaseUrl", "scope"])
    binding = preview["binding"]
    configured_origin = props["restBaseUrl"].rstrip("/")
    if configured_origin != binding["environment"]:
        raise ContractError("Configured restBaseUrl does not match the preview-bound environment.")
    token = get_access_token(props, token_cache=str(token_cache), open_browser=False)
    url = build_url(props, binding["relative_path"], binding["query"])
    try:
        content, response_headers, status = request_bytes(
            props,
            url,
            method=binding["method"],
            access_token=token,
            headers=binding["headers"],
            json_body=preview.get("body"),
            timeout=60,
        )
    except FusionHttpError as error:
        try:
            error_body: Any = json.loads(error.body)
        except json.JSONDecodeError:
            error_body = error.body
        return {
            "preview_sha256": preview["preview_sha256"],
            "request_binding_sha256": preview["request_binding_sha256"],
            "request_succeeded": False,
            "http_status": error.status_code,
            "response_headers": {},
            "response": error_body,
            "write_retried": False,
            "verification_required": bool(preview.get("mutation")),
        }
    try:
        response_body: Any = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        response_body = content.decode("utf-8", errors="replace")
    retained_headers = {
        key: value
        for key, value in response_headers.items()
        if key.casefold() in {"content-type", "etag", "x-oracle-dms-ecid", "x-request-id"}
    }
    return {
        "preview_sha256": preview["preview_sha256"],
        "request_binding_sha256": preview["request_binding_sha256"],
        "request_succeeded": True,
        "http_status": status,
        "response_headers": retained_headers,
        "response": response_body,
        "write_retried": False,
        "verification_required": bool(preview.get("mutation")),
    }


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    commands = result.add_subparsers(dest="command", required=True)
    preview = commands.add_parser("preview", allow_abbrev=False)
    preview.add_argument("--spec", required=True, type=Path)
    preview.add_argument("--describe", required=True, type=Path)
    preview.add_argument("--output", required=True, type=Path)
    run = commands.add_parser("execute", allow_abbrev=False)
    run.add_argument("--preview", required=True, type=Path)
    run.add_argument("--approval", type=Path, help="Legacy option; approval cannot enable REST writes.")
    run.add_argument("--properties", required=True, type=Path)
    run.add_argument("--token-cache", required=True, type=Path)
    run.add_argument("--output", required=True, type=Path)
    return result


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "preview":
            result = build_preview(read_object(args.spec, "request specification"), args.describe)
        else:
            preview = read_object(args.preview, "request preview")
            approval = read_object(args.approval, "approval") if args.approval else None
            result = execute(preview, args.properties, args.token_cache, approval)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        request_succeeded = result.get("request_succeeded", True)
        print(json.dumps({"status": "ok" if request_succeeded else "http_error", "output": str(args.output), "preview_sha256": result.get("preview_sha256")}))
        return 0 if request_succeeded else 2
    except (ContractError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
