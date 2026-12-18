"""Offline matching of complete, host-collected WTM reference pages.

No HTTP, authentication, file writes, or approval handling. A local match is
not proof of live provenance; the routed host must bind current target evidence.
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import json
from pathlib import Path
import re


class ReferenceError(ValueError):
    """Incomplete or inconsistent reference evidence."""


def positive_integer(value):
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value) and int(value) > 0:
        return int(value)
    raise ReferenceError("Expected a positive integer or decimal digit string")


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ReferenceError("Required reference text is missing")
    return value


def display_level_csv_value(value):
    """Map an explicit display choice without export evidence or defaulting."""
    normalized = " ".join(text(value).split()).casefold()
    mappings = {"day": "DAY", "detail": "DETAIL",
                "time card": "TIMECARD", "timecard": "TIMECARD"}
    if normalized not in mappings:
        raise ReferenceError("Display Level must be Day, Detail, or Time Card")
    return mappings[normalized]


def time_card_csv_value(value):
    """Apply the WTM-authored Time Card mapping without export evidence.

    This maps an explicit selection; it never defaults an omitted display level.
    For all three choices, use display_level_csv_value instead.
    """
    normalized = " ".join(text(value).split()).casefold()
    if normalized not in {"time card", "timecard"}:
        raise ReferenceError("This mapping requires an explicit Time Card selection")
    return display_level_csv_value(value)


def collect(pages, identity):
    if not isinstance(pages, list) or not pages:
        raise ReferenceError("Complete pages starting at offset zero are required")
    rows, seen, expected_offset = [], set(), 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise ReferenceError("Malformed reference page")
        items = page["items"]
        if (type(page.get("count")) is not int or page["count"] != len(items)
                or type(page.get("offset")) is not int or page["offset"] != expected_offset
                or type(page.get("limit")) is not int or page["limit"] <= 0
                or type(page.get("hasMore")) is not bool):
            raise ReferenceError("Invalid pagination metadata")
        if page["hasMore"] != (index < len(pages) - 1):
            raise ReferenceError("Missing continuation or pages after terminal evidence")
        if page["hasMore"] and not items:
            raise ReferenceError("Empty nonfinal page")
        for row in items:
            if not isinstance(row, dict):
                raise ReferenceError("Malformed reference item")
            key = identity(row)
            if key in seen:
                raise ReferenceError("Repeated reference identity")
            seen.add(key)
            rows.append(row)
        expected_offset += page["limit"]
    return rows


def _similar(value):
    return " ".join(re.sub(r"[-_]", " ", value).casefold().split())


def validate_create_scope(parent_rows, line_rows, name, existing_names):
    """Check captured create rows without reading/rebuilding the source ZIP.

    The host supplies names from its complete fresh export. This is only the
    row-scope gate, not proof of export provenance, field validity or approval.
    """
    text(name)
    if not isinstance(existing_names, (list, set, tuple)) or not all(
            isinstance(value, str) for value in existing_names):
        raise ReferenceError("Existing-name evidence is malformed")
    if name in existing_names:
        raise ReferenceError("Create name already exists; never convert create to update")
    if (not isinstance(parent_rows, list) or len(parent_rows) != 1
            or not isinstance(parent_rows[0], dict) or parent_rows[0].get("ItrSetName") != name):
        raise ReferenceError("Create package must contain exactly the requested parent")
    if not isinstance(line_rows, list):
        raise ReferenceError("Attestation line collection is missing")
    for row in line_rows:
        if (not isinstance(row, dict) or row.get("ItrSetName") != name
                or row.get("ORA_HWM_ATTESTATION_SET.ItrSetName") != name):
            raise ReferenceError("Unrelated or mismatched attestation line")
    return {"status": "scope_valid", "parent_count": 1, "line_count": len(line_rows)}


def _suggestions(rows, name, name_field, fields):
    ranked = []
    for row in rows:
        score = SequenceMatcher(None, _similar(name), _similar(row[name_field])).ratio()
        if score >= 0.45:
            ranked.append((score, {key: row[key] for key in fields}))
    ranked.sort(key=lambda item: (-item[0], json.dumps(item[1], sort_keys=True)))
    return [value for _, value in ranked[:3]]


def resolve(pages, name, *, kind="questionnaire", selected_code=None, selected_version=None):
    text(name)
    if kind not in {"questionnaire", "time-category"}:
        raise ReferenceError("Unsupported reference kind")
    if (selected_code is None) != (selected_version is None):
        raise ReferenceError("Selection requires both questionnaire code and version")
    if kind == "time-category" and selected_code is not None:
        raise ReferenceError("Questionnaire selection cannot identify a time category")
    if selected_code is not None:
        text(selected_code)
        positive_integer(selected_version)

    def identity(row):
        if kind == "time-category":
            text(row.get("TcatName"))
            return (positive_integer(row.get("TcatId")),)
        for field in ("QuestionnaireName", "QuestionnaireCode"):
            text(row.get(field))
        if positive_integer(row.get("SubscriberId")) != 11:
            raise ReferenceError("Returned questionnaire is outside the attestation subscriber")
        positive_integer(row.get("QuestionnaireTemplateId"))
        return (positive_integer(row.get("QuestionnaireId")),
                positive_integer(row.get("VersionNumber")))

    rows = collect(pages, identity)
    if kind == "questionnaire":
        name_field = "QuestionnaireName"
        fields = (name_field, "QuestionnaireCode", "VersionNumber")
        matches = [r for r in rows if r[name_field].strip() == name.strip()]
        if selected_code is not None:
            matches = [r for r in matches if r["QuestionnaireCode"] == selected_code
                       and positive_integer(r["VersionNumber"]) == positive_integer(selected_version)]
    else:
        name_field, fields = "TcatName", ("TcatName",)
        matches = [r for r in rows if r[name_field] == name]
    result = {"status": "matched" if len(matches) == 1 else "ambiguous" if matches else "missing",
              "match_count": len(matches), "page_count": len(pages), "item_count": len(rows),
              "collection_complete": True, "requires_current_target_binding": True,
              "candidates": [], "mapping": None}
    if len(matches) == 1:
        row = matches[0]
        if kind == "questionnaire":
            result["mapping"] = {key: row[key] for key in ("QuestionnaireName", "QuestionnaireCode", "QuestionnaireId")}
            result["mapping"]["QstnrVersionNum"] = row["VersionNumber"]
        else:
            result["mapping"] = {"TcatName": row["TcatName"], "TimeCategoryId": row["TcatId"]}
    elif matches:
        result["candidates"] = [{key: r[key] for key in fields} for r in matches]
    elif selected_code is None:
        result["candidates"] = _suggestions(rows, name, name_field, fields)
    # A failed selected identity never silently falls back to another suggestion.
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages-json", type=Path, required=True, help="JSON array of captured pages; data only")
    parser.add_argument("--name", required=True)
    parser.add_argument("--kind", choices=("questionnaire", "time-category"), default="questionnaire")
    parser.add_argument("--selected-code")
    parser.add_argument("--selected-version")
    parser.add_argument("--dry-run", action="store_true", help="Offline validation only; all modes have no side effects")
    args = parser.parse_args()
    try:
        result = resolve(json.loads(args.pages_json.read_text(encoding="utf-8")), args.name,
                         kind=args.kind, selected_code=args.selected_code, selected_version=args.selected_version)
    except (ReferenceError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "failed", "failure_class": "input_validation", "message": str(exc)}))
        return 2
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["status"] == "matched" else 1


if __name__ == "__main__":
    raise SystemExit(main())
