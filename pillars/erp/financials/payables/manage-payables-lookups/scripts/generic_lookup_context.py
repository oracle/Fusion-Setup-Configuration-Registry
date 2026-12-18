#!/usr/bin/env python3
"""Check Payables Generic lookup context in saved collection GET response pages.

This module performs no requests and imports no HTTP or authentication client.
Saved responses can resolve a reference context; they do not prove current live
state, a caller's privileges, or permission for a write operation.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import importlib.util
import json
from pathlib import Path
from typing import Any


FORMAT = "core-generic-lookup-context-v1"
CONFIGURATION_LEVELS = {"U": "User", "E": "Extensible", "S": "System"}
CONFIGURATION_LEVEL_SOURCE = "payables-generic-lookup-configuration-levels"


def write_receipt(project_id, output, rendered):
    """Use the common Payables project artifact guard for local lookup receipts."""
    helper = Path(__file__).resolve().parents[2] / "scripts" / "loader_output_paths.py"
    if helper.resolve(strict=True) != helper:
        raise ValueError("The Payables artifact guard must retain its local source path.")
    spec = importlib.util.spec_from_file_location("payables_lookup_receipt_paths", helper)
    if spec is None or spec.loader is None:
        raise ValueError("The Payables artifact guard is unavailable.")
    paths = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(paths)
    paths.write_project_receipt(project_id, output, rendered)


def _integer(value: Any) -> bool:
    # bool is a Python int subclass, but is not a JSON integer identity/count.
    return type(value) is int


def _response_application_id(value: Any) -> int | None:
    """Normalize a Fusion response ID to an integer within the text format's precision."""
    if _integer(value):
        return value
    if isinstance(value, str) and len(value) <= 18 and value.isascii() and value.isdecimal():
        return int(value)
    return None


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
        return fail("INVALID_LOOKUP_TYPE", "Enter the exact lookup type name without spaces before or after it.")
    if discover_identity and view_application_id is not None:
        return fail("DISCOVERY_VIEW_CONFLICT", (
            "Search within the view you selected. Searching across views would change the scope of your "
            "request."
        ))
    if not discover_identity and not _integer(view_application_id):
        return fail("INVALID_VIEW_APPLICATION_ID", "Enter the numeric ID of the lookup view.")
    if any(delimiter in lookup_type for delimiter in (",", ";")):
        return fail(
            "UNREPRESENTABLE_FINDER_VALUE",
            (
                "The lookup type name contains a comma or semicolon that I couldn't use directly in the "
                "search. I couldn't verify this lookup type."
            ),
        )
    if not discover_identity:
        result["finder"] = (
            f"LookupTypeFinder;LookupType={lookup_type},ViewApplicationId={view_application_id}"
        )
    if not isinstance(response_pages, Sequence) or isinstance(response_pages, (str, bytes)) or not response_pages:
        return fail("MISSING_RESPONSE_PAGES", "I don't have the lookup search results needed to verify this type. Run the search again.")

    expected_offset = 0
    closed = False
    exact_matches: list[Mapping[str, Any]] = []
    for page in response_pages:
        if closed:
            return fail("PAGES_AFTER_CLOSURE", "The saved results include an extra page after the search ended. Run the lookup again.")
        if not isinstance(page, Mapping):
            return fail("INVALID_RESPONSE_PAGE", "I couldn't read a page of the lookup results. Run the lookup again.", "fusion_api_error")
        result["evidence"]["page_count"] += 1
        items = page.get("items")
        if not isinstance(items, list):
            return fail("INVALID_ITEMS", "A page of the lookup response is missing its list of results. Run the lookup again.", "fusion_api_error")
        offset, count, limit, has_more = (
            page.get("offset"), page.get("count"), page.get("limit"), page.get("hasMore")
        )
        if not _integer(offset) or offset < 0 or offset != expected_offset:
            return fail("INVALID_PAGE_OFFSET", (
                "The lookup result pages are missing or out of order. Run the lookup again and retrieve all "
                "pages."
            ), "fusion_api_error")
        if not _integer(count) or count < 0 or count != len(items):
            return fail("INVALID_PAGE_COUNT", (
                "The number of results on a page doesn't match the count Fusion reported. Run the lookup "
                "again."
            ), "fusion_api_error")
        if not _integer(limit) or limit <= 0 or count > limit:
            return fail("INVALID_PAGE_LIMIT", "Fusion returned an invalid page size for this lookup. Run the lookup again.", "fusion_api_error")
        if type(has_more) is not bool:
            return fail("INVALID_HAS_MORE", "Fusion didn't indicate whether there are more lookup results. Run the lookup again.", "fusion_api_error")
        if count == 0 and has_more:
            return fail("NONADVANCING_PAGE", "Fusion returned an empty page but reported more results. Run the lookup again.", "fusion_api_error")
        result["evidence"]["item_count"] += count
        for item in items:
            view = _response_application_id(item.get("ViewApplicationId")) if isinstance(item, Mapping) else None
            if (
                not isinstance(item, Mapping)
                or not isinstance(item.get("LookupType"), str)
                or not item["LookupType"]
                or view is None
            ):
                return fail("INVALID_ITEM_IDENTITY", "A returned lookup type is missing a valid name or view ID. I couldn't verify the result.", "fusion_api_error")
            if item["LookupType"] == lookup_type and (discover_identity or view == view_application_id):
                exact_matches.append(dict(item, ViewApplicationId=view))
        expected_offset += count
        closed = not has_more

    result["evidence"]["exact_match_count"] = len(exact_matches)
    if not closed:
        return fail("INCOMPLETE_PAGING", (
            "The search still has more lookup results. I couldn't confirm the exact lookup type from the "
            "pages available."
        ))
    result["evidence"]["paging_complete"] = True
    if discover_identity:
        if result["evidence"]["item_count"] != len(exact_matches):
            return fail("UNEXPECTED_COLLECTION_SCOPE", "The search returned other lookup types. Confirm which lookup type you want to use.", "fusion_api_error")
        seen = set()
        candidates = []
        for item in exact_matches:
            view = item["ViewApplicationId"]
            if view in seen:
                return fail("DUPLICATE_IDENTITY", (
                    "The search returned the same lookup type more than once in the same view. Refresh the "
                    "results in the selected Fusion environment."
                ), "fusion_api_error")
            seen.add(view)
            app_id = _response_application_id(item.get("ApplicationId"))
            app_name = item.get("ApplicationShortName")
            if app_id is None or not isinstance(app_name, str) or not app_name.strip():
                return fail("MISSING_APPLICATION_CONTEXT", (
                    "Fusion didn't identify the application that owns this lookup type. I couldn't verify "
                    "whether it belongs to Payables."
                ), "fusion_api_error")
            candidates.append({"LookupType": lookup_type, "ViewApplicationId": view,
                               "ApplicationId": app_id, "ApplicationShortName": app_name})
        result["candidates"] = sorted(candidates, key=lambda candidate: candidate["ViewApplicationId"])
        if len(candidates) > 1:
            result["status"] = "AMBIGUOUS"
            return fail("AMBIGUOUS_LOOKUP_IDENTITY", "I found this lookup type in more than one view. Which view do you want to use?")
        if not candidates:
            return fail("NO_EXACT_MATCH", "I couldn't find an exact match for this lookup type in the search results.")
        view_application_id = candidates[0]["ViewApplicationId"]
    if not exact_matches:
        return fail("NO_EXACT_MATCH", "I couldn't find this exact lookup type in the selected view.")
    if len(exact_matches) != 1:
        return fail("AMBIGUOUS_EXACT_MATCH", (
            "I found more than one exact match for this lookup type in the selected view. I couldn't select a "
            "unique row."
        ))
    if result["evidence"]["item_count"] != 1:
        return fail(
            "UNEXPECTED_COLLECTION_SCOPE",
            (
                "The search returned other lookup types or views along with the requested one. I couldn't "
                "verify the target."
            ),
            "fusion_api_error",
        )
    level = exact_matches[0].get("CustomizationLevel")
    if not isinstance(level, str) or level not in CONFIGURATION_LEVELS:
        return fail("UNRESOLVED_CONFIGURATION_LEVEL", "I couldn't verify whether this lookup type is System, Extensible, or User. No changes were made.")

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
    parser.add_argument("--project-id", help="Selected implementation project, required with --output")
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
                "RESPONSE_PAGE_READ_FAILED", "I couldn't open a saved page of lookup results. Run the lookup again.",
                "artifact_persistence",
            )
            break
        except (UnicodeError, ValueError, RecursionError):
            load_error = _error(
                "RESPONSE_PAGE_READ_FAILED", "A saved lookup response has an invalid format. Run the lookup again.",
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
            write_receipt(args.project_id, args.output, rendered)
        except (OSError, ValueError):
            result["status"] = "UNRESOLVED"
            result["reference_context"] = None
            result["errors"].append(_error("OUTPUT_WRITE_FAILED", (
                "I couldn't save the validation result. Select the project and a new file name in its "
                "artifacts folder."
            ), "artifact_persistence"))
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
    else:
        print(rendered, end="")
    return 0 if result["status"] == "RESOLVED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
