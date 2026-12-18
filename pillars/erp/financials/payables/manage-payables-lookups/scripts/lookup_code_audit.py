#!/usr/bin/env python3
"""Extract code-row CreatedBy from saved Generic lookup child GET response pages.

This offline helper makes no requests. Saved JSON and a caller-supplied parent
binding cannot establish endpoint association, environment, freshness, privileges
or live state. The invoking workflow must verify those independently.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any


CONTEXT_PATH = Path(__file__).with_name("generic_lookup_context.py")
SPEC = importlib.util.spec_from_file_location("payables_code_audit_context", CONTEXT_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Payables Generic lookup context provider is unavailable.")
CONTEXT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTEXT)

FORMAT = "payables-lookup-code-audit-v1"
SEED_DATA_USER = "SEED_DATA_FROM_APPLICATION"
TRANSLATION_FIELDS = {"Language", "SourceLang", "SourceLanguage"}


def is_valid_created_by(value: Any) -> bool:
    """Check the saved REST creator shape without normalizing its exact value."""
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= 64
            and not any(ord(character) < 32 or ord(character) == 127 for character in value))


def _exact_key(value: Any) -> bool:
    return (isinstance(value, str) and bool(value)
            and value == value.strip()
            and not any(ord(character) < 32 or ord(character) == 127 for character in value))


def _exact_code(value: Any) -> bool:
    # Preserve business-code bytes; surrounding whitespace is not normalized.
    return (isinstance(value, str) and bool(value.strip())
            and not any(ord(character) < 32 or ord(character) == 127 for character in value))


def _base_result(lookup_type: Any, view_application_id: Any, lookup_code: Any) -> dict[str, Any]:
    return {
        "format": FORMAT,
        "status": "UNRESOLVED",
        "targetKey": {
            "LookupType": lookup_type if isinstance(lookup_type, str) else None,
            "ViewApplicationId": view_application_id if CONTEXT._integer(view_application_id) else None,
            "LookupCode": lookup_code if isinstance(lookup_code, str) else None,
        },
        "evidence": {
            "source": "saved-generic-lookup-code-get-response-pages",
            "page_count": 0,
            "item_count": 0,
            "paging_complete": False,
            "exact_match_count": 0,
            "live_execution_verified": False,
        },
        "errors": [],
    }


def check_lookup_code_audit(
    response_pages: Sequence[Mapping[str, Any]],
    *,
    lookup_type: str,
    view_application_id: int,
    lookup_code: str,
    parent_key: Mapping[str, Any],
) -> dict[str, Any]:
    """Resolve one exact code's creator, never the parent or translation creator.

    Supply raw collection bodies in request order, beginning at offset zero.
    ``parent_key`` must be exactly LookupType/ViewApplicationId for the parent
    whose returned child collection link the workflow followed. This binding is
    a consistency check, not independent proof that the request used that link.
    Empty or filtered collections do not prove that a code is absent.
    """
    result = _base_result(lookup_type, view_application_id, lookup_code)

    def fail(code: str, message: str, failure_class: str = "input_validation") -> dict[str, Any]:
        result["errors"].append(CONTEXT._error(code, message, failure_class))
        return result

    if not _exact_key(lookup_type):
        return fail("INVALID_LOOKUP_TYPE", "Enter the exact lookup type name without spaces before or after it.")
    if not CONTEXT._integer(view_application_id):
        return fail("INVALID_VIEW_APPLICATION_ID", "Enter the numeric ID of the lookup view.")
    if not _exact_code(lookup_code):
        return fail("INVALID_LOOKUP_CODE", "Enter the exact lookup code. It can't be blank or include hidden control characters.")
    if (not isinstance(parent_key, Mapping)
            or set(parent_key) != {"LookupType", "ViewApplicationId"}
            or parent_key.get("LookupType") != lookup_type
            or not CONTEXT._integer(parent_key.get("ViewApplicationId"))
            or parent_key["ViewApplicationId"] != view_application_id):
        return fail("CURRENT_PARENT_MISMATCH", "The saved lookup-code results don't match the selected lookup type and view.")
    if (not isinstance(response_pages, Sequence)
            or isinstance(response_pages, (str, bytes, bytearray)) or not response_pages):
        return fail("MISSING_RESPONSE_PAGES", (
            "I don't have the lookup-code results needed to verify who created this code. Run the lookup "
            "again."
        ))

    expected_offset = 0
    closed = False
    exact_matches: list[Mapping[str, Any]] = []
    for page in response_pages:
        if closed:
            return fail("PAGES_AFTER_CLOSURE", "The saved results include an extra page after the search ended. Run the lookup again.")
        if not isinstance(page, Mapping):
            return fail("INVALID_RESPONSE_PAGE", "I couldn't read a page of the lookup-code results. Run the lookup again.", "fusion_api_error")
        result["evidence"]["page_count"] += 1
        items = page.get("items")
        if not isinstance(items, list):
            return fail("INVALID_ITEMS", "A page of the lookup-code response is missing its list of codes. Run the lookup again.", "fusion_api_error")
        offset, count, limit, has_more = (
            page.get("offset"), page.get("count"), page.get("limit"), page.get("hasMore"))
        if not CONTEXT._integer(offset) or offset < 0 or offset != expected_offset:
            return fail("INVALID_PAGE_OFFSET", (
                "The lookup result pages are missing or out of order. Run the lookup again and retrieve all "
                "pages."
            ), "fusion_api_error")
        if not CONTEXT._integer(count) or count < 0 or count != len(items):
            return fail("INVALID_PAGE_COUNT", (
                "The number of results on a page doesn't match the count Fusion reported. Run the lookup "
                "again."
            ), "fusion_api_error")
        if not CONTEXT._integer(limit) or limit <= 0 or count > limit:
            return fail("INVALID_PAGE_LIMIT", "Fusion returned an invalid page size for this lookup. Run the lookup again.", "fusion_api_error")
        if type(has_more) is not bool:
            return fail("INVALID_HAS_MORE", "Fusion didn't indicate whether there are more lookup results. Run the lookup again.", "fusion_api_error")
        if count == 0 and has_more:
            return fail("NONADVANCING_PAGE", "Fusion returned an empty page but reported more results. Run the lookup again.", "fusion_api_error")
        result["evidence"]["item_count"] += count
        for item in items:
            view = CONTEXT._response_application_id(item.get("ViewApplicationId")) if isinstance(item, Mapping) else None
            if (not isinstance(item, Mapping)
                    or not _exact_code(item.get("LookupCode"))
                    or view is None):
                return fail("INVALID_CHILD_IDENTITY", "A returned lookup code is missing a valid code or view ID. I couldn't verify the result.", "fusion_api_error")
            if TRANSLATION_FIELDS & set(item):
                return fail("TRANSLATION_NOT_CODE_EVIDENCE", "The result is a translation. It doesn't tell me who created the lookup code.", "fusion_api_error")
            if "LookupType" in item and item["LookupType"] != lookup_type:
                return fail("RETURNED_PARENT_MISMATCH", "A returned lookup code belongs to a different lookup type than the one you selected.", "fusion_api_error")
            if view != view_application_id:
                return fail("RETURNED_PARENT_MISMATCH", "A returned lookup code belongs to a different view than the one you selected.", "fusion_api_error")
            if item["LookupCode"] == lookup_code:
                exact_matches.append(item)
        expected_offset += count
        closed = not has_more

    result["evidence"]["exact_match_count"] = len(exact_matches)
    if not closed:
        return fail("INCOMPLETE_PAGING", (
            "The search still has more lookup-code results. I couldn't confirm the code's creator from the "
            "pages available."
        ))
    result["evidence"]["paging_complete"] = True
    if not exact_matches:
        return fail("CODE_NOT_VISIBLE", (
            "I couldn't see this exact lookup code in the results available to your account. The code may "
            "still exist."
        ))
    if len(exact_matches) != 1:
        return fail("AMBIGUOUS_EXACT_MATCH", "I found more than one matching code. I couldn't verify who created it.", "fusion_api_error")
    creator = exact_matches[0].get("CreatedBy")
    if not is_valid_created_by(creator):
        return fail("CODE_CREATED_BY_UNRESOLVED", (
            "The lookup result doesn't show a valid CreatedBy value, so I couldn't verify who created the "
            "code."
        ))

    result["status"] = "RESOLVED"
    result["CreatedBy"] = creator
    # This exact UI marker is not a universal classification of all Oracle seed data.
    result["isSeedData"] = creator == SEED_DATA_USER
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lookup-type", required=True)
    parser.add_argument("--view-application-id", required=True, type=CONTEXT._cli_integer)
    parser.add_argument("--lookup-code", required=True)
    parser.add_argument("--parent-context", required=True, type=Path,
                        help="JSON object containing exactly the selected LookupType and ViewApplicationId.")
    parser.add_argument("--response-page", required=True, action="append", type=Path,
                        help="Saved raw child collection GET JSON; repeat in page order.")
    parser.add_argument("--project-id", help="Selected implementation project, required with --output")
    parser.add_argument("--output", type=Path,
                        help="Create a receipt exclusively; existing files are not overwritten.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = _base_result(args.lookup_type, args.view_application_id, args.lookup_code)
    try:
        raw = [path.read_bytes() for path in [args.parent_context, *args.response_page]]
        data = [json.loads(value.decode("utf-8"), object_pairs_hook=CONTEXT._unique_json_object,
                           parse_constant=CONTEXT._invalid_json_constant) for value in raw]
        result = check_lookup_code_audit(
            data[1:], lookup_type=args.lookup_type, view_application_id=args.view_application_id,
            lookup_code=args.lookup_code, parent_key=data[0])
        result["artifact_sha256"] = {
            "parent_context": hashlib.sha256(raw[0]).hexdigest(),
            "response_pages": [hashlib.sha256(value).hexdigest() for value in raw[1:]],
        }
    except OSError:
        result["errors"] = [CONTEXT._error("INPUT_ARTIFACT_UNREADABLE", "I couldn't open the saved lookup type or code results. Run the lookup again.", "artifact_persistence")]
    except (UnicodeError, ValueError, TypeError, RecursionError):
        result["errors"] = [CONTEXT._error("INPUT_ARTIFACT_INVALID", "The saved lookup type or code results have an invalid format. Run the lookup again.")]
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        try:
            CONTEXT.write_receipt(args.project_id, args.output, rendered)
        except (OSError, ValueError):
            result["status"] = "UNRESOLVED"
            result.pop("CreatedBy", None)
            result.pop("isSeedData", None)
            result["errors"].append(CONTEXT._error("OUTPUT_WRITE_FAILED", (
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
