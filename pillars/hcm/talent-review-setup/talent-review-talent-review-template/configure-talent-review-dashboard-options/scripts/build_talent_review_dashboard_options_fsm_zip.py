#!/usr/bin/env python3
"""Build a create-only Talent Review Dashboard Options FSM ZIP.

The builder is deliberately offline: it never reads credentials, calls Fusion,
or starts an import.  A caller must first resolve the authenticated user's
person number and rating-model codes through the task's declared lookup workflow.  The schema ZIP supplies
only the current target's CSV headers and FSM metadata; no data row from it is
copied to the generated package.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import tempfile
import zipfile
from decimal import Decimal, InvalidOperation
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET


METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
TEMPLATE_MEMBER = "HRR_DASHBOARD_TMPLS.csv"
METRIC_MEMBER = "ORA_HRR_TMPL_DASHB_METRIC_CONFIG.csv"
ANALYTIC_TYPE_MEMBER = "HRR_TMPL_ANALYTIC_TYPES.csv"
BOX_LABEL_MEMBER = "HRR_TMPL_ANLYT_BOX_LBLS.csv"
BOX_RATING_MEMBER = "HRR_TMPL_ANLYT_BOX_RATINGS.csv"
DISPLAY_PREF_MEMBER = "ORA_HRR_TMPL_DISPLAY_OPTN_PREFS.csv"
REQUIRED_CSV_MEMBERS = (
    TEMPLATE_MEMBER, METRIC_MEMBER, ANALYTIC_TYPE_MEMBER,
    BOX_LABEL_MEMBER, BOX_RATING_MEMBER, DISPLAY_PREF_MEMBER,
)
TASK_CODE = "HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS"
TALENT_REVIEW_TEMPLATE_TYPE = "ORA_HRR_TALENT_REVIEW_MEETING"
OPTION_CATALOG = Path(__file__).resolve().parents[1] / "references" / "data-option-fields.json"

METRICS = {
    "performance": {
        "label": "Performance",
        "metric_code": "PERFORMANCE_RATING",
        "dashboard_column_name": "PERF_RT_LVL_ID",
        "context_name": "PERFORMANCE_RATING",
        "var_context_name": "PERFORMANCE_RATING",
    },
    "potential": {
        "label": "Potential",
        "metric_code": "POTENTIAL",
        "dashboard_column_name": "POT_RT_LVL_ID",
        "context_name": "POTENTIAL",
        "var_context_name": "POTENTIAL",
    },
    "impact of loss": {
        "label": "Impact of Loss",
        "metric_code": "RISK_IMPACT_OF_LOSS",
        "dashboard_column_name": "IMPACT_LOSS_RT_LVL_ID",
        "context_name": "RISK",
        "var_context_name": "RISK",
    },
    "risk of loss": {
        "label": "Risk of Loss",
        "metric_code": "RISK_RISK_OF_LOSS",
        "dashboard_column_name": "RISK_LOSS_RT_LVL_ID",
        "context_name": "RISK",
        "var_context_name": "RISK",
    },
    "overall competencies rating": {
        "label": "Overall Competencies Rating",
        "metric_code": "SECTION_RATINGS_COMPETENCIES",
        "dashboard_column_name": "EXTN_METRIC_VALUE2",
        "context_name": "PERFORMANCE_RATING",
        "var_context_name": "COMPETENCY",
    },
    "overall goals rating": {
        "label": "Overall Goals Rating",
        "metric_code": "SECTION_RATINGS_GOALS",
        "dashboard_column_name": "EXTN_METRIC_VALUE1",
        "context_name": "PERFORMANCE_RATING",
        "var_context_name": "PERFORMANCE_RATING",
    },
    "talent score": {
        "label": "Talent Score",
        "metric_code": "TALENT_SCORE",
        "dashboard_column_name": "TALENT_SCORE_RT_LVL_ID",
        "context_name": "TALENT_SCORE",
        "var_context_name": "TALENT_SCORE",
    },
}


class PreparationError(ValueError):
    """A fail-closed request or package-contract error."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreparationError(message)


def text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def canonical_metric(value: Any) -> dict[str, str] | None:
    supplied = re.sub(r"\s+", " ", text(value))
    metric = METRICS.get(supplied.casefold())
    if metric is not None:
        return dict(metric)
    for suffix in (" rating", " metric"):
        if supplied.casefold().endswith(suffix):
            supplied = supplied[: -len(suffix)]
            break
    metric = METRICS.get(supplied.casefold())
    if metric is None:
        return None
    return dict(metric)


def custom_metric(label: str, section_id: str, slot: int) -> dict[str, str]:
    require(section_id, "Custom metrics require section_id after exact target profile-section resolution.")
    return {
        "label": label,
        "metric_code": f"SECTION_RATINGS_CUSTOM_{slot}",
        "dashboard_column_name": f"EXTN_METRIC_VALUE{slot}",
        "context_name": "CUSTOM_TALENT_RATING",
        "var_context_name": "CUSTOM_TALENT_RATING",
        "section_context": f"CUSTOM_TALENT_RATING_{section_id}",
        "section_id": section_id,
    }


def use_as_axis_flag(value: Any) -> str:
    flag = text(value or "Y").upper()
    require(flag in {"Y", "N"}, "use_as_axis_flag must be Y or N.")
    return flag


def optional_flag(value: Any, field: str) -> str:
    flag = text(value).upper()
    require(flag in {"", "Y", "N"}, f"{field} must be Y or N.")
    return flag


def explicit_flag(value: Any, field: str) -> str:
    flag = optional_flag(value, field)
    require(bool(flag), f"{field} must explicitly be Y or N.")
    return flag


