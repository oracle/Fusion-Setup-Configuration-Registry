#!/usr/bin/env python3
"""Fetch declared metadata and resolve Performance Template related fixtures."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from runpy import run_path
from typing import Any, Callable, Sequence
from urllib.parse import urlparse


TASK_ROOT = Path(__file__).resolve().parents[1]
FSCR_ROOT = Path(__file__).resolve().parents[6]
CONTRACT_PATH = TASK_ROOT / "ora-resource" / "related_fixture_routes.json"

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


class RouteError(ValueError):
    """The request is outside the declared related-fixture contract."""


def stable_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def digest(value: Any) -> str:
    return hashlib.sha256(stable_bytes(value)).hexdigest()


def read_object(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RouteError(f"{label} is unavailable or invalid JSON: {path}") from error
    if not isinstance(value, dict):
        raise RouteError(f"{label} must be a JSON object")
    return value


def required_string(value: dict[str, Any], key: str) -> str:
    result = value.get(key)
    if not isinstance(result, str) or not result.strip():
        raise RouteError(f"Request specification requires nonblank {key}")
    return result.strip()


def validate_environment(environment: str) -> str:
    parsed = urlparse(environment)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path not in {"", "/"}:
        raise RouteError("environment must be an HTTPS Fusion origin without a resource path")
    return environment.rstrip("/")


def contract() -> dict[str, Any]:
    return read_object(CONTRACT_PATH, "related-fixture route contract")


def metadata_binding(spec: dict[str, Any]) -> dict[str, Any]:
    routes = contract()["metadata_routes"]
    route_name = required_string(spec, "route")
    route = routes.get(route_name)
    if not isinstance(route, dict):
        raise RouteError(f"Metadata route is not declared: {route_name}")
    binding = {
        "environment": validate_environment(required_string(spec, "environment")),
        "method": "GET",
        "relative_path": route["path"],
        "query": {},
        "headers": contract()["required_headers"],
        "classification": "read_only_metadata",
        "route": route_name,
        "resource": route["resource"],
        "source": route["source"],
    }
    binding["binding_sha256"] = digest(binding)
    return binding


def _render_finder(route: dict[str, Any], arguments: dict[str, Any]) -> str | None:
    required = route.get("required_finder_arguments", [])
    if not required:
        if arguments:
            raise RouteError("This lookup route does not accept finder arguments")
        return None
    if set(arguments) != set(required):
        raise RouteError("Finder arguments must be exactly: " + ", ".join(required))
    allowed = route.get("allowed_finder_values", {})
    finder = route["finder"]
    for key in required:
        value = arguments[key]
        if not isinstance(value, str) or not value.strip() or any(ch in value for ch in ";,{}"):
            raise RouteError(f"Invalid finder argument {key}")
        if key in allowed and value not in allowed[key]:
            raise RouteError(f"Finder argument {key} is outside its declared allowlist")
        finder = finder.replace("{" + key + "}", value)
    return finder


def selection_context(route: dict[str, Any], spec: dict[str, Any]) -> dict[str, str] | None:
    """Validate UI selection inputs before any lookup request is dispatched."""
    policy = route.get("date_selection")
    keys = ("template_date_from", "template_date_to", "current_section_id", "current_rating_model_ids")
    supplied = {key: spec[key] for key in keys if spec.get(key) not in (None, "")}
    if policy is None:
        if supplied:
            raise RouteError("This route does not accept template selection dates or current_section_id")
        return None
    if spec.get("as_of") is not None:
        raise RouteError("UI selection routes do not accept as_of; use template_date_from/template_date_to for range-filtered routes")
    mode = policy.get("mode")
    if mode == "unfiltered":
        if supplied:
            raise RouteError("This UI selection route has no template date or current-section filter")
        return {}
    if mode not in {"template_range", "optional_template_range"}:
        raise RouteError("Unsupported date-selection policy")
    result = {}
    for key in keys[:2]:
        value = supplied.get(key)
        if value is None:
            if mode == "template_range":
                raise RouteError(f"This route requires {key} from the selected template")
            continue
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise RouteError(f"{key} must use YYYY-MM-DD")
        try:
            date.fromisoformat(value)
        except ValueError as error:
            raise RouteError(f"{key} must be a valid YYYY-MM-DD date") from error
        result[key] = value
    if len(result) == 2 and result[keys[0]] > result[keys[1]]:
        raise RouteError("Template end date must be on or after its start date")
    if "current_section_id" in supplied:
        value = supplied["current_section_id"]
        if (policy.get("current_item_field") != "SectionId" or not isinstance(value, str)
                or not re.fullmatch(r"[0-9]+", value) or int(value) <= 0):
            raise RouteError("current_section_id is only allowed for section editing and must be a positive numeric ID")
        result["current_section_id"] = value
    if "current_rating_model_ids" in supplied:
        values = supplied["current_rating_model_ids"]
        if (policy.get("current_item_field") != "RatingModelId" or not isinstance(values, list)
                or not values or any(not isinstance(value, str) or not re.fullmatch(r"[0-9]+", value)
                                     or int(value) <= 0 for value in values)):
            raise RouteError("current_rating_model_ids requires positive numeric IDs from the current template")
        result["current_rating_model_ids"] = ",".join(sorted(set(values)))
    if route.get("match_template_sync") and "template_enable_sync" in spec:
        result["template_enable_sync"] = _sync_flag(spec["template_enable_sync"])
    return result


def _sync_flag(value: Any) -> str:
    if value is True or value == "Y":
        return "Y"
    if value is False or value == "N":
        return "N"
    raise RouteError("Synchronization requires a verified boolean or Y/N value")


def apply_selection_query(route: dict[str, Any], selection: dict[str, str] | None, query: dict[str, Any]) -> None:
    if selection is None or route["date_selection"]["mode"] == "unfiltered":
        return
    policy = route["date_selection"]
    clauses = []
    for key, field, operator in (
        ("template_date_from", policy["start"], "<="),
        ("template_date_to", policy["end"], ">="),
    ):
        if key in selection:
            clause = f"{field} {operator} '{selection[key]}'"
            if key == "template_date_to" and policy.get("nullable_end"):
                clause = f"({clause} or {field} is null)"
            clauses.append(clause)
    predicate = " and ".join(clauses)
    if "current_section_id" in selection:
        predicate = f"({predicate}) or {policy['current_item_field']}={selection['current_section_id']}"
    if "current_rating_model_ids" in selection:
        predicate = f"(RatingModelId in ({selection['current_rating_model_ids']}) or ({predicate}))"
    if predicate:
        query["q"] = " and ".join(filter(None, [query.get("q"), predicate]))


def lookup_binding(spec: dict[str, Any], *, offset: int = 0) -> tuple[dict[str, Any], dict[str, Any]]:
    config = contract()
    route_name = required_string(spec, "route")
    route = config["lookup_routes"].get(route_name)
    if not isinstance(route, dict):
        raise RouteError(f"Lookup route is not declared: {route_name}")
    match_field = required_string(spec, "match_field")
    if match_field not in route["match_fields"]:
        raise RouteError(f"Match field is not allowed for {route_name}: {match_field}")
    match_value = required_string(spec, "match_value")
    selection = selection_context(route, spec)
    query = dict(route.get("fixed_query", {}))
    apply_selection_query(route, selection, query)
    query.update({"onlyData": "true", "limit": "499", "offset": str(offset)})
    if route.get("omit_fields") is not True:
        query["fields"] = ",".join(route["fields"])
    filters = spec.get("filters", {})
    if not isinstance(filters, dict):
        raise RouteError("filters must be an object")
    required_filters = route.get("required_filters", [])
    if set(filters) != set(required_filters):
        if filters or required_filters:
            raise RouteError("Filters must be exactly: " + ", ".join(required_filters))
    rendered_filters = []
    for key in required_filters:
        value = filters[key]
        if not isinstance(value, str) or not value.isdigit():
            raise RouteError(f"Filter {key} must be a numeric identifier string")
        rendered_filters.append(route["filter_templates"][key].replace("{value}", value))
    if rendered_filters:
        query["q"] = " and ".join(filter(None, [query.get("q"), *rendered_filters]))
    finder_arguments = spec.get("finder_arguments", {})
    if not isinstance(finder_arguments, dict):
        raise RouteError("finder_arguments must be an object")
    finder = _render_finder(route, finder_arguments)
    goal_types = route.get("goal_exclusion_by_section_type")
    if goal_types:
        kind = spec.get("section_type")
        if kind == "GOALS":
            kind = "GOAL"
        if kind not in goal_types:
            raise RouteError("Goal content lookup requires section_type GOAL or ORA_DEVGOAL")
        if finder_arguments["ItemText9"] != goal_types[kind]:
            raise RouteError("ItemText9 is an exclusion: GOAL requires DEVELOPMENT; ORA_DEVGOAL requires PERFORMANCE")
    if finder:
        query["finder"] = finder
    path = route["path"]
    path_arguments = spec.get("path_arguments", {})
    required_paths = route.get("path_arguments", [])
    if not isinstance(path_arguments, dict) or set(path_arguments) != set(required_paths):
        raise RouteError("Path arguments must be exactly: " + ", ".join(required_paths))
    for key, value in path_arguments.items():
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]+", value) or int(value) <= 0:
            raise RouteError(f"Path argument {key} must be a positive numeric identifier")
        path = path.replace("{" + key + "}", value)
    binding = {
        "environment": validate_environment(required_string(spec, "environment")),
        "method": "GET",
        "relative_path": path,
        "query": query,
        "headers": config["required_headers"],
        "classification": "read_only_lov",
        "route": route_name,
        "source": route["source"],
    }
    binding["binding_sha256"] = digest(binding)
    request = {
        "match_field": match_field,
        "match_value": match_value,
        "as_of": spec.get("as_of"),
        "selection": selection,
        "identity_field": route["identity_field"],
        "filters": filters,
    }
    return binding, request


def _resource_from_metadata(metadata: dict[str, Any], name: str) -> dict[str, Any]:
    resources = metadata.get("Resources")
    resource = resources.get(name) if isinstance(resources, dict) else None
    if not isinstance(resource, dict):
        raise RouteError(f"Metadata does not contain Resources.{name}")
    return resource


def _declared_item_get(resource: dict[str, Any]) -> None:
    item = resource.get("item")
    actions = item.get("actions") if isinstance(item, dict) else None
    matches = [
        action for action in actions or []
        if action.get("name") == "get" and action.get("method") == "GET"
    ]
    if len(matches) != 1:
        raise RouteError("Fresh metadata does not declare exactly one GET item action")


def _declared_collection_get(resource: dict[str, Any]) -> None:
    collection = resource.get("collection")
    actions = collection.get("actions") if isinstance(collection, dict) else None
    matches = [
        action for action in actions or []
        if action.get("name") == "get" and action.get("method") == "GET"
    ]
    if len(matches) != 1:
        raise RouteError("Fresh metadata does not declare exactly one GET collection action")


def setup_preview(spec: dict[str, Any]) -> dict[str, Any]:
    raise RouteError(
        "Performance Template REST writes are disabled, including related setup resources. "
        "Delegate prerequisite creation to the owning task's declared workflow."
    )


def setup_read_binding(spec: dict[str, Any]) -> dict[str, Any]:
    config = contract()
    route_name = required_string(spec, "route")
    route = config["setup_routes"].get(route_name)
    if not isinstance(route, dict):
        raise RouteError(f"Setup route is not declared: {route_name}")
    identity = required_string(spec, "identity")
    if not identity.isdigit():
        raise RouteError("Setup item read requires a numeric identity string")
    metadata_record = read_object(
        Path(required_string(spec, "metadata_path")), "fresh metadata record"
    )
    if (
        metadata_record.get("classification") != "read_only_metadata"
        or metadata_record.get("route") != route["metadata_route"]
    ):
        raise RouteError("Setup metadata record does not match the route's declared metadata provider")
    metadata = metadata_record.get("metadata")
    if not isinstance(metadata, dict) or metadata_record.get("response_sha256") != digest(metadata):
        raise RouteError("Setup metadata record is missing or its response digest changed")
    resource = _resource_from_metadata(metadata, route["resource"])
    _declared_item_get(resource)
    binding = {
        "environment": validate_environment(required_string(spec, "environment")),
        "method": "GET",
        "relative_path": route["path"] + "/" + identity,
        "query": {},
        "headers": config["required_headers"],
        "classification": "read_only_setup_item",
        "route": route_name,
        "identity": identity,
        "identity_field": route["identity_field"],
        "provider_skill": route["provider_skill"],
        "metadata_response_sha256": metadata_record["response_sha256"],
        "contract_sha256": hashlib.sha256(CONTRACT_PATH.read_bytes()).hexdigest(),
    }
    binding["binding_sha256"] = digest(binding)
    return binding


def setup_probe_binding(spec: dict[str, Any], *, offset: int = 0) -> tuple[dict[str, Any], str, str]:
    config = contract()
    route_name = required_string(spec, "route")
    route = config["setup_routes"].get(route_name)
    if not isinstance(route, dict):
        raise RouteError(f"Setup route is not declared: {route_name}")
    guard = route.get("duplicate_guard")
    if not isinstance(guard, dict):
        raise RouteError("Setup route does not declare a duplicate guard")
    match_field = required_string(spec, "match_field")
    if match_field != guard.get("match_field"):
        raise RouteError("Setup duplicate guard match field is not declared")
    match_value = required_string(spec, "match_value")
    metadata_record = read_object(
        Path(required_string(spec, "metadata_path")), "fresh metadata record"
    )
    if (
        metadata_record.get("classification") != "read_only_metadata"
        or metadata_record.get("route") != route["metadata_route"]
    ):
        raise RouteError("Setup metadata record does not match the route's declared metadata provider")
    metadata = metadata_record.get("metadata")
    if not isinstance(metadata, dict) or metadata_record.get("response_sha256") != digest(metadata):
        raise RouteError("Setup metadata record is missing or its response digest changed")
    resource = _resource_from_metadata(metadata, route["resource"])
    _declared_collection_get(resource)
    attribute_names = {
        item.get("name") for item in resource.get("attributes", []) if isinstance(item, dict)
    }
    fields = guard.get("fields")
    if not isinstance(fields, list) or not fields or any(field not in attribute_names for field in fields):
        raise RouteError("Setup duplicate guard fields do not match fresh metadata")
    binding = {
        "environment": validate_environment(required_string(spec, "environment")),
        "method": "GET",
        "relative_path": route["path"],
        "query": {
            "fields": ",".join(fields),
            "onlyData": "true",
            "limit": "499",
            "offset": str(offset),
        },
        "headers": config["required_headers"],
        "classification": "read_only_setup_duplicate_guard",
        "route": route_name,
        "provider_skill": route["provider_skill"],
        "metadata_response_sha256": metadata_record["response_sha256"],
        "contract_sha256": hashlib.sha256(CONTRACT_PATH.read_bytes()).hexdigest(),
    }
    binding["binding_sha256"] = digest(binding)
    return binding, match_field, match_value


def probe_setup_duplicates(
    spec: dict[str, Any], fetch_page: Callable[[dict[str, Any]], dict[str, Any]]
) -> dict[str, Any]:
    offset = 0
    matches: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    while True:
        binding, match_field, match_value = setup_probe_binding(spec, offset=offset)
        body = fetch_page(binding)
        items = body.get("items")
        if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
            raise RouteError("Setup duplicate guard response does not contain an items array")
        matches.extend(item for item in items if str(item.get(match_field, "")) == match_value)
        pages.append({
            "binding_sha256": binding["binding_sha256"],
            "offset": offset,
            "count": len(items),
            "response_sha256": digest(body),
        })
        if not body.get("hasMore"):
            break
        next_offset = body.get("offset", offset) + body.get("limit", len(items))
        if not isinstance(next_offset, int) or next_offset <= offset:
            raise RouteError("Setup duplicate guard pagination did not advance")
        offset = next_offset
    return {
        "status": "resolved",
        "classification": "read_only_setup_duplicate_guard",
        "route": spec["route"],
        "match_field": match_field,
        "match_value": match_value,
        "match_count": len(matches),
        "matches": matches,
        "pages": pages,
    }


def sanitize_provider_error(body: str) -> dict[str, Any] | str:
    """Keep bounded Oracle diagnostics without persisting URLs or credentials."""
    allowed = {"title", "detail", "errorCode", "o:errorCode", "message", "severity"}
    try:
        parsed = json.loads(body)
    except (TypeError, json.JSONDecodeError):
        return body[:1000]
    if not isinstance(parsed, dict):
        return "Provider returned a non-object error response"
    result: dict[str, Any] = {}
    def collect(value: Any) -> None:
        if isinstance(value, dict):
            for key, nested in value.items():
                if key in allowed and isinstance(nested, (str, int, float, bool)):
                    result.setdefault(key, nested[:1000] if isinstance(nested, str) else nested)
                elif isinstance(nested, (dict, list)):
                    collect(nested)
        elif isinstance(value, list):
            for nested in value[:20]:
                collect(nested)
    collect(parsed)
    return result or "Provider returned an error without a safe diagnostic field"


def _parse_date(value: Any, field: str) -> date | None:
    if value in {None, ""}:
        return None
    if not isinstance(value, str):
        raise RouteError(f"Returned {field} is not an ISO date string")
    try:
        return date.fromisoformat(value[:10])
    except ValueError as error:
        raise RouteError(f"Returned {field} is not an ISO date string") from error


def validate_candidate(
    route: dict[str, Any], item: dict[str, Any], as_of: str | None = None,
    selection: dict[str, str] | None = None,
) -> None:
    if route.get("match_template_sync") and item.get("SectionType") in {"GOAL", "GOALS", "ORA_DEVGOAL"}:
        if not selection or "template_enable_sync" not in selection:
            raise RouteError("Goal section selection requires verified template_enable_sync")
        if _sync_flag(item.get("EnableSyncFlag")) != selection["template_enable_sync"]:
            raise RouteError("Goal section synchronization does not match the template")
    status = route.get("status")
    if status and item.get(status["field"]) not in status["allowed"]:
        raise RouteError("Exact lookup match is not active")
    for key, value in route.get("required_values", {}).items():
        actual = item.get(key)
        if isinstance(value, str):
            actual = str(actual) if actual is not None else actual
        if actual != value:
            raise RouteError(f"Exact lookup match has ineligible {key}")
    policy = route.get("date_selection")
    if policy:
        if selection is None:
            raise RouteError("UI selection requires validated template selection context")
        if policy["mode"] == "unfiltered":
            return
        current_id = selection.get("current_section_id")
        if current_id is not None and str(item.get(policy["current_item_field"])) == current_id:
            return
        if str(item.get("RatingModelId")) in selection.get("current_rating_model_ids", "").split(","):
            return
        for key, field, is_start in (
            ("template_date_from", policy["start"], True),
            ("template_date_to", policy["end"], False),
        ):
            if key not in selection:
                continue
            bound = date.fromisoformat(selection[key])
            actual = _parse_date(item.get(field), field)
            if not is_start and actual is None and policy.get("nullable_end"):
                continue
            if actual is None or (actual > bound if is_start else actual < bound):
                raise RouteError("Exact lookup match does not cover the supplied template date range")
        return
    effectivity = route.get("effectivity")
    if effectivity:
        if not as_of:
            raise RouteError("This route requires as_of for a fresh effectivity check")
        try:
            day = date.fromisoformat(as_of)
        except ValueError as error:
            raise RouteError("as_of must use YYYY-MM-DD") from error
        start = _parse_date(item.get(effectivity["start"]), effectivity["start"])
        end = _parse_date(item.get(effectivity["end"]), effectivity["end"])
        if start and start > day or end and end < day:
            raise RouteError("Exact lookup match is not effective on as_of")


def validate_lookup_context(route: dict[str, Any], item: dict[str, Any], request: dict[str, Any]) -> None:
    if route.get("match_template_sync"):
        if not item.get("SectionType"):
            raise RouteError("Read the section type before validating section eligibility")
        if item["SectionType"] in {"GOAL", "GOALS", "ORA_DEVGOAL"}:
            _sync_flag(item.get("EnableSyncFlag"))
            if "template_enable_sync" not in (request.get("selection") or {}):
                raise RouteError("Goal section selection requires verified template_enable_sync")
    for field in route.get("validate_filter_fields", []):
        if str(item.get(field, "")) != request["filters"][field]:
            raise RouteError(f"Lookup match belongs to a different {field}")
    for field in route.get("complete_child_collections", []):
        child = item.get(field)
        if (not isinstance(child, dict) or not isinstance(child.get("items"), list)
                or child.get("hasMore") is not False):
            raise RouteError(f"Lookup requires a complete {field} child collection")


def list_pages(spec: dict[str, Any], fetch: Callable[[dict[str, Any]], dict[str, Any]]) -> dict[str, Any]:
    route_name = required_string(spec, "route")
    route = contract()["lookup_routes"].get(route_name)
    if not isinstance(route, dict) or route.get("allow_declared_list") is not True:
        raise RouteError("Declared list is not allowed for this lookup route")
    probe = dict(spec)
    probe.setdefault("match_field", route["identity_field"])
    probe.setdefault("match_value", "LIST_ONLY")
    items: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    excluded_ineligible_count = 0
    offset = 0
    while True:
        binding, request = lookup_binding(probe, offset=offset)
        body = fetch(binding)
        page_items = body.get("items", [])
        if not isinstance(page_items, list):
            raise RouteError("Lookup response items must be an array")
        for item in page_items:
            if not isinstance(item, dict):
                raise RouteError("Lookup response item must be an object")
            validate_lookup_context(route, item, request)
            try:
                validate_candidate(route, item, request["as_of"], request["selection"])
            except RouteError:
                excluded_ineligible_count += 1
                continue
            items.append(item)
        pages.append({"binding_sha256": binding["binding_sha256"], "offset": offset, "count": len(page_items), "response_sha256": digest(body)})
        if not body.get("hasMore"):
            break
        next_offset = body.get("offset", offset) + body.get("limit", len(page_items))
        if not isinstance(next_offset, int) or next_offset <= offset:
            raise RouteError("Lookup pagination did not advance")
        offset = next_offset
    return {
        "status": "listed",
        "classification": "read_only_lov",
        "route": route_name,
        "item_count": len(items),
        "identity_field": route["identity_field"],
        "items": items,
        "excluded_ineligible_count": excluded_ineligible_count,
        "selection": request["selection"],
        "pages": pages,
    }


def resolve_pages(
    spec: dict[str, Any], fetch_page: Callable[[dict[str, Any]], dict[str, Any]]
) -> dict[str, Any]:
    route = contract()["lookup_routes"][required_string(spec, "route")]
    offset = 0
    matches: list[dict[str, Any]] = []
    page_audits: list[dict[str, Any]] = []
    while True:
        binding, request = lookup_binding(spec, offset=offset)
        body = fetch_page(binding)
        items = body.get("items")
        if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
            raise RouteError("Lookup response does not contain an items array")
        matches.extend(item for item in items if str(item.get(request["match_field"], "")) == request["match_value"])
        page_audits.append({"binding_sha256": binding["binding_sha256"], "offset": offset, "count": len(items), "response_sha256": digest(body)})
        if not body.get("hasMore"):
            break
        next_offset = body.get("offset", offset) + body.get("limit", len(items))
        if not isinstance(next_offset, int) or next_offset <= offset:
            raise RouteError("Lookup pagination did not advance")
        offset = next_offset
    if len(matches) != 1:
        raise RouteError(f"Lookup returned {len(matches)} exact matches; exactly one is required")
    candidate = matches[0]
    validate_candidate(route, candidate, request["as_of"], request["selection"])
    validate_lookup_context(route, candidate, request)
    identity = candidate.get(request["identity_field"])
    if identity in {None, ""}:
        raise RouteError("Exact lookup match is missing its declared identity")
    return {
        "status": "resolved",
        "classification": "read_only_lov",
        "route": spec["route"],
        "identity_field": request["identity_field"],
        "identity": str(identity),
        "match_field": request["match_field"],
        "match_value": request["match_value"],
        "as_of": request["as_of"],
        "selection": request["selection"],
        "record": candidate,
        "pages": page_audits,
    }


def execute_get_response(
    binding: dict[str, Any], properties: Path, token_cache: Path
) -> tuple[dict[str, Any], dict[str, str], int]:
    props = read_properties(properties)
    require_props(props, ["environment", "restBaseUrl", "scope"])
    if props["restBaseUrl"].rstrip("/") != binding["environment"]:
        raise RouteError("Configured restBaseUrl does not match the request environment")
    token = get_access_token(props, token_cache=str(token_cache), open_browser=False)
    url = build_url(props, binding["relative_path"], binding["query"])
    content, headers, status = request_bytes(
        props, url, method="GET", access_token=token, headers=binding["headers"], json_body=None, timeout=60
    )
    if status != 200:
        raise RouteError(f"Declared read returned HTTP {status}")
    try:
        body = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RouteError("Declared read did not return JSON") from error
    if not isinstance(body, dict):
        raise RouteError("Declared read did not return a JSON object")
    return body, headers, status


def execute_get(binding: dict[str, Any], properties: Path, token_cache: Path) -> dict[str, Any]:
    body, _headers, _status = execute_get_response(binding, properties, token_cache)
    return body


def _header(headers: dict[str, str], name: str) -> str | None:
    expected = name.lower()
    for key, value in headers.items():
        if key.lower() == expected:
            return value
    return None


def run(spec: dict[str, Any], properties: Path, token_cache: Path) -> dict[str, Any]:
    command = required_string(spec, "command")
    if command == "profile_capability":
        # A single no-input, read-only UI action, never a generic POST executor.
        if set(spec) != {"command", "environment"}:
            raise RouteError("profile_capability accepts only command and environment")
        binding = metadata_binding({"route": "check_in_templates_describe", "environment": spec["environment"]})
        metadata = execute_get(binding, properties, token_cache)
        resource = _resource_from_metadata(metadata, "talentCheckInTemplates")
        collection = resource.get("collection", {})
        groups = [resource.get("actions", []), collection.get("actions", []) if isinstance(collection, dict) else None]
        if any(not isinstance(group, list) or any(not isinstance(action, dict) for action in group) for group in groups):
            raise RouteError("Target capability action metadata is malformed")
        matches = [action for group in groups for action in group
                   if action.get("name") == "isProfileV2Enabled" and action.get("method") == "POST"]
        parameters = matches[0].get("parameters", []) if len(matches) == 1 else None
        if (not isinstance(parameters, list)
                or any(not isinstance(p, dict) or p.get("mandatory") for p in parameters)):
            raise RouteError("Target metadata does not declare the no-input isProfileV2Enabled action")
        props = read_properties(properties)
        require_props(props, ["environment", "restBaseUrl", "scope"])
        if props["restBaseUrl"].rstrip("/") != binding["environment"]:
            raise RouteError("Configured restBaseUrl does not match the request environment")
        token = get_access_token(props, token_cache=str(token_cache), open_browser=False)
        path = "/hcmRestApi/resources/11.13.18.05/talentCheckInTemplates/action/isProfileV2Enabled"
        headers = {**contract()["required_headers"], "Content-Type": "application/vnd.oracle.adf.action+json"}
        content, _, status = request_bytes(props, build_url(props, path, {}), method="POST",
                                           access_token=token, headers=headers, json_body={}, timeout=60)
        if status != 200:
            raise RouteError(f"Profile capability read returned HTTP {status}")
        try:
            body = json.loads(content.decode("utf-8"))
        except (ValueError, UnicodeError) as error:
            raise RouteError("Profile capability response is not valid JSON") from error
        if not isinstance(body, dict) or type(body.get("result")) is not bool:
            raise RouteError("Profile capability read must return an explicit boolean result")
        return {"status": "resolved", "classification": "read_only_capability", "environment": binding["environment"],
                "is_profile_v2_enabled": body["result"], "metadata_sha256": digest(metadata),
                "response_sha256": digest(body)}
    if command == "metadata":
        binding = metadata_binding(spec)
        body = execute_get(binding, properties, token_cache)
        resources = body.get("Resources")
        if not isinstance(resources, dict) or binding["resource"] not in resources:
            raise RouteError("Metadata response does not contain the declared resource identity")
        return {
            "status": "resolved",
            "classification": binding["classification"],
            "route": binding["route"],
            "binding": binding,
            "response_sha256": digest(body),
            "metadata": body,
        }
    if command == "resolve":
        return resolve_pages(spec, lambda binding: execute_get(binding, properties, token_cache))
    if command == "list":
        return list_pages(spec, lambda binding: execute_get(binding, properties, token_cache))
    if command == "setup_preview":
        return setup_preview(spec)
    if command == "setup_read":
        binding = setup_read_binding(spec)
        body, headers, status = execute_get_response(binding, properties, token_cache)
        actual_identity = body.get(binding["identity_field"])
        if str(actual_identity) != binding["identity"]:
            raise RouteError("Setup item read returned a different identity")
        return {
            "status": "resolved",
            "classification": binding["classification"],
            "route": binding["route"],
            "binding": binding,
            "http_status": status,
            "etag": _header(headers, "ETag"),
            "response_sha256": digest(body),
            "record": body,
        }
    if command == "setup_probe":
        return probe_setup_duplicates(
            spec, lambda binding: execute_get(binding, properties, token_cache)
        )
    if command == "setup_execute":
        # Reject even previously approved previews before reading credentials or making a request.
        return setup_preview(spec)
    raise RouteError(f"Unsupported command: {command}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--spec", required=True, type=Path)
    result.add_argument("--properties", required=True, type=Path)
    result.add_argument("--token-cache", required=True, type=Path)
    result.add_argument("--output", required=True, type=Path)
    return result


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    result: dict[str, Any]
    exit_code = 0
    try:
        spec = read_object(args.spec, "request specification")
        result = run(spec, args.properties, args.token_cache)
    except FusionHttpError as error:
        result = {
            "status": "http_error",
            "http_status": error.status_code,
            "error": "Declared Fusion request failed",
            "provider_error": sanitize_provider_error(error.body),
            "write_retried": False,
        }
        exit_code = 2
    except (RouteError, OSError, RuntimeError, ValueError) as error:
        result = {"status": "validation_error", "error": str(error), "write_retried": False}
        exit_code = 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": result.get("status", "preview_ready"), "output": str(args.output)}))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
