"""Resolve local, complete Fusion metadata for a guided section workbook.

This module performs no network calls, reads no credentials and approves no
operation. The caller owns environment/provenance checks and the declared GET
workflow. A resolved workbook context is intake evidence, not import readiness.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
from typing import Any


_SPEC = importlib.util.spec_from_file_location(
    "ptcs_workbook_metadata_builder",
    Path(__file__).with_name("build_fsm_profile_type_section_zip.py"),
)
assert _SPEC and _SPEC.loader
BUILDER = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(BUILDER)
MetadataError = BUILDER.PreparationError


def _complete_items(payload: Any, label: str) -> list[dict[str, Any]]:
    """A final page or bare array must not be mistaken for a whole catalog."""
    BUILDER.require(
        isinstance(payload, dict) and isinstance(payload.get("items"), list),
        f"{label} must be a complete REST collection object.",
        "catalog_or_metadata_mismatch",
    )
    rows = BUILDER._collection_items(payload, label)
    offset = payload.get("offset", 0)
    BUILDER.require(
        not isinstance(offset, bool) and isinstance(offset, int) and offset == 0,
        f"{label} must include all pages from offset zero.",
        "catalog_or_metadata_mismatch",
    )
    if "totalResults" in payload:
        total = payload["totalResults"]
        BUILDER.require(
            not isinstance(total, bool) and isinstance(total, int) and total == len(rows),
            f"{label} totalResults does not match the complete collected rows.",
            "catalog_or_metadata_mismatch",
        )
    return rows


def _check_scope(
    rows: list[dict[str, Any]], *, label: str,
    profile_id: int, section_id: int | None = None,
    content_type_id: int | None = None,
) -> None:
    """Check identities when the confirmed provider exposes them; never invent them."""
    expected = {"ProfileTypeId": profile_id}
    if section_id is not None:
        expected["SectionId"] = section_id
    if content_type_id is not None:
        expected["ContentTypeId"] = content_type_id
    for row in rows:
        for field, value in expected.items():
            if row.get(field) is not None:
                actual = BUILDER._positive_int(row[field], f"{label} {field}")
                BUILDER.require(
                    actual == value,
                    f"{label} contains a foreign {field}; expected {value}.",
                    "catalog_or_metadata_mismatch",
                )


def _decorate_properties(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # The current builder identifies overrides by field and column. Do not let a
    # workbook imply independent editing when two source-scoped rows share them.
    override_keys = Counter((row["FieldName"], row["ColumnName"]) for row in rows)
    result = []
    for raw in rows:
        row = dict(raw)
        base_label = BUILDER._nonblank(row.get("AttributeDisplayLabel") or row.get("Label"))
        BUILDER.require(
            bool(base_label),
            f"Property {row['FieldName']} has no business display label in the metadata.",
            "catalog_or_metadata_mismatch",
        )
        row["WorkbookLabel"] = BUILDER._nonblank(row.get("CustomLabel")) or base_label
        required = row.get("RequiredFlag")
        row["WorkbookRequired"] = (
            None if required in (None, "") else
            BUILDER._boolean(required, f"{row['FieldName']}.RequiredFlag")
        )
        identity = [
            row["FieldName"], row["ColumnName"], row["SourceProfileTypeCode"],
            BUILDER._nonblank(row.get("SourceCode")),
        ]
        row["WorkbookKey"] = hashlib.sha256(
            json.dumps(identity, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        row["WorkbookOverrideSafe"] = override_keys[(row["FieldName"], row["ColumnName"])] == 1
        result.append(row)
    return result


def build_context(
    profile_type: str,
    template_name: str,
    templates_payload: Any,
    properties_payload: Any,
    *,
    person_sections_payload: Any = None,
    person_properties_payload: Any = None,
    person_section_context: str | None = None,
    target_sections_payload: Any = None,
    subscribers_payload: Any = None,
) -> dict[str, Any]:
    """Return exact identities, displayed property defaults and Person choices.

    The same template/property selectors as native FSM preparation enforce field
    exclusions, supported input types, leading-field pairs and distinct model
    sources. No section name, owner attributes, creation request or approval is
    required merely to prepare intake. Subscriber options are not selections.
    """
    code = BUILDER._nonblank(profile_type).upper()
    profile_ids = {value: key for key, value in BUILDER.PROFILE_TYPES.items()}
    BUILDER.require(code in profile_ids, "Unsupported profile_type.")
    BUILDER.require(
        isinstance(template_name, str) and bool(template_name.strip()),
        "An exact template_name is required for metadata-populated intake.",
    )
    is_person = code == "PERSON"
    BUILDER.require(
        is_person or subscribers_payload is None,
        "Model profile sections do not support a subscriber catalog; omit subscribers metadata.",
    )
    request = {
        "target_profile_type_code": code,
        "target_profile_type_id": profile_ids[code],
        "template_name": template_name,
    }
    if person_section_context is not None:
        BUILDER.require(
            isinstance(person_section_context, str) and bool(person_section_context.strip()),
            "person_section_context must identify the exact selected Person section.",
        )
        request["person_section_context"] = person_section_context

    template_rows = _complete_items(templates_payload, "Template catalog")
    template = BUILDER.select_template(template_rows, request)
    # A template catalog is its own scoped source, not an inferred seeded row.
    BUILDER.require(
        template.get("ProfileTypeId") is not None and template.get("TemplateFlag") is not None,
        "The selected template must expose ProfileTypeId and TemplateFlag.",
        "catalog_or_metadata_mismatch",
    )
    content_type_id = int(template["ContentTypeId"])
    request["content_type_id"] = content_type_id
    property_rows = _complete_items(properties_payload, "Template properties")
    _check_scope(
        property_rows, label="Template properties", profile_id=5,
        section_id=int(template["SectionId"]), content_type_id=content_type_id,
    )

    parent = None
    if is_person:
        properties = BUILDER.select_properties(property_rows, request)
    else:
        parent_rows = _complete_items(person_sections_payload, "Person sections")
        _check_scope(parent_rows, label="Person sections", profile_id=1)
        parent = BUILDER.select_person_section(parent_rows, request, template)
        base_rows = _complete_items(person_properties_payload, "Selected Person properties")
        _check_scope(
            base_rows, label="Selected Person properties", profile_id=1,
            section_id=int(parent["SectionId"]), content_type_id=content_type_id,
        )
        properties = BUILDER.select_model_properties(property_rows, base_rows, request)

    content_context = BUILDER._content_context(request, template, properties)
    target_evidence = {"status": "unknown", "blocking": False,
                       "diagnostic": "optional_target_lookup_not_available"}
    if target_sections_payload is not None:
        try:
            target_rows = _complete_items(target_sections_payload, "Target sections")
            _check_scope(target_rows, label="Target sections", profile_id=profile_ids[code])
            target_evidence = {"status": "available", "blocking": False,
                               "diagnostic": "unnamed_draft_has_no_duplicate_disposition"}
        except MetadataError:
            target_evidence["diagnostic"] = "optional_target_lookup_incomplete_or_invalid"
    # Required template/parent metadata is separate from optional duplicate evidence.
    subscriber_choices = []
    if is_person:
        _complete_items(subscribers_payload, "Person subscriber catalog")
        catalog = BUILDER.subscriber_choices(subscribers_payload, content_type_id)
        subscriber_choices = [
            {
                "label": f"{choice['Name']} [{choice['SourceCode']}]",
                "code": choice["SourceCode"],
                "source_id": choice["SourceId"],
                "content_type_id": choice["ContentTypeId"],
            }
            for choice in catalog["choices"] if choice["selectable"]
        ]
        BUILDER.require(
            all(choice["code"].casefold() != "none" for choice in subscriber_choices),
            "A subscriber code conflicts with the workbook's None decision. Resolve this unsupported selection contract; do not treat it as approval for no assignments.",
            "catalog_or_metadata_mismatch",
        )
        BUILDER.require(
            len({choice["label"] for choice in subscriber_choices}) == len(subscriber_choices),
            "Subscriber dropdown labels are ambiguous; preserve the catalog and resolve distinct labels before intake.",
            "catalog_or_metadata_mismatch",
        )
        subscriber_choices.sort(key=lambda choice: (choice["label"], choice["code"]))

    return {
        "schema_version": 1,
        "target_profile_type_code": code,
        "target_profile_type_id": profile_ids[code],
        "template": dict(template),
        "parent": dict(parent) if parent is not None else None,
        "content_type_context_name": content_context,
        "properties": _decorate_properties(properties),
        "subscribers_applicable": is_person,
        "subscriber_choices": subscriber_choices,
        "target_duplicate_evidence": target_evidence,
    }