def resolve_potential_assessment(evidence: Any) -> str:
    """Resolve complete caller-collected TR LOV pages; never perform network I/O."""
    require(isinstance(evidence, dict) and set(evidence) == {"reference", "target", "checked_at", "pages"},
            "potential_assessment requires reference, target, checked_at and complete current LOV pages.")
    target = urlsplit(text(evidence["target"]))
    require(target.scheme == "https" and target.hostname and not target.username and not target.password
            and target.path in {"", "/"} and not target.query and not target.fragment,
            "potential_assessment.target must be the configured HTTPS Fusion origin.")
    try:
        timestamp = datetime.fromisoformat(text(evidence["checked_at"]).replace("Z", "+00:00"))
        require(timestamp.tzinfo is not None, "Potential assessment checked_at must include a timezone.")
    except ValueError as exc:
        raise PreparationError("Potential assessment checked_at must be an ISO timestamp with timezone.") from exc
    reference = evidence["reference"]
    require(isinstance(reference, dict) and set(reference) == {"field", "value"},
            "Potential assessment reference requires field and value.")
    selectors = {"name": "Name", "code": "QuestionnaireCode", "id": "QuestionnaireId"}
    require(isinstance(reference["value"], (str, int)) and not isinstance(reference["value"], bool),
            "Potential assessment reference value must be text or an integer ID.")
    field, value = reference["field"], text(reference["value"])
    require(isinstance(field, str) and field in {*selectors, "untyped"} and value,
            "Potential assessment reference field must be name, code, id or untyped with a nonblank value.")
    pages = evidence["pages"]
    require(isinstance(pages, list) and pages, "Potential assessment LOV pages are missing.")
    rows, offset = [], 0
    seen_pages: set[str] = set()
    for index, page in enumerate(pages):
        require(isinstance(page, dict) and isinstance(page.get("items"), list)
                and page.get("offset") == offset and type(page.get("hasMore")) is bool,
                "Potential assessment LOV pagination is incomplete or malformed.")
        require(page["hasMore"] == (index < len(pages) - 1), "Potential assessment LOV pages must finish at hasMore=false.")
        require(not page["hasMore"] or bool(page["items"]), "Potential assessment LOV page does not advance.")
        fingerprint = json.dumps(page["items"], sort_keys=True)
        require(fingerprint not in seen_pages, "Potential assessment LOV returned a repeated page.")
        seen_pages.add(fingerprint)
        for row in page["items"]:
            require(isinstance(row, dict), "Potential assessment LOV contains a malformed row.")
            require(row.get("SubscriberCode", "TR") == "TR", "Potential assessment must belong to subscriber TR.")
            rows.append(row)
        offset += len(page["items"])
    fields = list(selectors.values()) if field == "untyped" else [selectors[field]]
    matches = [row for row in rows if any(text(row.get(key)) == value for key in fields)]
    require(len(matches) == 1, "Potential assessment must resolve exactly once by name, code or ID; clarify missing or ambiguous input.")
    match = matches[0]
    require(all(isinstance(match.get(key), (str, int)) and not isinstance(match.get(key), bool)
                and text(match[key]) for key in ["Name", "QuestionnaireId", "QuestionnaireCode"]),
            "Potential assessment LOV match must expose Name, QuestionnaireId and QuestionnaireCode; never substitute its ID for its code.")
    if "Status" in match:
        require(isinstance(match["Status"], str) and match["Status"] in {"A", "ACTIVE"},
                "Selected potential assessment is not active.")
    return text(match["QuestionnaireCode"])


def normalize_data_options(options: Any) -> dict[str, str]:
    """Expand global/group commands, then explicit field exceptions, for creation."""
    require(isinstance(options, dict) and set(options) <= {"all", "groups", "fields", "potential_assessment"},
            "data_options accepts only all, groups, fields and potential_assessment.")
    catalog = json.loads(OPTION_CATALOG.read_text(encoding="utf-8"))
    groups = catalog["groups"]
    fields = {f"{group}.{key}": item["column"] for group, items in groups.items() for key, item in items.items()}
    require(len(set(fields.values())) == len(fields), "Data option catalog contains duplicate CSV mappings.")
    group_flags, overrides = options.get("groups", {}), options.get("fields", {})
    require(isinstance(group_flags, dict) and set(group_flags) <= set(groups), "Unknown data option group.")
    require(isinstance(overrides, dict) and set(overrides) <= set(fields), "Unknown or unqualified data option field.")
    selected: dict[str, str] = {}
    code = ""
    if "all" in options:
        selected = {key: explicit_flag(options["all"], "data_options.all") for key in fields}
    for group, value in group_flags.items():
        flag = explicit_flag(value, f"data_options.groups.{group}")
        selected.update({f"{group}.{key}": flag for key in groups[group]})
    for key, value in overrides.items():
        selected[key] = explicit_flag(value, f"data_options.fields.{key}")
    for dependent, rule in catalog["dependencies"].items():
        if "requires" in rule:
            required = rule["requires"]
            if selected.get(required) == "N":
                require(selected.get(dependent) != "Y" or dependent not in overrides,
                        "Conflicting request: Proficiency cannot be enabled while Competency is disabled.")
                selected[dependent] = "N"
            require(selected.get(dependent) != "Y" or selected.get(required) == "Y",
                    "Enabling Proficiency requires Competency enabled; obtain the user's choice.")
        elif "requires_reference" in rule:
            evidence = options.get(rule["requires_reference"])
            if selected.get(dependent) == "Y":
                require(evidence is not None, "Enabling potential assessment requires a user-specified assessment by name, code or ID.")
                code = resolve_potential_assessment(evidence)
            else:
                require(evidence is None, "A potential assessment reference requires its action explicitly enabled.")
                code = ""
    result = {fields[key]: value for key, value in selected.items()}
    if code:
        result["QuestionnaireCode"] = code
    return result


LEVEL_FIELDS = {
    "numeric_rating", "rating_description", "rating_level_code", "rating_level_id",
    "rating_model_id", "rating_short_descr", "review_rating_descr",
}
LEVEL_SELECTORS = LEVEL_FIELDS - {"rating_model_id", "review_rating_descr"}


def numeric_rating(value: Any, context: str) -> Decimal:
    try:
        number = Decimal(text(value))
    except InvalidOperation as exc:
        raise PreparationError(f"{context}: numeric_rating must be a finite number.") from exc
    require(number.is_finite(), f"{context}: numeric_rating must be a finite number.")
    return number


