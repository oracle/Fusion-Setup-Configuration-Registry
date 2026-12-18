#!/usr/bin/env python3
"""Preview and execute an existing Document Type attachment create via Fusion REST."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import json
import mimetypes
import sys
from pathlib import Path
from types import MappingProxyType
from typing import Any


TASK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = TASK_ROOT.parents[4]
REST_CLIENT = REPO_ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
PROPERTIES = REPO_ROOT / "core/auth/fusionEnv.properties"
API_VERSION = "11.13.18.05"
RESOURCE = f"/hcmRestApi/resources/{API_VERSION}/hrDocumentTypes"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _load_core_module(name: str):
    """Load a repository-owned helper from the fixed Core REST directory."""
    spec = importlib.util.spec_from_file_location(name, REST_CLIENT.parent / f"{name}.py")
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load Core REST helper: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rest_client = _load_core_module("rest_client_common")
normalize_service_origin = _load_core_module("trusted_http").normalize_service_origin


class DocumentTypeRequestError(RuntimeError):
    """A request failure safe to persist or display without the server response."""

    def __init__(self, status_code=None):
        self.status_code = status_code if type(status_code) is int and 100 <= status_code <= 599 else None
        status = f" (HTTP {self.status_code})" if self.status_code is not None else ""
        super().__init__(f"Document Type request failed{status}; review Fusion diagnostics before retrying")


def safe_error_message(exc: Exception) -> str:
    if isinstance(exc, (rest_client.FusionHttpError, DocumentTypeRequestError)):
        return str(DocumentTypeRequestError(exc.status_code))
    return "Document Type operation failed; review diagnostics before retrying"


class DocumentTypeContext:
    """Bind Document Type requests to one in-memory profile using existing Core APIs."""

    def __init__(self, properties: dict[str, str]):
        rest_client.require_props(properties, ["environment", "restBaseUrl", "scope"])
        self._properties = MappingProxyType(dict(properties))
        self.environment = properties["environment"].strip()
        self.origin = normalize_service_origin(properties["restBaseUrl"])
        rest_client.request_context(dict(self._properties))

    @classmethod
    def from_properties(cls, path: Path):
        return cls(rest_client.read_properties(path))

    def validate_target(self, environment: str, base_url: str) -> None:
        if (not isinstance(environment, str) or environment.strip() != self.environment
                or not isinstance(base_url, str) or not base_url.strip()
                or normalize_service_origin(base_url) != self.origin):
            raise ValueError("Execution environment changed; rebuild the preview and reapprove")

    def request(self, endpoint: str, *, method="GET", query=None, body=None):
        try:
            return self._request(endpoint, method=method, query=query, body=body)
        except Exception as exc:
            status = exc.status_code if isinstance(exc, rest_client.FusionHttpError) else None
            raise DocumentTypeRequestError(status) from None

    def _request(self, endpoint: str, *, method="GET", query=None, body=None):
        path = rest_client.endpoint_path(endpoint)
        if method not in {"GET", "POST"} or not (path == RESOURCE or path.startswith(RESOURCE + "/")):
            raise ValueError("Document Type context supports only its declared GET/POST resource routes")
        props = rest_client.props_with_scope_property(dict(self._properties), "scope")
        url = rest_client.build_url(props, endpoint, query or {})
        args = rest_client.build_parser(description="Captured REST context", default_token_cache="auto").parse_args(
            [endpoint, "--no-open-browser"])
        token = rest_client.get_token(props, args)
        headers = {"Accept": "application/json"}
        try:
            content, _, _ = rest_client.request_bytes(props, url, method=method, access_token=token,
                                          headers=headers, json_body=body, timeout=60)
        except rest_client.FusionHttpError as exc:
            if exc.status_code not in {401, 403} or method != "GET":
                raise
            token = rest_client.get_token(props, args, force_login=True)
            content, _, _ = rest_client.request_bytes(props, url, method=method, access_token=token,
                                          headers=headers, json_body=body, timeout=60)
        return json.loads(content) if content.strip() else {}


def capture_context() -> DocumentTypeContext:
    return DocumentTypeContext.from_properties(PROPERTIES)


def safe_basename(path: Path) -> str:
    name = path.name
    if not name or name in {".", ".."} or "/" in name or "\\" in name:
        raise ValueError("Attachment must have a safe file basename")
    return name


def file_facts(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ValueError(f"Attachment file does not exist: {path}")
    content = path.read_bytes()
    if not content:
        raise ValueError("Attachment file is empty")
    mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return {
        "basename": safe_basename(path),
        "mime_type": mime_type,
        "size_bytes": len(content),
        "sha256": sha256_bytes(content),
        "content": content,
    }


def attachment_payload(facts: dict[str, Any], *, title: str) -> dict[str, Any]:
    return {
        "DatatypeCode": "FILE",
        "FileName": facts["basename"],
        "Title": title,
        "UploadedFileName": facts["basename"],
        "UploadedFileContentType": facts["mime_type"],
        "FileContents": base64.b64encode(facts["content"]).decode("ascii"),
    }


def run_rest(
    endpoint: str,
    *,
    method: str = "GET",
    query: list[str] | None = None,
    body: dict[str, Any] | None = None,
    context: DocumentTypeContext | None = None,
) -> Any:
    context = context or capture_context()
    return context.request(endpoint, method=method,
                           query=dict(value.split("=", 1) for value in query or []), body=body)


def resolve_parent(document_type: str, *, context: DocumentTypeContext | None = None) -> dict[str, Any]:
    escaped_document_type = document_type.replace("'", "''")
    response = run_rest(
        RESOURCE,
        query=[f"q=DocumentType='{escaped_document_type}'", "onlyData=true", "limit=2"],
        context=context,
    )
    items = [item for item in response.get("items", []) if item.get("DocumentType") == document_type]
    if len(items) != 1:
        raise ValueError(f"Expected exactly one current Document Type named {document_type!r}; found {len(items)}")
    return items[0]


def validate_contract(description: dict[str, Any]) -> None:
    resource = description.get("Resources", {}).get("attachments", {})
    actions = resource.get("collection", {}).get("actions", [])
    supports_post = any(action.get("name") == "create" and action.get("method") == "POST" for action in actions)
    attributes = {attribute.get("name"): attribute for attribute in resource.get("attributes", [])}
    if not supports_post:
        raise ValueError("Live Document Type attachments collection does not advertise POST create")
    if attributes.get("FileContents", {}).get("type") != "attachment":
        raise ValueError("Live attachment contract does not expose FileContents as an attachment")
    if attributes.get("AttachedDocumentId", {}).get("hasDefaultValueExpression") is not True:
        raise ValueError("Live attachment contract does not generate AttachedDocumentId")


def assert_no_duplicate(items: list[dict[str, Any]], basename: str) -> None:
    matches = [item for item in items if item.get("FileName") == basename or item.get("UploadedFileName") == basename]
    if matches:
        raise ValueError(f"An attachment named {basename!r} already exists; use a separately reviewed replace operation")


def build_preview(document_type: str, file_path: Path, title: str | None) -> dict[str, Any]:
    context = capture_context()
    parent = resolve_parent(document_type, context=context)
    parent_id = parent["DocumentTypeId"]
    endpoint = f"{RESOURCE}/{parent_id}/child/attachments"
    description = run_rest(f"{endpoint}/describe", context=context)
    validate_contract(description)
    current = run_rest(endpoint, query=["onlyData=true", "limit=100"], context=context)
    facts = file_facts(file_path)
    assert_no_duplicate(current.get("items", []), facts["basename"])
    resolved_title = title or facts["basename"]
    payload = attachment_payload(facts, title=resolved_title)
    return {
        "schema_version": "1.0",
        "operation": "create_document_type_attachment",
        "approval_required": True,
        "adapter_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "environment": context.environment,
        "target_base_url": context.origin,
        "document_type": document_type,
        "technical_target": {
            "document_type_id": parent_id,
            "endpoint": endpoint,
        },
        "attachment": {
            "source_path": str(file_path.resolve()),
            "basename": facts["basename"],
            "mime_type": facts["mime_type"],
            "size_bytes": facts["size_bytes"],
            "sha256": facts["sha256"],
            "title": resolved_title,
        },
        "payload_fields": sorted(payload),
        "payload_sha256": sha256_bytes(canonical_json(payload)),
        "contract_evidence": {
            "collection_create_method": "POST",
            "file_contents_type": "attachment",
            "attached_document_id_generated": True,
        },
        "current_attachment_count": len(current.get("items", [])),
    }


def preview_digest(preview: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json(preview))


def execute_preview(preview_path: Path, approved_sha256: str, result_path: Path) -> dict[str, Any]:
    preview = json.loads(preview_path.read_text(encoding="utf-8"))
    actual_preview_sha = preview_digest(preview)
    if actual_preview_sha != approved_sha256:
        raise ValueError("Approved preview fingerprint does not match the current preview")
    if preview.get("operation") != "create_document_type_attachment":
        raise ValueError("Preview operation is not supported")
    if preview.get("adapter_sha256") != sha256_bytes(Path(__file__).read_bytes()):
        raise ValueError("Attachment adapter changed after preview; rebuild and reapprove")

    context = capture_context()
    context.validate_target(preview.get("environment"), preview.get("target_base_url"))
    parent = resolve_parent(preview["document_type"], context=context)
    if parent["DocumentTypeId"] != preview["technical_target"]["document_type_id"]:
        raise ValueError("The resolved Document Type changed after preview; rebuild and reapprove")
    endpoint = f"{RESOURCE}/{parent['DocumentTypeId']}/child/attachments"
    if preview["technical_target"]["endpoint"] != endpoint:
        raise ValueError("Attachment endpoint does not match the verified parent; rebuild and reapprove")
    description = run_rest(f"{endpoint}/describe", context=context)
    validate_contract(description)
    current = run_rest(endpoint, query=["onlyData=true", "limit=100"], context=context)
    assert_no_duplicate(current.get("items", []), preview["attachment"]["basename"])

    file_path = Path(preview["attachment"]["source_path"])
    facts = file_facts(file_path)
    if facts["sha256"] != preview["attachment"]["sha256"] or facts["size_bytes"] != preview["attachment"]["size_bytes"]:
        raise ValueError("Attachment bytes changed after preview; rebuild and reapprove")
    payload = attachment_payload(facts, title=preview["attachment"]["title"])
    if sha256_bytes(canonical_json(payload)) != preview["payload_sha256"]:
        raise ValueError("Attachment payload changed after preview; rebuild and reapprove")

    response = run_rest(endpoint, method="POST", body=payload, context=context)
    created_id = response.get("AttachedDocumentId")
    verified = run_rest(endpoint, query=["onlyData=true", "limit=100"], context=context)
    if created_id is not None:
        matches = [item for item in verified.get("items", []) if item.get("AttachedDocumentId") == created_id]
    else:
        matches = [
            item for item in verified.get("items", [])
            if item.get("FileName") == facts["basename"] or item.get("UploadedFileName") == facts["basename"]
        ]
    status = "verified" if len(matches) == 1 else "unverified"
    result = {
        "status": status,
        "operation": preview["operation"],
        "environment": context.environment,
        "target_base_url": context.origin,
        "document_type": preview["document_type"],
        "attachment": {
            "basename": facts["basename"],
            "mime_type": facts["mime_type"],
            "size_bytes": facts["size_bytes"],
            "sha256": facts["sha256"],
        },
        "created_attachment_id": created_id,
        "response_file_name": response.get("FileName") or response.get("UploadedFileName"),
        "verification_match_count": len(matches),
    }
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if status != "verified":
        raise RuntimeError(f"Fusion accepted the POST but verification found {len(matches)} matching attachments; do not retry")
    return result


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("preview", help="Build an immutable approval preview without changing Fusion")
    plan.add_argument("--document-type", required=True)
    plan.add_argument("--file", required=True, type=Path)
    plan.add_argument("--title")
    plan.add_argument("--output", required=True, type=Path)
    execute = commands.add_parser("execute", help="Execute an exactly approved preview")
    execute.add_argument("--preview", required=True, type=Path)
    execute.add_argument("--approved-preview-sha256", required=True)
    execute.add_argument("--result", required=True, type=Path)
    return root


def main() -> int:
    args = parser().parse_args()
    if args.command == "preview":
        value = build_preview(args.document_type, args.file, args.title)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preview": str(args.output), "preview_sha256": preview_digest(value)}, indent=2))
        return 0
    result = execute_preview(args.preview, args.approved_preview_sha256, args.result)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
