#!/usr/bin/env python3
"""Check Payables Generic lookup context in saved collection GET response pages.

This module performs no requests and imports no HTTP or authentication client.
Saved responses can resolve a reference context; they do not prove current live
state, a caller's privileges, or permission for a write operation.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import json
from pathlib import Path
from typing import Any


FORMAT = "core-generic-lookup-context-v1"
CONFIGURATION_LEVELS = {"U": "User", "E": "Extensible", "S": "System"}
CONFIGURATION_LEVEL_SOURCE = "payables-generic-lookup-configuration-levels"


def _integer(value: Any) -> bool:
    # bool is a Python int subclass, but is not a JSON integer identity/count.
    return type(value) is int


def _error(code: str, message: str, failure_class: str = "input_validation") -> dict[str, str]:
    # Keep diagnostics fixed: never echo server bodies, headers, links, or paths.
    return {"code": code, "failure_class": failure_class, "message": message}


def _base_result(lookup_type: Any, view_application_id: Any) -> dict[str, Any]:
    return {
        "format": FORMAT,
        "status": "UNRESOLVED",
        "requested_identity": {
            "LookupType": lookup_type if isinstance(lookup_type, str) else None,
            "ViewApplicationId": view_application_id if _integer(view_application_id) else None,
        },
        "finder": None,
        "reference_context": None,
        "evidence": {
            "source": "saved-generic-lookup-get-response-pages",
            "page_count": 0,
            "item_count": 0,
            "paging_complete": False,
            "exact_match_count": 0,
            "live_execution_verified": False,
        },
        "errors": [],
    }


def check_generic_lookup_context(
    response_pages: Sequence[Mapping[str, Any]],
    *,
    lookup_type: str,
    view_application_id: int | None = None,
    discover_identity: bool = False,
) -> dict[str, Any]:
    """Resolve a requested type/view, or discover a unique view for an exact type.

    ``response_pages`` are raw JSON collection bodies saved by the shared REST
    client, supplied in request order. Each must contain ``items``, ``offset``,
    ``count``, ``limit``, and boolean ``hasMore``. No environment or permission
    result is inferred from these bodies. Errors return an unresolved receipt.
    """
    result = _base_result(lookup_type, view_application_id)
    if discover_identity:
        result["format"] = "payables-generic-lookup-identity-v1"
        result["candidates"] = []

    def fail(code: str, message: str, failure_class: str = "input_validation") -> dict[str, Any]:
        result["errors"].append(_error(code, message, failure_class))
        return result

    if (
        not isinstance(lookup_type, str)
        or not lookup_type
        or lookup_type != lookup_type.strip()
        or any(ord(character) < 32 or ord(character) == 127 for character in lookup_type)
    ):
        return fail("INVALID_LOOKUP_TYPE", "An exact non-empty LookupType without surrounding whitespace is required.")
    if discover_identity and view_application_id is not None:
        return fail("DISCOVERY_VIEW_CONFLICT", "Discovery must not replace an explicitly selected ViewApplicationId.")
    if not discover_identity and not _integer(view_application_id):
        return fail("INVALID_VIEW_APPLICATION_ID", "An explicit integer ViewApplicationId is required.")
    if any(delimiter in lookup_type for delimiter in (",", ";")):
        return fail(
            "UNREPRESENTABLE_FINDER_VALUE",
            "LookupType contains a raw finder delimiter; documented escaping is required before a request can be represented.",
        )
    if not discover_identity:
        result["finder"] = (
            f"LookupTypeFinder;LookupType={lookup_type},ViewApplicationId={view_application_id}"
        )
    if not isinstance(response_pages, Sequence) or isinstance(response_pages, (str, bytes)) or not response_pages:
        return fail("MISSING_RESPONSE_PAGES", "At least one ordered saved collection response page is required.")

    expected_offset = 0
    closed = False
    exact_matches: list[Mapping[str, Any]] = []
    for page in response_pages:
        if closed:
            return fail("PAGES_AFTER_CLOSURE", "A response page appears after hasMore closed the collection.")
        if not isinstance(page, Mapping):
            return fail("INVALID_RESPONSE_PAGE", "Each saved response page must be a JSON object.", "fusion_api_error")
        result["evidence"]["page_count"] += 1
        items = page.get("items")
        if not isinstance(items, list):
            return fail("INVALID_ITEMS", "Each collection page must contain an items array.", "fusion_api_error")
        offset, count, limit, has_more = (
            page.get("offset"), page.get("count"), page.get("limit"), page.get("hasMore")
        )
        if not _integer(offset) or offset < 0 or offset != expected_offset:
            return fail("INVALID_PAGE_OFFSET", "Page offsets must begin at zero and advance by the previous item count.", "fusion_api_error")
        if not _integer(count) or count < 0 or count != len(items):
            return fail("INVALID_PAGE_COUNT", "Each page count must be a non-negative integer equal to its items length.", "fusion_api_error")
        if not _integer(limit) or limit <= 0 or count > limit:
            return fail("INVALID_PAGE_LIMIT", "Each page limit must be a positive integer at least as large as its count.", "fusion_api_error")
        if type(has_more) is not bool:
            return fail("INVALID_HAS_MORE", "Each page hasMore must be an explicit JSON boolean.", "fusion_api_error")
        if count == 0 and has_more:
            return fail("NONADVANCING_PAGE", "A zero-count page cannot report hasMore=true.", "fusion_api_error")
        result["evidence"]["item_count"] += count
        for item in items:
            if (
                not isinstance(item, Mapping)
                or not isinstance(item.get("LookupType"), str)
                or not item["LookupType"]
                or not _integer(item.get("ViewApplicationId"))
            ):
                return fail("INVALID_ITEM_IDENTITY", "Every collection item must expose a string LookupType and integer ViewApplicationId.", "fusion_api_error")
            if item["LookupType"] == lookup_type and (discover_identity or item["ViewApplicationId"] == view_application_id):
                exact_matches.append(item)
        expected_offset += count
        closed = not has_more

    result["evidence"]["exact_match_count"] = len(exact_matches)
    if not closed:
        return fail("INCOMPLETE_PAGING", "The final saved page still reports hasMore=true; collection paging is incomplete.")
    result["evidence"]["paging_complete"] = True
    if discover_identity:
        if result["evidence"]["item_count"] != len(exact_matches):
            return fail("UNEXPECTED_COLLECTION_SCOPE", "Discovery returned other lookup types; resolve the request scope.", "fusion_api_error")
        seen = set()
        candidates = []
        for item in exact_matches:
            view = item["ViewApplicationId"]
            if view in seen:
                return fail("DUPLICATE_IDENTITY", "Repeated type/view identity requires refreshed environment or sandbox context, not automatic selection.", "fusion_api_error")
            seen.add(view)
            app_id, app_name = item.get("ApplicationId"), item.get("ApplicationShortName")
            if not _integer(app_id) or not isinstance(app_name, str) or not app_name.strip():
                return fail("MISSING_APPLICATION_CONTEXT", "Discovery must retain authoritative ApplicationId and ApplicationShortName separately from ViewApplicationId.", "fusion_api_error")
            candidates.append({"LookupType": lookup_type, "ViewApplicationId": view,
                               "ApplicationId": app_id, "ApplicationShortName": app_name})
        result["candidates"] = sorted(candidates, key=lambda candidate: candidate["ViewApplicationId"])
        if len(candidates) > 1:
            result["status"] = "AMBIGUOUS"
            return fail("AMBIGUOUS_LOOKUP_IDENTITY", "Ask the user to choose among the returned identities; do not select the first or assume AP view 200.")
        if not candidates:
            return fail("NO_EXACT_MATCH", "No exact lookup type was found in the completely paged discovery response.")
        view_application_id = candidates[0]["ViewApplicationId"]
    if not exact_matches:
        return fail("NO_EXACT_MATCH", "No parent matches the exact requested LookupType and ViewApplicationId.")
    if len(exact_matches) != 1:
        return fail("AMBIGUOUS_EXACT_MATCH", "More than one parent matches the exact requested LookupType and ViewApplicationId.")
    if result["evidence"]["item_count"] != 1:
        return fail(
            "UNEXPECTED_COLLECTION_SCOPE",
            "The exact finder response also contains other parent identities; resolve the request scope before using this context.",
            "fusion_api_error",
        )
    level = exact_matches[0].get("CustomizationLevel")
    if not isinstance(level, str) or level not in CONFIGURATION_LEVELS:
        return fail("UNRESOLVED_CONFIGURATION_LEVEL", "The exact parent must expose a known CustomizationLevel U, E, or S.")

    result["status"] = "RESOLVED"
    result["reference_context"] = {
        "LookupType": lookup_type,
        "ViewApplicationId": view_application_id,
        "CustomizationLevel": level,
        "configuration_level": CONFIGURATION_LEVELS[level],
    }
    if discover_identity:
        result["reference_context"].update(result["candidates"][0])
    result["evidence"]["configuration_level_source"] = {
        "rule": CONFIGURATION_LEVEL_SOURCE,
        "levels": dict(CONFIGURATION_LEVELS),
    }
    return result


def check_generic_lookup_absence(response_pages, *, lookup_type, view_application_id):
    """Check a create-only target using the same strict saved-page validation.

    An empty authorized exact query is necessary, not proof of write privilege
    or global absence. The workflow retains request provenance and freshness.
    """
    result = check_generic_lookup_context(
        response_pages, lookup_type=lookup_type, view_application_id=view_application_id)
    result["format"] = "payables-generic-lookup-absence-v1"
    if (result["evidence"]["paging_complete"]
            and result["evidence"]["item_count"] == 0
            and [error["code"] for error in result["errors"]] == ["NO_EXACT_MATCH"]):
        result["status"] = "ABSENT"
        result["errors"] = []
    elif result["status"] == "RESOLVED":
        result["status"] = "UNRESOLVED"
        result["errors"] = [_error("TYPE_ALREADY_EXISTS", "The selected type/view already exists; create must not become an update.")]
    return result


def _cli_integer(value: str) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("An explicit integer is required.") from exc


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result


def _invalid_json_constant(_value: str) -> None:
    raise ValueError("Non-JSON numeric constant.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lookup-type", required=True, help="Exact caller-selected LookupType.")
    identity = parser.add_mutually_exclusive_group(required=True)
    identity.add_argument("--view-application-id", type=_cli_integer)
    identity.add_argument("--discover-identity", action="store_true",
                          help="Resolve the unique view from exact-type, all-view discovery pages; never guesses an ID.")
    parser.add_argument(
        "--response-page", required=True, action="append", type=Path,
        help="Saved raw collection GET JSON response, repeated in page order.",
    )
    parser.add_argument("--output", type=Path, help="Create a context JSON receipt; existing files are not overwritten.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    pages: list[Any] = []
    load_error = None
    for path in args.response_page:
        try:
            pages.append(json.loads(
                path.read_text(encoding="utf-8"),
                object_pairs_hook=_unique_json_object,
                parse_constant=_invalid_json_constant,
            ))
        except OSError:
            load_error = _error(
                "RESPONSE_PAGE_READ_FAILED", "A response page could not be read.",
                "artifact_persistence",
            )
            break
        except (UnicodeError, ValueError, RecursionError):
            load_error = _error(
                "RESPONSE_PAGE_READ_FAILED", "A response page must contain valid, unambiguous JSON.",
                "input_validation",
            )
            break
    result = check_generic_lookup_context(
        pages, lookup_type=args.lookup_type, view_application_id=args.view_application_id,
        discover_identity=args.discover_identity,
    )
    if load_error:
        result["status"] = "UNRESOLVED"
        result["reference_context"] = None
        result["evidence"]["paging_complete"] = False
        result["errors"] = [load_error]
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        try:
            # Exclusive creation protects saved input files and existing receipts.
            with args.output.open("x", encoding="utf-8") as output:
                output.write(rendered)
        except OSError:
            result["status"] = "UNRESOLVED"
            result["reference_context"] = None
            result["errors"].append(_error("OUTPUT_WRITE_FAILED", "The context output could not be created; use a new writable destination.", "artifact_persistence"))
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
    else:
        print(rendered, end="")
    return 0 if result["status"] == "RESOLVED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