def lookup_code(value: str, entries: Any, context: str) -> str:
    """Resolve an exact Meaning from lookup rows read by the upstream workflow."""
    require(isinstance(entries, list) and entries, f"{context}: live lookup rows are required.")
    matches = []
    for entry in entries:
        require(isinstance(entry, dict) and set(entry) <= {"lookup_code", "meaning"},
                f"{context}: invalid live lookup row.")
        code, meaning = text(entry.get("lookup_code")), text(entry.get("meaning"))
        require(code and meaning, f"{context}: live lookup rows require lookup_code and meaning.")
        if meaning == value:
            matches.append(code)
    require(len(matches) == 1,
            f"{context}: '{value}' has {len(matches)} exact case-sensitive lookup matches; expected one.")
    return matches[0]


def display_preferences(rows: list[Any], metrics: dict[str, Any], lookups: dict[str, Any]) -> list[dict[str, str]]:
    """Validate supplied levels and combine compatible color/shape assignments."""
    levels_by_metric: dict[str, list[dict[str, Any]]] = {}
    assignments: dict[tuple[str, str], dict[str, str]] = {}
    for index, entry in enumerate(rows, start=1):
        context = f"display_preferences[{index}]"
        require(isinstance(entry, dict) and set(entry) <= LEVEL_SELECTORS | {"metric_code", "color", "shape"},
                f"{context}: unsupported assignment fields.")
        metric_code = text(entry.get("metric_code"))
        require(metric_code in metrics, f"{context}: metric_code '{metric_code}' is not configured for this template.")
        metric = metrics[metric_code]
        context += f" metric '{metric['label']}'"
        require(metric["use_as_display_optn"] == "Y", f"{context}: UseAsDisplayOptn must be Y for level assignments.")
        if metric_code not in levels_by_metric:
            model_id = metric["rating_model_id"]
            require(model_id, f"{context}: the resolved rating_model_id is required.")
            levels = metric.get("rating_levels")
            require(isinstance(levels, list) and levels, f"{context}: live rating_levels are required.")
            seen_ids: set[str] = set()
            for level in levels:
                require(isinstance(level, dict) and set(level) <= LEVEL_FIELDS, f"{context}: invalid live rating-level row.")
                level_id = text(level.get("rating_level_id"))
                require(level_id and text(level.get("rating_model_id")) == model_id,
                        f"{context}: every live level must belong to rating_model_id {model_id}.")
                require(level_id not in seen_ids, f"{context}: duplicate live rating_level_id '{level_id}'.")
                seen_ids.add(level_id)
            levels_by_metric[metric_code] = levels
        selectors = {field: entry[field] for field in LEVEL_SELECTORS if text(entry.get(field))}
        require(selectors, f"{context}: supply a rating-level ID, code, description, short description, or numeric rating.")
        if "numeric_rating" in selectors:
            selectors["numeric_rating"] = numeric_rating(selectors["numeric_rating"], context)
        matches = []
        for level in levels_by_metric[metric_code]:
            if all(
                (text(level.get(field)) != "" and numeric_rating(level[field], context) == supplied)
                if field == "numeric_rating" else text(level.get(field)) == text(supplied)
                for field, supplied in selectors.items()
            ):
                matches.append(level)
        reference = ", ".join(f"{field}={text(value)}" for field, value in sorted(selectors.items()))
        require(len(matches) == 1,
                f"{context}: rating level ({reference}) has {len(matches)} exact matches in the selected model; expected one.")
        level_id = text(matches[0]["rating_level_id"])
        color, shape = text(entry.get("color")), text(entry.get("shape"))
        require(not color or re.fullmatch(r"#[0-9A-Fa-f]{6}", color) is not None,
                f"{context} level '{level_id}': color must use #RRGGBB format.")
        shape_code = lookup_code(shape, lookups.get("shapes"), f"{context} level '{level_id}' shape") if shape else ""
        if not color and not shape_code:
            continue
        key = (metric_code, level_id)
        assignment = assignments.setdefault(key, {"metric_code": metric_code, "rating_level_id": level_id, "color": "", "shape_code": ""})
        for field, value in (("color", color), ("shape_code", shape_code)):
            require(not value or not assignment[field] or assignment[field] == value,
                    f"{context} level '{level_id}': conflicting {field} assignments.")
            if value:
                assignment[field] = value
    return list(assignments.values())


def positive_dimension(value: Any, field: str, maximum: int) -> str:
    rendered = text(value)
    require(re.fullmatch(r"[1-9][0-9]*", rendered) is not None, f"{field} is required and must be a positive whole number.")
    require(int(rendered) <= maximum, f"{field} must not exceed {maximum}.")
    return rendered


def load_request(path: Path) -> dict[str, Any]:
    require(path.is_file(), f"Request file does not exist: {path}")
    try:
        request = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise PreparationError(f"Request is not valid JSON: {exc}") from exc
    require(isinstance(request, dict), "Request must be a JSON object.")
    return request


