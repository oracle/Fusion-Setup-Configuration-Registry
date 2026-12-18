#!/usr/bin/env python3
"""Search published Sales Play content using the Knowledge token from scope."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
CORE_REST_SCRIPTS = REPOSITORY_ROOT / "core" / "fusion-api" / "rest-api-client" / "scripts"
sys.path.insert(0, str(CORE_REST_SCRIPTS))

from rest_client_common import (  # noqa: E402
    FusionHttpError,
    build_parser,
    build_url,
    get_token,
    parse_repeated_key_values,
    read_properties,
    request_bytes,
    require_props,
    write_or_print,
)


DEFAULT_TOKEN_CACHE = "auto"
CONTENT_INTELLIGENCE_PATH = "/api/knowledge-management/v2/contentIntelligence"
SALES_PLAY_FILTER = "contentTypeAttributes.ORA_CX_SALES_PLAY.SALES_PLAY"


def _unique_json_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON fields are not allowed in Content Intelligence requests")
    return result


def validate_content_search(args) -> tuple[dict, dict[str, str]]:
    """Validate the task's only semantic read before config, auth or file access."""
    if args.method != "POST" or args.endpoint != CONTENT_INTELLIGENCE_PATH:
        raise ValueError("Only POST to the exact relative Content Intelligence path is supported")
    if args.body_file is not None or args.output is not None:
        raise ValueError(
            "File input/output is not supported; use inline --body and stdout, "
            "then persist sanitized evidence through the project artifact workflow"
        )
    if args.query:
        raise ValueError("Content Intelligence does not accept query overrides")
    if args.service != "standard" or args.scim_only:
        raise ValueError("Content Intelligence requires the configured Knowledge Management profile")
    if args.access_token or args.token_cache != "auto":
        raise ValueError("Use the managed OAuth profile cache with --token-cache auto")

    try:
        headers = parse_repeated_key_values(
            args.header, separator_hint="header Name=value or Name: value"
        )
    except ValueError:
        raise ValueError("Malformed Content Intelligence header") from None
    if any(name.lower() not in {"accept", "content-type"} or value.lower() != "application/json"
           for name, value in headers.items()):
        raise ValueError("Only application/json Accept and Content-Type headers are supported")

    body = json.loads(args.body, object_pairs_hook=_unique_json_object) if args.body else None
    if not isinstance(body, dict) or set(body) != {"userInput", "connectorDetails", "filters"}:
        raise ValueError("Use the documented Sales Play Content Intelligence request body")
    if body["connectorDetails"] != {"connectorId": "ORA_CX_SALES_PLAY"}:
        raise ValueError("Content Intelligence requires the Sales Play connector")
    if not isinstance(body["userInput"], str):
        raise ValueError("userInput must be a serialized JSON object")
    try:
        user_input = json.loads(body["userInput"], object_pairs_hook=_unique_json_object)
    except json.JSONDecodeError as exc:
        raise ValueError("userInput must be a serialized JSON object") from exc
    if (not isinstance(user_input, dict)
            or set(user_input) != {"additionalFilters", "question", "extractFiltersFromQuestion"}
            or user_input["additionalFilters"] != []
            or user_input["extractFiltersFromQuestion"] is not False
            or not isinstance(user_input["question"], str)
            or not user_input["question"].strip()):
        raise ValueError("Require a non-empty question, no additional filters, and disabled filter extraction")
    filters = body["filters"]
    if not isinstance(filters, list) or len(filters) != 2:
        raise ValueError("Require the published-content and exact Sales Play filters")
    values = {}
    for item in filters:
        if (not isinstance(item, dict) or set(item) != {"fieldName", "value", "operator"}
                or not isinstance(item["fieldName"], str)
                or item["fieldName"] not in {"contentState", SALES_PLAY_FILTER}
                or item["fieldName"] in values or item["operator"] != "eq"
                or not isinstance(item["value"], str) or not item["value"].strip()):
            raise ValueError("Require the documented equality filters and one exact Sales Play ID")
        values[item["fieldName"]] = item["value"]
    if values.get("contentState") != "PUBLISHED" or SALES_PLAY_FILTER not in values:
        raise ValueError("Require published content for one exact Sales Play ID")
    return body, headers


def select_knowledge_management_scope(props: dict[str, str]) -> dict[str, str]:
    """Return OAuth properties narrowed to the one Knowledge Management scope."""
    regular_scope = props.get("scope", "")
    if not regular_scope.strip():
        raise ValueError("Missing required OAuth scope property: scope")
    matches = [value for value in regular_scope.split() if "knowledge-management" in value]
    if len(matches) != 1:
        raise ValueError(
            "Regular OAuth scope must include exactly one knowledge-management scope token"
        )
    scoped_props = dict(props)
    scoped_props["scope"] = matches[0]
    return scoped_props


def run_knowledge_client() -> int:
    parser = build_parser(
        description=(
            "Search published Sales Play content with the Knowledge Management "
            "token selected from scope. Only the exact "
            "Content Intelligence POST, inline --body and stdout are supported; "
            "file input/output and query overrides are rejected."
        ),
        default_token_cache=DEFAULT_TOKEN_CACHE,
    )
    args = parser.parse_args()
    json_body, headers = validate_content_search(args)

    props = read_properties(Path(args.properties))
    require_props(props, ["environment", "restBaseUrl", "scope"])
    auth_props = select_knowledge_management_scope(props)

    url = build_url(auth_props, CONTENT_INTELLIGENCE_PATH, {})
    target = urlsplit(url)
    if target.path != CONTENT_INTELLIGENCE_PATH or target.query or target.fragment:
        raise ValueError("Configured REST base URL must preserve the exact Content Intelligence path")
    access_token = get_token(auth_props, args)

    try:
        content, response_headers, status = request_bytes(
            auth_props,
            url,
            method="POST",
            access_token=access_token,
            headers=headers,
            json_body=json_body,
            timeout=args.timeout,
        )
    except FusionHttpError as exc:
        if exc.status_code not in {401, 403}:
            raise
        print("Cached access token was rejected by Fusion. Running login flow again.", file=sys.stderr)
        access_token = get_token(auth_props, args, force_login=True)
        content, response_headers, status = request_bytes(
            auth_props,
            url,
            method="POST",
            access_token=access_token,
            headers=headers,
            json_body=json_body,
            timeout=args.timeout,
        )

    write_or_print(content, response_headers, args)
    return 0


def main() -> int:
    return run_knowledge_client()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FusionHttpError as exc:
        print(f"Content Intelligence failed (HTTP {exc.status_code}); response body suppressed", file=sys.stderr)
        raise SystemExit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
