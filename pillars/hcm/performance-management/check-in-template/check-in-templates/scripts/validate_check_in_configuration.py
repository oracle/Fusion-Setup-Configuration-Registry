#!/usr/bin/env python3
"""Normalize explicit Check-In intent and validate the actual planned/imported data.

No language parsing, target discovery, or live writes occur here. An orchestrator
extracts structured business intent and obtains prerequisite evidence separately.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

_archive_spec = importlib.util.spec_from_file_location(
    "performance_management_foreign_keys",
    Path(__file__).resolve().parents[3] / "performance-management-common/scripts/validate_performance_management_foreign_keys.py",
)
_archive = importlib.util.module_from_spec(_archive_spec)
sys.modules[_archive_spec.name] = _archive
_archive_spec.loader.exec_module(_archive)

TASK_CODE = "ORA_MANAGE_CHECK_IN_TEMPLATES"
PROFILE_OWNER = "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
ELIGIBILITY_OWNER = "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
TOUCHPOINTS_PROFILE = "ORA_HRE_ENABLE_TOUCHPOINTS"
REDWOOD_PROFILE = "ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED"
MANAGER_TYPES_PROFILE = "ORA_HRE_SUPPORTED_MANAGER_TYPES"
TEMPLATE_TYPES = {"ORA_PERFORMANCE", "ORA_TOUCHPOINTS"}
REDWOOD_TOPIC_FIELDS = {"AnytimeFeedbackFlag", "RequestedFeedbackFlag", "CompetencyFlag",
                       "PositionProfileCompetencyFlag", "JobProfileCompetencyFlag",
                       "DevelopedSkillFlag", "DevelopingSkillFlag"}
CALENDAR_PROFILE = "ORA_HRA_REAL_TIME_CALENDAR_INTEGRATION_OPTION"
CALENDAR_MEANING = "Microsoft Office Calendar"
CALENDAR_MEANINGS = ("Microsoft 365 Calendar", CALENDAR_MEANING)
MAX_EVIDENCE_AGE_SECONDS = 3600
ROOT_CSV_BASENAME = "ORA_HRA_CHECK_IN_TEMPLATE.csv"
SKILL_FIELDS = {"developed": "DevelopedSkillFlag", "developing": "DevelopingSkillFlag"}
ROLE_FIELDS = {
    "worker": ("WorkerQuestionnaireId", "ShowMarkAsDoneForWkrQstnrFlag", "MgrCanViewWkrQstnrFlag", "WkrQstnrScoringFlag"),
    "manager": ("ManagerQuestionnaireId", "ShowMarkAsDoneForMgrQstnrFlag", "WkrCanViewMgrQstnrFlag", "MgrQstnrScoringFlag"),
}
NATIVE_ROLE_FIELDS = {
    "worker": ("QuestionnaireId", "WorkerQuestionnaire", "WkrQstnrSubscriberCode"),
    "manager": ("ManagerQuestionnaireId", "ManagerQuestionnaire", "MgrQstnrSubscriberCode"),
}
SCORE_FIELDS = {
    "worker": ("MgrCanViewWkrScoresFlag", "WkrCanViewWkrScoresFlag"),
    "manager": ("MgrCanViewMgrScoresFlag", "WkrCanViewMgrScoresFlag"),
}
HIDE_FIELDS = {"worker": "HideWkrQstnrUntilWkrMarksAsDoneFlag", "manager": "HideMgrQstnrUntilMgrMarksAsDoneFlag"}
NATIVE_INTENT_FLAGS = {
    "WorkerCanCreateFlag", "ManagerCanCreateFlag", "WorkerCanDeleteFlag", "ManagerCanDeleteFlag",
    "PerformanceGoalsFlag", "PerfGoalsAutoPopulateFlag", "DevelopmentGoalsFlag", "DevGoalsAutoPopulateFlag",
    "GeneralDiscussionTopicFlag", "CompetencyFlag", "NudgesFlag", "AnytimeFeedbackFlag", "RequestedFeedbackFlag",
    "IncludeInPerfDocFlag", "AllReviewPeriodsFlag", "TopicsPriorCheckInsFlag", "AllowTranscriptFlag",
    "StoreTranscriptFlag", "ShowConsentForTranscriptFlag", *SCORE_FIELDS["worker"], *SCORE_FIELDS["manager"],
}
NATIVE_INTENT_TEXT = {"AllManagerTypesCode", "ManagerTypes", "Comments"}
NATIVE_INTENT_FIELDS = NATIVE_INTENT_FLAGS | NATIVE_INTENT_TEXT | {"OpenTopicsNoOfMonths"}
KNOWN_FLAGS = NATIVE_INTENT_FLAGS | {"CalendarInviteFlag", "QuestionnaireFlag", "TeamSyncFlag", *SKILL_FIELDS.values(), *HIDE_FIELDS.values(), *(x for role in ROLE_FIELDS.values() for x in role[1:])}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    _require(isinstance(value, Mapping), label + " must be an object.")
    return value


def _bool(value: Any, label: str) -> bool:
    _require(type(value) is bool, label + " must be a Boolean.")
    return value


def _yn(value: Any) -> str | None:
    if type(value) is bool:
        return "Y" if value else "N"
    if isinstance(value, str) and value in ("Y", "N"):
        return value
    return None


def _null(value: Any) -> bool:
    return value is None or value in ("", "#null")


def _positive_id(value: Any) -> bool:
    return (type(value) is int and value > 0) or (isinstance(value, str) and value.isdecimal() and int(value) > 0)


def _sha256(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(x in "0123456789abcdef" for x in value)


def _manager_codes(value: Any) -> tuple[str, ...]:
    _require(isinstance(value, str), "ManagerTypes must be a native comma-delimited string.")
    codes = tuple(x.strip() for x in value.split(","))
    _require(bool(codes) and all(re.fullmatch(r"[A-Z][A-Z0-9_]*", x) is not None for x in codes) and len(codes) == len(set(codes)), "ManagerTypes contains blank, malformed, or duplicate manager codes.")
    return codes


def _native_intent(value: Any) -> dict[str, Any]:
    records = _mapping(value, "template_fields")
    _require(set(records) <= NATIVE_INTENT_FIELDS, "template_fields contains an unsupported native field; use declared questionnaire/calendar/skills controls instead of aliases.")
    result = {}
    for field, raw in records.items():
        record = _mapping(raw, "Native field intent")
        _require(set(record) == {"value", "source_ref"} and _text(record.get("source_ref")), "Every native field intent requires value and its own source_ref.")
        intended = record["value"]
        if field in NATIVE_INTENT_FLAGS:
            _require(_yn(intended) is not None, field + " requires a Boolean or Y/N value.")
            intended = _yn(intended)
        elif field == "AllManagerTypesCode":
            _require(intended in ("ORA_HRA_ALL_MANAGER_TYPES", "ORA_HRA_SPECIFIC_MANAGER_TYPES"), "Invalid native AllManagerTypesCode intent.")
        elif field == "ManagerTypes":
            intended = None if _null(intended) else ",".join(_manager_codes(intended))
        elif field == "OpenTopicsNoOfMonths":
            _require(_null(intended) or (type(intended) is int and intended > 0), "OpenTopicsNoOfMonths requires a positive integer or null.")
            intended = None if _null(intended) else intended
        else:
            _require(isinstance(intended, str) and len(intended) <= 4000, "Comments must be text with at most 4000 characters.")
        result[field] = intended
    return result


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def question_content_sha256(questions: Any) -> str:
    """Bind complete, ordered question shapes, rather than a loose content label."""
    _require(isinstance(questions, list) and bool(questions), "Enabled questionnaires require explicit question shapes.")
    for value in questions:
        item = _mapping(value, "Question")
        _require(set(item) <= {"text", "type", "choices", "required"}, "Question contains an unsupported field.")
        _require(_text(item.get("text")), "Question text is required.")
        _require(item.get("type") in ("TEXT", "1CHOICE", "MULTCHOICE", "NONE"), "Unsupported question type.")
        if "required" in item:
            _bool(item["required"], "Question required")
        if item["type"] in ("1CHOICE", "MULTCHOICE"):
            choices = item.get("choices")
            _require(isinstance(choices, list) and len(choices) >= 2 and all(_text(x) for x in choices), "Choice questions require two or more explicit choices.")
            _require(len(choices) == len(set(choices)), "Duplicate question choices.")
        else:
            _require("choices" not in item, "Non-choice question contains choices.")
    return hashlib.sha256(_canonical(questions)).hexdigest()


def _questionnaire_selector(value: Any) -> dict[str, Any]:
    selector = dict(_mapping(value, "existing_questionnaire"))
    _require(set(selector) <= {"name", "id", "subscriber_code"} and bool({"name", "id"} & set(selector)), "existing_questionnaire requires a name or ID and only supports name, id, and subscriber_code.")
    for field in ("name", "subscriber_code"):
        if field in selector:
            _require(_text(selector[field]), "Existing questionnaire " + field + " must be nonempty text.")
    if "id" in selector:
        _require(_positive_id(selector["id"]), "Existing questionnaire ID must be a positive numeric identity.")
    return selector


def _matches_questionnaire_selector(candidate: Mapping[str, Any], selector: Mapping[str, Any]) -> bool:
    return all(
        (_positive_id(candidate.get(field)) and int(candidate[field]) == int(value))
        if field == "id" else candidate.get(field) == value
        for field, value in selector.items()
    )


def _eligibility_intent(value: Any) -> list[dict[str, Any]]:
    _require(isinstance(value, list), "eligibility_profiles must be an array.")
    result, names, ids = [], set(), set()
    for raw in value:
        spec = dict(_mapping(raw, "Eligibility profile intent"))
        _require(set(spec) <= {"name", "id", "mode", "required", "source_ref", "fusion_elpro_setup_xlsx"}, "Unsupported eligibility profile intent field.")
        _require(_text(spec.get("source_ref")), "Eligibility profile intent requires source_ref.")
        spec.setdefault("mode", "reference")
        _require(spec["mode"] in ("reference", "create"), "Eligibility mode must be reference or explicitly requested create.")
        _require("name" in spec or "id" in spec, "Eligibility reference requires an exact name or ID.")
        if "name" in spec:
            _require(_text(spec["name"]) and spec["name"] not in names, "Eligibility profile names must be nonempty and distinct.")
            names.add(spec["name"])
        _require(spec["mode"] != "create" or "name" in spec, "Requested eligibility creation requires an exact name.")
        spec["required"] = _bool(spec.get("required", False), "Eligibility Required")
        if "id" in spec:
            _require(spec["mode"] == "reference" and _positive_id(spec["id"]) and int(spec["id"]) not in ids, "Eligibility reference ID must be positive and distinct; create intent cannot supply an ID.")
            ids.add(int(spec["id"]))
        if "fusion_elpro_setup_xlsx" in spec:
            _require(spec["mode"] == "create" and _text(spec["fusion_elpro_setup_xlsx"]), "Only create intent accepts the end-user workbook path.")
        result.append(spec)
    return result


def normalize_requirements(requirements: Mapping[str, Any]) -> dict[str, Any]:
    """Return inferred fields without overwriting explicitly scoped business choices.

    Create applies safe questionnaire defaults. Update checks only roles/features
    expressly present in the request; it does not reset unrelated existing data.
    """
    requirements = _mapping(requirements, "requirements")
    global_calendar = requirements.get("calendar_intent", "none")
    _require(global_calendar in ("none", "ics", "automated_outlook"), "Invalid global calendar intent.")
    operation = requirements.get("operation", "create")
    _require(operation in ("create", "update"), "Unsupported Check-In operation.")
    items = requirements.get("templates")
    _require(isinstance(items, list) and bool(items), "requirements.templates must be a nonempty array.")
    result = {"operation": operation, "calendar_intent": global_calendar, "templates": []}
    keys: set[str] = set()
    for value in items:
        item = copy.deepcopy(dict(_mapping(value, "Template requirement")))
        key = item.get("key")
        _require(_text(key) and key not in keys, "Template keys must be nonempty and unique.")
        _require(_text(item.get("source_ref")), "Template intent requires source_ref.")
        keys.add(key)
        for field in ("name", "population", "purpose"):
            if field in item:
                _require(_text(item[field]), field + " must be nonempty text.")
        calendar = item.get("calendar_intent", global_calendar)
        _require(calendar in ("none", "ics", "automated_outlook"), "Invalid template calendar intent.")
        item["calendar_intent"] = calendar
        fields: dict[str, Any] = {}
        if "name" in item:
            fields["Name"] = item["name"]
        elif operation == "create":
            label = " - ".join(item.get(x, "") for x in ("population", "purpose") if item.get(x))
            _require(bool(label), "Unnamed new templates require a population or purpose for a name suggestion.")
            item["suggested_name"] = label + " Check-In"
            fields["Name"] = item["suggested_name"]
        if calendar == "automated_outlook":
            fields["CalendarInviteFlag"] = "Y"
        fields.update(_native_intent(item.get("template_fields", {})))
        item["eligibility_profiles"] = _eligibility_intent(item.get("eligibility_profiles", []))
        roles = _mapping(item.get("questionnaires", {}), "questionnaires")
        _require(set(roles) <= set(ROLE_FIELDS), "Unknown questionnaire participant role.")
        item["questionnaires"] = {}
        for role in ROLE_FIELDS:
            if operation == "update" and role not in roles:
                continue
            role_spec = copy.deepcopy(dict(_mapping(roles.get(role, {"enabled": False}), role + " questionnaire")))
            enabled = _bool(role_spec.get("enabled"), role + " enabled")
            id_field, mark_field, visible_field, scoring_field = ROLE_FIELDS[role]
            if enabled:
                _require(_text(role_spec.get("source_ref")), "Questionnaire content requires source_ref.")
                if "existing_questionnaire" in role_spec:
                    role_spec["existing_questionnaire"] = _questionnaire_selector(role_spec["existing_questionnaire"])
                _require("questions" in role_spec or "existing_questionnaire" in role_spec, "Enabled questionnaires require explicit question shapes or an existing_questionnaire selector.")
                # Content hashes are derived from actual shapes, never from an
                # unresolved name or a caller's asserted digest.
                role_spec.pop("content_sha256", None)
                if "questions" in role_spec:
                    role_spec["content_sha256"] = question_content_sha256(role_spec["questions"])
                visible = _bool(role_spec.get("visible_to_other_role", True), role + " visibility")
                scoring = _bool(role_spec.get("scoring", False), role + " scoring")
                mark_done = _bool(role_spec.get("show_mark_as_done", True), role + " Mark as Done")
                hide = _bool(role_spec.get("hide_until_done", False), role + " delayed disclosure")
                _require(not hide or visible, "Delayed disclosure cannot be enabled when reciprocal visibility is disabled.")
                fields.update({mark_field: "Y" if mark_done else "N", visible_field: "Y" if visible else "N", scoring_field: "Y" if scoring else "N", HIDE_FIELDS[role]: "Y" if hide else "N"})
                for score_field in SCORE_FIELDS[role]:
                    if not scoring:
                        _require(fields.get(score_field, "N") == "N", "Score display cannot be enabled for an unscored questionnaire.")
                    fields.setdefault(score_field, "N")
            else:
                _require(all(fields.get(x, "N") == "N" for x in SCORE_FIELDS[role]), "Disabled questionnaire roles cannot display scores.")
                fields.update({mark_field: "N", visible_field: "N", scoring_field: "N", HIDE_FIELDS[role]: "N", **{x: "N" for x in SCORE_FIELDS[role]}})
                fields[id_field] = None
            item["questionnaires"][role] = role_spec
        if operation == "create" or set(roles) == set(ROLE_FIELDS):
            fields["QuestionnaireFlag"] = "Y" if any(x["enabled"] for x in item["questionnaires"].values()) else "N"
        elif any(x["enabled"] for x in item["questionnaires"].values()):
            fields["QuestionnaireFlag"] = "Y"
        if "include_skills" in item:
            include = _bool(item["include_skills"], "include_skills")
            categories = item.get("skill_categories", list(SKILL_FIELDS) if include else [])
            _require(isinstance(categories, list) and all(x in SKILL_FIELDS for x in categories) and len(categories) == len(set(categories)), "Invalid skill_categories.")
            _require(bool(categories) == include, "Skill categories conflict with include_skills.")
            item["skill_categories"] = categories
            fields.update({field: "Y" if category in categories else "N" for category, field in SKILL_FIELDS.items()})
        else:
            _require("skill_categories" not in item, "skill_categories requires include_skills.")
        item["expected_fields"] = fields
        result["templates"].append(item)
    return result


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _evidence_valid(value: Any, environment: str, now: datetime) -> bool:
    if not isinstance(value, Mapping) or value.get("verified") is not True or value.get("target_environment") != environment or not _text(value.get("source_ref")):
        return False
    try:
        timestamp = datetime.fromisoformat(value["verified_at"].replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            return False
        age = (now - timestamp.astimezone(timezone.utc)).total_seconds()
        return 0 <= age <= MAX_EVIDENCE_AGE_SECONDS
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def _effective_profile(records: list[Mapping[str, Any]], code: str, environment: str, now: datetime) -> Any:
    matches = [x for x in records if x.get("profile_option") == code]
    if (len(matches) == 1 and _evidence_valid(matches[0], environment, now)
            and matches[0].get("value_source") == "effective"):
        return matches[0].get("effective_value")
    return None


def _validate_feature_dependencies(fields: Mapping[str, Any], key: str, operation: str,
                                   profiles: list[Mapping[str, Any]], states: list[Mapping[str, Any]],
                                   managers: list[Mapping[str, Any]], manager_requested: bool,
                                   environment: str, now: datetime, issue: Any) -> None:
    """Evaluate supplied final native fields; no feature is enabled by this gate."""
    topics = any(_yn(fields.get(x)) == "Y" for x in REDWOOD_TOPIC_FIELDS)
    specific = fields.get("AllManagerTypesCode") == "ORA_HRA_SPECIFIC_MANAGER_TYPES" and _yn(fields.get("TeamSyncFlag")) != "Y"
    template_type = fields.get("TemplateTypeCode")
    if _null(template_type) and operation == "update":
        matches = [x for x in states if x.get("template_key") == key]
        if len(matches) == 1 and _evidence_valid(matches[0], environment, now):
            template_type = matches[0].get("template_type")
    if template_type not in TEMPLATE_TYPES:
        if operation == "create" or topics or specific or not _null(template_type):
            issue("TEMPLATE_TYPE_NOT_RESOLVED", "Resolve the template type before evaluating applicable feature dependencies.", key, "TemplateTypeCode", dependency=True)
        return

    if specific and (manager_requested or template_type == "ORA_TOUCHPOINTS"):
        try:
            selected_codes = _manager_codes(fields.get("ManagerTypes"))
        except ValueError:
            selected_codes = ()  # The native invariant reports malformed inputs.
        for code in selected_codes:
            matched = [x for x in managers if x.get("code") == code and x.get("lookup_type") == "PER_SUPERVISOR_TYPE"]
            if not (len(matched) == 1 and _evidence_valid(matched[0], environment, now)):
                issue("MANAGER_TYPE_NOT_RESOLVED", "The proposed specific manager code requires one exact current target PER_SUPERVISOR_TYPE lookup match.", key, "ManagerTypes", dependency=True,
                      action={"skill_id": "core.fusion-api.apps-common.lookups", "operation": "resolve_exact", "lookup_type": "PER_SUPERVISOR_TYPE", "code": code})

    def require_profile(code: str, valid: bool, message: str) -> None:
        if not valid:
            issue("PROFILE_OPTION_NOT_READY", message, key, dependency=True,
                  action={"skill_id": PROFILE_OWNER, "operation": "resolve_effective", "profile_option": code})

    if template_type == "ORA_TOUCHPOINTS":
        require_profile(TOUCHPOINTS_PROFILE, _effective_profile(profiles, TOUCHPOINTS_PROFILE, environment, now) == "Y",
                        "Touchpoints requires a verified effective enablement value of Y; do not enable it automatically.")
        if specific:
            supported = _effective_profile(profiles, MANAGER_TYPES_PROFILE, environment, now)
            try:
                allowed = None if supported == "ALL" else set(_manager_codes(supported.upper())) if isinstance(supported, str) else set()
                selected = set(_manager_codes(fields.get("ManagerTypes")))
                valid = allowed is None or bool(allowed) and selected <= allowed
            except ValueError:
                valid = False
            require_profile(MANAGER_TYPES_PROFILE, valid,
                            "Specific Touchpoints manager types must be allowed by the effective supported-manager-types profile and resolve through PER_SUPERVISOR_TYPE.")
    elif topics:
        require_profile(REDWOOD_PROFILE, _effective_profile(profiles, REDWOOD_PROFILE, environment, now) == "Y",
                        "Selected Performance feedback, competency, or skills topics require verified effective Redwood enablement.")


def _validate_eligibility_dependencies(specs: list[dict[str, Any]], records: list[Mapping[str, Any]],
                                     key: str, environment: str, now: datetime, issue: Any) -> None:
    for spec in specs:
        matches = [x for x in records if x.get("template_key") == key
                   and ("name" not in spec or x.get("name") == spec["name"])
                   and ("id" not in spec or _positive_id(x.get("id")) and int(x["id"]) == int(spec["id"]))]
        selected = matches[0] if len(matches) == 1 else {}
        ready = (_evidence_valid(selected, environment, now) and _positive_id(selected.get("id")) and _text(selected.get("name"))
                 and type(selected.get("match_count")) is int and selected["match_count"] == 1
                 and selected.get("stat_cd") == "A" and selected.get("asmt_to_use_cd") == "APS"
                 and selected.get("profile_type") == "PRTP")
        if spec["mode"] == "create":
            ready = ready and _text(selected.get("creation_result_ref"))
        if not ready:
            # A create request allows a provider handoff, not a mutation or an
            # assertion that the profile is absent. The provider owns preflight.
            action = {"skill_id": ELIGIBILITY_OWNER, "operation": "prepare_requested_create" if spec["mode"] == "create" else "resolve_existing",
                      "required": spec["required"], "source_ref": spec["source_ref"]}
            for field in ("name", "id", "fusion_elpro_setup_xlsx"):
                if field in spec:
                    action[field] = spec[field]
            issue("ELIGIBILITY_PROFILE_NOT_RESOLVED", "Resolve one active compatible eligibility profile. Requested creation uses the owning Eligibility Profiles workflow and its workbook/approval gates; never create from a missing reference alone.", key, dependency=True, action=action)


def _section_resource_key(value: Any, identity: int) -> tuple[str, int | None] | None:
    """Bind a returned scalar/composite Fusion key to its numeric identity."""
    if not isinstance(value, str) or re.fullmatch(r"[0-9]+(?:,[0-9]+)?", value) is None:
        return None
    parts = value.split(",")
    if int(parts[0]) != identity or identity <= 0 or (len(parts) == 2 and int(parts[1]) <= 0):
        return None
    return value, int(parts[1]) if len(parts) == 2 else None


def _skill_subscriptions_valid(skills: Mapping[str, Any]) -> bool:
    mappings = skills.get("subscriber_mappings", [])
    subscriptions = skills.get("section_subscriptions", [])
    if not isinstance(mappings, list) or not isinstance(subscriptions, list):
        return False
    codes: set[str] = set()
    for semantic in ("Performance Management", "Skill Center"):
        hits = [x for x in mappings if isinstance(x, Mapping) and x.get("semantic") == semantic and _text(x.get("code"))]
        if len(hits) != 1:
            return False
        codes.add(hits[0]["code"])
    if len(codes) != 2:
        return False

    rest_mode = skills.get("source_type") == "profile_types_rest"
    rest = skills.get("rest_evidence", {})
    owner_base = "/hcmRestApi/resources/11.13.18.05/talentProfileTypes/"
    owner_key = None
    owner_paths: set[str] = set()
    if "rest_evidence" in skills and not rest_mode:
        return False
    if rest_mode:
        if not isinstance(rest, Mapping):
            return False
        owner_key = _section_resource_key(rest.get("owner_resource_key", "1"), 1)
        if owner_key is None:
            return False
        owner_paths = {owner_base + "1", owner_base + owner_key[0]}
        if not isinstance(rest, Mapping) or not (
            _positive_id(rest.get("profile_type_id")) and int(rest["profile_type_id"]) == 1
            and rest.get("profile_type_code") == "PERSON"
            and rest.get("owner_resource") in owner_paths
            and rest.get("sections_resource") in {path + "/child/contentSections" for path in owner_paths}
            and _positive_id(rest.get("content_type_id"))
            and _text(rest.get("content_type_context_name"))
            and all(rest.get(flag) is True for flag in (
                "sections_pagination_complete", "content_type_verified",
                "subscriber_catalog_verified", "capabilities_verified",
            ))
        ):
            return False

    seen: set[int] = set()
    intersection = False
    for row in subscriptions:
        if not isinstance(row, Mapping) or row.get("content_type") != "Skill" or row.get("profile_type") != "PERSON" or row.get("active") is not True:
            return False
        sid, subscribed = row.get("section_id"), row.get("subscriber_codes")
        if not _positive_id(sid) or not isinstance(subscribed, list) or not all(_text(x) for x in subscribed):
            return False
        identity = int(sid)
        # One complete record per section; aliases and split records cannot
        # manufacture an intersection by merging unproven assignments.
        if identity in seen or len(subscribed) != len(set(subscribed)):
            return False
        seen.add(identity)
        if rest_mode:
            bound_keys = "owner_resource_key" in rest
            if ("section_resource_key" in row) != bound_keys:
                return False
            section_key = _section_resource_key(row.get("section_resource_key", str(identity)), identity)
            if section_key is None or section_key[1] != owner_key[1]:
                return False
            if not (
                _positive_id(row.get("profile_type_id")) and int(row["profile_type_id"]) == 1
                and _positive_id(row.get("content_type_id")) and int(row["content_type_id"]) == int(rest["content_type_id"])
                and row.get("subscribers_resource") in {path + "/child/contentSections/" + section_key[0] + "/child/subscribers" for path in owner_paths}
                and row.get("subscribers_pagination_complete") is True
            ):
                return False
        intersection = intersection or codes <= set(subscribed)
    return intersection


def _actual_templates(context: Mapping[str, Any], requirements: Mapping[str, Any],
                      archive_bytes: bytes | None = None) -> tuple[dict[str, dict[str, Any]], set[str]]:
    archive = context.get("archive")
    if archive is None:
        _require(context["stage"] == "planning", "Import/functional validation requires the exact CSV archive.")
        values = context.get("templates")
        _require(isinstance(values, list), "Planning templates must be an array.")
        result: dict[str, dict[str, Any]] = {}
        for value in values:
            item = _mapping(value, "Planned template")
            _require(_text(item.get("key")) and item["key"] not in result, "Duplicate or invalid planned template key.")
            result[item["key"]] = dict(_mapping(item.get("fields"), "Template fields"))
        return result, set().union(*(set(x) for x in result.values())) if result else set()
    archive = _mapping(archive, "archive")
    _require(_text(archive.get("path")), "Archive path is required.")
    path = Path(archive["path"])
    # Live sessions supply the captured ZIP; never reopen a load source.
    if archive_bytes is None:
        archive_bytes = _archive.read_zip_bytes(path)
    _require(isinstance(archive_bytes, bytes), "Captured archive must contain bytes.")
    archive_bytes = _archive.read_zip_bytes(archive_bytes)
    digest = hashlib.sha256(archive_bytes).hexdigest()
    _require(archive.get("sha256") == digest, "Archive SHA-256 does not match the exact candidate bytes.")
    member = archive.get("templates_member")
    _require(_text(member) and Path(member).name == ROOT_CSV_BASENAME, "Archive templates_member must name the native ORA_HRA_CHECK_IN_TEMPLATE.csv root.")
    mapping = _mapping(archive.get("field_mapping", {}), "archive.field_mapping")
    _require(all(_text(k) and _text(v) for k, v in mapping.items()), "Invalid exported field mapping.")
    _require(all(k == v or (k == "WorkerQuestionnaireId" and v == "QuestionnaireId") for k, v in mapping.items()), "Native exported fields require identity mapping; only WorkerQuestionnaireId to QuestionnaireId is a supported alias.")
    _require(not any(x.lower() == "includeskillflag" for x in (*mapping.keys(), *mapping.values())), "includeSkillFlag is not an exported Check-In field.")
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zipped:
        names = zipped.namelist()
        _require(len(names) == len(set(names)), "Duplicate archive member names.")
        _require(sum(Path(name).name == ROOT_CSV_BASENAME for name in names) == 1, "The native Check-In root member must occur exactly once.")
    roots: dict[str, tuple[list[str], list[dict[str, str]]]] = {}
    for name, header, rows in _archive.csv_members(archive_bytes):
        if "Name" in header and "CalendarInviteFlag" in header:
            _require(len(header) == len(set(header)), "Duplicate template CSV headers.")
            _require(all(None not in row and all(value is not None for value in row.values()) for row in rows), "Malformed template CSV rows.")
            roots[name] = (header, rows)
    _require(len(roots) == 1 and member in roots, "The declared template member must be the sole Check-In root CSV; shadow roots are invalid.")
    header, rows = roots[member]
    key_field = archive.get("key_field")
    _require(key_field == "Name" and key_field in header and mapping.get("Name", "Name") == "Name", "Archive key_field must be the native Name field, not a shadow key.")
    identities = _mapping(archive.get("template_keys"), "archive.template_keys")
    _require(set(identities) == {x["key"] for x in requirements["templates"]} and all(_text(x) for x in identities.values()), "Archive template keys must cover the exact intent scope.")
    _require(len(set(identities.values())) == len(identities), "Duplicate archive template identities.")
    by_id: dict[str, dict[str, str]] = {}
    for row in rows:
        identity = row[key_field]
        _require(_text(identity) and identity not in by_id, "Duplicate or empty imported template identity.")
        by_id[identity] = row
    _require(set(by_id) == set(identities.values()), "Imported root rows must match the exact reviewed template scope.")
    result = {}
    for key, identity in identities.items():
        raw = by_id[identity]
        fields = dict(raw)
        if "QuestionnaireId" in raw:
            fields["WorkerQuestionnaireId"] = raw["QuestionnaireId"]
        for canonical, exported in mapping.items():
            _require(exported in header, "Mapped field is absent from exported CSV headers: " + exported)
            fields[canonical] = raw[exported]
        result[key] = fields
    return result, set(header)


def _validate_native_invariants(fields: Mapping[str, Any], key: str, issue: Any) -> None:
    """Validate supplied values even when their business intent was not selected.

    Unselected update values receive no defaults. Missing optional fields remain
    absent, while contradictory supplied dependent values always block.
    """
    for field in KNOWN_FLAGS & set(fields):
        if not _null(fields[field]) and _yn(fields[field]) is None:
            issue("NATIVE_FIELD_INVALID", "Native flag requires Boolean or Y/N semantics.", key, field)
    for field, maximum in (("Name", 400), ("Comments", 4000)):
        if field in fields and not (isinstance(fields[field], str) and len(fields[field]) <= maximum):
            issue("NATIVE_FIELD_INVALID", "Native text field has an invalid type or length.", key, field)
    resets = {
        "WkrQstnrScoringFlag": SCORE_FIELDS["worker"],
        "MgrQstnrScoringFlag": SCORE_FIELDS["manager"],
        "PerformanceGoalsFlag": ("PerfGoalsAutoPopulateFlag",),
        "DevelopmentGoalsFlag": ("DevGoalsAutoPopulateFlag",),
        "MgrCanViewWkrQstnrFlag": (HIDE_FIELDS["worker"],),
        "WkrCanViewMgrQstnrFlag": (HIDE_FIELDS["manager"],),
        "AllowTranscriptFlag": ("StoreTranscriptFlag", "ShowConsentForTranscriptFlag"),
        "QuestionnaireFlag": (*SCORE_FIELDS["worker"], *SCORE_FIELDS["manager"], *HIDE_FIELDS.values(), *(x for role in ROLE_FIELDS.values() for x in role[1:])),
    }
    for controller, dependents in resets.items():
        if _yn(fields.get(controller)) == "N":
            for dependent in dependents:
                if dependent in fields and _yn(fields[dependent]) != "N":
                    issue("DEPENDENT_INVARIANT_VIOLATION", controller + "=N requires " + dependent + "=N.", key, dependent)
    if _yn(fields.get("QuestionnaireFlag")) == "N":
        for names in NATIVE_ROLE_FIELDS.values():
            for field in names:
                if field in fields and not _null(fields[field]):
                    issue("DEPENDENT_INVARIANT_VIOLATION", "Disabled questionnaires cannot retain native association references.", key, field)
    if _yn(fields.get("TopicsPriorCheckInsFlag")) == "N" and not _null(fields.get("OpenTopicsNoOfMonths")):
        issue("DEPENDENT_INVARIANT_VIOLATION", "Disabled prior topics require OpenTopicsNoOfMonths=null.", key, "OpenTopicsNoOfMonths")
    if "OpenTopicsNoOfMonths" in fields and not _null(fields["OpenTopicsNoOfMonths"]):
        if not _positive_id(fields["OpenTopicsNoOfMonths"]):
            issue("NATIVE_FIELD_INVALID", "OpenTopicsNoOfMonths requires a positive integer.", key, "OpenTopicsNoOfMonths")
    if _yn(fields.get("TopicsPriorCheckInsFlag")) == "Y" and _null(fields.get("OpenTopicsNoOfMonths")):
        issue("DEPENDENT_INVARIANT_VIOLATION", "Enabled prior topics require a positive OpenTopicsNoOfMonths.", key, "OpenTopicsNoOfMonths")
    if "AllManagerTypesCode" in fields and _yn(fields.get("TeamSyncFlag")) != "Y":
        mode = fields["AllManagerTypesCode"]
        if mode == "ORA_HRA_ALL_MANAGER_TYPES":
            if not _null(fields.get("ManagerTypes")):
                issue("DEPENDENT_INVARIANT_VIOLATION", "All manager types requires ManagerTypes=null.", key, "ManagerTypes")
        elif mode == "ORA_HRA_SPECIFIC_MANAGER_TYPES":
            try:
                _manager_codes(fields.get("ManagerTypes"))
            except ValueError as error:
                issue("DEPENDENT_INVARIANT_VIOLATION", str(error), key, "ManagerTypes")
        else:
            issue("NATIVE_FIELD_INVALID", "AllManagerTypesCode must be a documented native selection.", key, "AllManagerTypesCode")


def validate_final_data(final_data: Mapping[str, Any], *, evaluated_at: datetime | None = None,
                        archive_bytes: bytes | None = None) -> list[dict[str, Any]]:
    """Return structured findings; error severity blocks the requested stage."""
    issues: list[dict[str, Any]] = []
    stage = final_data.get("stage") if isinstance(final_data, Mapping) else None

    def issue(code: str, message: str, key: str | None = None, field: str | None = None, dependency: bool = False, action: dict[str, Any] | None = None) -> None:
        value = {"code": code, "message": message, "severity": "warning" if dependency and stage == "planning" else "error", "stage": stage}
        if key is not None:
            value["template_key"] = key
        if field is not None:
            value["field"] = field
        if action is not None:
            value["action"] = action
        issues.append(value)

    try:
        context = _mapping(final_data, "Check-In configuration")
        _require(type(context.get("contract_version")) is int and context["contract_version"] == 1, "contract_version must be 1.")
        _require(stage in ("planning", "import", "functional"), "Unknown validation stage.")
        environment = context.get("target_environment")
        _require(_text(environment), "target_environment is required.")
        requirements = normalize_requirements(context.get("requirements"))
        evidence = _mapping(context.get("evidence", {}), "evidence")
        actual, header = _actual_templates(context, requirements, archive_bytes)
        _require(set(actual) == {x["key"] for x in requirements["templates"]}, "Actual template keys must match reviewed intent exactly.")
        now = _now() if evaluated_at is None else evaluated_at
        _require(isinstance(now, datetime) and now.tzinfo is not None and now.utcoffset() is not None, "evaluated_at must be a timezone-aware datetime.")
        now = now.astimezone(timezone.utc)
        if stage == "functional":
            archive = context["archive"]
            provenance = archive.get("provenance", {})
            if not (_evidence_valid(provenance, environment, now) and provenance.get("kind") in ("target_export", "target_readback") and provenance.get("sha256") == archive["sha256"]):
                issue("FUNCTIONAL_READBACK_NOT_VERIFIED", "Functional readiness requires a fresh target export/readback-derived native CSV archive, not the originally submitted import payload.")
        questionnaires = evidence.get("questionnaires", [])
        _require(isinstance(questionnaires, list) and all(isinstance(x, Mapping) for x in questionnaires), "Questionnaire evidence must be an array of objects.")
        manager_evidence = evidence.get("manager_types", [])
        _require(isinstance(manager_evidence, list) and all(isinstance(x, Mapping) for x in manager_evidence), "Manager-type evidence must be an array of objects.")
        collections = {}
        for name in ("profile_options", "template_states", "eligibility_profiles"):
            records = evidence.get(name, [])
            _require(isinstance(records, list) and all(isinstance(x, Mapping) for x in records), name + " evidence must be an array of objects.")
            collections[name] = records
        for item in requirements["templates"]:
            key, fields = item["key"], actual[item["key"]]
            _require(not any(str(x).lower() == "includeskillflag" for x in fields), "includeSkillFlag must not be invented in template data.")
            for field, expected in item["expected_fields"].items():
                got = fields.get(field)
                if field in KNOWN_FLAGS:
                    matches = _yn(got) == expected
                elif expected is None:
                    matches = _null(got)
                elif field == "ManagerTypes":
                    try:
                        matches = set(_manager_codes(got)) == set(_manager_codes(expected))
                    except ValueError:
                        matches = False
                elif field == "OpenTopicsNoOfMonths":
                    matches = str(got) == str(expected)
                else:
                    matches = got == expected
                if not matches:
                    issue("INTENT_FIELD_MISMATCH", "Actual configuration must contain the inferred or explicitly requested value.", key, field)
            _validate_native_invariants(fields, key, issue)
            native_intent = item.get("template_fields", {})
            _validate_feature_dependencies(fields, key, requirements["operation"], collections["profile_options"], collections["template_states"], manager_evidence,
                                           bool({"ManagerTypes", "AllManagerTypesCode"} & set(native_intent)), environment, now, issue)
            _validate_eligibility_dependencies(item["eligibility_profiles"], collections["eligibility_profiles"], key, environment, now, issue)
            if item["calendar_intent"] == "automated_outlook":
                calendar = evidence.get("calendar", {})
                meanings = calendar.get("value_meanings", {}) if isinstance(calendar, Mapping) else {}
                stored = calendar.get("effective_value") if isinstance(calendar, Mapping) else None
                meaning = meanings.get(stored, stored) if isinstance(meanings, Mapping) and isinstance(stored, str) else None
                if not (_evidence_valid(calendar, environment, now) and calendar.get("profile_option") == CALENDAR_PROFILE and meaning in CALENDAR_MEANINGS):
                    issue("CALENDAR_PROFILE_NOT_READY", "Automated Outlook scheduling requires a verified effective Microsoft 365 Calendar or Microsoft Office Calendar profile value.", key, dependency=True, action={"skill_id": PROFILE_OWNER, "operation": "resolve_effective", "profile_option": CALENDAR_PROFILE, "meaning": CALENDAR_MEANINGS[0], "accepted_meanings": list(CALENDAR_MEANINGS)})
                steps = calendar.get("external_steps", []) if isinstance(calendar, Mapping) else []
                complete = isinstance(steps, list) and bool(steps) and all(isinstance(x, Mapping) and _text(x.get("key")) and _text(x.get("source_ref")) and x.get("verified") is True for x in steps) and calendar.get("external_steps_complete") is True
                if not complete:
                    issue("CALENDAR_EXTERNAL_STEPS_INCOMPLETE", "Office365 agent and other declared external integration steps remain incomplete; template configuration alone does not establish scheduling readiness.", key, dependency=True, action={"operation": "complete_office365_agent_handoff"})
                    if stage == "import":
                        issues[-1]["severity"] = "warning"
            for role, spec in item["questionnaires"].items():
                if not spec["enabled"]:
                    for reference in NATIVE_ROLE_FIELDS[role]:
                        if reference in fields and not _null(fields[reference]):
                            issue("INTENT_FIELD_MISMATCH", "Disabled questionnaire associations must be cleared rather than retaining native role references.", key, reference)
                    continue
                selector = spec.get("existing_questionnaire")
                # role identifies the template's assignment slot, not an
                # Oracle questionnaire eligibility property. Legacy role_valid
                # assertions do not replace or restrict current target evidence.
                matches = []
                for candidate in questionnaires:
                    if candidate.get("template_key") != key or candidate.get("role") != role:
                        continue
                    if selector is not None:
                        if (_matches_questionnaire_selector(candidate, selector)
                                and _evidence_valid(candidate, environment, now)
                                and candidate.get("active") is True):
                            matches.append(candidate)
                        continue
                    digest = question_content_sha256(candidate.get("questions"))
                    _require("content_sha256" not in candidate or candidate["content_sha256"] == digest, "Questionnaire evidence digest differs from its actual target question shapes.")
                    if digest == spec["content_sha256"]:
                        matches.append(candidate)
                valid = len(matches) == 1 and _evidence_valid(matches[0], environment, now) and matches[0].get("active") is True and type(matches[0].get("match_count")) is int and matches[0]["match_count"] == 1
                selected = matches[0] if valid else {}
                identity = selected.get("id")
                valid = valid and _positive_id(identity) and _text(selected.get("name")) and _text(selected.get("subscriber_code"))
                if valid and selector is not None:
                    try:
                        digest = question_content_sha256(selected.get("questions"))
                    except (TypeError, ValueError):
                        # An incomplete lookup can remain pending in planning;
                        # import still requires complete target question shapes.
                        valid = False
                    else:
                        _require("content_sha256" not in selected or selected["content_sha256"] == digest, "Questionnaire evidence digest differs from its actual target question shapes.")
                        valid = "content_sha256" not in spec or spec["content_sha256"] == digest
                if not valid:
                    action = {"skill_id": "hcm.hcm-tool.questionnaire", "operation": "resolve_existing" if selector is not None else "resolve_or_prepare_create", "role": role, "source_ref": spec["source_ref"]}
                    if selector is not None:
                        action["existing_questionnaire"] = copy.deepcopy(selector)
                    if "content_sha256" in spec:
                        action["content_sha256"] = spec["content_sha256"]
                    message = "Resolve one exact active existing questionnaire for the selected template role and read its complete content; do not create a replacement from its name alone." if selector is not None else "Resolve an exact active questionnaire for the stated role and complete question content, or prepare the missing questionnaire through HCM Tool."
                    issue("QUESTIONNAIRE_NOT_RESOLVED", message, key, dependency=True, action=action)
                else:
                    id_field = ROLE_FIELDS[role][0]
                    native_id, name_field, subscriber_field = NATIVE_ROLE_FIELDS[role]
                    configured_id = fields.get(id_field, fields.get(native_id))
                    association_matches = str(configured_id) == str(identity) if not _null(configured_id) else fields.get(name_field) == selected["name"] and fields.get(subscriber_field) == selected["subscriber_code"]
                    if not _null(fields.get(name_field)) or not _null(fields.get(subscriber_field)):
                        association_matches = association_matches and fields.get(name_field) == selected["name"] and fields.get(subscriber_field) == selected["subscriber_code"]
                    if not association_matches:
                        issue("QUESTIONNAIRE_ID_MISMATCH", "Imported questionnaire identity differs from exact verified role/content evidence.", key, id_field)
                    if selected.get("scored") is not spec.get("scoring", False):
                        issue("QUESTIONNAIRE_SCORING_MISMATCH", "Questionnaire scoring must match the stated intent and verified target; scoring is not inferred from content.", key, ROLE_FIELDS[role][3], dependency=True)
            if item.get("include_skills") is True:
                skills = evidence.get("skills", {})
                ready = _evidence_valid(skills, environment, now) and _skill_subscriptions_valid(skills)
                if not ready:
                    issue("SKILLS_SUBSCRIPTIONS_NOT_READY", "Skills in Skills Center requires an active Person Skill section with both verified subscriber assignments; REST evidence must bind complete reads to the exact owner and section.", key, dependency=True, action={"skill_id": "hcm.hcm-tool.profile-types-and-content-section-configuration", "operation": "verify_or_prepare_missing_skill_section"})
                exported = skills.get("export_mapping", {}) if isinstance(skills, Mapping) else {}
                field_names = exported.get("field_names", []) if isinstance(exported, Mapping) else []
                expected_names = set(SKILL_FIELDS.values())
                mapping_ready = isinstance(field_names, list) and all(_text(x) for x in field_names) and len(field_names) == len(set(field_names)) and set(field_names) == expected_names and exported.get("source") == "verified_export" and _text(exported.get("member")) and _sha256(exported.get("archive_sha256"))
                archive = context.get("archive")
                if isinstance(archive, Mapping):
                    mapping_ready = mapping_ready and exported["archive_sha256"] == archive["sha256"] and exported["member"] == archive["templates_member"] and expected_names <= header and all(archive.get("field_mapping", {}).get(x, x) == x for x in expected_names)
                if not mapping_ready:
                    issue("SKILLS_EXPORT_MAPPING_UNVERIFIED", "Verify DevelopedSkillFlag and DevelopingSkillFlag against the actual exported root CSV; do not invent IncludeSkillFlag.", key, dependency=True)
    except (ValueError, TypeError, KeyError, OSError, zipfile.BadZipFile, UnicodeError, csv.Error) as error:
        issue("CHECKIN_CONTEXT_INVALID", str(error))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Structured Check-In configuration JSON.")
    parser.add_argument("--stage", choices=("planning", "import", "functional"))
    args = parser.parse_args()
    try:
        context = json.loads(args.input.read_text(encoding="utf-8"))
        if args.stage:
            _mapping(context, "Input")["stage"] = args.stage
        findings = validate_final_data(context)
        normalized = normalize_requirements(context["requirements"]) if isinstance(context, Mapping) and not any(x["code"] == "CHECKIN_CONTEXT_INVALID" for x in findings) else None
        result = {"task_code": TASK_CODE, "status": "blocked" if any(x["severity"] == "error" for x in findings) else "ready" if not findings else "partial", "normalized_requirements": normalized, "issues": findings, "writes_performed": False}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result["status"] == "blocked" else 0
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({"task_code": TASK_CODE, "status": "blocked", "error": str(error), "writes_performed": False}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