def validate_request(request: dict[str, Any]) -> dict[str, Any]:
    require(set(request) <= {"template", "metrics", "analytic_types", "box_labels", "box_ratings", "display_preferences", "display_option_lookups", "data_options", "all_display_options"}, "Unsupported top-level request fields (builder supports create only).")
    data_options = normalize_data_options(request.get("data_options", {}))
    all_display = explicit_flag(request["all_display_options"], "all_display_options") if "all_display_options" in request else "N"
    template = request.get("template")
    metrics = request.get("metrics")
    analytic_types = request.get("analytic_types", [])
    box_labels = request.get("box_labels", [])
    box_ratings = request.get("box_ratings", [])
    display_rows = request.get("display_preferences", [])
    display_lookups = request.get("display_option_lookups", {})
    require(isinstance(template, dict), "template must be an object.")
    require(isinstance(metrics, list), "metrics must be an array.")
    require(isinstance(analytic_types, list), "analytic_types must be an array.")
    require(isinstance(box_labels, list), "box_labels must be an array.")
    require(isinstance(box_ratings, list), "box_ratings must be an array.")
    require(isinstance(display_rows, list), "display_preferences must be an array.")
    require(isinstance(display_lookups, dict) and set(display_lookups) <= {"preferences", "shapes"}, "display_option_lookups must contain only preferences and shapes lookup arrays.")
    require(1 <= len(metrics) <= 7, "metrics must contain one through seven entries.")
    require(
        set(template) <= {"name", "person_number", "status", "maximum_records_allowed", "submission_threshold", "template_type"},
        "Unsupported template field.",
    )
    template_type = text(template.get("template_type")) or TALENT_REVIEW_TEMPLATE_TYPE
    require(template_type == TALENT_REVIEW_TEMPLATE_TYPE,
            "Only Talent Review templates are supported. This skill does not yet support creating Performance Calibration templates; "
            f"unsupported template.template_type: {template_type}.")
    name = text(template.get("name"))
    person_number = text(template.get("person_number"))
    require(name, "template.name is required.")
    require(person_number, "template.person_number is required after authenticated-user resolution.")
    maximum = template.get("maximum_records_allowed", 500)
    require(not isinstance(maximum, bool) and re.fullmatch(r"[1-9][0-9]*", text(maximum)) is not None,
            "template.maximum_records_allowed must be a positive whole number.")
    status = text(template.get("status") or "ACTIVE")
    normalized_metrics: list[dict[str, Any]] = []
    seen_labels: set[str] = set()
    seen_section_ids: set[str] = set()
    custom_slot = 3
    for index, entry in enumerate(metrics, start=1):
        require(isinstance(entry, dict), f"metrics[{index}] must be an object.")
        require(set(entry) <= {"label", "rating_model_code", "rating_model_id", "section_id", "use_as_axis_flag", "use_as_display_optn", "display_optn_pref", "rating_levels"}, f"metrics[{index}] has unsupported fields.")
        metric = canonical_metric(entry.get("label"))
        supplied_label = text(entry.get("label"))
        if metric is not None:
            require("section_id" not in entry, f"metrics[{index}].section_id is only valid for a custom metric.")
            duplicate_key = metric["label"]
            require(duplicate_key not in seen_labels, f"Duplicate predefined metric: {metric['label']}.")
        else:
            require(supplied_label, f"metrics[{index}].label is required.")
            section_id = text(entry.get("section_id"))
            require(section_id, f"metrics[{index}] custom metric '{supplied_label}' requires section_id after exact target profile-section resolution.")
            require(supplied_label not in seen_labels, f"Duplicate custom metric: {supplied_label}.")
            require(section_id not in seen_section_ids, f"Duplicate custom metric SectionId: {section_id}.")
            require(custom_slot <= 10, "At most eight custom metric slots (3 through 10) are available.")
            metric = custom_metric(supplied_label, section_id, custom_slot)
            seen_section_ids.add(section_id)
            custom_slot += 1
            duplicate_key = supplied_label
        seen_labels.add(duplicate_key)
        code = text(entry.get("rating_model_code"))
        require(code, f"metrics[{index}].rating_model_code is required after exact target resolution.")
        metric["rating_model_code"] = code
        metric["rating_model_id"] = text(entry.get("rating_model_id"))
        metric["use_as_axis_flag"] = use_as_axis_flag(entry.get("use_as_axis_flag"))
        metric["use_as_display_optn"] = optional_flag(entry.get("use_as_display_optn"), f"metrics[{index}].use_as_display_optn") or all_display
        preference = text(entry.get("display_optn_pref"))
        require(not preference or metric["use_as_display_optn"] == "Y", f"metrics[{index}] '{metric['label']}': DisplayOptnPref requires UseAsDisplayOptn Y.")
        require(not preference or preference in {"Colors", "Shapes"}, f"metrics[{index}] '{metric['label']}': display_optn_pref must be Colors or Shapes (case-sensitive).")
        metric["display_optn_pref"] = lookup_code(preference, display_lookups.get("preferences"), f"metrics[{index}] '{metric['label']}' preference") if preference else ""
        metric["rating_levels"] = entry.get("rating_levels", [])
        normalized_metrics.append(metric)
    metric_codes = {metric["metric_code"]: metric for metric in normalized_metrics}
    normalized_display_preferences = display_preferences(display_rows, metric_codes, display_lookups)
    normalized_analytic_types: list[dict[str, str]] = []
    seen_view_names: set[str] = set()
    seen_xy_pairs: set[tuple[str, str]] = set()
    seen_single_metrics: set[str] = set()
    for index, entry in enumerate(analytic_types, start=1):
        require(isinstance(entry, dict), f"analytic_types[{index}] must be an object.")
        require(
            set(entry) <= {"analytic_view_name", "analytic_view_mode", "horizontal_axis_metric_code", "vertical_axis_metric_code", "metric_code", "default_view_flag", "submit_box_assignment_flag", "view_column_count", "view_row_count", "horizontal_axis_categories", "vertical_axis_categories", "rating_levels"},
            f"analytic_types[{index}] has unsupported fields.",
        )
        view_name = text(entry.get("analytic_view_name"))
        require(view_name, f"analytic_types[{index}].analytic_view_name is required.")
        require(view_name not in seen_view_names, f"Duplicate analytic view name: {view_name}.")
        seen_view_names.add(view_name)
        mode = text(entry.get("analytic_view_mode")).upper()
        require(mode in {"XY", "TALENT_SCORE"}, f"analytic_types[{index}].analytic_view_mode must be XY or TALENT_SCORE.")
        default_flag = optional_flag(entry.get("default_view_flag"), f"analytic_types[{index}].default_view_flag")
        assignment_flag = optional_flag(entry.get("submit_box_assignment_flag"), f"analytic_types[{index}].submit_box_assignment_flag")
        if mode == "XY":
            require("metric_code" not in entry, f"analytic_types[{index}].metric_code must be blank for XY.")
            require("view_column_count" not in entry and "view_row_count" not in entry, f"analytic_types[{index}] view dimensions must be blank for XY.")
            horizontal = text(entry.get("horizontal_axis_metric_code"))
            vertical = text(entry.get("vertical_axis_metric_code"))
            require(horizontal in metric_codes, f"analytic_types[{index}] horizontal axis metric is not configured for this template.")
            require(vertical in metric_codes, f"analytic_types[{index}] vertical axis metric is not configured for this template.")
            require(horizontal != vertical, f"analytic_types[{index}] XY axes must reference different metrics.")
            require(metric_codes[horizontal]["use_as_axis_flag"] == "Y", f"analytic_types[{index}] horizontal axis metric is not enabled for axis use.")
            require(metric_codes[vertical]["use_as_axis_flag"] == "Y", f"analytic_types[{index}] vertical axis metric is not enabled for axis use.")
            pair = tuple(sorted((horizontal, vertical)))
            require(pair not in seen_xy_pairs, f"Duplicate XY view metric pair: {pair[0]} and {pair[1]}.")
            seen_xy_pairs.add(pair)
            def categories(value: Any, axis: str) -> list[dict[str, str]]:
                require(isinstance(value, list) and value, f"analytic_types[{index}].{axis}_axis_categories must contain the live resolved categories.")
                normalized: list[dict[str, str]] = []
                descriptions: set[str] = set()
                previous_boundary: float | None = None
                for category_index, category in enumerate(value, start=1):
                    require(isinstance(category, dict) and set(category) <= {"category_id", "category_name", "upper_boundary"}, f"analytic_types[{index}].{axis}_axis_categories[{category_index}] is invalid.")
                    category_id = text(category.get("category_id"))
                    category_name = text(category.get("category_name"))
                    boundary = text(category.get("upper_boundary"))
                    require(category_id and category_name and re.fullmatch(r"-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", boundary) is not None, f"analytic_types[{index}].{axis}_axis_categories[{category_index}] requires category_id, category_name, and numeric upper_boundary.")
                    require(category_name not in descriptions, f"analytic_types[{index}] has duplicate {axis} category name: {category_name}.")
                    numeric_boundary = float(boundary)
                    require(previous_boundary is None or numeric_boundary >= previous_boundary, f"analytic_types[{index}].{axis}_axis_categories must preserve ascending UpperBoundary order.")
                    previous_boundary = numeric_boundary
                    descriptions.add(category_name)
                    normalized.append({"category_id": category_id, "category_name": category_name, "upper_boundary": boundary})
                return normalized
            normalized_analytic_types.append({"analytic_view_name": view_name, "analytic_view_mode": mode, "horizontal_axis_code": horizontal, "vertical_axis_code": vertical, "default_view_flag": default_flag, "submit_box_assignment_flag": assignment_flag, "horizontal_axis_categories": categories(entry.get("horizontal_axis_categories"), "horizontal"), "vertical_axis_categories": categories(entry.get("vertical_axis_categories"), "vertical")})
        else:
            require("horizontal_axis_metric_code" not in entry and "vertical_axis_metric_code" not in entry, f"analytic_types[{index}] axis metrics must be blank for TALENT_SCORE.")
            metric_code = text(entry.get("metric_code"))
            require(metric_code in metric_codes, f"analytic_types[{index}] metric is not configured for this template.")
            require(metric_code not in seen_single_metrics, f"Duplicate TALENT_SCORE metric: {metric_code}.")
            seen_single_metrics.add(metric_code)
            rating_model_id = metric_codes[metric_code]["rating_model_id"]
            require(rating_model_id, f"analytic_types[{index}] requires the metric's resolved rating_model_id.")
            levels = entry.get("rating_levels", metric_codes[metric_code]["rating_levels"])
            require(isinstance(levels, list) and levels, f"analytic_types[{index}].rating_levels must contain live resolved rating levels.")
            normalized_levels: list[dict[str, str]] = []
            level_ids: set[str] = set()
            descriptions: set[str] = set()
            for level_index, level in enumerate(levels, start=1):
                require(isinstance(level, dict) and set(level) <= LEVEL_FIELDS, f"analytic_types[{index}].rating_levels[{level_index}] is invalid.")
                level_id = text(level.get("rating_level_id"))
                description = text(level.get("rating_description"))
                level_code = text(level.get("rating_level_code"))
                level_model_id = text(level.get("rating_model_id"))
                require(level_id and description and level_code and level_model_id == rating_model_id, f"analytic_types[{index}].rating_levels[{level_index}] must identify a level of rating_model_id {rating_model_id}.")
                require(level_id not in level_ids and description not in descriptions, f"analytic_types[{index}] has duplicate live rating-level identity.")
                level_ids.add(level_id)
                descriptions.add(description)
                normalized_levels.append({"rating_level_id": level_id, "rating_description": description, "rating_level_code": level_code})
            rows = positive_dimension(entry.get("view_row_count"), f"analytic_types[{index}].view_row_count", 5)
            columns = positive_dimension(entry.get("view_column_count"), f"analytic_types[{index}].view_column_count", 7)
            require(int(rows) * int(columns) <= len(normalized_levels), f"analytic_types[{index}] has more boxes than resolved rating levels.")
            normalized_analytic_types.append({"analytic_view_name": view_name, "analytic_view_mode": mode, "metric_code": metric_code, "rating_model_code": metric_codes[metric_code]["rating_model_code"], "rating_model_id": rating_model_id, "default_view_flag": default_flag, "submit_box_assignment_flag": assignment_flag, "view_column_count": columns, "view_row_count": rows, "rating_levels": normalized_levels})
    for mode in ("XY", "TALENT_SCORE"):
        require(
            any(item["analytic_view_mode"] == mode for item in normalized_analytic_types),
            f"At least one {mode} analytic view is required for this template.",
        )
    if normalized_analytic_types:
        explicit_defaults = [item for item in normalized_analytic_types if item["default_view_flag"] == "Y"]
        supplied_default_flags = [item for item in normalized_analytic_types if item["default_view_flag"]]
        if not explicit_defaults and not supplied_default_flags:
            normalized_analytic_types[0]["default_view_flag"] = "Y"
        else:
            require(len(explicit_defaults) == 1, "Exactly one analytic type must have default_view_flag Y.")
        for item in normalized_analytic_types:
            if not item["default_view_flag"]:
                item["default_view_flag"] = "N"
        for mode in ("XY", "TALENT_SCORE"):
            mode_items = [item for item in normalized_analytic_types if item["analytic_view_mode"] == mode]
            if mode_items:
                enabled = [item for item in mode_items if item["submit_box_assignment_flag"] == "Y"]
                require(len(enabled) == 1, f"Select exactly one {mode} analytic view with submit_box_assignment_flag Y.")
                for item in mode_items:
                    if not item["submit_box_assignment_flag"]:
                        item["submit_box_assignment_flag"] = "N"
    xy_views = {item["analytic_view_name"]: item for item in normalized_analytic_types if item["analytic_view_mode"] == "XY"}
    normalized_box_labels: list[dict[str, str]] = []
    labels_by_view: dict[str, list[dict[str, str]]] = {name: [] for name in xy_views}
    seen_box_cells: set[tuple[str, str, str]] = set()
    seen_box_label_values: set[tuple[str, str]] = set()
    for index, entry in enumerate(box_labels, start=1):
        require(isinstance(entry, dict) and set(entry) <= {"analytic_view_name", "horizontal_category_name", "vertical_category_name", "box_label", "boxcell_background_color"}, f"box_labels[{index}] is invalid.")
        view_name = text(entry.get("analytic_view_name"))
        horizontal_name = text(entry.get("horizontal_category_name"))
        vertical_name = text(entry.get("vertical_category_name"))
        label = text(entry.get("box_label"))
        color = text(entry.get("boxcell_background_color"))
        require(not color or re.fullmatch(r"#[0-9A-Fa-f]{6}", color) is not None,
                f"box_labels[{index}] view '{view_name}' cell '{horizontal_name}' / '{vertical_name}': boxcell_background_color must use #RRGGBB format.")
        require(view_name in xy_views, f"box_labels[{index}] references an unknown or non-XY analytic view.")
        require(horizontal_name and vertical_name and label, f"box_labels[{index}] requires axis category names and box_label.")
        view = xy_views[view_name]
        horizontal = [item for item in view["horizontal_axis_categories"] if item["category_name"] == horizontal_name]
        vertical = [item for item in view["vertical_axis_categories"] if item["category_name"] == vertical_name]
        require(len(horizontal) == 1 and len(vertical) == 1, f"box_labels[{index}] category names do not match the resolved categories for {view_name}.")
        cell = (view_name, horizontal_name, vertical_name)
        require(cell not in seen_box_cells, f"Duplicate box label cell for {view_name}: {horizontal_name} / {vertical_name}.")
        label_key = (view_name, label)
        require(label_key not in seen_box_label_values, f"Duplicate BoxLabel for {view_name}: {label}.")
        seen_box_cells.add(cell)
        seen_box_label_values.add(label_key)
        sequence = view["vertical_axis_categories"].index(vertical[0]) * len(view["horizontal_axis_categories"]) + view["horizontal_axis_categories"].index(horizontal[0]) + 1
        row = {"analytic_view_name": view_name, "box_sequence": str(sequence), "box_label": label, "boxcell_background_color": color}
        labels_by_view[view_name].append(row)
        normalized_box_labels.append(row)
    for view_name, view in xy_views.items():
        expected = len(view["horizontal_axis_categories"]) * len(view["vertical_axis_categories"])
        require(len(labels_by_view[view_name]) == expected, f"{view_name} requires exactly {expected} BoxLabel entries for its resolved XY category matrix.")
    normalized_box_labels.sort(key=lambda item: (item["analytic_view_name"], int(item["box_sequence"])))
    single_views = {item["analytic_view_name"]: item for item in normalized_analytic_types if item["analytic_view_mode"] == "TALENT_SCORE"}
    normalized_box_ratings: list[dict[str, str]] = []
    ratings_by_view: dict[str, list[dict[str, str]]] = {name: [] for name in single_views}
    seen_rating_cells: set[tuple[str, str, str]] = set()
    seen_rating_levels: set[tuple[str, str]] = set()
    for index, entry in enumerate(box_ratings, start=1):
        require(isinstance(entry, dict) and set(entry) <= {"analytic_view_name", "row", "column", "rating_description", "boxcell_background_color"}, f"box_ratings[{index}] is invalid.")
        view_name = text(entry.get("analytic_view_name"))
        row = text(entry.get("row"))
        column = text(entry.get("column"))
        description = text(entry.get("rating_description"))
        color = text(entry.get("boxcell_background_color"))
        require(not color or re.fullmatch(r"#[0-9A-Fa-f]{6}", color) is not None,
                f"box_ratings[{index}] view '{view_name}' row {row}, column {column}: boxcell_background_color must use #RRGGBB format.")
        require(view_name in single_views, f"box_ratings[{index}] references an unknown or non-TALENT_SCORE analytic view.")
        require(re.fullmatch(r"[1-9][0-9]*", row) is not None and re.fullmatch(r"[1-9][0-9]*", column) is not None and description, f"box_ratings[{index}] requires positive UI row, column, and rating_description.")
        view = single_views[view_name]
        require(int(row) <= int(view["view_row_count"]) and int(column) <= int(view["view_column_count"]), f"box_ratings[{index}] UI row or column is outside {view_name}'s grid.")
        cell = (view_name, row, column)
        require(cell not in seen_rating_cells, f"Duplicate box rating cell for {view_name}: row {row}, column {column}.")
        matches = [level for level in view["rating_levels"] if level["rating_description"] == description]
        require(len(matches) == 1, f"box_ratings[{index}] rating_description does not match a resolved rating level for {view_name}.")
        level = matches[0]
        level_key = (view_name, level["rating_level_id"])
        require(level_key not in seen_rating_levels, f"Duplicate rating level for {view_name}: {description}.")
        seen_rating_cells.add(cell)
        seen_rating_levels.add(level_key)
        sequence = (int(view["view_row_count"]) - int(row)) * int(view["view_column_count"]) + int(column)
        rating = {"analytic_view_name": view_name, "box_sequence": str(sequence), "rating_level_code": level["rating_level_code"], "rating_model_code": view["rating_model_code"], "boxcell_background_color": color}
        ratings_by_view[view_name].append(rating)
        normalized_box_ratings.append(rating)
    for view_name, view in single_views.items():
        expected = int(view["view_row_count"]) * int(view["view_column_count"])
        require(len(ratings_by_view[view_name]) == expected, f"{view_name} requires exactly {expected} Box Rating entries for its configured grid.")
    normalized_box_ratings.sort(key=lambda item: (item["analytic_view_name"], int(item["box_sequence"])))
    return {
        "template": {
            "name": name,
            "template_type": template_type,
            "person_number": person_number,
            "status": status,
            "maximum_records_allowed": str(maximum),
            "submission_threshold": text(template.get("submission_threshold")),
            "data_options": data_options,
        },
        "metrics": normalized_metrics,
        "analytic_types": normalized_analytic_types,
        "box_labels": normalized_box_labels,
        "box_ratings": normalized_box_ratings,
        "display_preferences": normalized_display_preferences,
    }


