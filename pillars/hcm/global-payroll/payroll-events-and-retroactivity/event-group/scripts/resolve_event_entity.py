#!/usr/bin/env python3
"""Build the declared entity LOV query or resolve its captured, complete pages.

No HTTP, authentication, persistence, or Fusion writes occur here. The invoking
Event Group workflow owns release eligibility, GETs through the core REST
client, and any user selection. stdin is one JSON line, treated only as data.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

RESOURCE_PATH = "/hcmRestApi/resources/11.13.18.05/payrollGenericLOV"
FIELDS = "ResultValue1,ResultValue2,ResultValue3"


def _entity_name(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Supply a nonempty entity name from the user's input.")
    # The verified finder uses double-quoted values. No escaping contract for
    # embedded quotes/backslashes or control characters has been established.
    if any(ord(c) < 32 or ord(c) == 127 or c in '\\"' for c in value):
        raise ValueError("Entity name contains unsupported finder characters; do not invent an escape sequence.")
    return value.strip()


def build_lookup_query(entity_name: str, offset: int = 0) -> dict[str, str]:
    """Raw query values: pass each once to the core REST client's encoder."""
    name = _entity_name(entity_name)
    if type(offset) is not int or offset < 0:
        raise ValueError("Offset must be a nonnegative integer.")
    return {
        "finder": (
            'findByWord;PayRestName="Events_ChangedAreaVVO",'
            'DisplayAttributes="SourceObjectId||DisplayName||Name",'
            'SortBy="DisplayName ASC||SourceObjectId ASC",'
            f'FilterAttributes="DisplayName",SearchTerms="{name}"'
        ),
        "fields": FIELDS,
        "onlyData": "true",
        "limit": "25",
        "offset": str(offset),
    }


def _blocked(message: str) -> dict[str, Any]:
    return {"status": "blocked", "confirmationRequired": False, "error": message}


def _captured_candidates(pages: Any) -> list[dict[str, Any]]:
    if not isinstance(pages, list) or not pages:
        raise ValueError("Supply all captured LOV response pages, including a terminal hasMore=false page.")
    candidates: list[dict[str, Any]] = []
    expected_offset = 0
    previous_items: list[Any] | None = None
    for number, page in enumerate(pages):
        if not isinstance(page, dict):
            raise ValueError("Each captured page must be a JSON object.")
        items = page.get("items")
        if not isinstance(items, list):
            raise ValueError("A captured page has no valid items array.")
        if type(page.get("hasMore")) is not bool:
            raise ValueError("Every page must declare boolean hasMore.")
        if type(page.get("offset")) is not int or page["offset"] != expected_offset:
            raise ValueError("Captured pages must begin at offset 0 and continue without gaps or repeated offsets.")
        if type(page.get("count")) is not int or page["count"] != len(items):
            raise ValueError("Page count does not agree with its returned items.")
        if type(page.get("limit")) is not int or page["limit"] <= 0 or len(items) > page["limit"]:
            raise ValueError("A captured page has invalid limit/count metadata.")
        if number and items and items == previous_items:
            raise ValueError("The lookup repeated a result page; completeness is unverified.")
        if page["hasMore"]:
            if not items or number == len(pages) - 1:
                raise ValueError("Lookup pagination is incomplete or did not advance; fetch the next page before resolution.")
        elif number != len(pages) - 1:
            raise ValueError("Captured pages continue after hasMore=false.")
        for row in items:
            if not isinstance(row, dict):
                raise ValueError("A source-object candidate is not a JSON object.")
            source_id = row.get("ResultValue1")
            if type(source_id) is int:
                source_id = str(source_id)
            if not isinstance(source_id, str) or not re.fullmatch(r"[0-9]+", source_id) or int(source_id) <= 0:
                raise ValueError("A candidate lacks a positive SourceObjectId (ResultValue1).")
            display_name = row.get("ResultValue2")
            full_name = row.get("ResultValue3")
            if not isinstance(display_name, str):
                raise ValueError("A candidate lacks DisplayName (ResultValue2); an empty string is allowed.")
            if not isinstance(full_name, str) or not full_name.strip():
                raise ValueError("A candidate lacks the qualified Name (ResultValue3); never construct a package prefix.")
            candidates.append({
                "index": len(candidates) + 1,
                "sourceObjectId": source_id,
                "displayName": display_name,
                "datedObjectName": full_name,
            })
        expected_offset += len(items)
        previous_items = items
    return candidates


def resolve_entity(entity_name: str, pages: Any, selected_index: int | None = None) -> dict[str, Any]:
    """One row auto-resolves; multiple rows require a user-selected 1-based index.

    Cardinality is the complete returned row count, not a locally narrowed or
    deduplicated set. A selected_index is host input, not proof of user consent:
    the caller must obtain the actual choice before supplying it.
    """
    try:
        name = _entity_name(entity_name)
        candidates = _captured_candidates(pages)
        if selected_index is not None and (
            type(selected_index) is not int or not 1 <= selected_index <= len(candidates)
        ):
            raise ValueError("Selection must identify a candidate from this captured result set by its 1-based index.")
    except ValueError as exc:
        return _blocked(str(exc))
    result: dict[str, Any] = {
        "inputEntity": name,
        "candidateCount": len(candidates),
        "confirmationRequired": False,
    }
    if not candidates:
        return {**result, "status": "not_found", "error": "No entity was returned. Correct the user input or target setup; do not use documentation as a runtime fallback."}
    if len(candidates) > 1 and selected_index is None:
        return {
            **result, "status": "selection_required", "confirmationRequired": True,
            "candidates": candidates,
            "message": "Ask the user to choose one returned source object before continuing entity resolution.",
        }
    chosen = candidates[0] if len(candidates) == 1 else candidates[selected_index - 1]
    return {
        **result, "status": "resolved",
        "selection": "automatic" if len(candidates) == 1 else "user_selected",
        "resolvedEntity": {k: v for k, v in chosen.items() if k != "index"},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-stdin", required=True, action="store_true", help="Read one JSON line containing entityName, pages, and optional selectedIndex.")
    parser.add_argument("--query", action="store_true", help="Build a request plan from entityName and optional offset; never send it.")
    args = parser.parse_args()
    try:
        request = json.loads(sys.stdin.readline())
        if not isinstance(request, dict):
            raise ValueError("Input must be one JSON object.")
        if args.query:
            result = {
                "status": "query_ready", "method": "GET", "path": RESOURCE_PATH,
                "query": build_lookup_query(request.get("entityName"), request.get("offset", 0)),
                "headers": {"REST-Framework-Version": "9"},
            }
        else:
            result = resolve_entity(request.get("entityName"), request.get("pages"), request.get("selectedIndex"))
    except (ValueError, TypeError):
        result = _blocked("Invalid input: supply one JSON line with a supported entityName and complete response pages.")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] in {"query_ready", "resolved", "selection_required"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
