#!/usr/bin/env python3
"""Build a review-only HRT_MANAGE_PROFILE_TYPES FSM ZIP from REST metadata.

This module performs no Fusion calls and reads no authentication material. The
calling skill must obtain complete GET responses through the shared core REST
client, keep raw responses in a safe temporary location, and pass them here.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_input_limits as input_limits


_OWNER_SPEC = importlib.util.spec_from_file_location(
    "ptcs_owner_parent", Path(__file__).with_name("validate_fsm_owner_parent.py")
)
assert _OWNER_SPEC and _OWNER_SPEC.loader
owner_parent = importlib.util.module_from_spec(_OWNER_SPEC)
_OWNER_SPEC.loader.exec_module(owner_parent)


PROFILE_TYPES = {
    1: "PERSON",
    2: "JOB",
    3: "POSITION",
    4: "ORGANIZATION",
    5: "TEMPLATE",
    10: "REQUISITION",
    11: "PREREQUISITE",
    12: "GUIDE",
}
PERSON_PROFILE_TYPE_ID = 1
TEMPLATE_PROFILE_TYPE_ID = 5

METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
PROFILE_MEMBER = "HRT_PROFILE_TYPES_B.csv"
SECTION_MEMBER = "ORA_HRT_PROFILE_TYPE_SECTIONS.csv"
PROPERTY_MEMBER = "ORA_HRT_PROFILE_TYPE_SECTION_PROPS.csv"
SECTION_TRANSLATION_MEMBER = "ORA_HRT_PROFILE_TYPE_SECTIONS_TRANSLATION.csv"
PROPERTY_TRANSLATION_MEMBER = "ORA_HRT_PROFILE_TYPE_SECTION_PROPS_TRANSLATION.csv"
CONTENT_SOURCE_MEMBER = "ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv"

BASE_MEMBERS = (
    PROFILE_MEMBER,
    SECTION_MEMBER,
    PROPERTY_MEMBER,
    SECTION_TRANSLATION_MEMBER,
    PROPERTY_TRANSLATION_MEMBER,
)

PROFILE_KEY = "HRT_PROFILE_TYPES_B.ProfileTypeCode"
SECTION_PARENT_PREFIX = "ORA_HRT_PROFILE_TYPE_SECTIONS."
PROPERTY_PARENT_PREFIX = "ORA_HRT_PROFILE_TYPE_SECTION_PROPS."
SAFE_CONTEXT = re.compile(r"^[A-Z][A-Z0-9_]{0,299}$")
SECRET_TEXT = re.compile(
    r"(?:authorization\s*[:=]|bearer\s+[a-z0-9._-]+|cookie\s*[:=]|xsrf-token)",
    flags=re.IGNORECASE,
)

DISPLAY_CODES = {
    "S": "S",
    "SUMMARY": "S",
    "D": "D",
    "DETAIL": "D",
    "DETAILS": "D",
    "B": "B",
    "BOTH": "B",
    "N": "N",
    "H": "N",
    "HIDE": "N",
    "HIDDEN": "N",
}

INPUT_TYPE_CODES = {
    "CLOB": "CLOB",
    "CHARACTER LARGE OBJECT": "CLOB",
    "DATE": "DATE",
    "DECIMAL": "DECIMAL",
    "ITEM VALUE SET": "VALUESET",
    "ITEM_VALUE_SET": "VALUESET",
    "VALUE SET": "VALUESET",
    "VALUESET": "VALUESET",
    "LIST OF VALUES": "LOV",
    "LIST_OF_VALUES": "LOV",
    "LOV": "LOV",
    "LOOKUP": "LOOKUP",
    "NUMBER": "NUMBER",
    "TEXT": "TEXT",
}

# Exact enhanced-template storage companions observed with rating-level LOVs.
RATING_PROPERTY_PAIRS = {
    ("READING_MODEL_ID", "RATING_MODEL_ID1"): ("READING_LEVEL_ID", "RATING_LEVEL_ID1"),
    ("WRITING_MODEL_ID", "RATING_MODEL_ID2"): ("WRITING_LEVEL_ID", "RATING_LEVEL_ID2"),
    ("SPEAKING_MODEL_ID", "RATING_MODEL_ID3"): ("SPEAKING_LEVEL_ID", "RATING_LEVEL_ID3"),
    ("PROF_RATING_MODEL_ID", "RATING_MODEL_ID1"): ("PROF_RATING_LEVEL_ID", "RATING_LEVEL_ID1"),
    ("PERF_RATING_MODEL_ID", "RATING_MODEL_ID2"): ("PERF_RATING_LEVEL_ID", "RATING_LEVEL_ID2"),
}
RATING_PROPERTY_SOURCES = {
    "READING_LEVEL_ID": "B", "WRITING_LEVEL_ID": "B", "SPEAKING_LEVEL_ID": "B",
    "PROF_RATING_LEVEL_ID": "P", "PERF_RATING_LEVEL_ID": "P",
}

# The eligible Talent subscriber predicate declared by resolve_profile_type_reference.
# This is an eligibility rule, never a replacement for the environment's catalog.
EXCLUDED_TALENT_SUBSCRIBER_CODES = frozenset({
    "CPPR", "DGPR", "EQPR", "HRMSSPC", "HRS", "HRTR", "OTA", "TM", "PREF",
})
SUBSCRIBER_LABEL_FIELDS = (
    "Name", "SourceName", "Meaning", "DisplayName", "SourceDescription", "Description",
)


class PreparationError(ValueError):
    """A fail-closed input, metadata, or package-contract error."""

    def __init__(self, message: str, failure_class: str = "input_validation", *, questions: list[dict[str, Any]] | None = None):
        super().__init__(message)
        self.failure_class = failure_class
        self.questions = questions or []


def require(condition: bool, message: str, failure_class: str = "input_validation") -> None:
    if not condition:
        raise PreparationError(message, failure_class)


def _nonblank(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _positive_int(value: Any, label: str) -> int:
    require(
        not isinstance(value, bool) and re.fullmatch(r"[1-9][0-9]*", _nonblank(value)) is not None,
        f"{label} must be a positive integer.",
    )
    return int(value)


def _boolean(value: Any, label: str, default: bool | None = None) -> bool:
    if value is None and default is not None:
        return default
    if isinstance(value, bool):
        return value
    text = _nonblank(value).upper()
    if text in {"Y", "YES", "TRUE", "1"}:
        return True
    if text in {"N", "NO", "FALSE", "0"}:
        return False
    raise PreparationError(f"{label} must be a boolean or Y/N value.")


def _flag(value: Any, label: str, default: bool | None = None) -> str:
    return "Y" if _boolean(value, label, default) else "N"


def _load_json(path: Path, label: str) -> Any:
    require(path.is_file(), f"{label} file does not exist: {path}")
    text = path.read_text(encoding="utf-8")
    require(not SECRET_TEXT.search(text), f"{label} appears to contain authentication or cookie material.")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise PreparationError(f"{label} is not valid JSON: {exc}") from exc


def _collection_items(payload: Any, label: str) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        rows = payload
    else:
        require(isinstance(payload, dict), f"{label} must be a JSON object or array.")
        require(
            payload.get("hasMore") is False,
            f"{label} must prove complete pagination with hasMore=false.",
            "catalog_or_metadata_mismatch",
        )
        rows = payload.get("items")
    require(isinstance(rows, list), f"{label} must contain an items array.")
    require(all(isinstance(row, dict) for row in rows), f"{label} items must be JSON objects.")
    return [dict(row) for row in rows]


def _complete_property_items(payload: Any, label: str) -> list[dict[str, Any]]:
    require(
        isinstance(payload, dict) and "items" in payload,
        f"{label} must be a complete REST collection object.",
        "catalog_or_metadata_mismatch",
    )
    return _collection_items(payload, label)


def _profile_items(payload: Any) -> list[dict[str, Any]]:
    if payload is None:
        return []
    require(isinstance(payload, dict), "Profile types response must be an exact owner item or a complete REST collection.", "catalog_or_metadata_mismatch")
    if isinstance(payload, dict) and "items" not in payload:
        return [dict(payload)]
    return _collection_items(payload, "profile types response")


def validate_request(request: Any) -> dict[str, Any]:
    require(isinstance(request, dict), "Request must be a JSON object.")
    allowed = {
        "operation",
        "target_profile_type_id",
        "target_profile_type_code",
        "template_name",
        "content_type_id",
        "content_type_context_name",
        "section_name",
        "description",
        "active",
        "approval_required",
        "default_section",
        "section_item_required",
        "display_order",
        "section_layout",
        "linkedin_enabled",
        "skill_recommend_enabled",
        "person_section_id",
        "person_section_context",
        "property_overrides",
        "subscribers",
        "subscriber_sync",
        "translations",
        "source_language",
    }
    require("section_context" not in request,
            "section_context is generated internally for new creation; remove it from the request. "
            "Existing migration/update identities must use the native-archive workflow.")
    unknown = sorted(set(request) - allowed)
    require(not unknown, "Unsupported request fields: " + ", ".join(unknown))

    result = dict(request)
    require(result.get("operation", "create") == "create",
            "This builder supports new creation only. Explicit migration/update requests must use "
            "the native-archive workflow and preserve existing section contexts.")
    result["operation"] = "create"
    profile_type_id = _positive_int(result.get("target_profile_type_id"), "target_profile_type_id")
    profile_type_code = _nonblank(result.get("target_profile_type_code")).upper()
    require(PROFILE_TYPES.get(profile_type_id) == profile_type_code, "The target profile type ID/code pair is invalid.")
    result["target_profile_type_id"] = profile_type_id
    result["target_profile_type_code"] = profile_type_code

    for field, maximum in (("template_name", 240), ("section_name", 240), ("description", 4000)):
        value = _nonblank(result.get(field))
        require(value, f"{field} is required.")
        require(len(value) <= maximum, f"{field} exceeds {maximum} characters.")
        result[field] = value

    if result.get("content_type_id") is not None:
        result["content_type_id"] = _positive_int(result["content_type_id"], "content_type_id")
    if result.get("content_type_context_name") is not None:
        content_context = _nonblank(result["content_type_context_name"]).upper()
        require(SAFE_CONTEXT.fullmatch(content_context) is not None, "content_type_context_name is invalid.")
        result["content_type_context_name"] = content_context

    for field, default in (
        ("active", True),
        ("approval_required", False),
        ("default_section", False),
        ("section_item_required", False),
        ("linkedin_enabled", False),
        ("skill_recommend_enabled", False),
    ):
        result[field] = _boolean(result.get(field), field, default)

    if result.get("display_order") is not None:
        result["display_order"] = _positive_int(result["display_order"], "display_order")
    result["section_layout"] = _nonblank(result.get("section_layout") or "TABLE").upper()
    require(result["section_layout"] in {"TABLE", "LIST"}, "section_layout must be TABLE or LIST.")

    if profile_type_id != PERSON_PROFILE_TYPE_ID:
        require(
            result.get("person_section_id") is not None or _nonblank(result.get("person_section_context")),
            "A non-Person section requires person_section_id or person_section_context.",
        )
        if result.get("person_section_id") is not None:
            result["person_section_id"] = _positive_int(result["person_section_id"], "person_section_id")
        if result.get("person_section_context") is not None:
            parent_context = _nonblank(result["person_section_context"]).upper()
            require(SAFE_CONTEXT.fullmatch(parent_context) is not None, "person_section_context is invalid.")
            result["person_section_context"] = parent_context

    overrides = result.get("property_overrides", [])
    require(isinstance(overrides, list), "property_overrides must be an array.")
    seen_overrides: set[tuple[str, str]] = set()
    for override in overrides:
        require(isinstance(override, dict), "Each property override must be an object.")
        allowed_override = {"field_name", "column_name", "display", "required", "custom_label", "default_value",
                            "value_set_id", "rating_model_id", "field_type"}
        require(not set(override) - allowed_override, "Unsupported property override field.")
        field_name = _nonblank(override.get("field_name")).upper()
        require(field_name, "Each property override requires field_name.")
        column_name = _nonblank(override.get("column_name")).upper()
        key = (field_name, column_name)
        require(key not in seen_overrides, f"Duplicate property override for {field_name}/{column_name or '*'}.")
        seen_overrides.add(key)
        override["field_name"] = field_name
        if column_name:
            override["column_name"] = column_name
        if "display" in override:
            require(_display_code(override["display"]), f"Unsupported display value for {field_name}.")
        if "required" in override:
            override["required"] = _boolean(override["required"], f"{field_name}.required")
        if "custom_label" in override:
            require(len(_nonblank(override["custom_label"])) <= 240, f"Custom label for {field_name} exceeds 240 characters.")
        if "field_type" in override:
            require(isinstance(override["field_type"], str) and override["field_type"] in {"VALUESET", "TEXT"},
                    f"{field_name}.field_type must be VALUESET or TEXT.")
            require(profile_type_id == PERSON_PROFILE_TYPE_ID,
                    "Field types must be selected on the Person section; model sections inherit them.")
            require(column_name, f"{field_name}.field_type requires the exact column_name.")
            require(override["field_type"] != "TEXT" or not any(
                key in override for key in ("value_set_id", "rating_model_id")),
                f"Property {field_name} cannot select a catalog and Text field type together.")
        selections = [key for key in ("value_set_id", "rating_model_id") if key in override]
        require(len(selections) <= 1, f"Property {field_name} cannot select both an item value set and a rating model.")
        for key in selections:
            require(profile_type_id == PERSON_PROFILE_TYPE_ID,
                    "Item value sets and rating models must be selected on the Person section; model sections inherit them.")
            require(column_name, f"{field_name}.{key} requires the exact column_name.")
            override[key] = str(_positive_int(override[key], f"{field_name}.{key}"))

    subscribers = result.get("subscribers", [])
    if profile_type_id != PERSON_PROFILE_TYPE_ID:
        require(
            isinstance(subscribers, list) and not subscribers,
            f"{profile_type_code} is a model profile type and does not support subscribers. "
            "Omit subscribers or provide an empty array; subscriber selection applies only to PERSON.",
        )
        require(
            "subscriber_sync" not in result,
            f"{profile_type_code} is a model profile type and does not support subscriber synchronization. "
            "Omit subscriber_sync entirely, including false/No; synchronization applies only to PERSON.",
        )
    require(isinstance(subscribers, list), "subscribers must be an array.")
    require(all(isinstance(value, str) and value.strip() for value in subscribers), "Each subscriber must be a nonempty name or code.")
    # Several reviewed names/codes can be aliases of one subscriber. Resolve and
    # deduplicate canonical identities later; omission remains a pending choice.
    if "subscriber_sync" in result:
        require(isinstance(result["subscriber_sync"], bool), "subscriber_sync must be a JSON boolean.")
        require(subscribers, "subscriber_sync requires at least one subscriber assignment.")

    translations = result.get("translations", [])
    require(isinstance(translations, list), "translations must be an array.")
    for translation in translations:
        require(isinstance(translation, dict), "Each translation must be an object.")
        require(set(translation) <= {"language", "source_language", "name", "description"}, "Unsupported translation field.")
        language = _nonblank(translation.get("language")).upper()
        require(language, "Each translation requires language.")
        translation["language"] = language
        if "source_language" in translation:
            translation["source_language"] = _nonblank(translation["source_language"]).upper()
    result["source_language"] = _nonblank(result.get("source_language") or "US").upper()
    return result


def _display_code(value: Any) -> str:
    return DISPLAY_CODES.get(_nonblank(value).upper(), "")


def _input_type_code(row: dict[str, Any]) -> str:
    saw_value = False
    for field in ("InputType", "InputFieldTypeCode", "InputFieldTypeMeaning"):
        value = _nonblank(row.get(field)).upper()
        saw_value = saw_value or bool(value)
        if value in INPUT_TYPE_CODES:
            return INPUT_TYPE_CODES[value]
    if not saw_value:
        return ""
    raise PreparationError(
        f"Property {_nonblank(row.get('FieldName')) or '<unknown>'} has no supported input field type.",
        "catalog_or_metadata_mismatch",
    )


def select_template(rows: list[dict[str, Any]], request: dict[str, Any]) -> dict[str, Any]:
    matches = [row for row in rows if row.get("Name") == request["template_name"]]
    if request.get("content_type_id") is not None:
        matches = [row for row in matches if str(row.get("ContentTypeId")) == str(request["content_type_id"])]
    matches = [
        row
        for row in matches
        if row.get("TemplateFlag") is None or _boolean(row.get("TemplateFlag"), "TemplateFlag")
    ]
    require(len(matches) == 1, f"Template match must be exact and unique; found {len(matches)}.", "catalog_or_metadata_mismatch")
    template = matches[0]
    _positive_int(template.get("SectionId"), "Template SectionId")
    _positive_int(template.get("ContentTypeId"), "Template ContentTypeId")
    if template.get("ProfileTypeId") is not None:
        require(int(template["ProfileTypeId"]) == TEMPLATE_PROFILE_TYPE_ID, "Template row is not owned by profile type 5.", "catalog_or_metadata_mismatch")
    return template


def _content_context(request: dict[str, Any], template: dict[str, Any], properties: list[dict[str, Any]]) -> str:
    candidates = [
        request.get("content_type_context_name"),
        template.get("ContentTypeContextName"),
        template.get("ContextName"),
    ]
    candidates.extend(row.get("ContextName") for row in properties)
    values = {_nonblank(value).upper() for value in candidates if _nonblank(value)}
    require(len(values) == 1, "Content type context is missing or ambiguous; provide content_type_context_name.", "catalog_or_metadata_mismatch")
    context = values.pop()
    require(SAFE_CONTEXT.fullmatch(context) is not None, "Resolved content type context is invalid.", "catalog_or_metadata_mismatch")
    return context


def generated_section_context(request: dict[str, Any], content_context: str) -> str:
    """Allocate a repeatable FSM business key, never a database SectionId.

    Mutable section settings do not change the identity of the prepared section.
    A repeated create targeting this key must be reconciled, not used as an update.
    The v1 derivation is part of the persisted package contract: do not change it
    for existing candidates or regenerate an approved import artifact.
    """
    require(SAFE_CONTEXT.fullmatch(content_context) is not None
            and content_context != "PERSON" and not content_context.startswith("PERSON_"),
            "The resolved template context cannot generate a reserved PERSON_ section identity.",
            "catalog_or_metadata_mismatch")
    identity = ["fscr-profile-section-v1", request["target_profile_type_code"],
                request["target_profile_type_id"], content_context,
                request["content_type_id"], request["section_name"]]
    digest = hashlib.sha256(json.dumps(identity, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).digest()
    context = f"{content_context}_{int.from_bytes(digest[:16], 'big')}"
    require(SAFE_CONTEXT.fullmatch(context) is not None,
            "Generated section context exceeds the supported context syntax/length.",
            "catalog_or_metadata_mismatch")
    return context


def require_new_section_identity(payload: Any, request: dict[str, Any]) -> None:
    """Positive evidence of an existing key must never become an implicit update."""
    rows = payload.get("items") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        return
    require(not any(isinstance(row, dict)
                    and str(row.get("ProfileTypeId")) == str(request["target_profile_type_id"])
                    and row.get("SectionContext") == request["section_context"] for row in rows),
            "The generated section context already exists. Reconcile the previous creation/import; "
            "use an explicit migration/update workflow to modify an existing section.",
            "catalog_or_metadata_mismatch")


def select_person_section(
    rows: list[dict[str, Any]], request: dict[str, Any], template: dict[str, Any]
) -> dict[str, Any]:
    matches = rows
    if request.get("person_section_id") is not None:
        matches = [row for row in matches if str(row.get("SectionId")) == str(request["person_section_id"])]
    if request.get("person_section_context"):
        matches = [row for row in matches if row.get("SectionContext") == request["person_section_context"]]
    matches = [row for row in matches if str(row.get("ContentTypeId")) == str(template["ContentTypeId"])]
    require(len(matches) == 1, f"Active Person source match must be exact and unique; found {len(matches)}.", "catalog_or_metadata_mismatch")
    parent = matches[0]
    if parent.get("ProfileTypeId") is not None:
        require(
            int(parent["ProfileTypeId"]) == PERSON_PROFILE_TYPE_ID,
            "The selected parent row is not owned by the Person profile type.",
            "catalog_or_metadata_mismatch",
        )
    require(_boolean(parent.get("ActiveFlag"), "Person ActiveFlag"), "The selected Person content section is inactive.", "catalog_or_metadata_mismatch")
    if parent.get("TemplateBasedSectionFlag") is not None:
        require(_boolean(parent["TemplateBasedSectionFlag"], "Person TemplateBasedSectionFlag"), "The selected Person section is not template-based.", "catalog_or_metadata_mismatch")
    _positive_int(parent.get("SectionId"), "Person SectionId")
    require(_nonblank(parent.get("SectionContext")), "The Person source lacks SectionContext.", "catalog_or_metadata_mismatch")
    return parent


def existing_record_advisory(payload, request, template, parent):
    """Duplicate-only evidence never gates package preparation or proves an update."""
    result = {"status": "unknown", "blocking": False, "match_count": None,
              "matches": [], "choices": ["continue_with_zip", "optionally_remove_existing"],
              "import_semantics": "FSM may leave matching records unchanged or update differing values."}
    if payload is None:
        result["diagnostic"] = "duplicate_lookup_not_available"
        return result
    try:
        rows = _collection_items(payload, "target sections response")
        if not isinstance(payload, dict) or payload.get("offset", 0) != 0:
            raise ValueError("incomplete collection")
        for row in rows:
            if (str(row.get("ProfileTypeId")) != str(request["target_profile_type_id"])
                    or not _nonblank(row.get("SectionContext"))
                    or not _nonblank(row.get("SectionName", row.get("Name")))
                    or row.get("ContentTypeId") is None):
                raise ValueError("incomplete identity")
            reasons = []
            if row["SectionContext"] == request["section_context"]:
                reasons.append("section_context")
            if (row.get("SectionName", row.get("Name")) == request["section_name"]
                    and str(row["ContentTypeId"]) == str(template["ContentTypeId"])):
                reasons.append("name_and_template")
            if parent is not None:
                if (str(row.get("ParentSectionId")) == str(parent["SectionId"])
                        or (_nonblank(row.get("ParentSectionSectionContext"))
                            and row.get("ParentSectionSectionContext") == parent.get("SectionContext"))):
                    reasons.append("person_parent")
            if reasons:
                result["matches"].append({"section_context": row["SectionContext"], "reasons": reasons})
    except (PreparationError, ValueError, TypeError, AttributeError):
        result["matches"] = []
        result["diagnostic"] = "duplicate_lookup_incomplete_or_invalid"
        return result
    result["match_count"] = len(result["matches"])
    result["status"] = "existing_records_found" if result["matches"] else "not_found"
    return result


def valueset_companion_primary(
    properties: list[dict[str, Any]], companion: dict[str, Any], *,
    allowed_types: tuple[str, ...] = ("VALUESET",),
) -> dict[str, Any]:
    """Resolve a blank-input companion by metadata identity, never field name."""
    def identity(row: dict[str, Any]) -> tuple[str, ...]:
        return tuple(_nonblank(row.get(key)) for key in (
            "SourceProfileTypeCode", "SourceCode", "ContextName", "DisplayOrder", "AttributeLabelKey",
        ))

    companion_identity = identity(companion)
    # Use the existing canonical type so older metadata supplied via
    # InputFieldTypeCode/Meaning retains the same native/read-back contract.
    matches = [row for row in properties
               if row["InputFieldTypeCode"] in allowed_types
               and identity(row) == companion_identity]
    alternatives = [row for row in properties
                    if not row["InputFieldTypeCode"] and identity(row) == companion_identity]
    require(
        not companion["InputFieldTypeCode"] and all(companion_identity[-2:])
        and len(matches) == 1 and len(alternatives) == 1,
        f"Property {companion['FieldName']} has a blank input type without one exact selected leading-attribute alternative.",
        "catalog_or_metadata_mismatch",
    )
    return matches[0]


def select_properties(
    rows: list[dict[str, Any]], request: dict[str, Any]
) -> list[dict[str, Any]]:
    profile_id = request["target_profile_type_id"]
    allowed_sources = {"P", "B"} if profile_id == PERSON_PROFILE_TYPE_ID else ({"G", "B"} if profile_id == 12 else {"M", "B"})
    selected: list[dict[str, Any]] = []
    keys: set[tuple[str, str, str, str]] = set()
    for row in rows:
        source = _nonblank(row.get("SourceProfileTypeCode")).upper()
        if source not in allowed_sources:
            continue
        field_name = _nonblank(row.get("FieldName")).upper()
        column_name = _nonblank(row.get("ColumnName")).upper()
        if column_name in {"COUNTRY_ID", "STATE_PROVINCE_ID"} or field_name == "NEXT_MOVE_LOCATION2":
            continue
        require(field_name and column_name, "Every eligible property requires FieldName and ColumnName.", "catalog_or_metadata_mismatch")
        key = (field_name, column_name, source, _nonblank(row.get("SourceCode")))
        require(key not in keys, f"Duplicate eligible property metadata for {field_name}/{column_name}.", "catalog_or_metadata_mismatch")
        keys.add(key)
        normalized = dict(row)
        normalized["FieldName"] = field_name
        normalized["ColumnName"] = column_name
        normalized["SourceProfileTypeCode"] = source
        normalized["InputFieldTypeCode"] = _input_type_code(row)
        display = _display_code(row.get("DisplayModeCode") or row.get("DisplayModeMeaning"))
        require(display, f"Property {field_name} has no supported display mode.", "catalog_or_metadata_mismatch")
        normalized["DisplayFlag"] = display
        selected.append(normalized)
    require(selected, "No eligible properties remain for the requested profile type.", "catalog_or_metadata_mismatch")

    # Any VALUESET property can have a blank-input companion proven by its
    # source, context, order and attribute key. Preserve both native fields.
    # A hidden companion can accompany a visible catalog field; never alter
    # its returned visibility or input type merely to establish the pair.
    blank_input_rows = [row for row in selected if not row["InputFieldTypeCode"]]
    leading_pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    # Enhanced Language and Competency templates return hidden storage
    # companions for their rating-level LOVs without a field type. Preserve
    # those exact returned pairs; they are not independently editable inputs.
    hidden_rating_rows: list[dict[str, Any]] = []

    def compatible_visibility(catalog: dict[str, Any], alternative: dict[str, Any]) -> bool:
        return (
            alternative["DisplayFlag"] == catalog["DisplayFlag"]
            or (alternative["DisplayFlag"] == "N" and catalog["DisplayFlag"] in {"S", "D", "B"})
        )

    for row in blank_input_rows:
        rating_pair = RATING_PROPERTY_PAIRS.get((row["FieldName"], row["ColumnName"]))
        if rating_pair is not None:
            pair_matches = [candidate for candidate in selected
                            if (candidate["FieldName"], candidate["ColumnName"]) == rating_pair
                            and candidate["SourceProfileTypeCode"] == row["SourceProfileTypeCode"]
                            and _nonblank(candidate.get("SourceCode")) == _nonblank(row.get("SourceCode"))
                            and _nonblank(candidate.get("ContextName")) == _nonblank(row.get("ContextName"))]
            require(
                row["DisplayFlag"] == "N" and len(pair_matches) == 1
                and pair_matches[0]["InputFieldTypeCode"] == "LOV",
                f"Property {row['FieldName']} requires one exact rating-level LOV and a hidden model companion.",
                "catalog_or_metadata_mismatch",
            )
            hidden_rating_rows.append(row)
            continue
        primary = valueset_companion_primary(selected, row, allowed_types=("VALUESET", "TEXT"))
        require(
            compatible_visibility(primary, row),
            f"Property {row['FieldName']} has inconsistent leading-attribute visibility: "
            "the blank-input companion must match the catalog placement or remain hidden while the catalog is visible.",
            "catalog_or_metadata_mismatch",
        )
        leading_pairs.append((primary, row))

    overrides = list(request.get("property_overrides", []))
    for override in overrides:
        if any(key in override for key in ("value_set_id", "rating_model_id", "field_type")):
            require(
                sum(row["FieldName"] == override["field_name"]
                    and row["ColumnName"] == override.get("column_name") for row in selected) == 1,
                f"Catalog or field type selection requires one exact eligible property for {override['field_name']}.",
                "catalog_or_metadata_mismatch",
            )
    text_pairs: dict[int, dict[str, Any]] = {}
    for override in overrides:
        if "field_type" not in override:
            continue
        primary = next(row for row in selected if row["FieldName"] == override["field_name"]
                       and row["ColumnName"] == override["column_name"])
        require(request["target_profile_type_id"] == PERSON_PROFILE_TYPE_ID
                and primary.get("InputType") == "VALUESET"
                and primary["SourceProfileTypeCode"] in {"P", "B"}
                and primary.get("SourceCode") in (None, ""),
                f"field_type is not supported for property {primary['FieldName']}/{primary['ColumnName']}.",
                "catalog_or_metadata_mismatch")
        if override["field_type"] == "VALUESET":
            continue
        companions = [alternative for catalog, alternative in leading_pairs if catalog is primary]
        require(len(companions) == 1,
                f"Text field type requires one verified companion for {primary['FieldName']}/{primary['ColumnName']}.",
                "catalog_or_metadata_mismatch")
        require(not any(_nonblank(primary.get(key)) for key in ("DefaultValue", "DefaultListValue")),
                f"Text field type cannot convert the source catalog default for {primary['FieldName']}; "
                "the native default mapping requires resolution.", "catalog_or_metadata_mismatch")
        companion = companions[0]
        effective_display = _display_code(override["display"]) if "display" in override else primary["DisplayFlag"]
        for companion_override in overrides:
            if (companion_override["field_name"] != companion["FieldName"]
                    or (companion_override.get("column_name")
                        and companion_override["column_name"] != companion["ColumnName"])):
                continue
            require(set(companion_override) <= {"field_name", "column_name", "display"}
                    and ("display" not in companion_override
                         or _display_code(companion_override["display"]) == effective_display),
                    f"Text companion overrides conflict for {companion['FieldName']}; "
                    "configure the logical property through its original VALUESET field.")
        # Native exports retain both rows: the catalog row has no input type,
        # and the existing free-text storage row becomes the TEXT input.
        primary["InputFieldTypeCode"] = ""
        primary["ValueSetName"] = ""
        primary["ContentValueSetCode"] = ""
        companion["InputFieldTypeCode"] = "TEXT"
        # Keep the logical property's known presentation when its active
        # storage row changes. Unknown requiredness must not become False;
        # an explicitly empty custom label still represents a known choice.
        if primary.get("RequiredFlag") not in (None, ""):
            companion["RequiredFlag"] = primary["RequiredFlag"]
        if "CustomLabel" in primary:
            companion["CustomLabel"] = _nonblank(primary["CustomLabel"])
        text_pairs[id(primary)] = companion
    matched_overrides: set[int] = set()
    for row in selected:
        candidates = [
            (index, override)
            for index, override in enumerate(overrides)
            if override["field_name"] == row["FieldName"]
            and (not override.get("column_name") or override["column_name"] == row["ColumnName"])
        ]
        require(len(candidates) <= 1, f"Property override is ambiguous for {row['FieldName']}.")
        if candidates:
            index, override = candidates[0]
            require(
                row not in hidden_rating_rows,
                f"Property {row['FieldName']} is a hidden rating-model companion; configure its rating-level property instead.",
            )
            matched_overrides.add(index)
            effective = text_pairs.get(id(row), row)
            if "display" in override:
                row["DisplayFlag"] = _display_code(override["display"])
            if "required" in override:
                effective["RequiredFlag"] = override["required"]
            if "custom_label" in override:
                effective["CustomLabel"] = _nonblank(override["custom_label"])
            if "default_value" in override:
                effective["DefaultValue"] = override["default_value"]
            for selection, expected_type in (
                ("value_set_id", "VALUESET"),
                ("rating_model_id", "LOV"),
            ):
                if selection in override:
                    if selection == "value_set_id":
                        eligible_assignment = (
                            request["target_profile_type_id"] == PERSON_PROFILE_TYPE_ID
                            and row.get("InputType") == "VALUESET"
                            and row["SourceProfileTypeCode"] in {"P", "B"}
                            and row.get("SourceCode") in (None, "")
                        )
                    else:
                        eligible_assignment = (
                            (row["FieldName"], row["ColumnName"]) in RATING_PROPERTY_PAIRS.values()
                            and row["SourceProfileTypeCode"] == RATING_PROPERTY_SOURCES.get(row["FieldName"])
                            and not _nonblank(row.get("SourceCode"))
                        )
                    require(
                        row["InputFieldTypeCode"] == expected_type
                        and eligible_assignment,
                        f"{selection} is not supported for property {row['FieldName']}/{row['ColumnName']}.",
                        "catalog_or_metadata_mismatch",
                    )
                    require(
                        not _nonblank(row.get("ContentValueSetCode")),
                        f"Property {row['FieldName']} has a portable content-value-set code that conflicts with a same-environment ID selection.",
                        "catalog_or_metadata_mismatch",
                    )
                    if selection == "rating_model_id":
                        require(
                            any(RATING_PROPERTY_PAIRS[(companion["FieldName"], companion["ColumnName"])]
                                == (row["FieldName"], row["ColumnName"])
                                and companion["SourceProfileTypeCode"] == row["SourceProfileTypeCode"]
                                and _nonblank(companion.get("SourceCode")) == _nonblank(row.get("SourceCode"))
                                and _nonblank(companion.get("ContextName")) == _nonblank(row.get("ContextName"))
                                for companion in hidden_rating_rows),
                            f"Property {row['FieldName']} requires its exact hidden rating-model companion.",
                            "catalog_or_metadata_mismatch",
                        )
                    # Configured section GETs identify catalog/rating selections
                    # as numeric ValueSetName strings. These are target-local
                    # identities, not DefaultValue or portable catalog codes.
                    row["ValueSetName"] = override[selection]
    unmatched = [overrides[index]["field_name"] for index in range(len(overrides)) if index not in matched_overrides]
    require(not unmatched, "Property overrides did not match eligible metadata: " + ", ".join(unmatched), "catalog_or_metadata_mismatch")
    for catalog, alternative in leading_pairs:
        if id(catalog) in text_pairs:
            alternative["DisplayFlag"] = catalog["DisplayFlag"]
        require(
            compatible_visibility(catalog, alternative),
            f"Property overrides create unsupported leading-attribute visibility for {alternative['FieldName']}; "
            "a blank input-type alternative cannot replace the typed catalog field. Preserve a compatible returned pair.",
            "input_validation",
        )
    def order_key(row: dict[str, Any]) -> tuple[int, str, str]:
        value = row.get("DisplayOrder")
        if value in (None, ""):
            order = 999999
        else:
            order = _positive_int(value, f"{row['FieldName']}.DisplayOrder")
        return order, row["FieldName"], row["ColumnName"]

    return sorted(selected, key=order_key)


def select_guide_properties(
    template_rows: list[dict[str, Any]],
    person_section_rows: list[dict[str, Any]],
    request: dict[str, Any],
) -> list[dict[str, Any]]:
    """Resolve GUIDE template inventory using matching Person P/B settings.

    Mirrors prepareGuidePropertyArray in the source-pinned Profiles UI contract
    documented in references/guide-property-selection.md. Never union all P rows
    into GUIDE or match by storage column: distinct fields can share a column.
    """
    require(request["target_profile_type_id"] == 12, "GUIDE selection requires profile type 12.")
    require(bool(template_rows) and all(_nonblank(row.get("SourceProfileTypeCode")).upper() == "G"
            and not _nonblank(row.get("SourceCode")) for row in template_rows),
            "GUIDE template properties must contain only G rows with null SourceCode.", "catalog_or_metadata_mismatch")
    require(bool(person_section_rows) and all(_nonblank(row.get("SourceProfileTypeCode")).upper() in {"P", "B"}
            and not _nonblank(row.get("SourceCode")) for row in person_section_rows),
            "GUIDE requires selected Person P/B properties with null SourceCode.", "catalog_or_metadata_mismatch")
    # The UI's DSv2 Skills branch additionally constructs fields from container
    # catalog/subscription evidence. Those inputs are not part of this builder.
    require(request.get("content_type_id") != 134 and not any(_nonblank(row.get("FieldName")).upper() in {"SKILLS", "SKILL_LEVEL_ID", "MIN_SKILL_LEVEL_ID", "MAX_SKILL_LEVEL_ID"}
                    for row in template_rows),
            "GUIDE Skills requires a verified DSv2/container-catalog mapping not yet supported by this builder.",
            "catalog_or_metadata_mismatch")
    parent_by_field: dict[str, dict[str, Any]] = {}
    for row in person_section_rows:
        name = _nonblank(row.get("FieldName")).upper()
        require(name and name not in parent_by_field, "GUIDE Person property FieldName is missing or ambiguous: " + name,
                "catalog_or_metadata_mismatch")
        parent_by_field[name] = row
    retain_guide_source = {"MASTERY_LEVEL_ID", "READINESS_LEVEL_ID", "EDUCATIONAL_ESTABLISHMENT_ID",
                           "READING_LEVEL_ID", "WRITING_LEVEL_ID", "SPEAKING_LEVEL_ID"}
    resolved = []
    for original in template_rows:
        row = dict(original)
        name = _nonblank(row.get("FieldName")).upper()
        competency = request.get("content_type_id") == 104 or _nonblank(row.get("ContextName")).upper() == "COMPETENCY"
        parent_name = "PROF_RATING_LEVEL_ID" if competency and name in {"MASTERY_LEVEL_ID", "READINESS_LEVEL_ID"} else name
        parent = parent_by_field.get(parent_name)
        if parent is not None:
            for key in ("ValueSetName", "ValueSetDisplayName", "DisplayOrder", "DefaultValue", "DefaultListValue"):
                row[key] = parent.get(key)
            display = _display_code(parent.get("DisplayModeCode") or parent.get("DisplayModeMeaning"))
            require(display, "GUIDE inherited property has no supported display mode: " + name, "catalog_or_metadata_mismatch")
            row["DisplayModeCode"] = "S" if display in {"S", "D"} else "N"
            row["DisplayModeMeaning"] = "Show" if row["DisplayModeCode"] == "S" else "Hide"
            if name not in retain_guide_source:
                row["SourceProfileTypeCode"] = "B"
        resolved.append(row)
    selected = select_properties(resolved, request)
    inventory_order = {(_nonblank(row.get("FieldName")).upper(), _nonblank(row.get("ColumnName")).upper()): index
                       for index, row in enumerate(template_rows)}
    # The UI uses stable DisplayOrder sorting, retaining template order on ties.
    return sorted(selected, key=lambda row: (
        int(row["DisplayOrder"]) if row.get("DisplayOrder") not in (None, "") else 999999,
        inventory_order[(row["FieldName"], row["ColumnName"])],
    ))


def select_model_properties(
    template_rows: list[dict[str, Any]],
    person_section_rows: list[dict[str, Any]],
    request: dict[str, Any],
) -> list[dict[str, Any]]:
    """Merge model-only template rows with base rows from the selected Person section."""
    if request["target_profile_type_id"] == 12:
        return select_guide_properties(template_rows, person_section_rows, request)
    require(
        request["target_profile_type_id"] != PERSON_PROFILE_TYPE_ID,
        "Two-source model property resolution applies only to non-Person targets.",
    )

    invalid_template = [
        _nonblank(row.get("SourceProfileTypeCode")).upper()
        for row in template_rows
        if _nonblank(row.get("SourceProfileTypeCode")).upper() != "M"
    ]
    require(
        not invalid_template,
        "Model template properties response must contain only SourceProfileTypeCode M rows.",
        "catalog_or_metadata_mismatch",
    )

    invalid_person = [
        row
        for row in person_section_rows
        if _nonblank(row.get("SourceProfileTypeCode")).upper() != "B"
        or _nonblank(row.get("SourceCode"))
    ]
    require(
        not invalid_person,
        "Selected Person section properties response must contain only SourceProfileTypeCode B rows with null SourceCode.",
        "catalog_or_metadata_mismatch",
    )

    return select_properties([*person_section_rows, *template_rows], request)


@input_limits.scoped
def _safe_zip(source: Path) -> zipfile.ZipFile:
    require(source.is_file(), f"Source template ZIP does not exist: {source}")
    require(zipfile.is_zipfile(source), "Source template is not a valid ZIP.")
    try:
        owner_parent.read_archive(source)
    except owner_parent.OwnerParentError as exc:
        raise PreparationError(str(exc), "catalog_or_metadata_mismatch") from exc
    archive = input_limits.open_archive(source, PreparationError)
    names = archive.namelist()
    require(len(names) == len(set(names)), "Source template ZIP contains duplicate member names.")
    for name in names:
        path = Path(name)
        require(not path.is_absolute() and ".." not in path.parts, f"Unsafe ZIP member: {name}")
    require(archive.testzip() is None, "Source template ZIP failed its CRC check.")
    required = {METADATA_MEMBER, *BASE_MEMBERS}
    missing = sorted(required - set(names))
    require(not missing, "Source template ZIP is missing: " + ", ".join(missing), "catalog_or_metadata_mismatch")
    metadata = archive.read(METADATA_MEMBER)
    require(b"HRT_MANAGE_PROFILE_TYPES" in metadata, "Metadata marker is not for HRT_MANAGE_PROFILE_TYPES.", "catalog_or_metadata_mismatch")
    return archive


def _read_csv(archive: zipfile.ZipFile, member: str) -> tuple[list[str], list[dict[str, str]]]:
    try:
        return owner_parent.read_csv(archive.read(member), member)
    except owner_parent.OwnerParentError as exc:
        raise PreparationError(str(exc), "catalog_or_metadata_mismatch") from exc


def _validate_empty_native_template(archive: zipfile.ZipFile) -> None:
    csv_members = [name for name in archive.namelist() if name.lower().endswith(".csv")]
    require(csv_members, "Source template ZIP contains no CSV members.", "catalog_or_metadata_mismatch")
    nonempty = []
    for member in csv_members:
        _header, rows = _read_csv(archive, member)
        if rows:
            nonempty.append(member)
    require(
        not nonempty,
        "Source template ZIP must be a native template/spec export with header-only CSVs; "
        "data rows were found in: " + ", ".join(sorted(nonempty)),
        "catalog_or_metadata_mismatch",
    )


def _blank_row(header: list[str]) -> dict[str, Any]:
    return {field: "" for field in header}


def _set(row: dict[str, Any], values: dict[str, Any], member: str) -> dict[str, Any]:
    missing = sorted(set(values) - set(row))
    require(not missing, f"{member} source header is missing required columns: " + ", ".join(missing), "catalog_or_metadata_mismatch")
    for key, value in values.items():
        row[key] = "" if value is None else value
    return row


def _parent_section_keys(code: str, context: str, section_context: str) -> dict[str, str]:
    return {
        PROFILE_KEY: code,
        SECTION_PARENT_PREFIX + "ContentTypeContextName": context,
        SECTION_PARENT_PREFIX + "ProfileTypeCode": code,
        SECTION_PARENT_PREFIX + "SectionContext": section_context,
    }


def _base_section_keys(code: str, context: str, section_context: str) -> dict[str, str]:
    return {
        PROFILE_KEY: code,
        "ContentTypeContextName": context,
        "ProfileTypeCode": code,
        "SectionContext": section_context,
    }


def _property_keys(code: str, context: str, section_context: str, property_row: dict[str, Any]) -> dict[str, str]:
    return {
        **_parent_section_keys(code, context, section_context),
        "ProfileTypeCode": code,
        "ContextName": context,
        "ColumnName": property_row["ColumnName"],
        "SectionContext": section_context,
        "FieldName": property_row["FieldName"],
    }


def _display_order(request: dict[str, Any], target_rows: list[dict[str, Any]]) -> int:
    if request.get("display_order") is not None:
        return int(request["display_order"])
    values = []
    for row in target_rows:
        value = row.get("DisplayOrder")
        if not isinstance(value, bool) and re.fullmatch(r"[0-9]+", _nonblank(value)):
            values.append(int(value))
    return max(values, default=0) + 1


def _validate_owner_reference(
    code: str,
    profile_type_id: int,
    profile_metadata: list[dict[str, Any]],
) -> None:
    """Resolve existing owner identity; native owner data is a separate input."""
    require(
        PROFILE_TYPES.get(profile_type_id) == code,
        "Cannot resolve an existing owner for an invalid profile type ID/code pair.",
        "catalog_or_metadata_mismatch",
    )
    candidates = [
        row
        for row in profile_metadata
        if str(row.get("ProfileTypeId")) == str(profile_type_id)
        or _nonblank(row.get("ProfileTypeCode")).upper() == code
    ]
    require(
        len(candidates) == 1
        and str(candidates[0].get("ProfileTypeId")) == str(profile_type_id)
        and _nonblank(candidates[0].get("ProfileTypeCode")).upper() == code,
        f"Existing owner identity must resolve exactly once to {code} "
        f"(ProfileTypeId {profile_type_id}) in source-backed Profile Type metadata. "
        "Supply the exact owner GET item or a complete collection; do not invent the identity.",
        "catalog_or_metadata_mismatch",
    )


def _section_row(
    header: list[str],
    request: dict[str, Any],
    context: str,
    parent: dict[str, Any] | None,
    order: int,
) -> dict[str, Any]:
    code = request["target_profile_type_code"]
    section_context = request["section_context"]
    values: dict[str, Any] = {
        **_base_section_keys(code, context, section_context),
        "ViewInstanceName": "ProfileTypeSection",
        "GroupingKey": f"{code},{context},{section_context}",
        "ContentTypeRelationId": "",
        "SectionItemReqdFlag": _flag(request["section_item_required"], "section_item_required"),
        "ApprovalRequiredFlag": _flag(request["approval_required"], "approval_required"),
        "ModuleId": "",
        "ParentSectionProfileTypeCode": "PERSON" if parent else "",
        "ParentSectionContextName": context if parent else "",
        "DisplayOrder": order,
        "SectionLayout": request["section_layout"],
        "ActiveFlag": _flag(request["active"], "active"),
        "AnalyticPriority": "",
        "AnalyticPrioritySourceCode": "LATEST",
        "DffContextName": section_context,
        "Name": request["section_name"],
        "TemplateFlag": "",
        "Description": request["description"],
        "DefaultFlag": _flag(request["default_section"], "default_section"),
        "SecurityContext": section_context,
        "TemplateBasedSectionFlag": "Y",
        "LinkedinEnabledFlag": _flag(request["linkedin_enabled"], "linkedin_enabled"),
        "SkillRecommendEnabledFlag": _flag(request["skill_recommend_enabled"], "skill_recommend_enabled"),
        "ParentSectionSectionContext": parent.get("SectionContext", "") if parent else "",
        "SectionId": "",
        "ProfileTypeId": "",
        # Leave the generated surrogate relationship unset.  A literal
        # ``#null`` prevents the FSM importer from propagating the newly
        # resolved section identity to ProfileTypeSectionProperty children.
        "ContentTypeId": "",
        "ParentSectionId": "",
        "QualifierSetId1": "#null",
        "QualifierSetId2": "#null",
        "ParentSectionContentTypeId": "",
    }
    return _set(_blank_row(header), values, SECTION_MEMBER)


def _property_row(
    header: list[str], request: dict[str, Any], context: str, metadata: dict[str, Any]
) -> dict[str, Any]:
    code = request["target_profile_type_code"]
    section_context = request["section_context"]
    label = _nonblank(metadata.get("AttributeDisplayLabel") or metadata.get("Label"))
    require(label, f"Property {metadata['FieldName']} has no display label.", "catalog_or_metadata_mismatch")
    default_value = metadata.get("DefaultValue")
    if default_value is None:
        default_value = metadata.get("DefaultListValue")
    required = metadata.get("RequiredFlag")
    required_flag = _flag(required, f"{metadata['FieldName']}.RequiredFlag", False)
    custom_label = _nonblank(metadata.get("CustomLabel"))
    values: dict[str, Any] = {
        **_property_keys(code, context, section_context, metadata),
        "ViewInstanceName": "ProfileTypeSectionProperty",
        "GroupingKey": f"{code},{context},{section_context},{metadata['FieldName']}",
        "ValueSetName": metadata.get("ValueSetName") or "",
        # UI create/update serializes every GUIDE property with source G;
        # derived B above is presentation/inheritance state, not write identity.
        "PropertySource": "G" if request["target_profile_type_id"] == 12 else metadata["SourceProfileTypeCode"],
        "RequiredFlag": required_flag,
        "DisplayFlag": metadata["DisplayFlag"],
        "DefaultValue": default_value,
        "ModuleId": "",
        "AttributeLabel": label,
        "SearchFlag": _flag(metadata.get("SearchFlag"), f"{metadata['FieldName']}.SearchFlag", False),
        "ViewAttrbName": metadata.get("ViewAttrbName") or metadata.get("ViewAttributeName") or "",
        "SGUID": "",
        "AttributeLabelKey": metadata.get("AttributeLabelKey") or "",
        "SourceCode": metadata.get("SourceCode") or "",
        "InputFieldTypeCode": metadata["InputFieldTypeCode"],
        "DisplayOrder": metadata.get("DisplayOrder") or "",
        "ContentValueSetCode": metadata.get("ContentValueSetCode") or "",
        "CustomLabel": custom_label,
        "SectionPropId": "",
        "SectionId": "",
        "ProfileTypeId": "",
        "ContentTypeId": "",
    }
    return _set(_blank_row(header), values, PROPERTY_MEMBER)


def _translations(request: dict[str, Any]) -> list[dict[str, str]]:
    translations = request.get("translations") or [
        {
            "language": request["source_language"],
            "source_language": request["source_language"],
            "name": request["section_name"],
            "description": request["description"],
        }
    ]
    result = []
    for row in translations:
        result.append(
            {
                "language": row["language"],
                "source_language": row.get("source_language") or request["source_language"],
                "name": row.get("name") or request["section_name"],
                "description": row.get("description") or request["description"],
            }
        )
    require(len({row["language"] for row in result}) == len(result), "Duplicate translation language.")
    require(request["source_language"] in {row["language"] for row in result}, "translations must include source_language.")
    return result


def _section_translation_rows(
    header: list[str], request: dict[str, Any], context: str
) -> list[dict[str, Any]]:
    code = request["target_profile_type_code"]
    section_context = request["section_context"]
    result = []
    for translation in _translations(request):
        values = {
            **_parent_section_keys(code, context, section_context),
            "ViewInstanceName": "ProfileTypeSectionTranslation",
            "GroupingKey": section_context,
            "Description": translation["description"],
            "Language": translation["language"],
            "Name": translation["name"],
            "SourceLang": translation["source_language"],
            "SectionContext": section_context,
            "SectionId": "",
        }
        result.append(_set(_blank_row(header), values, SECTION_TRANSLATION_MEMBER))
    return result


def _property_translation_rows(
    header: list[str],
    request: dict[str, Any],
    context: str,
    properties: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    code = request["target_profile_type_code"]
    section_context = request["section_context"]
    result = []
    for metadata in properties:
        label = _nonblank(metadata.get("CustomLabel") or metadata.get("AttributeDisplayLabel") or metadata.get("Label"))
        base_keys = {
            **_parent_section_keys(code, context, section_context),
            PROPERTY_PARENT_PREFIX + "ProfileTypeCode": code,
            PROPERTY_PARENT_PREFIX + "ContextName": context,
            PROPERTY_PARENT_PREFIX + "ColumnName": metadata["ColumnName"],
            PROPERTY_PARENT_PREFIX + "SectionContext": section_context,
            PROPERTY_PARENT_PREFIX + "FieldName": metadata["FieldName"],
        }
        for translation in _translations(request):
            values = {
                **base_keys,
                "ViewInstanceName": "ProfileTypeSectionPropertyTranslation",
                "GroupingKey": f"{code},{context},{section_context},{metadata['FieldName']}",
                "Language": translation["language"],
                "SourceLang": translation["source_language"],
                "AttributeLabel": label,
                "FieldName": metadata["FieldName"],
                "ProfileTypeCode": code,
                "ContextName": context,
                "SectionContext": section_context,
                "SourceCode": metadata.get("SourceCode") or "",
                "SectionPropId": "",
                "SectionId": "",
                "ProfileTypeId": "",
                "ContentTypeId": "",
            }
            result.append(_set(_blank_row(header), values, PROPERTY_TRANSLATION_MEMBER))
    return result


def subscriber_choices(
    payload: Any = None, content_type_id: int | None = None, *, target_profile_type_code: str = "PERSON",
) -> dict[str, Any]:
    """Present Person choices; model profiles need no catalog lookup or selection."""
    target_code = _nonblank(target_profile_type_code).upper()
    require(target_code in PROFILE_TYPES.values(), "Unsupported target_profile_type_code.")
    if target_code != "PERSON":
        return {
            "status": "not_applicable", "target_profile_type_code": target_code,
            "choices": [], "selectable_count": 0, "catalog_read": False,
            "assignments_verified": False, "writes_performed": False, "execution_authorized": False,
            "note": "Model profile sections do not support subscribers or subscriber synchronization. No subscriber lookup or user selection is required.",
        }
    require(isinstance(payload, dict), "Subscriber catalog must be a complete REST collection object.", "catalog_or_metadata_mismatch")
    catalog = _collection_items(payload, "subscriber catalog response")
    require(payload.get("offset", 0) == 0, "Subscriber catalog must include every page, not only a final nonzero-offset page.", "catalog_or_metadata_mismatch")
    if "totalResults" in payload:
        require(not isinstance(payload["totalResults"], bool) and isinstance(payload["totalResults"], int)
                and payload["totalResults"] == len(catalog),
                "Subscriber catalog totalResults does not match the complete collected rows.", "catalog_or_metadata_mismatch")
    if content_type_id is not None:
        content_type_id = _positive_int(content_type_id, "content_type_id")
    choices = []
    seen_codes: set[str] = set()
    seen_ids: set[int] = set()
    for row in catalog:
        require(all(row.get(field) is None or isinstance(row.get(field), str)
                    for field in ("SourceCode", "SubscriberCode", *SUBSCRIBER_LABEL_FIELDS)),
                "Subscriber catalog codes and labels must be strings.", "catalog_or_metadata_mismatch")
        code = _nonblank(row.get("SourceCode") or row.get("SubscriberCode"))
        require(bool(code), "Subscriber catalog row is missing SourceCode.", "catalog_or_metadata_mismatch")
        if _nonblank(row.get("SourceCode")) and _nonblank(row.get("SubscriberCode")):
            require(row["SourceCode"] == row["SubscriberCode"], "Subscriber SourceCode and SubscriberCode disagree.", "catalog_or_metadata_mismatch")
        source_id = _positive_int(row.get("SourceId"), "Subscriber SourceId")
        require(code not in seen_codes and source_id not in seen_ids, "Subscriber catalog has duplicate or ambiguous SourceCode/SourceId identities.", "catalog_or_metadata_mismatch")
        seen_codes.add(code)
        seen_ids.add(source_id)
        scope = row.get("ContentTypeId")
        scope = _positive_int(scope, "Subscriber ContentTypeId") if scope is not None else None
        matches_content_type = scope is None or content_type_id is None or scope == content_type_id
        description = _nonblank(row.get("SourceDescription"))
        eligible = code not in EXCLUDED_TALENT_SUBSCRIBER_CODES and bool(description)
        aliases = list(dict.fromkeys(_nonblank(row.get(field)) for field in SUBSCRIBER_LABEL_FIELDS if _nonblank(row.get(field))))
        reasons = []
        if code in EXCLUDED_TALENT_SUBSCRIBER_CODES:
            reasons.append("excluded_by_eligible_talent_predicate")
        if not description:
            reasons.append("missing_source_description_for_eligible_talent_predicate")
        if not matches_content_type:
            reasons.append("different_content_type")
        choices.append({
            "SourceCode": code,
            "SourceId": source_id,
            "Name": next(iter(aliases), code),
            "SourceDescription": description,
            "ContentTypeId": scope,
            "aliases": aliases,
            "eligible_talent_subscriber": eligible,
            "content_type_applicability": (
                "unscoped_catalog_option" if scope is None else
                "not_evaluated" if content_type_id is None else
                "matching_content_type" if matches_content_type else "different_content_type"
            ),
            "selectable": eligible and matches_content_type,
            "not_selectable_reasons": reasons,
        })
    return {
        "status": "catalog_choices_only", "pagination_complete": True,
        "content_type_id": content_type_id, "observed_count": len(choices),
        "selectable_count": sum(choice["selectable"] for choice in choices),
        "choices": choices, "assignments_verified": False,
        "writes_performed": False, "execution_authorized": False,
        "note": "These are observed predefined catalog options, not saved section assignments. An unscoped LOV does not prove content-type-specific assignment or eligibility beyond the declared Talent predicate.",
    }


def _selected_subscribers(request: dict[str, Any], catalog: dict[str, Any], content_type_id: int) -> list[dict[str, Any]]:
    result = []
    selected_codes: set[str] = set()
    for requested in request.get("subscribers", []):
        requested = requested.strip()
        matches = [row for row in catalog["choices"] if requested == row["SourceCode"]]
        if not matches:
            matches = [row for row in catalog["choices"] if requested in row["aliases"]]
        require(len(matches) == 1, f"Subscriber {requested!r} must resolve exactly once; found {len(matches)}.", "catalog_or_metadata_mismatch")
        source = matches[0]
        require(source["ContentTypeId"] in (None, content_type_id), f"Subscriber {requested!r} is scoped to a different content type.", "catalog_or_metadata_mismatch")
        require(source["SourceCode"] not in EXCLUDED_TALENT_SUBSCRIBER_CODES, f"Subscriber {requested!r} is excluded by the documented Talent subscriber policy.", "catalog_or_metadata_mismatch")
        # Explicit subsets use their own exact-code resolver and need not be
        # broadened to a new all-eligible request just to recover a description.
        if source["SourceCode"] not in selected_codes:
            selected_codes.add(source["SourceCode"])
            result.append(source)
    return result


def _content_source_rows(
    header: list[str],
    request: dict[str, Any],
    context: str,
    subscriber_catalog: dict[str, Any],
    content_type_id: int,
) -> list[dict[str, Any]]:
    code = request["target_profile_type_code"]
    section_context = request["section_context"]
    result = []
    for source in _selected_subscribers(request, subscriber_catalog, content_type_id):
        source_code = source["SourceCode"]
        source_id = source["SourceId"]
        values = {
            **_parent_section_keys(code, context, section_context),
            "SourceCode": source_code,
            "SectionContext": section_context,
            "ViewInstanceName": "ContentSourceRelationship1",
            "GroupingKey": f"{source_id},{content_type_id},{section_context}",
            "SourceId": source_id,
            "ContentTypeId": content_type_id,
            "ModuleId": "",
            # This affects only the explicitly requested section subscribers.
            # Omission is intentionally distinct from an explicit No; it does
            # not select or modify global Job/Position synchronization rules.
            "SyncSectionPropFlag": (
                _flag(request["subscriber_sync"], "subscriber_sync")
                if "subscriber_sync" in request else ""
            ),
            "ContentSourceRlatId": "",
        }
        result.append(_set(_blank_row(header), values, CONTENT_SOURCE_MEMBER))
    return result


def _csv_bytes(header: list[str], rows: list[dict[str, Any]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=header, extrasaction="raise", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o600 << 16
    return info


@input_limits.scoped
def prepare(
    request: dict[str, Any],
    templates_payload: Any,
    properties_payload: Any,
    target_sections_payload: Any,
    source_template_zip: Path,
    output: Path,
    *,
    profile_types_payload: Any | None = None,
    person_sections_payload: Any | None = None,
    person_properties_payload: Any | None = None,
    subscriber_payload: Any | None = None,
    owner_reference_zip: Path | None = None,
    owner_values: dict[str, Any] | None = None,
    require_import_ready: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    request = validate_request(request)
    templates = _collection_items(templates_payload, "template response")
    profile_types = _profile_items(profile_types_payload)
    property_metadata = _complete_property_items(properties_payload, "property response")
    template = select_template(templates, request)
    if request.get("content_type_id") is None:
        request["content_type_id"] = int(template["ContentTypeId"])
    parent = None
    if request["target_profile_type_id"] == PERSON_PROFILE_TYPE_ID:
        properties = select_properties(property_metadata, request)
        person_base_property_count = None
        model_property_count = None
    else:
        require(person_sections_payload is not None, "A non-Person section requires a complete Person sections response.")
        parent = select_person_section(_collection_items(person_sections_payload, "Person sections response"), request, template)
        require(
            person_properties_payload is not None,
            "A non-Person section requires the complete selected Person section properties response.",
        )
        person_property_metadata = _complete_property_items(
            person_properties_payload, "selected Person section properties response"
        )
        properties = select_model_properties(property_metadata, person_property_metadata, request)
        person_base_property_count = len(person_property_metadata)
        model_property_count = len(property_metadata)
    context = _content_context(request, template, properties)
    request["section_context"] = generated_section_context(request, context)
    require_new_section_identity(target_sections_payload, request)
    duplicate_advisory = existing_record_advisory(target_sections_payload, request, template, parent)

    requested_subscribers = request.get("subscribers", [])
    subscriber_selection_status = (
        "not_applicable" if request["target_profile_type_id"] != PERSON_PROFILE_TYPE_ID else
        "pending" if "subscribers" not in request else
        "selected" if requested_subscribers else "none_selected"
    )
    if requested_subscribers:
        require(subscriber_payload is not None, "Subscriber assignments require a subscriber catalog response.")
        subscriber_catalog = subscriber_choices(subscriber_payload, int(template["ContentTypeId"]))
    else:
        subscriber_catalog = {"choices": []}

    require(not output.exists(), f"Output already exists: {output}", "approval_blocker")
    with _safe_zip(source_template_zip) as source:
        _validate_empty_native_template(source)
        source_names = source.namelist()
        source_member_bytes = {member: source.read(member) for member in source_names}
        metadata = source_member_bytes[METADATA_MEMBER]
        headers: dict[str, list[str]] = {}
        for member in BASE_MEMBERS:
            headers[member], _source_rows = _read_csv(source, member)
        if requested_subscribers:
            require(CONTENT_SOURCE_MEMBER in source.namelist(), f"Source template ZIP lacks {CONTENT_SOURCE_MEMBER}.", "catalog_or_metadata_mismatch")
            headers[CONTENT_SOURCE_MEMBER], _source_rows = _read_csv(source, CONTENT_SOURCE_MEMBER)

        code = request["target_profile_type_code"]
        _validate_owner_reference(
            code,
            request["target_profile_type_id"],
            profile_types,
        )
        owner_row = None
        reference_members = None
        owner_resolution = None
        if owner_reference_zip is not None:
            require(owner_values is None, "Approved owner answers cannot be combined with a native unchanged-owner reference.")
            try:
                owner_row, reference_members = owner_parent.load_owner_reference(
                    owner_reference_zip, request["target_profile_type_id"], code,
                    expected_header=headers[PROFILE_MEMBER], template_metadata=metadata,
                )
            except owner_parent.OwnerParentError as exc:
                raise PreparationError(str(exc), "catalog_or_metadata_mismatch") from exc
        else:
            try:
                owner_resolution = owner_parent.owner_resolver.resolve_owner(
                    headers[PROFILE_MEMBER], request["target_profile_type_id"], code,
                    profile_types_payload, owner_values,
                )
            except owner_parent.owner_resolver.OwnerResolutionError as exc:
                raise PreparationError(str(exc), "catalog_or_metadata_mismatch") from exc
            if owner_resolution["status"] == "resolved":
                owner_row = owner_resolution["owner_row"]
        target_sections = (target_sections_payload["items"]
                           if duplicate_advisory["status"] != "unknown" else [])
        order = _display_order(request, target_sections)
        section = _section_row(headers[SECTION_MEMBER], request, context, parent, order)
        property_rows = [_property_row(headers[PROPERTY_MEMBER], request, context, item) for item in properties]
        section_translations = _section_translation_rows(headers[SECTION_TRANSLATION_MEMBER], request, context)
        property_translations = _property_translation_rows(headers[PROPERTY_TRANSLATION_MEMBER], request, context, properties)
        content_sources = (
            _content_source_rows(
                headers[CONTENT_SOURCE_MEMBER],
                request,
                context,
                subscriber_catalog,
                int(template["ContentTypeId"]),
            )
            if requested_subscribers
            else []
        )

        member_bytes = {
            SECTION_MEMBER: _csv_bytes(headers[SECTION_MEMBER], [section]),
            PROPERTY_MEMBER: _csv_bytes(headers[PROPERTY_MEMBER], property_rows),
            SECTION_TRANSLATION_MEMBER: _csv_bytes(headers[SECTION_TRANSLATION_MEMBER], section_translations),
            PROPERTY_TRANSLATION_MEMBER: _csv_bytes(headers[PROPERTY_TRANSLATION_MEMBER], property_translations),
        }
        if content_sources:
            member_bytes[CONTENT_SOURCE_MEMBER] = _csv_bytes(headers[CONTENT_SOURCE_MEMBER], content_sources)
        if owner_row is not None:
            member_bytes[PROFILE_MEMBER] = _csv_bytes(headers[PROFILE_MEMBER], [owner_row])

    empty_template_members = dict(source_member_bytes)
    source_member_bytes.update(member_bytes)
    blockers = []
    questions = owner_resolution["questions"] if owner_resolution else []
    if questions:
        blockers.append("Owner values need user input: " + "; ".join(question["prompt"] for question in questions))
    if subscriber_selection_status == "pending":
        blockers.append("Subscriber choice is pending: show the available eligible subscriber options and ask which to include, or record an explicit empty subscribers array if the user chooses none.")
    owner_validation = None
    if owner_row is not None:
        try:
            owner_validation = owner_parent.validate_members(
                source_member_bytes, reference_members,
                request["target_profile_type_id"], request["target_profile_type_code"],
                expected_owner=owner_row if owner_resolution else None,
                template_members=empty_template_members,
            )
        except owner_parent.OwnerParentError as exc:
            blockers.append(str(exc))
    elif not questions:
        blockers.append("A resolved existing-owner row is required before import.")
    if require_import_ready and blockers:
        raise PreparationError("Import readiness blocked: " + "; ".join(blockers),
                               "catalog_or_metadata_mismatch", questions=questions)

    result: dict[str, Any] = {
        "status": "planned" if dry_run else "prepared",
        "read_only_fusion_discovery": True,
        "fusion_writes_performed": False,
        "owner_reference_only": owner_row is None,
        "owner_rows_written": int(owner_row is not None),
        "owner_values_preserved": owner_row is not None and (owner_resolution["owner_values_preserved"] if owner_resolution else True),
        "owner_source_mode": "profile_types_get" if owner_resolution else "native_reference",
        "owner_field_provenance": owner_resolution["field_provenance"] if owner_resolution else {},
        "owner_warnings": owner_resolution["warnings"] if owner_resolution else [],
        "owner_resolution_status": owner_resolution["status"] if owner_resolution else "resolved",
        "observed_owner_values_preserved": owner_resolution["observed_owner_values_preserved"] if owner_resolution else True,
        "questions": questions,
        "owner_package_validation": owner_validation,
        "import_ready": not blockers,
        "existing_record_advisory": duplicate_advisory,
        "display_order_source": ("request" if request.get("display_order") is not None else
                                 "available_target_rows" if target_sections else "default_1"),
        "import_readiness_scope": "resolved_existing_owner_package_and_person_subscriber_choice_if_applicable_only",
        "blockers": blockers,
        "execution_authorized": False,
        "local_review_only": True,
        "live_acceptance_verified": False,
        "target_profile_type_id": request["target_profile_type_id"],
        "target_profile_type_code": request["target_profile_type_code"],
        "template_name": request["template_name"],
        "template_section_id": int(template["SectionId"]),
        "content_type_id": int(template["ContentTypeId"]),
        "content_type_context_name": context,
        "section_context": request["section_context"],
        "operation": "create",
        "section_context_source": "fscr_template_identity_sha256_v1",
        "section_context_is_database_section_id": False,
        "person_parent_section_id": int(parent["SectionId"]) if parent else None,
        "person_parent_section_context": parent.get("SectionContext") if parent else None,
        "property_count": len(property_rows),
        "person_base_property_count": person_base_property_count,
        "model_property_count": model_property_count,
        "subscriber_count": len(content_sources),
        "subscriber_selection_status": subscriber_selection_status,
        "selected_subscriber_codes": [row["SourceCode"] for row in content_sources],
        "translation_count": len(section_translations),
        "source_template_zip": str(source_template_zip),
        "source_template_sha256": hashlib.sha256(source_template_zip.read_bytes()).hexdigest(),
        "output": str(output),
        "checks": [
            "complete REST collections",
            "exact template match",
            "profile-type property applicability",
            "two-source model property resolution when required",
            "active Person parent when required",
            "advisory existing-record lookup; continuing with matches is an approval choice",
            "native FSM template/spec archive with header-only CSVs",
            "native FSM header and member contract",
            "exact existing owner identity referenced by section business key",
            "owner row resolved from GET attributes, approved answers, and explicit skill defaults, or retained unchanged from optional native owner-row data",
            "Person subscriber choice explicit; model subscribers and synchronization not applicable and rejected if supplied",
            "unused native members preserved byte-for-byte; no unrelated reference rows copied",
            "local review-only preparation; live task-specific acceptance is not verified",
            "metadata marker preserved byte-for-byte",
        ],
    }
    if owner_reference_zip is not None:
        result["owner_reference_zip"] = str(owner_reference_zip)
        result["owner_reference_sha256"] = hashlib.sha256(owner_reference_zip.read_bytes()).hexdigest()
    elif owner_resolution is not None:
        result["profile_types_payload_sha256"] = owner_resolution["profile_types_payload_sha256"]
    if "subscriber_sync" in request:
        result["subscriber_sync"] = request["subscriber_sync"]
    if dry_run:
        return result

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as candidate:
        for member in source_names:
            candidate.writestr(_zip_info(member), source_member_bytes[member])
    require(zipfile.is_zipfile(output), "Generated candidate is not a valid ZIP.", "artifact_persistence")
    with zipfile.ZipFile(output) as candidate:
        require(candidate.testzip() is None, "Generated candidate failed its CRC check.", "artifact_persistence")
        require(candidate.read(METADATA_MEMBER) == metadata, "Generated candidate changed the metadata marker.", "artifact_persistence")
    result["sha256"] = hashlib.sha256(output.read_bytes()).hexdigest()
    result["members"] = list(BASE_MEMBERS) + [METADATA_MEMBER] + ([CONTENT_SOURCE_MEMBER] if content_sources else [])
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build a review-only Profile Types FSM ZIP from complete, sanitized REST GET responses."
    )
    parser.add_argument("--request", required=True, type=Path, help="Normalized configuration request JSON.")
    parser.add_argument("--templates-response", required=True, type=Path, help="Complete findTemplateSections response JSON.")
    parser.add_argument(
        "--properties-response",
        required=True,
        type=Path,
        help="Complete P/B template properties response for Person, or complete M template properties response for a non-Person target.",
    )
    parser.add_argument("--target-sections-response", type=Path, help="Optional duplicate-only REST evidence; missing or incomplete evidence is advisory.")
    parser.add_argument("--profile-types-response", type=Path, help="Exact existing-owner GET item or complete collection; resolve actual attributes into the native owner row.")
    parser.add_argument("--owner-values-json", type=Path, help="Previously approved owner-field answers, separate from the section request.")
    parser.add_argument("--owner-reference-zip", type=Path, help="Optional alternate native same-environment reference; preserve its owner cells instead of GET construction.")
    parser.add_argument("--require-import-ready", action="store_true", help="Fail before writing if the local native owner-package gate or applicable Person subscriber choice is incomplete; does not grant execution approval.")
    parser.add_argument("--person-sections-response", type=Path, help="Complete Person parent-section response JSON for non-Person targets.")
    parser.add_argument(
        "--person-properties-response",
        type=Path,
        help="Complete selected Person properties: P/B for GUIDE, B for other model targets; null SourceCode only.",
    )
    parser.add_argument("--subscriber-response", type=Path, help="Complete subscriber catalog response JSON when Person subscribers are requested; not applicable to model profiles.")
    parser.add_argument("--source-template-zip", required=True, type=Path, help="Native HRT_MANAGE_PROFILE_TYPES FSM ZIP used only for headers and metadata.")
    parser.add_argument("--output", required=True, type=Path, help="New candidate ZIP path; existing files are never overwritten.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and print the plan without writing the candidate ZIP.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        request = _load_json(args.request, "request")
        templates = _load_json(args.templates_response, "template response")
        properties = _load_json(args.properties_response, "property response")
        target_sections = None
        if args.target_sections_response:
            try:
                target_sections = _load_json(args.target_sections_response, "target sections response")
            except PreparationError:
                target_sections = {"duplicate_lookup_failed": True}
        profile_types = _load_json(args.profile_types_response, "profile types response") if args.profile_types_response else None
        owner_values = _load_json(args.owner_values_json, "approved owner values") if args.owner_values_json else None
        person_sections = _load_json(args.person_sections_response, "Person sections response") if args.person_sections_response else None
        person_properties = (
            _load_json(args.person_properties_response, "selected Person section properties response")
            if args.person_properties_response
            else None
        )
        subscribers = _load_json(args.subscriber_response, "subscriber catalog response") if args.subscriber_response else None
        result = prepare(
            request,
            templates,
            properties,
            target_sections,
            args.source_template_zip,
            args.output,
            profile_types_payload=profile_types,
            person_sections_payload=person_sections,
            person_properties_payload=person_properties,
            subscriber_payload=subscribers,
            owner_reference_zip=args.owner_reference_zip,
            owner_values=owner_values,
            require_import_ready=args.require_import_ready,
            dry_run=args.dry_run,
        )
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except PreparationError as exc:
        failure = {
            "status": "blocked",
            "import_ready": False,
            "execution_authorized": False,
            "live_acceptance_verified": False,
            "failure_class": exc.failure_class,
            "message": str(exc),
            "questions": exc.questions,
            "recommended_action": ("Ask the listed plain-language questions, retain existing approvals, and supply only the approved answers with --owner-values-json; then run a new dry-run."
                                   if exc.questions else "Correct the input or refresh the complete REST metadata, then run a new dry-run."),
        }
        print(
            json.dumps(
                failure,
                indent=2,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2 if exc.failure_class == "catalog_or_metadata_mismatch" else 1


if __name__ == "__main__":
    raise SystemExit(main())