def source_members(schema_zip: Path) -> tuple[dict[str, list[str]], bytes]:
    require(schema_zip.is_file(), f"Schema ZIP does not exist: {schema_zip}")
    try:
        with zipfile.ZipFile(schema_zip) as archive:
            names = archive.namelist()
            require(METADATA_MEMBER in names, f"Schema ZIP is missing {METADATA_MEMBER}.")
            headers: dict[str, list[str]] = {}
            for name in names:
                if not name.casefold().endswith(".csv"):
                    continue
                reader = csv.reader(io.TextIOWrapper(archive.open(name), encoding="utf-8-sig", newline=""))
                header = next(reader, None)
                require(header, f"Schema ZIP member {name} has no CSV header.")
                headers[name] = header
            for member in REQUIRED_CSV_MEMBERS:
                require(member in headers, f"Schema ZIP is missing {member}.")
            return headers, archive.read(METADATA_MEMBER)
    except zipfile.BadZipFile as exc:
        raise PreparationError(f"Schema ZIP is invalid: {schema_zip}") from exc


def row_for_header(header: list[str], values: dict[str, str]) -> list[str]:
    missing = sorted(set(values) - set(header))
    require(not missing, "Schema ZIP lacks required columns: " + ", ".join(missing))
    return [values.get(column, "") for column in header]


def sanitized_metadata(source: bytes) -> bytes:
    """Preserve the FSM schema declaration while removing export-instance state."""
    try:
        root = ET.fromstring(source)
    except ET.ParseError as exc:
        raise PreparationError("Schema ZIP has invalid FSM metadata XML.") from exc
    metadata = root.find("MigrationProcessCSVMetadataVORow")
    require(metadata is not None, "Schema ZIP FSM metadata has no process row.")
    object_name = metadata.find("ObjectShortName")
    require(object_name is not None and text(object_name.text) == TASK_CODE,
            f"Schema ZIP FSM metadata is not for {TASK_CODE}.")
    for tag, value in {
        "ProcessId": "-999",
        "ProcessName": "TalentReviewDashboardOptions",
        "ProcessDescription": "TalentReviewDashboardOptions",
        "ProcessDate": "",
        "ProcessEnv": "",
        "ProcessStartDate": "",
        "ProcessEndDate": "",
        "SubmittedBy": "",
        "ESSRequestId": "",
    }.items():
        element = metadata.find(tag)
        if element is not None:
            element.text = value
    scope = metadata.find("MigrationProcessScopeValueCSVMetadata")
    if scope is not None:
        for child in list(scope):
            scope.remove(child)
        scope.set("null", "true")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def template_row(template: dict[str, Any], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "Name": template["name"],
        "ViewInstanceName": "DashboardTemplateVO",
        "GroupingKey": template["name"],
        "MaxMarkersAllowed": template["maximum_records_allowed"],
        "PersonNumber": template["person_number"],
        "TemplateStatusCode": template["status"],
        "TemplateType": template["template_type"],
        "PopulationSizeForEss": template["submission_threshold"],
        **template["data_options"],
    })


def metric_row(template_name: str, metric: dict[str, str], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "HRR_DASHBOARD_TMPLS.Name": template_name,
        "Name": template_name,
        "MetricCode": metric["metric_code"],
        "ViewInstanceName": "TemplateMetricConfig",
        "GroupingKey": f"{template_name},{metric['metric_code']},{metric['label']}",
        "DashboardColumnName": metric["dashboard_column_name"],
        "ContextName": metric["context_name"],
        "RatingModelCode": metric["rating_model_code"],
        "Label": metric["label"],
        "SectionContext": metric.get("section_context", ""),
        "VarContextName": metric["var_context_name"],
        "UseAsAxisFlag": metric["use_as_axis_flag"],
        "UseAsDisplayOptn": metric["use_as_display_optn"],
        "DisplayOptnPref": metric["display_optn_pref"],
    })


def analytic_type_row(template_name: str, analytic_type: dict[str, str], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "HRR_DASHBOARD_TMPLS.Name": template_name,
        "AnalyticTypeCode": "BOX_CHART",
        "Name": template_name,
        "AnalyticViewName": analytic_type["analytic_view_name"],
        "ViewInstanceName": "TemplateAnalyticType",
        "GroupingKey": f"{template_name},{analytic_type['analytic_view_name']}",
        "HorizontalAxisCode": analytic_type.get("horizontal_axis_code", ""),
        "VerticalAxisCode": analytic_type.get("vertical_axis_code", ""),
        "AnalyticViewMode": analytic_type["analytic_view_mode"],
        "DefaultViewFlag": analytic_type["default_view_flag"],
        "MetricCode": analytic_type.get("metric_code", ""),
        "SubmitBoxAsgnmntFlag": analytic_type["submit_box_assignment_flag"],
        "ViewColumnCount": analytic_type.get("view_column_count", ""),
        "ViewRowCount": analytic_type.get("view_row_count", ""),
    })


def box_label_row(template_name: str, box_label: dict[str, str], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "HRR_DASHBOARD_TMPLS.Name": template_name,
        "HRR_TMPL_ANALYTIC_TYPES.AnalyticTypeCode": "BOX_CHART",
        "HRR_TMPL_ANALYTIC_TYPES.Name": template_name,
        "HRR_TMPL_ANALYTIC_TYPES.AnalyticViewName": box_label["analytic_view_name"],
        "BoxSequence": box_label["box_sequence"],
        "Name": template_name,
        "AnalyticViewName": box_label["analytic_view_name"],
        "ViewInstanceName": "TemplateAnalyticBoxLabel",
        "GroupingKey": f"{template_name},{box_label['analytic_view_name']},{box_label['box_sequence']}",
        "BoxLabel": box_label["box_label"],
        "BoxcellBackgroundColor": box_label["boxcell_background_color"],
        "AnalyticTypeCode": "BOX_CHART",
    })


def box_rating_row(template_name: str, box_rating: dict[str, str], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "HRR_DASHBOARD_TMPLS.Name": template_name,
        "HRR_TMPL_ANALYTIC_TYPES.AnalyticTypeCode": "BOX_CHART",
        "HRR_TMPL_ANALYTIC_TYPES.Name": template_name,
        "HRR_TMPL_ANALYTIC_TYPES.AnalyticViewName": box_rating["analytic_view_name"],
        "BoxSequence": box_rating["box_sequence"],
        "Name": template_name,
        "AnalyticViewName": box_rating["analytic_view_name"],
        "ViewInstanceName": "TemplateAnalyticBoxRating",
        "GroupingKey": f"{template_name},{box_rating['analytic_view_name']},{box_rating['box_sequence']}",
        "RatingLevelCode": box_rating["rating_level_code"],
        "AnalyticTypeCode": "BOX_CHART",
        "RatingModelCode": box_rating["rating_model_code"],
        "BoxcellBackgroundColor": box_rating["boxcell_background_color"],
    })


def display_preference_row(template_name: str, preference: dict[str, str], header: list[str]) -> list[str]:
    return row_for_header(header, {
        "HRR_DASHBOARD_TMPLS.Name": template_name,
        "Name": template_name,
        "ViewInstanceName": "TemplateDisplayOptionPreferences",
        "GroupingKey": f"{template_name},{preference['metric_code']},{preference['rating_level_id']}",
        "DisplayOptnType": preference["metric_code"],
        "MetricCode": preference["metric_code"],
        "DisplayOptnValue": preference["rating_level_id"],
        "DisplayValueColor": preference["color"],
        "DisplayValueShape": preference["shape_code"],
        "Roldisplayoptnvalue": "#null",
        "Ioldisplayoptnvalue": "#null",
    })


def prepare(request: dict[str, Any], schema_zip: Path, output: Path, *, dry_run: bool = False) -> dict[str, Any]:
    normalized = validate_request(request)
    headers, metadata = source_members(schema_zip)
    metadata = sanitized_metadata(metadata)
    rows = {
        TEMPLATE_MEMBER: [template_row(normalized["template"], headers[TEMPLATE_MEMBER])],
        METRIC_MEMBER: [metric_row(normalized["template"]["name"], metric, headers[METRIC_MEMBER]) for metric in normalized["metrics"]],
    }
    if normalized["analytic_types"]:
        require(ANALYTIC_TYPE_MEMBER in headers, f"Schema ZIP is missing {ANALYTIC_TYPE_MEMBER}.")
        rows[ANALYTIC_TYPE_MEMBER] = [
            analytic_type_row(normalized["template"]["name"], analytic_type, headers[ANALYTIC_TYPE_MEMBER])
            for analytic_type in normalized["analytic_types"]
        ]
    if normalized["box_labels"]:
        require(BOX_LABEL_MEMBER in headers, f"Schema ZIP is missing {BOX_LABEL_MEMBER}.")
        rows[BOX_LABEL_MEMBER] = [box_label_row(normalized["template"]["name"], box_label, headers[BOX_LABEL_MEMBER]) for box_label in normalized["box_labels"]]
    if normalized["box_ratings"]:
        require(BOX_RATING_MEMBER in headers, f"Schema ZIP is missing {BOX_RATING_MEMBER}.")
        rows[BOX_RATING_MEMBER] = [box_rating_row(normalized["template"]["name"], box_rating, headers[BOX_RATING_MEMBER]) for box_rating in normalized["box_ratings"]]
    if normalized["display_preferences"]:
        rows[DISPLAY_PREF_MEMBER] = [display_preference_row(normalized["template"]["name"], preference, headers[DISPLAY_PREF_MEMBER]) for preference in normalized["display_preferences"]]
    result = {
        "status": "planned" if dry_run else "prepared",
        "task_code": TASK_CODE,
        "template_name": normalized["template"]["name"],
        "metric_count": len(normalized["metrics"]),
        "analytic_type_count": len(normalized["analytic_types"]),
        "box_label_count": len(normalized["box_labels"]),
        "box_rating_count": len(normalized["box_ratings"]),
        "display_preference_count": len(normalized["display_preferences"]),
        "csv_members": sorted(headers),
    }
    require(not output.exists(), f"Destination already exists; choose a new candidate path: {output}")
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for member in sorted(headers):
            stream = io.StringIO(newline="")
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(headers[member])
            writer.writerows(rows.get(member, []))
            archive.writestr(member, stream.getvalue().encode("utf-8"))
        archive.writestr(METADATA_MEMBER, metadata)
    if dry_run:
        return result
    output.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete archive. link() fails if another writer has
    # created the destination since preflight; an existing candidate is never replaced.
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".tr-dashboard-", suffix=".tmp", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(payload.getvalue())
        os.link(temporary_path, output)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a Talent Review Dashboard Options FSM ZIP without Fusion connectivity.")
    parser.add_argument("--request", required=True, type=Path, help="Normalized create-only request JSON with resolved person_number values.")
    parser.add_argument("--schema-zip", required=True, type=Path, help="Comparable same-target FSM export used only for headers and metadata.")
    parser.add_argument("--output", required=True, type=Path, help="New destination FSM ZIP; existing files are never overwritten.")
    parser.add_argument("--dry-run", action="store_true", help="Validate request and schema without writing a ZIP.")
    args = parser.parse_args(argv)
    try:
        result = prepare(load_request(args.request), args.schema_zip, args.output, dry_run=args.dry_run)
    except PreparationError as exc:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation", "message": str(exc)}), file=sys.stderr)
        return 2
    except OSError as exc:
        print(json.dumps({"status": "blocked", "failure_class": "artifact_persistence", "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
