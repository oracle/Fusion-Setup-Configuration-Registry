#!/usr/bin/env python3
"""Validate Questionnaire-family HDL DAT artifacts without contacting Fusion."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable


ALLOWED_OPERATION = "MERGE"
GENERATED_ID_ATTRIBUTES = {
    "AnswerId",
    "AttachmentId",
    "OwnerPersonId",
    "QuestionId",
    "QuestionAnswerId",
    "QuestionContextId",
    "QuestionnaireId",
    "QuestionnaireSectionId",
    "QuestionnaireTemplateId",
    "QstnrSectionId",
    "QstnrTemplateId",
    "RatingModelId",
    "SectionId",
}
AUDIT_ATTRIBUTES = {
    "CreatedBy",
    "CreationDate",
    "LastUpdateDate",
    "LastUpdatedBy",
    "LastUpdateLogin",
}
# Canonical portable values emitted to HDL for these explicitly source-backed
# attributes are the codes Y or N.  This includes Yes/No lookups and code sets
# such as HRQ_PRIVACY.  Do not infer a domain from an attribute name: some
# non-boolean lookup fields, such as RandomQstns and RandomAnswers, are strings
# with a different value domain.
HDL_YN_CODE_ATTRIBUTES = {
    "AddAttachmentFlag",
    "AdhocFlag",
    "AdhocQstn",
    "AllJobFamiliesFlag",
    "AllJobFunctionsFlag",
    "AllLocationsFlag",
    "AllOrganizationsFlag",
    "AllowAdhoc",
    "AllowFormatChg",
    "AllowIntroChg",
    "AllowQstnOrderChg",
    "AllowRespOrderChg",
    "AllowSectionChg",
    "AttachmentAllowed",
    "BasicSetupFlag",
    "CheckBoxImageResponse",
    "ConditionDisplay",
    "CorrectFlag",
    "DateResponse",
    "DeleteAttachmentFlag",
    "EnableComments",
    "LockQuestionFlag",
    "Mandatory",
    "MultipleChoiceCheckResponse",
    "MultipleChoiceListResponse",
    "NewPage",
    "NoneResponse",
    "OverrideDescFlag",
    "PlainTextResponse",
    "PrivacyFlag",
    "RadioButtonImageResponse",
    "RichTextResponse",
    "ScoredFlag",
    "SingleChoiceListResponse",
    "SingleChoiceRadioResponse",
    "TemplateFlag",
    "UpdateAllowed",
}
HDL_ORDER_CODE_ATTRIBUTES = {"RandomAnswers", "RandomQstns"}

# Exact Questionnaire task fields whose selected current component attribute
# must publish HRC_YES_NO or YES_NO.  Keep this list component-qualified: the
# live Questionnaire metadata contains other similarly named flags that this
# skill does not authorize for emission.
QUESTIONNAIRE_HDL_YES_NO_FIELD_CATALOGS = frozenset(
    {
        ("Questionnaire", "UpdateAllowed"),
        ("Section", "Mandatory"),
        ("Section", "AllowAdhoc"),
        ("Question", "Mandatory"),
        ("Question", "AdhocQstn"),
        ("Question", "ConditionDisplay"),
        ("Question", "ScoredFlag"),
        ("Answer", "CorrectFlag"),
        ("QuestionnaireTranslation", "TemplateFlag"),
    }
)
CONTEXT_DIMENSIONS = (
    "LocationName",
    "OrganizationName",
    "JobFunction",
    "JobFamilyName",
)

CONTEXT_CANONICAL_SOURCES = {
    "LocationName": "recruitingGeographyHierarchyLocationsLOV",
    "OrganizationName": "organizationsLOV",
    "JobFunction": "commonLookupsLOV",
    "JobFamilyName": "jobFamiliesLov",
}

INACTIVATION_REQUIRED_ENDPOINTS = frozenset(
    {"questionnaireQuestionsLOV", "questionnaireTemplates"}
)
INACTIVATION_APPROVAL_SCOPE_FIELDS = (
    "environment",
    "release_evidence",
    "principal_evidence",
    "question_key",
    "current_state",
    "change",
    "changed_fields",
    "child_rows",
    "template",
    "preserved_values_sha256",
)

# These are the portable create-time minima established by the task resources.
# Caller-supplied component_contract.required_attributes may add fields, but it
# must never weaken these profiles.
CREATE_REQUIRED_ATTRIBUTES: dict[str, dict[str, tuple[str, ...]]] = {
    "question-library": {
        "Question": (
            "QuestionText",
            "QuestionType",
            "ResponseTypeName",
            "Status",
            "PrivacyFlag",
            "CategoryName",
        ),
        "QuestionTranslation": ("QuestionText",),
    },
    "questionnaire-templates": {
        "QuestionnaireTemplate": (
            "Name",
            "Status",
            "PrivacyFlag",
            "AllowFormatChg",
            "AllowIntroChg",
            "AllowQstnOrderChg",
            "AllowRespOrderChg",
            "AllowSectionChg",
        ),
        "Section": ("Name",),
        "Question": ("AdhocQstn",),
    },
    "questionnaires": {
        "Questionnaire": (
            "QuestionnaireName",
            "Status",
            "InUse",
            "PrivacyFlag",
        ),
        "Section": ("Name",),
        "QuestionnaireTranslation": ("Name",),
    },
}

EXPECTED_FILE_ROOTS = {
    "Question.dat": ("question-library", "Question"),
    "QuestionTranslation.dat": ("question-library", "QuestionTranslation"),
    "QuestionnaireTemplate.dat": (
        "questionnaire-templates",
        "QuestionnaireTemplate",
    ),
    "Questionnaire.dat": ("questionnaires", "Questionnaire"),
    "QuestionnaireTranslation.dat": (
        "questionnaires",
        "QuestionnaireTranslation",
    ),
}

FILE_ALLOWED_COMPONENTS = {
    "Question.dat": frozenset({"Question", "Answer", "QuestionContext"}),
    "QuestionTranslation.dat": frozenset({"QuestionTranslation"}),
    "QuestionnaireTemplate.dat": frozenset(
        {"QuestionnaireTemplate", "Section", "Question"}
    ),
    "Questionnaire.dat": frozenset(
        {"Questionnaire", "Section", "Question", "Answer"}
    ),
    "QuestionnaireTranslation.dat": frozenset({"QuestionnaireTranslation"}),
}


# Exact target-returned code catalogs are bound to a build specification instead
# of hard-coded here.  The resolver name is part of the evidence contract so a
# caller cannot satisfy (for example) a CandidateCode check with an unrelated
# lookup result.
FIELD_VALUE_RESOLVERS: dict[str, dict[tuple[str, str], str]] = {
    "question-library": {
        ("Question", "Status"): "resolve_live_question_status",
        ("Question", "CandidateCode"): "resolve_live_question_candidate_type",
        ("Question", "ClassificationCode"): "resolve_live_question_classification",
        ("Question", "QstnResponseOrder"): "resolve_live_question_response_order",
        ("Question", "AttachmentAllowed"): "resolve_question_hdl_contract",
    },
    "questionnaire-templates": {
        ("QuestionnaireTemplate", "Status"): "resolve_live_template_status",
        ("QuestionnaireTemplate", "SectionOrder"): "resolve_live_template_section_order",
        (
            "QuestionnaireTemplate",
            "SectionPresentation",
        ): "resolve_live_template_section_presentation",
        ("QuestionnaireTemplate", "PageLayout"): "resolve_live_template_page_layout",
        (
            "QuestionnaireTemplate",
            "RandomQstns",
        ): "resolve_live_template_randomization_order",
        (
            "QuestionnaireTemplate",
            "RandomAnswers",
        ): "resolve_live_template_randomization_order",
        ("Section", "QuestionOrder"): "resolve_live_template_question_order",
        ("Section", "ResponseOrder"): "resolve_live_template_response_order",
        (
            "Question",
            "QstnResponseTypeName",
        ): "resolve_live_template_response_format",
    },
    "questionnaires": {
        ("Questionnaire", "Status"): "resolve_live_questionnaire_status",
        ("Questionnaire", "InUse"): "resolve_questionnaire_hdl_contract",
        (
            "Questionnaire",
            "PrivacyFlag",
        ): "resolve_questionnaire_hdl_contract",
        (
            "Questionnaire",
            "UpdateAllowed",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        ("Questionnaire", "SectionOrder"): "resolve_live_questionnaire_section_order",
        (
            "Questionnaire",
            "SectionPresentation",
        ): "resolve_live_questionnaire_section_presentation",
        ("Questionnaire", "LayoutOption"): "resolve_live_questionnaire_layout_option",
        ("Questionnaire", "PageLayout"): "resolve_live_questionnaire_page_layout",
        ("Section", "QuestionOrder"): "resolve_live_questionnaire_question_order",
        ("Section", "ResponseOrder"): "resolve_live_questionnaire_response_order",
        (
            "Section",
            "NewPage",
        ): "resolve_questionnaire_section_new_page_domain",
        (
            "Section",
            "Mandatory",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Section",
            "AllowAdhoc",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Question",
            "Status",
        ): "resolve_live_questionnaire_direct_question_status",
        (
            "Question",
            "CandidateCode",
        ): "resolve_live_questionnaire_direct_question_candidate_type",
        (
            "Question",
            "ClassificationCode",
        ): "resolve_live_questionnaire_direct_question_classification",
        (
            "Question",
            "QstnResponseOrder",
        ): "resolve_live_questionnaire_direct_question_response_order",
        (
            "Question",
            "PrivacyFlag",
        ): "resolve_live_questionnaire_direct_question_owner",
        (
            "Question",
            "AttachmentAllowed",
        ): "resolve_questionnaire_direct_question_contract",
        (
            "Question",
            "Mandatory",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Question",
            "AdhocQstn",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Question",
            "ConditionDisplay",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Question",
            "ScoredFlag",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "Answer",
            "CorrectFlag",
        ): "resolve_questionnaire_hdl_yes_no_domain",
        (
            "QuestionnaireTranslation",
            "TemplateFlag",
        ): "resolve_questionnaire_hdl_yes_no_domain",
    },
}

RESPONSE_TYPE_PAIR_RESOLVERS: dict[str, frozenset[str]] = {
    "question-library": frozenset({"resolve_live_question_response_type"}),
    "questionnaire-templates": frozenset(
        {
            "resolve_template_question_version",
            "resolve_live_template_question_version",
            "resolve_live_template_response_format",
        }
    ),
    "questionnaires": frozenset(
        {
            "resolve_questionnaire_question_version",
            "resolve_live_questionnaire_question_version",
            "resolve_questionnaire_direct_question_contract",
        }
    ),
}

DIRECT_QUESTION_TYPES = frozenset({"TEXT", "1CHOICE", "MULTCHOICE", "NONE"})
CHOICE_QUESTION_TYPES = frozenset({"1CHOICE", "MULTCHOICE"})
PAGE_SIZE_APPLICABILITY = frozenset({"prohibited", "optional", "required"})

PORTABLE_USER_KEYS: dict[str, dict[str, tuple[str, ...]]] = {
    "question-library": {
        "Question": ("SubscriberName", "QuestionCode", "QstnVersionNum"),
        "Answer": (
            "SubscriberName",
            "QuestionCode",
            "QstnVersionNum",
            "AnswerCode",
        ),
        "QuestionTranslation": (
            "SubscriberName",
            "QuestionCode",
            "QstnVersionNum",
            "Language",
        ),
    },
    "questionnaire-templates": {
        "QuestionnaireTemplate": ("SubscriberName", "QuestionnaireCode"),
        "Section": ("SubscriberName", "QuestionnaireCode", "SectionSeqNum"),
        "Question": (
            "SubscriberName",
            "QuestionnaireCode",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
            "SeqNum",
        ),
    },
    "questionnaires": {
        "Questionnaire": ("SubscriberName", "QuestionnaireCode", "QstnrVersionNum"),
        "Section": (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
        ),
        "Question": (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
            "QstnSequenceNumber",
        ),
        "Answer": (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
            "AnswerCode",
        ),
        "QuestionnaireTranslation": (
            "SubscriberName",
            "QuestionnaireCode",
            "VersionNumber",
            "TemplateFlag",
            "Language",
        ),
    },
}

ALLOWED_REFERENCE_RESOLVERS: dict[str, frozenset[str]] = {
    "question-library": frozenset(
        {
            "resolve_controlling_question_answer",
            "resolve_live_controlling_question_answer",
            "resolve_live_question_additional_questionnaire",
            "resolve_live_question_answer_code_uniqueness",
            "resolve_live_question_category",
            "resolve_live_question_downstream_usage",
            "resolve_live_question_existing_identity",
            "resolve_live_question_language",
            "resolve_live_question_owner",
            "resolve_live_question_rating_model",
            "resolve_live_questionnaire_subscriber",
            "resolve_live_recruiting_question_context",
            "resolve_question_category",
            "resolve_question_downstream_usage",
            "resolve_question_date_bounds",
            "resolve_question_existing_identity",
            "resolve_question_language",
            "resolve_question_owner",
            "resolve_question_rating_model",
            "resolve_question_scoring",
            "resolve_question_subscriber",
            "resolve_question_translation_existing_identity",
            "resolve_recruiting_question_context",
        }
    ),
    "questionnaire-templates": frozenset(
        {
            "resolve_live_questionnaire_subscriber",
            "resolve_live_template_downstream_usage",
            "resolve_live_template_existing_identity",
            "resolve_live_template_owner",
            "resolve_live_template_question_version",
            "resolve_live_template_response_format",
            "resolve_live_template_scoring",
            "resolve_template_downstream_usage",
            "resolve_template_existing_identity",
            "resolve_template_owner",
            "resolve_template_question_version",
            "resolve_template_response_format",
            "resolve_template_scoring",
            "resolve_template_subscriber",
        }
    ),
    "questionnaires": frozenset(
        {
            "resolve_live_questionnaire_category",
            "resolve_live_questionnaire_direct_additional_questionnaire",
            "resolve_live_questionnaire_direct_answer_code_uniqueness",
            "resolve_live_questionnaire_direct_controlling_question_answer",
            "resolve_questionnaire_direct_question_date_bounds",
            "resolve_live_questionnaire_direct_question_category",
            "resolve_live_questionnaire_direct_question_owner",
            "resolve_live_questionnaire_direct_question_rating_model",
            "resolve_live_questionnaire_existing_identity",
            "resolve_live_questionnaire_language",
            "resolve_live_questionnaire_lifecycle",
            "resolve_live_questionnaire_owner",
            "resolve_live_questionnaire_question_version",
            "resolve_live_questionnaire_response_override",
            "resolve_live_questionnaire_scoring",
            "resolve_live_questionnaire_subscriber",
            "resolve_live_questionnaire_template",
            "resolve_questionnaire_category",
            "resolve_questionnaire_direct_question_contract",
            "resolve_questionnaire_direct_question_scoring",
            "resolve_questionnaire_existing_identity",
            "resolve_questionnaire_language",
            "resolve_questionnaire_owner",
            "resolve_questionnaire_question_version",
            "resolve_questionnaire_response_type",
            "resolve_questionnaire_scoring",
            "resolve_questionnaire_subscriber",
            "resolve_questionnaire_template",
            "resolve_questionnaire_translation_existing_identity",
            "resolve_questionnaire_usage_state",
        }
    ),
}

REFERENCE_KEY_BINDINGS: dict[str, tuple[tuple[str, str], ...]] = {
    "resolve_question_subscriber": (("SubscriberName", "SubscriberName"),),
    "resolve_template_subscriber": (("SubscriberName", "SubscriberName"),),
    "resolve_questionnaire_subscriber": (("SubscriberName", "SubscriberName"),),
    "resolve_question_existing_identity": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionCode", "QuestionCode"),
        ("QstnVersionNum", "QstnVersionNum"),
    ),
    "resolve_template_existing_identity": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionnaireCode", "QuestionnaireCode"),
    ),
    "resolve_questionnaire_existing_identity": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionnaireCode", "QuestionnaireCode"),
        ("QstnrVersionNum", "QstnrVersionNum"),
    ),
    "resolve_question_category": (
        ("SubscriberName", "SubscriberName"),
        ("CategoryName", "CategoryName"),
    ),
    "resolve_questionnaire_category": (
        ("SubscriberName", "SubscriberName"),
        ("CategoryName", "CategoryName"),
    ),
    "resolve_template_question_version": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionCode", "QuestionCode"),
        ("QstnVersionNum", "QstnVersionNum"),
    ),
    "resolve_questionnaire_question_version": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionCode", "QuestionCode"),
        ("QstnVersionNum", "QstnVersionNum"),
    ),
    "resolve_template_owner": (("OwnerPersonNumber", "OwnerPersonNumber"),),
    "resolve_question_owner": (("OwnerPersonNumber", "OwnerPersonNumber"),),
    "resolve_questionnaire_owner": (("OwnerPersonNumber", "OwnerPersonNumber"),),
    "resolve_template_scoring": (("MaxPossibleScore", "MaxPossibleScore"),),
    "resolve_questionnaire_scoring": (("MaxPossibleScore", "MaxPossibleScore"),),
    "resolve_questionnaire_template": (
        ("SubscriberName", "SubscriberName"),
        ("TemplateQstnrCode", "TemplateQstnrCode"),
    ),
    "resolve_question_language": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionCode", "QuestionCode"),
        ("QstnVersionNum", "QstnVersionNum"),
        ("Language", "Language"),
    ),
    "resolve_question_translation_existing_identity": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionCode", "QuestionCode"),
        ("QstnVersionNum", "QstnVersionNum"),
        ("Language", "Language"),
    ),
    "resolve_questionnaire_language": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionnaireCode", "QuestionnaireCode"),
        ("VersionNumber", "VersionNumber"),
        ("TemplateFlag", "TemplateFlag"),
        ("Language", "Language"),
    ),
    "resolve_questionnaire_translation_existing_identity": (
        ("SubscriberName", "SubscriberName"),
        ("QuestionnaireCode", "QuestionnaireCode"),
        ("VersionNumber", "VersionNumber"),
        ("TemplateFlag", "TemplateFlag"),
        ("Language", "Language"),
    ),
}


class DatValidationError(ValueError):
    """A fail-closed local Questionnaire DAT validation error."""

    def __init__(self, message: str, *, line_number: int | None = None) -> None:
        self.line_number = line_number
        prefix = f"Line {line_number}: " if line_number is not None else ""
        super().__init__(prefix + message)


@dataclass(frozen=True)
class TemplateContract:
    source_name: str
    lines: tuple[str, ...]
    section_order: tuple[str, ...]
    attributes: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class DataRow:
    line_number: int
    operation: str
    component: str
    attributes: dict[str, str]


@dataclass(frozen=True)
class ReferenceResult:
    component: str
    row_key: dict[str, str]
    resolver: str
    reference_key: dict[str, str]
    status: str
    evidence_id: str
    source_fingerprint: str
    match_count: int
    complete: bool
    compatibility: str
    waiver_id: str | None = None


@dataclass(frozen=True)
class FieldValueCatalog:
    component: str
    row_key: dict[str, str]
    attribute: str
    resolver: str
    values: frozenset[str]
    evidence_id: str
    selected_match_count: int
    catalog_complete: bool
    qstns_per_page_applicability: str | None = None
    source_route: str | None = None
    corroborating_source_fingerprint: str | None = None


@dataclass(frozen=True)
class ResponseTypePair:
    component: str
    row_key: dict[str, str]
    question_type: str
    response_type_name: str
    resolver: str
    evidence_id: str
    match_count: int
    complete: bool
    compatibility: str


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _require_sha256(value: Any, *, path: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(
        character not in "0123456789abcdef" for character in value
    ):
        raise DatValidationError(f"{path} must be a lowercase SHA-256")
    return value


def _decode_utf8(content: bytes, source_name: str) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DatValidationError(f"{source_name} must contain valid UTF-8 text") from exc


def _normalized_attribute_name(raw_name: str) -> str:
    return raw_name.split("=", 1)[0]


def is_nonportable_attribute(attribute: str) -> bool:
    return (
        attribute in GENERATED_ID_ATTRIBUTES
        or attribute.endswith("Id")
        or attribute in AUDIT_ATTRIBUTES
        or attribute == "Owner"
        or attribute == "SourceRefTableName"
        or attribute.startswith("SourceRef")
    )


def parse_template(content: bytes, *, source_name: str) -> TemplateContract:
    text = _decode_utf8(content, source_name)
    lines = tuple(text.splitlines())
    section_order: list[str] = []
    attributes: dict[str, tuple[str, ...]] = {}

    for line_number, line in enumerate(lines, start=1):
        if not line:
            continue
        parts = line.split("|")
        directive = parts[0]
        if line == "COMMENT" or line.startswith("COMMENT ") or directive == "COMMENT":
            continue
        if directive != "METADATA":
            raise DatValidationError(
                "the live template must contain only COMMENT, METADATA, and blank lines",
                line_number=line_number,
            )
        if len(parts) < 3 or not parts[1]:
            raise DatValidationError("malformed METADATA line", line_number=line_number)
        component = parts[1]
        if component in attributes:
            raise DatValidationError(
                f"duplicate METADATA component {component!r}", line_number=line_number
            )
        raw_attributes = tuple(parts[2:])
        if any(not value for value in raw_attributes):
            raise DatValidationError(
                f"METADATA component {component!r} contains an empty attribute",
                line_number=line_number,
            )
        normalized = tuple(_normalized_attribute_name(value) for value in raw_attributes)
        if len(normalized) != len(set(normalized)):
            raise DatValidationError(
                f"METADATA component {component!r} repeats an attribute",
                line_number=line_number,
            )
        section_order.append(component)
        attributes[component] = normalized

    if not section_order:
        raise DatValidationError("the live template contains no METADATA sections")
    return TemplateContract(source_name, lines, tuple(section_order), attributes)


def _validate_portable_values(row: DataRow) -> None:
    for attribute, value in row.attributes.items():
        if not value:
            continue
        if attribute in GENERATED_ID_ATTRIBUTES or attribute.endswith("Id"):
            raise DatValidationError(
                f"{row.component}.{attribute} is a generated identifier and must remain blank",
                line_number=row.line_number,
            )
        if attribute in AUDIT_ATTRIBUTES:
            raise DatValidationError(
                f"{row.component}.{attribute} is an audit attribute and must remain blank",
                line_number=row.line_number,
            )
        if attribute == "Owner":
            raise DatValidationError(
                f"{row.component}.Owner is not portable; use OwnerPersonNumber",
                line_number=row.line_number,
            )
        if attribute == "SourceRefTableName" or attribute.startswith("SourceRef"):
            raise DatValidationError(
                f"{row.component}.{attribute} is a source reference and must remain blank",
                line_number=row.line_number,
            )
        if attribute in HDL_YN_CODE_ATTRIBUTES:
            if value not in {"Y", "N"}:
                raise DatValidationError(
                    f"{row.component}.{attribute} must be Y or N as canonical HDL "
                    f"codes, not {value!r}",
                    line_number=row.line_number,
                )
        elif attribute in HDL_ORDER_CODE_ATTRIBUTES:
            if value not in {"V", "R"}:
                raise DatValidationError(
                    f"{row.component}.{attribute} must be V or R as a canonical "
                    f"HRQ_QUESTION_ORDER HDL code, not {value!r}",
                    line_number=row.line_number,
                )
        elif attribute.endswith("Flag"):
            raise DatValidationError(
                f"{row.component}.{attribute} has no declared portable HDL value "
                "domain; resolve current target metadata and author an explicit "
                "field contract before emitting it",
                line_number=row.line_number,
            )


def _validation_evidence(
    spec: dict[str, Any] | None,
) -> tuple[dict[str, Any], frozenset[str]] | None:
    """Return the evidence object and its declared immutable evidence IDs."""
    if spec is None:
        return None
    evidence = spec.get("validation_evidence")
    if not isinstance(evidence, dict):
        raise DatValidationError("spec.validation_evidence must be an object")
    target = evidence.get("target")
    if not isinstance(target, str) or not target.strip():
        raise DatValidationError(
            "spec.validation_evidence.target must be a non-empty target identifier"
        )
    checked_at = evidence.get("checked_at")
    if not isinstance(checked_at, str) or not checked_at:
        raise DatValidationError(
            "spec.validation_evidence.checked_at must be an RFC 3339 timestamp with timezone"
        )
    try:
        parsed_checked_at = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DatValidationError(
            "spec.validation_evidence.checked_at must be an RFC 3339 timestamp with timezone"
        ) from exc
    if parsed_checked_at.tzinfo is None or parsed_checked_at.utcoffset() is None:
        raise DatValidationError(
            "spec.validation_evidence.checked_at must include a timezone"
        )
    release = evidence.get("release")
    release_fallback: dict[str, Any] | None = None
    if release is None:
        release_evidence = evidence.get("release_evidence")
        current_target_fallback = (
            isinstance(release_evidence, dict)
            and release_evidence.get("status") == "unavailable"
            and release_evidence.get("target") == target
            and release_evidence.get("checked_at") == checked_at
            and isinstance(release_evidence.get("reason"), str)
            and bool(release_evidence["reason"].strip())
            and isinstance(release_evidence.get("evidence_id"), str)
            and bool(release_evidence["evidence_id"])
            and isinstance(release_evidence.get("current_target_contract"), dict)
        )
        if current_target_fallback:
            _require_sha256(
                release_evidence.get("source_fingerprint"),
                path="spec.validation_evidence.release_evidence.source_fingerprint",
            )
            live_contract = release_evidence["current_target_contract"]
            main_template = evidence.get("main_template")
            component_contract = evidence.get("component_contract")
            if not isinstance(main_template, dict) or not isinstance(
                component_contract, dict
            ):
                raise DatValidationError(
                    "release_evidence current-target fallback requires main_template and component_contract"
                )
            expected_component_hash = hashlib.sha256(
                json.dumps(
                    component_contract,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest()
            if (
                live_contract.get("template_file_name")
                != main_template.get("file_name")
                or live_contract.get("template_sha256")
                != main_template.get("sha256")
                or live_contract.get("component_contract_sha256")
                != expected_component_hash
                or main_template.get("merge_registered") is not True
            ):
                raise DatValidationError(
                    "release_evidence current_target_contract must bind the exact live template, "
                    "component contract, and registered MERGE operation"
                )
            release_fallback = release_evidence
        else:
            raise DatValidationError(
                "spec.validation_evidence.release must be a non-empty release, or null with "
                "a current-target unavailable release_evidence record bound to fresh live "
                "contract evidence"
            )
    elif not isinstance(release, str) or not release.strip():
        raise DatValidationError(
            "spec.validation_evidence.release must be a non-empty release"
        )
    raw_evidence_ids = evidence.get("evidence_ids")
    if not isinstance(raw_evidence_ids, list) or any(
        not isinstance(value, str) or not value for value in raw_evidence_ids
    ):
        raise DatValidationError(
            "spec.validation_evidence.evidence_ids must be an array of non-empty strings"
        )
    if len(raw_evidence_ids) != len(set(raw_evidence_ids)):
        raise DatValidationError(
            "spec.validation_evidence.evidence_ids must not contain duplicates"
        )
    if release_fallback is not None:
        if release_fallback["evidence_id"] not in raw_evidence_ids:
            raise DatValidationError(
                "spec.validation_evidence.release_evidence.evidence_id must be declared in "
                "validation_evidence.evidence_ids"
            )
    return evidence, frozenset(raw_evidence_ids)


def _task_from_spec(spec: dict[str, Any] | None) -> str | None:
    if spec is None:
        return None
    task = spec.get("task")
    if not isinstance(task, str) or task not in FIELD_VALUE_RESOLVERS:
        raise DatValidationError(
            "spec.task must be question-library, questionnaire-templates, or questionnaires"
        )
    return task


def _field_value_catalogs_from_spec(
    spec: dict[str, Any] | None,
) -> tuple[FieldValueCatalog, ...] | None:
    """Return exact target-proven values, bound to the declared field resolver."""
    context = _validation_evidence(spec)
    task = _task_from_spec(spec)
    if context is None or task is None:
        return None
    evidence, evidence_ids = context
    raw_catalogs = evidence.get("field_value_catalogs")
    if raw_catalogs is None:
        return ()
    if not isinstance(raw_catalogs, list):
        raise DatValidationError(
            "spec.validation_evidence.field_value_catalogs must be an array"
        )

    expected_resolvers = FIELD_VALUE_RESOLVERS[task]
    catalogs: list[FieldValueCatalog] = []
    identities: set[tuple[str, tuple[tuple[str, str], ...], str]] = set()
    for index, raw_catalog in enumerate(raw_catalogs):
        path = f"spec.validation_evidence.field_value_catalogs[{index}]"
        if not isinstance(raw_catalog, dict):
            raise DatValidationError(f"{path} must be an object")
        component = raw_catalog.get("component")
        attribute = raw_catalog.get("attribute")
        resolver = raw_catalog.get("resolver")
        status = raw_catalog.get("status")
        evidence_id = raw_catalog.get("evidence_id")
        for field_name, value in (
            ("component", component),
            ("attribute", attribute),
            ("resolver", resolver),
            ("evidence_id", evidence_id),
        ):
            if not isinstance(value, str) or not value:
                raise DatValidationError(f"{path}.{field_name} must be a non-empty string")
        key = (component, attribute)
        expected_resolver = expected_resolvers.get(key)
        if expected_resolver is None:
            raise DatValidationError(
                f"{path} declares unsupported field catalog {component}.{attribute} "
                f"for task {task!r}"
            )
        if resolver != expected_resolver:
            raise DatValidationError(
                f"{path}.resolver must be {expected_resolver!r} for "
                f"{component}.{attribute}"
            )
        if status != "passed":
            raise DatValidationError(
                f"{path}.status must be 'passed'; target value catalogs cannot be waived"
            )
        if evidence_id not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id is not listed in validation_evidence.evidence_ids"
            )
        _require_sha256(
            raw_catalog.get("source_fingerprint"),
            path=f"{path}.source_fingerprint",
        )
        row_key = raw_catalog.get("row_key")
        if not isinstance(row_key, dict) or not row_key or any(
            not isinstance(key_name, str)
            or not key_name
            or not isinstance(item, str)
            or not item
            for key_name, item in row_key.items()
        ):
            raise DatValidationError(
                f"{path}.row_key must be a non-empty object of non-empty strings"
            )
        raw_values = raw_catalog.get("values")
        if not isinstance(raw_values, list) or not raw_values or any(
            not isinstance(value, str) or not value for value in raw_values
        ):
            raise DatValidationError(
                f"{path}.values must be a non-empty array of non-empty strings"
            )
        if len(raw_values) != len(set(raw_values)):
            raise DatValidationError(f"{path}.values must not contain duplicates")
        is_questionnaire_hdl_yes_no = (
            task == "questionnaires"
            and key in QUESTIONNAIRE_HDL_YES_NO_FIELD_CATALOGS
        )
        if is_questionnaire_hdl_yes_no and set(raw_values) != {"Y", "N"}:
            raise DatValidationError(
                f"{path}.values must contain exactly the canonical HDL Yes/No "
                "values Y and N"
            )
        is_questionnaire_section_new_page = (
            task == "questionnaires" and key == ("Section", "NewPage")
        )
        source_route_supplied = "source_route" in raw_catalog
        corroborating_fingerprint_supplied = (
            "corroborating_source_fingerprint" in raw_catalog
        )
        if is_questionnaire_section_new_page:
            if len(raw_values) != 2 or set(raw_values) != {"Y", "N"}:
                raise DatValidationError(
                    f"{path}.values must contain exactly the canonical NewPage values Y and N"
                )
            source_route = raw_catalog.get("source_route")
            allowed_source_routes = {
                "direct_attribute_lookup",
                "questionnaire_template_section_new_page_corroboration",
            }
            if (
                not isinstance(source_route, str)
                or source_route not in allowed_source_routes
            ):
                raise DatValidationError(
                    f"{path}.source_route must be direct_attribute_lookup or "
                    "questionnaire_template_section_new_page_corroboration"
                )
            if source_route == "direct_attribute_lookup":
                if corroborating_fingerprint_supplied:
                    raise DatValidationError(
                        f"{path}.corroborating_source_fingerprint must be omitted for "
                        "source_route direct_attribute_lookup"
                    )
                corroborating_source_fingerprint = None
            else:
                corroborating_source_fingerprint = _require_sha256(
                    raw_catalog.get("corroborating_source_fingerprint"),
                    path=f"{path}.corroborating_source_fingerprint",
                )
        else:
            if source_route_supplied or corroborating_fingerprint_supplied:
                raise DatValidationError(
                    f"{path} supplies NewPage-only provenance fields for "
                    f"{component}.{attribute}"
                )
            source_route = None
            corroborating_source_fingerprint = None
        selected_match_count = raw_catalog.get("selected_match_count")
        if selected_match_count != 1:
            raise DatValidationError(
                f"{path}.selected_match_count must be 1 for the emitted exact value"
            )
        if raw_catalog.get("catalog_complete") is not True:
            raise DatValidationError(
                f"{path}.catalog_complete must be true"
            )
        applicability = raw_catalog.get("qstns_per_page_applicability")
        if attribute == "PageLayout":
            if applicability not in PAGE_SIZE_APPLICABILITY:
                raise DatValidationError(
                    f"{path}.qstns_per_page_applicability must be prohibited, optional, or required"
                )
        elif applicability is not None:
            raise DatValidationError(
                f"{path}.qstns_per_page_applicability is allowed only for PageLayout"
            )
        identity = (component, tuple(sorted(row_key.items())), attribute)
        if identity in identities:
            raise DatValidationError(
                f"{path} duplicates field catalog {component}.{attribute} for its row_key"
            )
        identities.add(identity)
        catalogs.append(
            FieldValueCatalog(
                component=component,
                row_key=dict(row_key),
                attribute=attribute,
                resolver=resolver,
                values=frozenset(raw_values),
                evidence_id=evidence_id,
                selected_match_count=selected_match_count,
                catalog_complete=True,
                qstns_per_page_applicability=applicability,
                source_route=source_route,
                corroborating_source_fingerprint=corroborating_source_fingerprint,
            )
        )
    return tuple(catalogs)


def _validation_waivers_from_spec(
    evidence: dict[str, Any], evidence_ids: frozenset[str]
) -> dict[str, dict[str, str]]:
    raw_waivers = evidence.get("validation_waivers")
    if raw_waivers is None:
        return {}
    if not isinstance(raw_waivers, list):
        raise DatValidationError(
            "spec.validation_evidence.validation_waivers must be an array"
        )
    waivers: dict[str, dict[str, str]] = {}
    required_fields = (
        "waiver_id",
        "resolver",
        "status",
        "failure_class",
        "evidence_id",
        "reason",
        "run_id",
        "scope",
    )
    for index, raw_waiver in enumerate(raw_waivers):
        path = f"spec.validation_evidence.validation_waivers[{index}]"
        if not isinstance(raw_waiver, dict):
            raise DatValidationError(f"{path} must be an object")
        values: dict[str, str] = {}
        for field_name in required_fields:
            value = raw_waiver.get(field_name)
            if not isinstance(value, str) or not value:
                raise DatValidationError(f"{path}.{field_name} must be a non-empty string")
            values[field_name] = value
        if values["status"] != "overridden":
            raise DatValidationError(f"{path}.status must be 'overridden'")
        if values["evidence_id"] not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id is not listed in validation_evidence.evidence_ids"
            )
        waiver_id = values["waiver_id"]
        if waiver_id in waivers:
            raise DatValidationError(f"{path}.waiver_id must be unique")
        waivers[waiver_id] = values
    return waivers


def _reference_results_from_spec(
    spec: dict[str, Any] | None,
) -> tuple[ReferenceResult, ...] | None:
    """Parse immutable row-bound reference results and validate waiver bindings."""
    context = _validation_evidence(spec)
    if context is None:
        return None
    task = _task_from_spec(spec)
    if task is None:
        return None
    evidence, evidence_ids = context
    waivers = _validation_waivers_from_spec(evidence, evidence_ids)
    raw_results = evidence.get("reference_results")
    if raw_results is None:
        return ()
    if not isinstance(raw_results, list):
        raise DatValidationError(
            "spec.validation_evidence.reference_results must be an array"
        )

    results: list[ReferenceResult] = []
    identities: set[tuple[str, tuple[tuple[str, str], ...], str]] = set()
    used_waivers: set[str] = set()
    for index, raw_result in enumerate(raw_results):
        path = f"spec.validation_evidence.reference_results[{index}]"
        if not isinstance(raw_result, dict):
            raise DatValidationError(f"{path} must be an object")
        component = raw_result.get("component")
        resolver = raw_result.get("resolver")
        status = raw_result.get("status")
        evidence_id = raw_result.get("evidence_id")
        for field_name, value in (
            ("component", component),
            ("resolver", resolver),
            ("status", status),
            ("evidence_id", evidence_id),
        ):
            if not isinstance(value, str) or not value:
                raise DatValidationError(f"{path}.{field_name} must be a non-empty string")
        if resolver not in ALLOWED_REFERENCE_RESOLVERS[task]:
            raise DatValidationError(
                f"{path}.resolver {resolver!r} is not declared for task {task!r}"
            )
        if evidence_id not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id is not listed in validation_evidence.evidence_ids"
            )
        source_fingerprint = _require_sha256(
            raw_result.get("source_fingerprint"),
            path=f"{path}.source_fingerprint",
        )
        match_count = raw_result.get("match_count")
        if isinstance(match_count, bool) or not isinstance(match_count, int) or match_count < 0:
            raise DatValidationError(f"{path}.match_count must be a nonnegative integer")
        if raw_result.get("complete") is not True:
            raise DatValidationError(f"{path}.complete must be true")
        compatibility = raw_result.get("compatibility")
        if compatibility not in {"passed", "failed", "partial"}:
            raise DatValidationError(
                f"{path}.compatibility must be 'passed', 'failed', or 'partial'"
            )
        row_key = raw_result.get("row_key")
        reference_key = raw_result.get("reference_key")
        for field_name, value in (("row_key", row_key), ("reference_key", reference_key)):
            if not isinstance(value, dict) or not value or any(
                not isinstance(key, str)
                or not key
                or not isinstance(item, str)
                or not item
                for key, item in value.items()
            ):
                raise DatValidationError(
                    f"{path}.{field_name} must be a non-empty object of non-empty strings"
                )
        waiver_id = raw_result.get("waiver_id")
        if status == "passed":
            if compatibility != "passed":
                raise DatValidationError(
                    f"{path}.compatibility must be 'passed' when status is 'passed'"
                )
            if "uniqueness" in resolver:
                if spec.get("intent") == "create":
                    expected_match_count = 0
                else:
                    child_intent = (
                        raw_result.get("reference_key", {}).get("child_intent")
                        if isinstance(raw_result.get("reference_key"), dict)
                        else None
                    )
                    if child_intent not in {"existing", "new"}:
                        raise DatValidationError(
                            f"{path}.reference_key.child_intent must be 'existing' or 'new' "
                            "for update uniqueness evidence"
                        )
                    expected_match_count = 1 if child_intent == "existing" else 0
            elif resolver.endswith("existing_identity"):
                expected_match_count = 0 if spec.get("intent") == "create" else 1
            elif any(
                marker in resolver
                for marker in ("downstream_usage", "usage_state", "lifecycle")
            ):
                expected_match_count = None
            else:
                expected_match_count = 1
            if expected_match_count is not None and match_count != expected_match_count:
                raise DatValidationError(
                    f"{path}.match_count must be {expected_match_count} for {resolver}"
                )
            if waiver_id is not None:
                raise DatValidationError(
                    f"{path}.waiver_id is allowed only when status is 'overridden'"
                )
            normalized_waiver_id = None
        elif status == "overridden":
            if not isinstance(waiver_id, str) or not waiver_id:
                raise DatValidationError(
                    f"{path}.waiver_id is required when status is 'overridden'"
                )
            waiver = waivers.get(waiver_id)
            if waiver is None:
                raise DatValidationError(
                    f"{path}.waiver_id does not identify a declared validation waiver"
                )
            if waiver["resolver"] != resolver or waiver["evidence_id"] != evidence_id:
                raise DatValidationError(
                    f"{path} does not match its validation waiver resolver and evidence_id"
                )
            used_waivers.add(waiver_id)
            normalized_waiver_id = waiver_id
        else:
            raise DatValidationError(
                f"{path}.status must be 'passed' or an explicitly waived 'overridden'"
            )
        identity = (component, tuple(sorted(row_key.items())), resolver)
        if identity in identities:
            raise DatValidationError(
                f"{path} duplicates a component, row_key, and resolver result"
            )
        identities.add(identity)
        results.append(
            ReferenceResult(
                component=component,
                row_key=dict(row_key),
                resolver=resolver,
                reference_key=dict(reference_key),
                status=status,
                evidence_id=evidence_id,
                source_fingerprint=source_fingerprint,
                match_count=match_count,
                complete=True,
                compatibility=compatibility,
                waiver_id=normalized_waiver_id,
            )
        )
    unused_waivers = sorted(set(waivers) - used_waivers)
    if unused_waivers:
        raise DatValidationError(
            "validation waiver(s) are not bound to an overridden reference result: "
            + ", ".join(unused_waivers)
        )
    return tuple(results)


def _response_type_pairs_from_spec(
    spec: dict[str, Any] | None,
) -> tuple[ResponseTypePair, ...] | None:
    """Return exact target-proven HDL response pairs bound to the specification."""
    if spec is None:
        return None
    context = _validation_evidence(spec)
    task = _task_from_spec(spec)
    if context is None or task is None:
        return None
    evidence, evidence_ids = context
    raw_pairs = evidence.get("response_type_pairs")
    if raw_pairs is None:
        return ()
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise DatValidationError(
            "spec.validation_evidence.response_type_pairs must be a non-empty array when supplied"
        )

    pairs: list[ResponseTypePair] = []
    identities: set[tuple[tuple[tuple[str, str], ...], str, str]] = set()
    for index, raw_pair in enumerate(raw_pairs):
        path = f"spec.validation_evidence.response_type_pairs[{index}]"
        if not isinstance(raw_pair, dict):
            raise DatValidationError(f"{path} must be an object")
        question_type = raw_pair.get("question_type")
        response_type_name = raw_pair.get("response_type_name")
        component = raw_pair.get("component")
        resolver = raw_pair.get("resolver")
        evidence_id = raw_pair.get("evidence_id")
        for field_name, value in (
            ("question_type", question_type),
            ("response_type_name", response_type_name),
            ("component", component),
            ("resolver", resolver),
            ("evidence_id", evidence_id),
        ):
            if not isinstance(value, str) or not value:
                raise DatValidationError(f"{path}.{field_name} must be a non-empty string")
        if evidence_id not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id is not listed in validation_evidence.evidence_ids"
            )
        _require_sha256(
            raw_pair.get("source_fingerprint"),
            path=f"{path}.source_fingerprint",
        )
        if component != "Question":
            raise DatValidationError(f"{path}.component must be 'Question'")
        if resolver not in RESPONSE_TYPE_PAIR_RESOLVERS[task]:
            raise DatValidationError(
                f"{path}.resolver {resolver!r} is not declared for task {task!r}"
            )
        row_key = raw_pair.get("row_key")
        if not isinstance(row_key, dict) or not row_key or any(
            not isinstance(key, str)
            or not key
            or not isinstance(value, str)
            or not value
            for key, value in row_key.items()
        ):
            raise DatValidationError(
                f"{path}.row_key must be a non-empty object of non-empty strings"
            )
        match_count = raw_pair.get("match_count")
        if match_count != 1:
            raise DatValidationError(f"{path}.match_count must be 1")
        if raw_pair.get("complete") is not True:
            raise DatValidationError(f"{path}.complete must be true")
        if raw_pair.get("compatibility") != "passed":
            raise DatValidationError(f"{path}.compatibility must be 'passed'")
        identity = (
            tuple(sorted(row_key.items())),
            question_type,
            response_type_name,
        )
        if identity in identities:
            raise DatValidationError(
                f"{path} duplicates a row-bound QuestionType/ResponseTypeName pair"
            )
        identities.add(identity)
        pairs.append(
            ResponseTypePair(
                component=component,
                row_key=dict(row_key),
                question_type=question_type,
                response_type_name=response_type_name,
                resolver=resolver,
                evidence_id=evidence_id,
                match_count=1,
                complete=True,
                compatibility="passed",
            )
        )
    return tuple(pairs)


def _recruiting_question_contexts_from_spec(
    spec: dict[str, Any] | None,
) -> dict[tuple[str, str, str, str, str], dict[str, str]] | None:
    """Return exact live evidence for every Recruiting OLFF QuestionContext row.

    ``recruitingOrganizationsLOV`` is a discovery view: its Name can be a hierarchy
    label and is therefore not portable for ``QuestionContext.OrganizationName``.
    Organization evidence therefore uses the canonical ``organizationsLOV`` result.
    Location, job-family, and job-function rows bind to their declared exact live
    lookup source. Internal IDs are transient and must never be persisted.
    """
    if spec is None:
        return None
    evidence = spec.get("validation_evidence")
    if not isinstance(evidence, dict):
        raise DatValidationError("spec.validation_evidence must be an object")
    raw_evidence_ids = evidence.get("evidence_ids")
    if not isinstance(raw_evidence_ids, list) or any(
        not isinstance(value, str) or not value for value in raw_evidence_ids
    ):
        raise DatValidationError(
            "spec.validation_evidence.evidence_ids must be an array of non-empty strings"
        )
    evidence_ids = set(raw_evidence_ids)
    raw_contexts = evidence.get("recruiting_question_contexts")
    legacy_name = False
    if raw_contexts is None and "recruiting_organization_contexts" in evidence:
        raw_contexts = evidence.get("recruiting_organization_contexts")
        legacy_name = True
    if raw_contexts is None:
        return {}
    if not isinstance(raw_contexts, list):
        raise DatValidationError(
            "spec.validation_evidence.recruiting_question_contexts must be an array"
        )

    contexts: dict[tuple[str, str, str, str, str], dict[str, str]] = {}
    for index, raw_context in enumerate(raw_contexts):
        collection = (
            "recruiting_organization_contexts"
            if legacy_name
            else "recruiting_question_contexts"
        )
        path = f"spec.validation_evidence.{collection}[{index}]"
        if not isinstance(raw_context, dict):
            raise DatValidationError(f"{path} must be an object")
        if any("organizationid" in key.lower() for key in raw_context if isinstance(key, str)):
            raise DatValidationError(
                f"{path} must not persist OrganizationId; it is transient lookup state"
            )
        row_key = raw_context.get("row_key")
        if not isinstance(row_key, dict):
            raise DatValidationError(f"{path}.row_key must be an object")
        base_keys = {"SubscriberName", "QuestionCode", "QstnVersionNum"}
        dimensions = set(row_key).intersection(CONTEXT_DIMENSIONS)
        if set(row_key) - base_keys != dimensions or len(dimensions) != 1:
            raise DatValidationError(
                f"{path}.row_key must contain exactly the complete QuestionContext user key"
            )
        dimension = next(iter(dimensions))
        if legacy_name and dimension != "OrganizationName":
            raise DatValidationError(
                f"{path} legacy recruiting_organization_contexts supports only OrganizationName"
            )
        values: dict[str, str] = {}
        for field_name in (
            "SubscriberName",
            "QuestionCode",
            "QstnVersionNum",
            dimension,
        ):
            value = row_key.get(field_name)
            if not isinstance(value, str) or not value:
                raise DatValidationError(
                    f"{path}.row_key.{field_name} must be a non-empty string"
                )
            values[field_name] = value
        for field_name, expected in (
            ("resolver", "resolve_live_recruiting_question_context"),
            ("canonical_source", CONTEXT_CANONICAL_SOURCES[dimension]),
            ("status", "passed"),
            ("compatibility", "passed"),
        ):
            if raw_context.get(field_name) != expected:
                raise DatValidationError(f"{path}.{field_name} must be {expected!r}")
        if raw_context.get("match_count") != 1:
            raise DatValidationError(f"{path}.match_count must be 1")
        if raw_context.get("complete") is not True:
            raise DatValidationError(f"{path}.complete must be true")
        evidence_id = raw_context.get("evidence_id")
        if not isinstance(evidence_id, str) or evidence_id not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id must reference validation_evidence.evidence_ids"
            )
        _require_sha256(
            raw_context.get("source_fingerprint"),
            path=f"{path}.source_fingerprint",
        )
        key = (
            values["SubscriberName"],
            values["QuestionCode"],
            values["QstnVersionNum"],
            dimension,
            values[dimension],
        )
        if key in contexts:
            raise DatValidationError(f"{path} duplicates Recruiting question context {key!r}")
        contexts[key] = {"evidence_id": evidence_id}
    return contexts


def _validate_recruiting_question_context(
    row: DataRow,
    *,
    canonical_contexts: dict[tuple[str, str, str, str, str], dict[str, str]] | None,
) -> None:
    """Require exact row-bound live evidence for every emitted OLFF context."""
    if row.component != "QuestionContext":
        return
    if canonical_contexts is None:
        return
    dimensions = [name for name in CONTEXT_DIMENSIONS if row.attributes.get(name)]
    if len(dimensions) != 1:
        return
    if row.attributes.get("SubscriberName") != "Recruiting":
        raise DatValidationError(
            "QuestionContext OLFF values are supported only for the exactly resolved "
            "Recruiting subscriber",
            line_number=row.line_number,
        )
    dimension = dimensions[0]
    key = (
        row.attributes.get("SubscriberName", ""),
        row.attributes.get("QuestionCode", ""),
        row.attributes.get("QstnVersionNum", ""),
        dimension,
        row.attributes.get(dimension, ""),
    )
    if key not in canonical_contexts:
        raise DatValidationError(
            f"QuestionContext.{dimension} must exactly match one passed row-bound "
            f"{CONTEXT_CANONICAL_SOURCES[dimension]} evidence entry",
            line_number=row.line_number,
        )


def _row_matches_key(row: DataRow, row_key: dict[str, str]) -> bool:
    return all(row.attributes.get(attribute) == value for attribute, value in row_key.items())


def _validate_field_value_catalogs(
    row: DataRow,
    *,
    task: str | None,
    catalogs: tuple[FieldValueCatalog, ...] | None,
) -> None:
    if task is None or catalogs is None:
        return
    for (component, attribute), resolver in FIELD_VALUE_RESOLVERS[task].items():
        value = row.attributes.get(attribute, "") if row.component == component else ""
        if not value:
            continue
        matches = [
            catalog
            for catalog in catalogs
            if catalog.component == component
            and catalog.attribute == attribute
            and catalog.resolver == resolver
            and _row_matches_key(row, catalog.row_key)
        ]
        if len(matches) != 1:
            raise DatValidationError(
                f"{component}.{attribute} requires exactly one row-bound, passed "
                f"validation_evidence.field_value_catalogs entry from {resolver}; "
                f"found {len(matches)}",
                line_number=row.line_number,
            )
        if value not in matches[0].values:
            raise DatValidationError(
                f"{component}.{attribute} value {value!r} is absent from its exact "
                f"target-proven catalog returned by {resolver}",
                line_number=row.line_number,
            )


def _matching_reference_results(
    row: DataRow,
    resolver: str,
    results: tuple[ReferenceResult, ...] | None,
) -> list[ReferenceResult]:
    if results is None:
        return []
    return [
        result
        for result in results
        if result.component == row.component
        and result.resolver == resolver
        and _row_matches_key(row, result.row_key)
    ]


def _require_reference_result(
    row: DataRow,
    resolver: str,
    *,
    results: tuple[ReferenceResult, ...] | None,
    expected_reference_key: dict[str, str] | None = None,
    passed_only: bool = False,
) -> ReferenceResult:
    matches = _matching_reference_results(row, resolver, results)
    if len(matches) != 1:
        raise DatValidationError(
            f"{row.component} requires exactly one row-bound reference_results entry "
            f"from {resolver}; found {len(matches)}",
            line_number=row.line_number,
        )
    result = matches[0]
    if passed_only and result.status != "passed":
        raise DatValidationError(
            f"{row.component} reference result from {resolver} must have status 'passed'; "
            "this gate is not waivable",
            line_number=row.line_number,
        )
    if expected_reference_key:
        mismatched = [
            name
            for name, value in expected_reference_key.items()
            if result.reference_key.get(name) != value
        ]
        if mismatched:
            raise DatValidationError(
                f"{row.component} reference result from {resolver} does not bind "
                "the emitted value(s): " + ", ".join(mismatched),
                line_number=row.line_number,
            )
    return result


def _expected_reference_key_for_row(
    row: DataRow, resolver: str
) -> dict[str, str] | None:
    bindings = REFERENCE_KEY_BINDINGS.get(resolver)
    if not bindings:
        return None
    expected: dict[str, str] = {}
    missing: list[str] = []
    for reference_name, row_attribute in bindings:
        value = row.attributes.get(row_attribute, "")
        if not value:
            missing.append(row_attribute)
        else:
            expected[reference_name] = value
    if missing:
        raise DatValidationError(
            f"{row.component} cannot run {resolver} without emitted attribute(s): "
            + ", ".join(missing),
            line_number=row.line_number,
        )
    return expected


def _is_positive_integer(value: str) -> bool:
    return bool(value) and value.isdigit() and int(value) > 0


def _validate_positive_integer(
    row: DataRow, attribute: str, *, required_when_present: bool = True
) -> None:
    value = row.attributes.get(attribute, "")
    if not value:
        if required_when_present:
            raise DatValidationError(
                f"{row.component}.{attribute} must be an integer greater than zero",
                line_number=row.line_number,
            )
        return
    if not _is_positive_integer(value):
        raise DatValidationError(
            f"{row.component}.{attribute} must be an integer greater than zero",
            line_number=row.line_number,
        )


def _validate_numeric_shapes(row: DataRow, *, task: str | None) -> None:
    for version_attribute in (
        "QstnVersionNum",
        "QstnrVersionNum",
        "VersionNumber",
        "ConditionQstnVersionNum",
    ):
        if version_attribute in row.attributes:
            _validate_positive_integer(
                row, version_attribute, required_when_present=False
            )
    for positive_attribute in ("QstnSampleSize", "RandomSampleSize"):
        if positive_attribute in row.attributes and row.attributes.get(positive_attribute):
            _validate_positive_integer(
                row, positive_attribute, required_when_present=False
            )
    if task in {"questionnaire-templates", "questionnaires"}:
        if row.component == "Section" and "SectionSeqNum" in row.attributes:
            _validate_positive_integer(row, "SectionSeqNum", required_when_present=False)
        placement_attribute = (
            "SeqNum" if task == "questionnaire-templates" else "QstnSequenceNumber"
        )
        if row.component == "Question" and placement_attribute in row.attributes:
            _validate_positive_integer(row, placement_attribute, required_when_present=False)
        if row.component in {"QuestionnaireTemplate", "Questionnaire"}:
            qstns_per_page = row.attributes.get("QstnsPerPage", "")
            if qstns_per_page and not _is_positive_integer(qstns_per_page):
                raise DatValidationError(
                    f"{row.component}.QstnsPerPage must be an integer greater than zero",
                    line_number=row.line_number,
                )
            max_score = row.attributes.get("MaxPossibleScore", "")
            if max_score:
                try:
                    parsed_score = Decimal(max_score)
                except InvalidOperation as exc:
                    raise DatValidationError(
                        f"{row.component}.MaxPossibleScore must be a finite nonnegative decimal",
                        line_number=row.line_number,
                    ) from exc
                if not parsed_score.is_finite() or parsed_score < 0:
                    raise DatValidationError(
                        f"{row.component}.MaxPossibleScore must be a finite nonnegative decimal",
                        line_number=row.line_number,
                    )
    if task == "question-library" and row.component == "Answer":
        if "SequenceNumber" in row.attributes:
            _validate_positive_integer(row, "SequenceNumber", required_when_present=False)
    if task == "questionnaires" and row.component == "Answer":
        if "AnsSequenceNumber" in row.attributes:
            _validate_positive_integer(row, "AnsSequenceNumber", required_when_present=False)

    for attribute in ("MinLength", "MaxLength", "MinSelections", "MaxSelections"):
        value = row.attributes.get(attribute, "")
        if value and (not value.isdigit() or int(value) < 0):
            raise DatValidationError(
                f"{row.component}.{attribute} must be a nonnegative integer",
                line_number=row.line_number,
            )
    for minimum, maximum in (
        ("MinLength", "MaxLength"),
        ("MinSelections", "MaxSelections"),
        ("MinThresholdScore", "MaxThresholdScore"),
    ):
        low = row.attributes.get(minimum, "")
        high = row.attributes.get(maximum, "")
        if low and high:
            try:
                low_value = Decimal(low)
                high_value = Decimal(high)
            except InvalidOperation as exc:
                raise DatValidationError(
                    f"{row.component}.{minimum} and {maximum} must be finite numbers",
                    line_number=row.line_number,
                ) from exc
            if (
                not low_value.is_finite()
                or not high_value.is_finite()
                or low_value > high_value
            ):
                raise DatValidationError(
                    f"{row.component}.{minimum} must be less than or equal to {maximum}",
                    line_number=row.line_number,
                )
    for attribute in (
        "MinThresholdScore",
        "MaxThresholdScore",
        "MaxPossibleScore",
        "ScoreWeight",
        "Score",
    ):
        value = row.attributes.get(attribute, "")
        if not value:
            continue
        try:
            parsed = Decimal(value)
        except InvalidOperation as exc:
            raise DatValidationError(
                f"{row.component}.{attribute} must be a finite decimal",
                line_number=row.line_number,
            ) from exc
        if not parsed.is_finite():
            raise DatValidationError(
                f"{row.component}.{attribute} must be a finite decimal",
                line_number=row.line_number,
            )
        if attribute == "MaxPossibleScore" and parsed < 0:
            raise DatValidationError(
                f"{row.component}.{attribute} must be nonnegative",
                line_number=row.line_number,
            )


def _validate_conditional_reference_evidence(
    row: DataRow,
    *,
    task: str | None,
    intent: str | None,
    results: tuple[ReferenceResult, ...] | None,
) -> None:
    if task is None or results is None:
        return

    if row.component == "Answer" and row.attributes.get("AnswerCode"):
        resolver = {
            "question-library": "resolve_live_question_answer_code_uniqueness",
            "questionnaires": "resolve_live_questionnaire_direct_answer_code_uniqueness",
        }.get(task)
        if resolver:
            uniqueness_result = _require_reference_result(
                row,
                resolver,
                results=results,
                expected_reference_key={"AnswerCode": row.attributes["AnswerCode"]},
                passed_only=True,
            )
            if intent == "update" and uniqueness_result.reference_key.get(
                "child_intent"
            ) == "existing":
                parent_names = (
                    ("SubscriberName", "QuestionCode", "QstnVersionNum")
                    if task == "question-library"
                    else (
                        "SubscriberName",
                        "QuestionnaireCode",
                        "QstnrVersionNum",
                        "SectionSeqNum",
                        "QuestionCode",
                        "QstnVersionNum",
                    )
                )
                mismatched = [
                    name
                    for name in parent_names
                    if uniqueness_result.reference_key.get(name)
                    != row.attributes.get(name)
                ]
                if mismatched:
                    raise DatValidationError(
                        "existing AnswerCode uniqueness evidence does not reconcile to "
                        "the same parent row: " + ", ".join(mismatched),
                        line_number=row.line_number,
                    )

    if row.component == "Answer":
        addl_code = row.attributes.get("AddlQuestionnaireCode", "")
        addl_version = row.attributes.get("AddlQstnrVersionNum", "")
        if bool(addl_code) != bool(addl_version):
            raise DatValidationError(
                "Answer.AddlQuestionnaireCode and AddlQstnrVersionNum must be supplied together",
                line_number=row.line_number,
            )
        if addl_version and not _is_positive_integer(addl_version):
            raise DatValidationError(
                "Answer.AddlQstnrVersionNum must be an integer greater than zero",
                line_number=row.line_number,
            )
        if addl_code:
            resolver = {
                "question-library": "resolve_live_question_additional_questionnaire",
                "questionnaires": "resolve_live_questionnaire_direct_additional_questionnaire",
            }.get(task)
            if resolver:
                reference_key = {
                    "AddlQuestionnaireCode": addl_code,
                    "AddlQstnrVersionNum": addl_version,
                }
                subscriber = row.attributes.get("SubscriberName", "")
                if not subscriber:
                    raise DatValidationError(
                        "Answer additional-questionnaire reference requires SubscriberName",
                        line_number=row.line_number,
                    )
                if task == "question-library" and subscriber != "Recruiting":
                    raise DatValidationError(
                        "Question Library additional-questionnaire links are supported only "
                        "for the exactly resolved Recruiting subscriber",
                        line_number=row.line_number,
                    )
                reference_key["SubscriberName"] = subscriber
                _require_reference_result(
                    row,
                    resolver,
                    results=results,
                    expected_reference_key=reference_key,
                    passed_only=True,
                )

    if row.component != "Question":
        return

    if (
        task == "questionnaires"
        and not _is_direct_question_row(row, task=task)
        and row.attributes.get("QstnrQstnResponseTypeName")
    ):
        _require_reference_result(
            row,
            "resolve_questionnaire_response_type",
            results=results,
            expected_reference_key={
                "SubscriberName": row.attributes.get("SubscriberName", ""),
                "QuestionCode": row.attributes.get("QuestionCode", ""),
                "QstnVersionNum": row.attributes.get("QstnVersionNum", ""),
                "QstnrQstnResponseTypeName": row.attributes[
                    "QstnrQstnResponseTypeName"
                ],
            },
            passed_only=True,
        )

    if task == "question-library" and row.attributes.get("CategoryName"):
        category_reference_key = {"CategoryName": row.attributes["CategoryName"]}
        if row.attributes.get("SubscriberName"):
            category_reference_key["SubscriberName"] = row.attributes["SubscriberName"]
        _require_reference_result(
            row,
            "resolve_question_category",
            results=results,
            expected_reference_key=category_reference_key,
        )

    if task == "questionnaires" and row.attributes.get("CategoryName"):
        category_reference_key = {"CategoryName": row.attributes["CategoryName"]}
        if row.attributes.get("SubscriberName"):
            category_reference_key["SubscriberName"] = row.attributes["SubscriberName"]
        _require_reference_result(
            row,
            "resolve_live_questionnaire_direct_question_category",
            results=results,
            expected_reference_key=category_reference_key,
            passed_only=True,
        )

    owner_resolver = {
        "question-library": "resolve_question_owner",
        "questionnaires": "resolve_live_questionnaire_direct_question_owner",
    }.get(task)
    privacy = row.attributes.get("PrivacyFlag", "")
    owner = row.attributes.get("OwnerPersonNumber", "")
    if owner_resolver and (privacy == "Y" or owner):
        if not owner:
            raise DatValidationError(
                "Question.OwnerPersonNumber is required when PrivacyFlag=Y",
                line_number=row.line_number,
            )
        _require_reference_result(
            row,
            owner_resolver,
            results=results,
            expected_reference_key={"OwnerPersonNumber": owner},
            passed_only=True,
        )

    rating_model = row.attributes.get("RatingModelCode", "")
    if rating_model:
        resolver = {
            "question-library": "resolve_question_rating_model",
            "questionnaires": "resolve_live_questionnaire_direct_question_rating_model",
        }.get(task)
        if resolver:
            _require_reference_result(
                row,
                resolver,
                results=results,
                expected_reference_key={"RatingModelCode": rating_model},
                passed_only=True,
            )

    condition_fields = {
        name: row.attributes.get(name, "")
        for name in (
            "ConditionQuestionCode",
            "ConditionQstnVersionNum",
            "ConditionAnswerCode",
        )
    }
    if any(condition_fields.values()):
        resolver = {
            "question-library": "resolve_controlling_question_answer",
            "questionnaires": "resolve_live_questionnaire_direct_controlling_question_answer",
        }.get(task)
        if resolver:
            subscriber = row.attributes.get("SubscriberName", "")
            if subscriber:
                condition_fields["SubscriberName"] = subscriber
            _require_reference_result(
                row,
                resolver,
                results=results,
                expected_reference_key=condition_fields,
                passed_only=True,
            )


def _is_direct_question_row(row: DataRow, *, task: str | None) -> bool:
    if task != "questionnaires" or row.component != "Question":
        return False
    reusable_placement_fields = {
        "SubscriberName",
        "QuestionnaireCode",
        "QstnrVersionNum",
        "SectionSeqNum",
        "QuestionCode",
        "QstnVersionNum",
        "QstnSequenceNumber",
        "Mandatory",
        "AdhocQstn",
        "QstnrQstnResponseTypeName",
        "QuestionType",
        "ResponseTypeName",
    }
    return any(
        value
        for attribute, value in row.attributes.items()
        if attribute not in reusable_placement_fields
        and not is_nonportable_attribute(attribute)
    )


def _validate_component_semantics(
    row: DataRow,
    *,
    task: str | None,
    response_type_pairs: tuple[ResponseTypePair, ...] | None,
) -> None:
    values = row.attributes
    if "Attachment" in row.component:
        raise DatValidationError(
            f"{row.component} is outside the current Questionnaire pillar safe scope",
            line_number=row.line_number,
        )
    attachment_content = (
        "AttachmentTitle",
        "AttachmentDescription",
        "AttachmentFile",
        "AttachmentFileName",
        "AddAttachmentFlag",
        "DeleteAttachmentFlag",
    )
    populated_attachment_content = [
        name
        for name in attachment_content
        if values.get(name)
        and not (name in {"AddAttachmentFlag", "DeleteAttachmentFlag"} and values[name] == "N")
    ]
    if populated_attachment_content:
        raise DatValidationError(
            "attachment content/mutation is outside the current Questionnaire pillar "
            "safe scope: " + ", ".join(populated_attachment_content),
            line_number=row.line_number,
        )
    if task == "questionnaire-templates" and row.component == "Answer":
        raise DatValidationError(
            "Questionnaire Template Answer rows are unsupported because embedded-question "
            "creation is outside the task safe scope",
            line_number=row.line_number,
        )
    if task == "questionnaire-templates" and row.component == "Question":
        reusable_placement_fields = {
            "SubscriberName",
            "QuestionnaireCode",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
            "SeqNum",
            "Mandatory",
            "AdhocQstn",
            "QstnResponseTypeName",
        }
        unsupported = sorted(
            name
            for name, value in values.items()
            if value
            and name not in reusable_placement_fields
            and not is_nonportable_attribute(name)
        )
        if unsupported:
            raise DatValidationError(
                "Questionnaire Template Question rows may reference reusable questions only; "
                "non-placement fields are unsupported: " + ", ".join(unsupported),
                line_number=row.line_number,
            )
    if row.component == "QuestionContext":
        populated = [name for name in CONTEXT_DIMENSIONS if values.get(name)]
        if len(populated) != 1:
            raise DatValidationError(
                "QuestionContext must populate exactly one of LocationName, "
                "OrganizationName, JobFunction, or JobFamilyName",
                line_number=row.line_number,
            )
        missing_parent = [
            name
            for name in ("SubscriberName", "QuestionCode", "QstnVersionNum")
            if not values.get(name)
        ]
        if missing_parent:
            raise DatValidationError(
                "QuestionContext is missing parent key attribute(s): "
                + ", ".join(missing_parent),
                line_number=row.line_number,
            )

    if row.component == "Question" and "ConditionDisplay" in values:
        condition_display = values.get("ConditionDisplay", "")
        condition_fields = (
            "ConditionQuestionCode",
            "ConditionQstnVersionNum",
            "ConditionAnswerCode",
        )
        populated = [name for name in condition_fields if values.get(name)]
        if condition_display == "Y" and len(populated) != len(condition_fields):
            raise DatValidationError(
                "ConditionDisplay=Y requires ConditionQuestionCode, "
                "ConditionQstnVersionNum, and ConditionAnswerCode",
                line_number=row.line_number,
            )
        if condition_display not in {"", "Y", "N"}:
            raise DatValidationError(
                f"Question.ConditionDisplay must be Y or N, not {condition_display!r}",
                line_number=row.line_number,
            )
        if condition_display != "Y" and populated:
            raise DatValidationError(
                "conditional reference fields require ConditionDisplay=Y",
                line_number=row.line_number,
            )

    if row.component == "Question" and (
        "QuestionType" in values or "ResponseTypeName" in values
    ):
        question_type = values.get("QuestionType", "")
        response_type_name = values.get("ResponseTypeName", "")
        if bool(question_type) != bool(response_type_name):
            raise DatValidationError(
                "QuestionType and ResponseTypeName must be supplied together",
                line_number=row.line_number,
            )
        if question_type and response_type_name and response_type_pairs is not None:
            matches = [
                pair
                for pair in response_type_pairs
                if pair.component == row.component
                and pair.question_type == question_type
                and pair.response_type_name == response_type_name
                and _row_matches_key(row, pair.row_key)
            ]
            if len(matches) != 1:
                raise DatValidationError(
                    "QuestionType/ResponseTypeName pair "
                    f"{(question_type, response_type_name)!r} requires exactly one "
                    "row-bound exact target-proven "
                    "validation_evidence.response_type_pairs catalog; "
                    "ResponseTypeName must be the HDL display Name and never an FSM "
                    f"ResponseTypeCode; found {len(matches)}",
                    line_number=row.line_number,
                )
            selected = matches[0]
            if task == "questionnaires":
                direct = _is_direct_question_row(row, task=task)
                allowed = (
                    {"resolve_questionnaire_direct_question_contract"}
                    if direct
                    else {
                        "resolve_questionnaire_question_version",
                        "resolve_live_questionnaire_question_version",
                    }
                )
                if selected.resolver not in allowed:
                    route = "direct" if direct else "reusable"
                    raise DatValidationError(
                        f"QuestionType/ResponseTypeName evidence for a {route} Question "
                        f"cannot use resolver {selected.resolver!r}",
                        line_number=row.line_number,
                    )


def _required_attributes_from_spec(spec: dict[str, Any] | None) -> dict[str, tuple[str, ...]]:
    if spec is None:
        return {}
    evidence = spec.get("validation_evidence")
    if not isinstance(evidence, dict):
        raise DatValidationError("spec.validation_evidence must be an object")
    component_contract = evidence.get("component_contract")
    if not isinstance(component_contract, dict):
        raise DatValidationError(
            "spec.validation_evidence.component_contract must be an object"
        )
    task = _task_from_spec(spec)
    intent = spec.get("intent")
    result: dict[str, tuple[str, ...]] = {}
    for component, contract in component_contract.items():
        if not isinstance(component, str) or not isinstance(contract, dict):
            raise DatValidationError("each component contract must be an object")
        required = contract.get("required_attributes", [])
        if not isinstance(required, list) or any(not isinstance(item, str) for item in required):
            raise DatValidationError(
                f"component contract {component!r} has invalid required_attributes"
            )
        minimum = (
            CREATE_REQUIRED_ATTRIBUTES.get(task or "", {}).get(component, ())
            if intent == "create"
            else ()
        )
        result[component] = tuple(dict.fromkeys(tuple(required) + minimum))
    return result


def _user_keys_from_spec(spec: dict[str, Any] | None) -> dict[str, tuple[str, ...]]:
    if spec is None:
        return {}
    evidence = spec.get("validation_evidence")
    if not isinstance(evidence, dict):
        raise DatValidationError("spec.validation_evidence must be an object")
    component_contract = evidence.get("component_contract")
    if not isinstance(component_contract, dict) or not component_contract:
        raise DatValidationError(
            "spec.validation_evidence.component_contract must be a non-empty object"
        )
    task = _task_from_spec(spec)
    if task is None:
        return {}
    result: dict[str, tuple[str, ...]] = {}
    for component, contract in component_contract.items():
        if not isinstance(component, str) or not component or not isinstance(contract, dict):
            raise DatValidationError("each component contract must be an object")
        user_keys = contract.get("user_keys")
        if not isinstance(user_keys, list) or not user_keys or any(
            not isinstance(item, str) or not item for item in user_keys
        ):
            raise DatValidationError(
                f"component contract {component!r} must declare non-empty user_keys"
            )
        if len(user_keys) != len(set(user_keys)):
            raise DatValidationError(
                f"component contract {component!r} repeats a user key"
            )
        declared = tuple(user_keys)
        expected = PORTABLE_USER_KEYS[task].get(component)
        if component == "QuestionContext" and task == "question-library":
            base = {"SubscriberName", "QuestionCode", "QstnVersionNum"}
            supplied = set(declared)
            dimensions = supplied.intersection(CONTEXT_DIMENSIONS)
            if supplied - base != dimensions or len(dimensions) != 1 or not base.issubset(supplied):
                raise DatValidationError(
                    "component contract 'QuestionContext' user_keys must contain the "
                    "Question parent key plus exactly one context dimension"
                )
        elif expected is not None and set(declared) != set(expected):
            raise DatValidationError(
                f"component contract {component!r} user_keys differ from the approved "
                f"portable {task} key profile"
            )
        result[component] = declared
    return result


def _require_complete_evidence_row_key(
    *,
    component: str,
    row_key: dict[str, str],
    user_keys: dict[str, tuple[str, ...]],
    evidence_path: str,
) -> None:
    expected = user_keys.get(component)
    if expected is None:
        raise DatValidationError(
            f"{evidence_path}.component {component!r} is absent from component_contract"
        )
    if set(row_key) != set(expected):
        missing = sorted(set(expected) - set(row_key))
        extra = sorted(set(row_key) - set(expected))
        details: list[str] = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unexpected " + ", ".join(extra))
        raise DatValidationError(
            f"{evidence_path}.row_key must equal the complete portable user key for "
            f"{component}: " + "; ".join(details)
        )


def _validate_evidence_row_key_profiles(
    *,
    catalogs: tuple[FieldValueCatalog, ...] | None,
    results: tuple[ReferenceResult, ...] | None,
    response_type_pairs: tuple[ResponseTypePair, ...] | None,
    user_keys: dict[str, tuple[str, ...]],
) -> None:
    for index, catalog in enumerate(catalogs or ()):
        _require_complete_evidence_row_key(
            component=catalog.component,
            row_key=catalog.row_key,
            user_keys=user_keys,
            evidence_path=f"spec.validation_evidence.field_value_catalogs[{index}]",
        )
    for index, result in enumerate(results or ()):
        _require_complete_evidence_row_key(
            component=result.component,
            row_key=result.row_key,
            user_keys=user_keys,
            evidence_path=f"spec.validation_evidence.reference_results[{index}]",
        )
    for index, pair in enumerate(response_type_pairs or ()):
        _require_complete_evidence_row_key(
            component=pair.component,
            row_key=pair.row_key,
            user_keys=user_keys,
            evidence_path=f"spec.validation_evidence.response_type_pairs[{index}]",
        )


def _required_reference_types_from_spec(
    spec: dict[str, Any] | None,
) -> dict[str, tuple[str, ...]]:
    if spec is None:
        return {}
    evidence = spec.get("validation_evidence")
    if not isinstance(evidence, dict):
        raise DatValidationError("spec.validation_evidence must be an object")
    component_contract = evidence.get("component_contract")
    if not isinstance(component_contract, dict):
        raise DatValidationError(
            "spec.validation_evidence.component_contract must be an object"
        )
    task = _task_from_spec(spec)
    if task is None:
        return {}
    result: dict[str, tuple[str, ...]] = {}
    for component, contract in component_contract.items():
        if not isinstance(component, str) or not isinstance(contract, dict):
            raise DatValidationError("each component contract must be an object")
        required = contract.get("required_reference_types", [])
        if not isinstance(required, list) or any(
            not isinstance(item, str) or not item for item in required
        ):
            raise DatValidationError(
                f"component contract {component!r} has invalid required_reference_types"
            )
        if len(required) != len(set(required)):
            raise DatValidationError(
                f"component contract {component!r} repeats a required_reference_type"
            )
        undeclared = sorted(set(required) - ALLOWED_REFERENCE_RESOLVERS[task])
        if undeclared:
            raise DatValidationError(
                f"component contract {component!r} uses undeclared reference resolver(s): "
                + ", ".join(undeclared)
            )
        result[component] = tuple(required)
    return result


def _validate_reference_result_bindings(
    rows: list[DataRow],
    *,
    required_by_component: dict[str, tuple[str, ...]],
    results: tuple[ReferenceResult, ...] | None,
) -> None:
    if results is None:
        return
    for row in rows:
        for resolver in required_by_component.get(row.component, ()):
            _require_reference_result(
                row,
                resolver,
                results=results,
                expected_reference_key=_expected_reference_key_for_row(row, resolver),
            )

    for result in results:
        matching_rows = [
            row
            for row in rows
            if row.component == result.component and _row_matches_key(row, result.row_key)
        ]
        if len(matching_rows) != 1:
            raise DatValidationError(
                "reference_results entry for "
                f"{result.component}/{result.resolver} must bind exactly one emitted row; "
                f"found {len(matching_rows)}"
            )


def _validate_field_catalog_bindings(
    rows: list[DataRow], *, catalogs: tuple[FieldValueCatalog, ...] | None
) -> None:
    if catalogs is None:
        return
    for catalog in catalogs:
        matching_rows = [
            row
            for row in rows
            if row.component == catalog.component and _row_matches_key(row, catalog.row_key)
        ]
        if len(matching_rows) != 1:
            raise DatValidationError(
                "field_value_catalogs entry for "
                f"{catalog.component}.{catalog.attribute} must bind exactly one emitted row; "
                f"found {len(matching_rows)}"
            )
        emitted_value = matching_rows[0].attributes.get(catalog.attribute, "")
        if not emitted_value:
            raise DatValidationError(
                "field_value_catalogs entry for "
                f"{catalog.component}.{catalog.attribute} is not used by its emitted row"
            )
        if emitted_value not in catalog.values:
            raise DatValidationError(
                "field_value_catalogs entry for "
                f"{catalog.component}.{catalog.attribute} does not contain emitted value "
                f"{emitted_value!r}"
            )


def _validate_response_type_pair_bindings(
    rows: list[DataRow], *, pairs: tuple[ResponseTypePair, ...] | None
) -> None:
    if pairs is None:
        return
    for pair in pairs:
        matching_rows = [
            row
            for row in rows
            if row.component == pair.component and _row_matches_key(row, pair.row_key)
        ]
        if len(matching_rows) != 1:
            raise DatValidationError(
                "response_type_pairs entry for "
                f"{pair.question_type}/{pair.response_type_name} must bind exactly one "
                f"emitted Question row; found {len(matching_rows)}"
            )
        emitted = matching_rows[0].attributes
        if (
            emitted.get("QuestionType") != pair.question_type
            or emitted.get("ResponseTypeName") != pair.response_type_name
        ):
            raise DatValidationError(
                "response_type_pairs entry does not equal the emitted "
                "QuestionType/ResponseTypeName values"
            )


def _validate_unique_sequences(rows: list[DataRow], *, task: str | None) -> None:
    if task is None:
        return
    definitions: list[tuple[str, str, tuple[str, ...]]] = []
    if task == "question-library":
        definitions.extend(
            [
                (
                    "Answer",
                    "SequenceNumber",
                    ("SubscriberName", "QuestionCode", "QstnVersionNum"),
                ),
                ("Answer", "AnswerCode", ()),
            ]
        )
    elif task == "questionnaire-templates":
        definitions.extend(
            [
                ("Section", "SectionSeqNum", ("SubscriberName", "QuestionnaireCode")),
                (
                    "Question",
                    "SeqNum",
                    ("SubscriberName", "QuestionnaireCode", "SectionSeqNum"),
                ),
            ]
        )
    elif task == "questionnaires":
        definitions.extend(
            [
                (
                    "Section",
                    "SectionSeqNum",
                    ("SubscriberName", "QuestionnaireCode", "QstnrVersionNum"),
                ),
                (
                    "Question",
                    "QstnSequenceNumber",
                    (
                        "SubscriberName",
                        "QuestionnaireCode",
                        "QstnrVersionNum",
                        "SectionSeqNum",
                    ),
                ),
                (
                    "Answer",
                    "AnsSequenceNumber",
                    (
                        "SubscriberName",
                        "QuestionnaireCode",
                        "QstnrVersionNum",
                        "SectionSeqNum",
                        "QuestionCode",
                        "QstnVersionNum",
                    ),
                ),
                ("Answer", "AnswerCode", ()),
            ]
        )

    for component, attribute, parent_attributes in definitions:
        seen: dict[tuple[str, ...], DataRow] = {}
        for row in rows:
            if row.component != component:
                continue
            value = row.attributes.get(attribute, "")
            if not value:
                continue
            key = tuple(row.attributes.get(name, "") for name in parent_attributes) + (value,)
            if key in seen:
                first = seen[key]
                parent_label = ", ".join(parent_attributes) or "the submitted DAT"
                raise DatValidationError(
                    f"{component}.{attribute} value {value!r} is duplicated within "
                    f"{parent_label}; first emitted at line {first.line_number}",
                    line_number=row.line_number,
                )
            seen[key] = row


def _validate_parent_child_integrity(rows: list[DataRow], *, task: str | None) -> None:
    relationships: dict[str, tuple[tuple[str, str, tuple[str, ...]], ...]] = {
        "question-library": (
            ("Answer", "Question", ("SubscriberName", "QuestionCode", "QstnVersionNum")),
            (
                "QuestionContext",
                "Question",
                ("SubscriberName", "QuestionCode", "QstnVersionNum"),
            ),
        ),
        "questionnaire-templates": (
            ("Section", "QuestionnaireTemplate", ("SubscriberName", "QuestionnaireCode")),
            (
                "Question",
                "Section",
                ("SubscriberName", "QuestionnaireCode", "SectionSeqNum"),
            ),
        ),
        "questionnaires": (
            (
                "Section",
                "Questionnaire",
                ("SubscriberName", "QuestionnaireCode", "QstnrVersionNum"),
            ),
            (
                "Question",
                "Section",
                (
                    "SubscriberName",
                    "QuestionnaireCode",
                    "QstnrVersionNum",
                    "SectionSeqNum",
                ),
            ),
            (
                "Answer",
                "Question",
                (
                    "SubscriberName",
                    "QuestionnaireCode",
                    "QstnrVersionNum",
                    "SectionSeqNum",
                    "QuestionCode",
                    "QstnVersionNum",
                ),
            ),
        ),
    }
    for child_component, parent_component, key_attributes in relationships.get(task or "", ()):
        parents = [row for row in rows if row.component == parent_component]
        for child in (row for row in rows if row.component == child_component):
            matches = [
                parent
                for parent in parents
                if all(
                    child.attributes.get(attribute, "")
                    and child.attributes.get(attribute) == parent.attributes.get(attribute)
                    for attribute in key_attributes
                )
            ]
            if len(matches) != 1:
                raise DatValidationError(
                    f"{child_component} must match exactly one emitted {parent_component} "
                    "by parent key " + ", ".join(key_attributes) + f"; found {len(matches)}",
                    line_number=child.line_number,
                )


def _validate_recruiting_context_flags(
    rows: list[DataRow], *, task: str | None
) -> None:
    if task != "question-library":
        return
    questions = [row for row in rows if row.component == "Question"]
    contexts = [row for row in rows if row.component == "QuestionContext"]
    parent_key = ("SubscriberName", "QuestionCode", "QstnVersionNum")
    flag_dimensions = {
        "AllLocationsFlag": "LocationName",
        "AllOrganizationsFlag": "OrganizationName",
        "AllJobFunctionsFlag": "JobFunction",
        "AllJobFamiliesFlag": "JobFamilyName",
    }
    for question in questions:
        populated_flags = [
            flag for flag in flag_dimensions if question.attributes.get(flag)
        ]
        if populated_flags and question.attributes.get("SubscriberName") != "Recruiting":
            raise DatValidationError(
                "Question OLFF All... flags are supported only for the exactly resolved "
                "Recruiting subscriber: " + ", ".join(populated_flags),
                line_number=question.line_number,
            )
        children = [
            context
            for context in contexts
            if all(
                context.attributes.get(name) == question.attributes.get(name)
                for name in parent_key
            )
        ]
        for flag, dimension in flag_dimensions.items():
            value = question.attributes.get(flag, "")
            matching = [row for row in children if row.attributes.get(dimension)]
            if value == "N" and not matching:
                raise DatValidationError(
                    f"Question.{flag}=N requires at least one exact {dimension} "
                    "QuestionContext row",
                    line_number=question.line_number,
                )
            if matching and value != "N":
                raise DatValidationError(
                    f"QuestionContext.{dimension} requires Question.{flag}=N; "
                    f"the current value is {value!r}",
                    line_number=matching[0].line_number,
                )


def _validate_direct_question_answer_contract(
    rows: list[DataRow], *, task: str | None
) -> None:
    if task != "questionnaires":
        return
    answer_parent_key = (
        "SubscriberName",
        "QuestionnaireCode",
        "QstnrVersionNum",
        "SectionSeqNum",
        "QuestionCode",
        "QstnVersionNum",
    )
    answers = [row for row in rows if row.component == "Answer"]
    for answer in answers:
        if not answer.attributes.get("LongText", ""):
            raise DatValidationError(
                "direct Questionnaire Answer.LongText must be nonblank",
                line_number=answer.line_number,
            )
    questions = [row for row in rows if row.component == "Question"]
    direct_questions = [
        row for row in questions if _is_direct_question_row(row, task=task)
    ]
    for question in direct_questions:
        direct_required = (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
            "QstnSequenceNumber",
            "QuestionText",
            "QuestionType",
            "ResponseTypeName",
            "Status",
            "PrivacyFlag",
            "CategoryName",
            "Mandatory",
            "AdhocQstn",
        )
        missing = [
            attribute
            for attribute in direct_required
            if not question.attributes.get(attribute, "")
        ]
        if missing:
            raise DatValidationError(
                "direct Question is missing required attribute(s): " + ", ".join(missing),
                line_number=question.line_number,
            )
        question_type = question.attributes.get("QuestionType", "")
        if question_type not in DIRECT_QUESTION_TYPES:
            raise DatValidationError(
                "direct Question.QuestionType must be TEXT, 1CHOICE, MULTCHOICE, or NONE",
                line_number=question.line_number,
            )
        matching_answers = [
            answer
            for answer in answers
            if all(
                answer.attributes.get(attribute, "")
                and answer.attributes.get(attribute) == question.attributes.get(attribute)
                for attribute in answer_parent_key
            )
        ]
        if question_type in CHOICE_QUESTION_TYPES and not matching_answers:
            raise DatValidationError(
                f"direct {question_type} Question requires at least one Answer row",
                line_number=question.line_number,
            )
        if question_type in {"TEXT", "NONE"} and matching_answers:
            raise DatValidationError(
                f"direct {question_type} Question must not emit Answer rows",
                line_number=question.line_number,
            )
    for answer in answers:
        parent_questions = [
            question
            for question in questions
            if all(
                answer.attributes.get(attribute, "")
                and answer.attributes.get(attribute) == question.attributes.get(attribute)
                for attribute in answer_parent_key
            )
        ]
        if len(parent_questions) == 1 and parent_questions[0] not in direct_questions:
            raise DatValidationError(
                "Questionnaire Answer rows are supported only beneath a direct Question",
                line_number=answer.line_number,
            )


def _validate_question_library_answer_contract(
    rows: list[DataRow], *, task: str | None
) -> None:
    if task != "question-library":
        return
    parent_key = ("SubscriberName", "QuestionCode", "QstnVersionNum")
    answers = [row for row in rows if row.component == "Answer"]
    for answer in answers:
        if not answer.attributes.get("LongText", ""):
            raise DatValidationError(
                "Question Library Answer.LongText must be nonblank",
                line_number=answer.line_number,
            )
    for question in (row for row in rows if row.component == "Question"):
        question_type = question.attributes.get("QuestionType", "")
        matching_answers = [
            answer
            for answer in answers
            if all(
                answer.attributes.get(attribute, "")
                and answer.attributes.get(attribute) == question.attributes.get(attribute)
                for attribute in parent_key
            )
        ]
        if question_type in CHOICE_QUESTION_TYPES and not matching_answers:
            raise DatValidationError(
                f"Question Library {question_type} Question requires at least one Answer row",
                line_number=question.line_number,
            )
        if question_type in {"TEXT", "NONE"} and matching_answers:
            raise DatValidationError(
                f"Question Library {question_type} Question must not emit Answer rows",
                line_number=question.line_number,
            )


def _validate_question_design_semantics(
    rows: list[DataRow],
    *,
    task: str | None,
    results: tuple[ReferenceResult, ...] | None,
) -> None:
    if task not in {"question-library", "questionnaires"}:
        return
    questions = [
        row
        for row in rows
        if row.component == "Question"
        and (task == "question-library" or _is_direct_question_row(row, task=task))
    ]
    answers = [row for row in rows if row.component == "Answer"]
    parent_names = (
        ("SubscriberName", "QuestionCode", "QstnVersionNum")
        if task == "question-library"
        else (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
            "QuestionCode",
            "QstnVersionNum",
        )
    )
    for question in questions:
        children = [
            answer
            for answer in answers
            if all(
                answer.attributes.get(name)
                and answer.attributes.get(name) == question.attributes.get(name)
                for name in parent_names
            )
        ]
        question_type = question.attributes.get("QuestionType", "")
        response_name = question.attributes.get("ResponseTypeName", "")
        selection_fields = ("MinSelections", "MaxSelections")
        text_fields = ("MinLength", "MaxLength")
        date_fields = ("MinDate", "MaxDate")
        if question_type in {"TEXT", "NONE"}:
            incompatible = [name for name in selection_fields if question.attributes.get(name)]
            if incompatible:
                raise DatValidationError(
                    f"{question_type} Question must not use choice-selection fields: "
                    + ", ".join(incompatible),
                    line_number=question.line_number,
                )
        if question_type in CHOICE_QUESTION_TYPES:
            incompatible = [
                name for name in text_fields + date_fields if question.attributes.get(name)
            ]
            if incompatible:
                raise DatValidationError(
                    f"{question_type} Question must not use text/date bound fields: "
                    + ", ".join(incompatible),
                    line_number=question.line_number,
                )
            max_selections = question.attributes.get("MaxSelections", "")
            min_selections = question.attributes.get("MinSelections", "")
            if max_selections and int(max_selections) > len(children):
                raise DatValidationError(
                    "Question.MaxSelections cannot exceed the emitted answer population",
                    line_number=question.line_number,
                )
            if min_selections and int(min_selections) > len(children):
                raise DatValidationError(
                    "Question.MinSelections cannot exceed the emitted answer population",
                    line_number=question.line_number,
                )
            if question_type == "1CHOICE" and any(
                int(value) > 1
                for value in (min_selections, max_selections)
                if value
            ):
                raise DatValidationError(
                    "1CHOICE selection bounds cannot exceed 1",
                    line_number=question.line_number,
                )
        populated_dates = {
            name: question.attributes[name]
            for name in date_fields
            if question.attributes.get(name)
        }
        if populated_dates:
            if "date" not in response_name.lower():
                raise DatValidationError(
                    "Question MinDate/MaxDate require an exact target-proven date response type",
                    line_number=question.line_number,
                )
            resolver = (
                "resolve_question_date_bounds"
                if task == "question-library"
                else "resolve_questionnaire_direct_question_date_bounds"
            )
            date_result = _require_reference_result(
                question,
                resolver,
                results=results,
                expected_reference_key=populated_dates,
                passed_only=True,
            )
            returned_format = date_result.reference_key.get("DateFormat")
            format_map = {
                "YYYY-MM-DD": "%Y-%m-%d",
                "yyyy-MM-dd": "%Y-%m-%d",
                "YYYY/MM/DD": "%Y/%m/%d",
                "yyyy/MM/dd": "%Y/%m/%d",
            }
            parser_format = format_map.get(returned_format)
            if parser_format is None:
                raise DatValidationError(
                    "date-bound evidence must include a supported exact target DateFormat",
                    line_number=question.line_number,
                )
            parsed_dates: dict[str, datetime] = {}
            for attribute, value in populated_dates.items():
                try:
                    parsed_dates[attribute] = datetime.strptime(value, parser_format)
                except ValueError as exc:
                    raise DatValidationError(
                        f"Question.{attribute} does not match target DateFormat {returned_format}",
                        line_number=question.line_number,
                    ) from exc
                if parsed_dates[attribute].strftime(parser_format) != value:
                    raise DatValidationError(
                        f"Question.{attribute} must use the exact zero-padded target "
                        f"DateFormat {returned_format}",
                        line_number=question.line_number,
                    )
            if (
                "MinDate" in parsed_dates
                and "MaxDate" in parsed_dates
                and parsed_dates["MinDate"] > parsed_dates["MaxDate"]
            ):
                raise DatValidationError(
                    "Question.MinDate must be less than or equal to MaxDate",
                    line_number=question.line_number,
                )
        sample_size = question.attributes.get("QstnSampleSize", "")
        if sample_size and int(sample_size) > len(children):
            raise DatValidationError(
                "Question.QstnSampleSize cannot exceed the emitted answer population",
                line_number=question.line_number,
            )
        scoring_fields = (
            "MinThresholdScore",
            "MaxThresholdScore",
            "MaxPossibleScore",
            "RatingModelCode",
        )
        answer_scoring = any(
            any(answer.attributes.get(name) for name in ("Score", "ScoreWeight", "CorrectFlag"))
            for answer in children
        )
        scoring_supplied = any(question.attributes.get(name) for name in scoring_fields) or answer_scoring
        scored = question.attributes.get("ScoredFlag", "")
        if scoring_supplied and scored != "Y":
            raise DatValidationError(
                "Question scoring fields require ScoredFlag=Y",
                line_number=question.line_number,
            )
        thresholds = (
            question.attributes.get("MinThresholdScore", ""),
            question.attributes.get("MaxThresholdScore", ""),
        )
        if bool(thresholds[0]) != bool(thresholds[1]):
            raise DatValidationError(
                "Question MinThresholdScore and MaxThresholdScore must be supplied together",
                line_number=question.line_number,
            )
        if scored == "Y" and not scoring_supplied:
            raise DatValidationError(
                "ScoredFlag=Y requires a complete answer score, threshold, or rating-model design",
                line_number=question.line_number,
            )
        if scoring_supplied:
            for answer_attribute in ("Score", "ScoreWeight", "CorrectFlag"):
                if any(answer.attributes.get(answer_attribute) for answer in children):
                    missing = [
                        answer.attributes.get("AnswerCode", "<unknown>")
                        for answer in children
                        if not answer.attributes.get(answer_attribute)
                    ]
                    if missing:
                        raise DatValidationError(
                            f"Question answer scoring field {answer_attribute} must be supplied "
                            "for every answer in the scored design; missing: "
                            + ", ".join(missing),
                            line_number=question.line_number,
                        )
            scoring_payload = {
                "question": {
                    name: question.attributes[name]
                    for name in (
                        "ScoredFlag",
                        "MinThresholdScore",
                        "MaxThresholdScore",
                        "MaxPossibleScore",
                        "RatingModelCode",
                    )
                    if question.attributes.get(name)
                },
                "answers": [
                    {
                        name: answer.attributes[name]
                        for name in ("AnswerCode", "Score", "ScoreWeight", "CorrectFlag")
                        if answer.attributes.get(name)
                    }
                    for answer in sorted(
                        children,
                        key=lambda item: item.attributes.get("AnswerCode", ""),
                    )
                ],
            }
            design_sha = hashlib.sha256(
                json.dumps(
                    scoring_payload,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest()
            scoring_resolver = (
                "resolve_question_scoring"
                if task == "question-library"
                else "resolve_questionnaire_direct_question_scoring"
            )
            _require_reference_result(
                question,
                scoring_resolver,
                results=results,
                expected_reference_key={"ScoringDesignSha256": design_sha},
                passed_only=True,
            )


def _validate_create_hierarchy_cardinality(
    rows: list[DataRow], *, task: str | None, intent: str | None
) -> None:
    if intent != "create":
        return
    main_root = {
        "questionnaire-templates": "QuestionnaireTemplate",
        "questionnaires": "Questionnaire",
    }.get(task or "")
    if (
        main_root
        and any(row.component == main_root for row in rows)
        and not any(row.component == "Section" for row in rows)
    ):
        root = "Questionnaire Template" if task == "questionnaire-templates" else "Questionnaire"
        raise DatValidationError(f"{root} create requires at least one Section row")


def _validate_random_section_samples(
    rows: list[DataRow], *, task: str | None
) -> None:
    if task not in {"questionnaire-templates", "questionnaires"}:
        return
    parent_names = (
        ("SubscriberName", "QuestionnaireCode", "SectionSeqNum")
        if task == "questionnaire-templates"
        else (
            "SubscriberName",
            "QuestionnaireCode",
            "QstnrVersionNum",
            "SectionSeqNum",
        )
    )
    questions = [row for row in rows if row.component == "Question"]
    for section in (row for row in rows if row.component == "Section"):
        sample_size = section.attributes.get("RandomSampleSize", "")
        if not sample_size:
            continue
        if section.attributes.get("QuestionOrder") != "R":
            raise DatValidationError(
                "Section.RandomSampleSize is allowed only when QuestionOrder is the "
                "target-proven random code R",
                line_number=section.line_number,
            )
        eligible = sum(
            1
            for question in questions
            if all(
                question.attributes.get(name)
                and question.attributes.get(name) == section.attributes.get(name)
                for name in parent_names
            )
        )
        if int(sample_size) > eligible:
            raise DatValidationError(
                "Section.RandomSampleSize cannot exceed the emitted eligible question population",
                line_number=section.line_number,
            )


def _validate_required_task_references(
    rows: list[DataRow],
    *,
    task: str | None,
    intent: str | None,
    results: tuple[ReferenceResult, ...] | None,
) -> None:
    if task is None:
        return

    def require(
        row: DataRow,
        resolver: str,
        reference_key: dict[str, str],
    ) -> ReferenceResult:
        return _require_reference_result(
            row,
            resolver,
            results=results,
            expected_reference_key=reference_key,
            passed_only=True,
        )

    if task == "question-library":
        for row in (item for item in rows if item.component == "Question"):
            business_key = {
                name: row.attributes[name]
                for name in ("SubscriberName", "QuestionCode", "QstnVersionNum")
            }
            require(
                row,
                "resolve_question_subscriber",
                {"SubscriberName": row.attributes["SubscriberName"]},
            )
            require(row, "resolve_question_existing_identity", business_key)
        for row in (item for item in rows if item.component == "QuestionTranslation"):
            if intent != "create":
                raise DatValidationError(
                    "QuestionTranslation update is outside the current task safe scope",
                    line_number=row.line_number,
                )
            translation_key = {
                name: row.attributes[name]
                for name in (
                    "SubscriberName",
                    "QuestionCode",
                    "QstnVersionNum",
                    "Language",
                )
            }
            require(
                row,
                "resolve_question_language",
                translation_key,
            )
            identity = require(
                row,
                "resolve_question_translation_existing_identity",
                translation_key,
            )
            if identity.match_count != 0:
                raise DatValidationError(
                    "QuestionTranslation create requires zero exact existing translation matches",
                    line_number=row.line_number,
                )

    elif task == "questionnaire-templates":
        for row in (
            item for item in rows if item.component == "QuestionnaireTemplate"
        ):
            require(
                row,
                "resolve_template_subscriber",
                {"SubscriberName": row.attributes["SubscriberName"]},
            )
            require(
                row,
                "resolve_template_existing_identity",
                {
                    "SubscriberName": row.attributes["SubscriberName"],
                    "QuestionnaireCode": row.attributes["QuestionnaireCode"],
                },
            )
            privacy = row.attributes.get("PrivacyFlag", "")
            owner = row.attributes.get("OwnerPersonNumber", "")
            if privacy == "Y" or owner:
                if not owner:
                    raise DatValidationError(
                        "QuestionnaireTemplate.OwnerPersonNumber is required when PrivacyFlag=Y",
                        line_number=row.line_number,
                    )
                require(
                    row,
                    "resolve_template_owner",
                    {"OwnerPersonNumber": owner},
                )
        for row in (item for item in rows if item.component == "Question"):
            require(
                row,
                "resolve_template_question_version",
                {
                    "SubscriberName": row.attributes["SubscriberName"],
                    "QuestionCode": row.attributes["QuestionCode"],
                    "QstnVersionNum": row.attributes["QstnVersionNum"],
                },
            )

    elif task == "questionnaires":
        for row in (item for item in rows if item.component == "Questionnaire"):
            require(
                row,
                "resolve_questionnaire_subscriber",
                {"SubscriberName": row.attributes["SubscriberName"]},
            )
            require(
                row,
                "resolve_questionnaire_existing_identity",
                {
                    "SubscriberName": row.attributes["SubscriberName"],
                    "QuestionnaireCode": row.attributes["QuestionnaireCode"],
                    "QstnrVersionNum": row.attributes["QstnrVersionNum"],
                },
            )
            category = row.attributes.get("CategoryName", "")
            if category:
                require(
                    row,
                    "resolve_questionnaire_category",
                    {
                        "SubscriberName": row.attributes["SubscriberName"],
                        "CategoryName": category,
                    },
                )
            template_code = row.attributes.get("TemplateQstnrCode", "")
            if template_code:
                require(
                    row,
                    "resolve_questionnaire_template",
                    {
                        "SubscriberName": row.attributes["SubscriberName"],
                        "TemplateQstnrCode": template_code,
                    },
                )
            privacy = row.attributes.get("PrivacyFlag", "")
            owner = row.attributes.get("OwnerPersonNumber", "")
            if privacy == "Y" or owner:
                if not owner:
                    raise DatValidationError(
                        "Questionnaire.OwnerPersonNumber is required when PrivacyFlag=Y",
                        line_number=row.line_number,
                    )
                require(
                    row,
                    "resolve_questionnaire_owner",
                    {"OwnerPersonNumber": owner},
                )
        for row in (
            item for item in rows if item.component == "QuestionnaireTranslation"
        ):
            translation_key = {
                name: row.attributes[name]
                for name in (
                    "SubscriberName",
                    "QuestionnaireCode",
                    "VersionNumber",
                    "TemplateFlag",
                    "Language",
                )
            }
            require(
                row,
                "resolve_questionnaire_language",
                translation_key,
            )
            identity = require(
                row,
                "resolve_questionnaire_translation_existing_identity",
                translation_key,
            )
            if identity.match_count != 0:
                raise DatValidationError(
                    "QuestionnaireTranslation create requires zero exact existing translation matches",
                    line_number=row.line_number,
                )
        for row in (item for item in rows if item.component == "Question"):
            if _is_direct_question_row(row, task=task):
                require(
                    row,
                    "resolve_questionnaire_direct_question_contract",
                    {
                        "SubscriberName": row.attributes["SubscriberName"],
                        "QuestionCode": row.attributes["QuestionCode"],
                        "QstnVersionNum": row.attributes["QstnVersionNum"],
                        "QuestionType": row.attributes["QuestionType"],
                    },
                )
            else:
                require(
                    row,
                    "resolve_questionnaire_question_version",
                    {
                        "SubscriberName": row.attributes["SubscriberName"],
                        "QuestionCode": row.attributes["QuestionCode"],
                        "QstnVersionNum": row.attributes["QstnVersionNum"],
                    },
                )


def _require_string_list(value: Any, *, path: str) -> list[str]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item for item in value
    ):
        raise DatValidationError(f"{path} must be an array of non-empty strings")
    if len(value) != len(set(value)):
        raise DatValidationError(f"{path} must not contain duplicates")
    return value


def _require_timestamp(value: Any, *, path: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise DatValidationError(f"{path} must be an RFC 3339 timestamp with timezone")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DatValidationError(
            f"{path} must be an RFC 3339 timestamp with timezone"
        ) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DatValidationError(f"{path} must include a timezone")
    return parsed


def _canonical_sha256(value: Any) -> str:
    try:
        payload = json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise DatValidationError(
            f"inactivation review value is not canonical JSON: {exc}"
        ) from exc
    return hashlib.sha256(payload).hexdigest()


def _inactivation_approval_basis(
    snapshot: Any, *, path: str
) -> dict[str, Any]:
    """Validate and project the schema-2 comparator's material approval scope."""

    if not isinstance(snapshot, dict):
        raise DatValidationError(f"{path} must be a schema-2 review snapshot object")
    if snapshot.get("review_schema") != 2:
        raise DatValidationError(f"{path}.review_schema must be 2")
    if (
        snapshot.get("task") != "question-library"
        or snapshot.get("requested_operation") != "inactivate"
    ):
        raise DatValidationError(
            f"{path} must describe Question Library inactivation"
        )
    for field in INACTIVATION_APPROVAL_SCOPE_FIELDS:
        if field not in snapshot:
            raise DatValidationError(f"{path} is missing approval field {field!r}")
    environment = snapshot.get("environment")
    scan_id = snapshot.get("scan_id")
    for field_name, value in (("environment", environment), ("scan_id", scan_id)):
        if not isinstance(value, str) or not value:
            raise DatValidationError(f"{path}.{field_name} must be a non-empty string")
    _require_timestamp(snapshot.get("checked_at"), path=f"{path}.checked_at")
    _require_sha256(
        snapshot.get("preserved_values_sha256"),
        path=f"{path}.preserved_values_sha256",
    )

    release = snapshot.get("release_evidence")
    if not isinstance(release, dict) or set(release) != {"status", "value"}:
        raise DatValidationError(
            f"{path}.release_evidence must contain only status and value"
        )
    if release.get("status") == "verified":
        if not isinstance(release.get("value"), str) or not release["value"]:
            raise DatValidationError(
                f"{path}.release_evidence verified status requires a non-empty value"
            )
    elif release.get("status") == "unavailable":
        if release.get("value") is not None:
            raise DatValidationError(
                f"{path}.release_evidence unavailable status requires a null value"
            )
    else:
        raise DatValidationError(
            f"{path}.release_evidence.status must be verified or unavailable"
        )

    principal = snapshot.get("principal_evidence")
    if not isinstance(principal, dict) or set(principal) != {
        "status",
        "fingerprint_sha256",
    }:
        raise DatValidationError(
            f"{path}.principal_evidence must contain only status and fingerprint_sha256"
        )
    if principal.get("status") == "verified":
        _require_sha256(
            principal.get("fingerprint_sha256"),
            path=f"{path}.principal_evidence.fingerprint_sha256",
        )
    elif principal.get("status") == "unavailable":
        if principal.get("fingerprint_sha256") is not None:
            raise DatValidationError(
                f"{path}.principal_evidence unavailable status requires a null fingerprint"
            )
    else:
        raise DatValidationError(
            f"{path}.principal_evidence.status must be verified or unavailable"
        )

    question_key = snapshot.get("question_key")
    if not isinstance(question_key, dict) or set(question_key) != {
        "SubscriberName",
        "QuestionCode",
        "QstnVersionNum",
    }:
        raise DatValidationError(
            f"{path}.question_key must contain the exact portable versioned key"
        )
    if any(
        not isinstance(question_key.get(field), str) or not question_key[field]
        for field in ("SubscriberName", "QuestionCode")
    ):
        raise DatValidationError(
            f"{path}.question_key subscriber and code must be non-empty strings"
        )
    if (
        isinstance(question_key.get("QstnVersionNum"), bool)
        or not isinstance(question_key.get("QstnVersionNum"), int)
        or question_key["QstnVersionNum"] <= 0
    ):
        raise DatValidationError(
            f"{path}.question_key.QstnVersionNum must be a positive integer"
        )

    state = snapshot.get("current_state")
    if (
        not isinstance(state, dict)
        or state.get("Status") != "A"
        or state.get("LatestVersion") != "Y"
        or state.get("UpdateAllowedFlag") is not True
    ):
        raise DatValidationError(
            f"{path}.current_state must prove active, latest, and positively updateable"
        )
    if state.get("InUse") != "N" or state.get("Seeded") is not False or state.get(
        "Locked"
    ) is not False:
        raise DatValidationError(
            f"{path}.current_state must prove InUse=N, Seeded=false, and Locked=false"
        )
    if snapshot.get("lifecycle_conflicts") != []:
        raise DatValidationError(f"{path}.lifecycle_conflicts must be empty")
    if (
        snapshot.get("change") != {"Status": {"from": "A", "to": "I"}}
        or snapshot.get("changed_fields") != ["Status"]
        or isinstance(snapshot.get("child_rows"), bool)
        or snapshot.get("child_rows") != 0
    ):
        raise DatValidationError(
            f"{path} permits only Status A to I with no child rows"
        )

    checks = snapshot.get("checks")
    required_checks = (
        "identity_exact",
        "fresh",
        "hdl_contract_validated",
        "inactive_status_validated",
        "preserved_values_verified",
        "lifecycle_state_checked",
    )
    if not isinstance(checks, dict) or any(
        checks.get(field) is not True for field in required_checks
    ):
        raise DatValidationError(
            f"{path}.checks must prove identity, freshness, HDL contract, inactive "
            "status, preservation, and lifecycle state"
        )

    template = snapshot.get("template")
    if (
        not isinstance(template, dict)
        or set(template)
        != {"file", "sha256", "contract_sha256", "supported_operation"}
        or template.get("file") != "Question.dat"
        or template.get("supported_operation") != "MERGE"
    ):
        raise DatValidationError(
            f"{path}.template must bind Question.dat and supported MERGE"
        )
    _require_sha256(template.get("sha256"), path=f"{path}.template.sha256")
    _require_sha256(
        template.get("contract_sha256"), path=f"{path}.template.contract_sha256"
    )

    visible_usage = snapshot.get("visible_usage")
    if not isinstance(visible_usage, dict) or visible_usage.get("coverage") != "partial":
        raise DatValidationError(
            f"{path}.visible_usage.coverage must remain partial"
        )
    endpoints = visible_usage.get("endpoints")
    if not isinstance(endpoints, dict) or set(endpoints) != set(
        INACTIVATION_REQUIRED_ENDPOINTS
    ):
        raise DatValidationError(
            f"{path}.visible_usage.endpoints must contain exactly both declared endpoints"
        )
    lookup_scopes: dict[str, str] = {}
    for endpoint_name, endpoint in endpoints.items():
        endpoint_path = f"{path}.visible_usage.endpoints.{endpoint_name}"
        if not isinstance(endpoint, dict) or any(
            endpoint.get(field) is not True
            for field in (
                "success",
                "pagination_complete",
                "child_pagination_complete",
                "scope_verified",
            )
        ):
            raise DatValidationError(
                f"{endpoint_path} must prove successful complete scope-verified traversal"
            )
        if endpoint.get("matching_placements") != []:
            raise DatValidationError(
                f"{endpoint_path}.matching_placements must be empty"
            )
        lookup_scopes[endpoint_name] = _require_sha256(
            endpoint.get("request_scope_sha256"),
            path=f"{endpoint_path}.request_scope_sha256",
        )

    diagnostics = snapshot.get("scan_diagnostics")
    if not isinstance(diagnostics, dict):
        raise DatValidationError(f"{path}.scan_diagnostics must be an object")
    for field in ("templates_checked", "placements_checked"):
        value = diagnostics.get(field)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise DatValidationError(
                f"{path}.scan_diagnostics.{field} must be a nonnegative integer"
            )
    _require_sha256(
        diagnostics.get("template_set_sha256"),
        path=f"{path}.scan_diagnostics.template_set_sha256",
    )

    return {
        **{field: snapshot[field] for field in INACTIVATION_APPROVAL_SCOPE_FIELDS},
        "review_schema": 2,
        "task": "question-library",
        "requested_operation": "inactivate",
        "coverage": "partial",
        "lookup_scopes": lookup_scopes,
    }


def _validate_changed_and_preserved_fields(
    row: DataRow,
    *,
    changed: list[str],
    preserved: list[str],
    user_keys: tuple[str, ...],
    path: str,
) -> None:
    changed_set = set(changed)
    preserved_set = set(preserved)
    if changed_set & preserved_set:
        raise DatValidationError(f"{path} changed and preserved fields must be disjoint")
    forbidden = sorted(
        name
        for name in changed_set
        if name in user_keys or is_nonportable_attribute(name) or name == "UpdateAllowed"
    )
    if forbidden:
        raise DatValidationError(
            f"{path} must not change immutable/nonportable attribute(s): "
            + ", ".join(forbidden)
        )
    unknown = sorted((changed_set | preserved_set) - set(row.attributes))
    if unknown:
        raise DatValidationError(
            f"{path} names attribute(s) absent from the live component: "
            + ", ".join(unknown)
        )
    emitted_nonkey = {
        name
        for name, value in row.attributes.items()
        if value and name not in user_keys and not is_nonportable_attribute(name)
    }
    if changed_set | preserved_set != emitted_nonkey:
        missing = sorted(emitted_nonkey - changed_set - preserved_set)
        extra = sorted((changed_set | preserved_set) - emitted_nonkey)
        detail: list[str] = []
        if missing:
            detail.append("unclassified emitted fields: " + ", ".join(missing))
        if extra:
            detail.append("listed but not emitted fields: " + ", ".join(extra))
        raise DatValidationError(f"{path} does not cover the emitted row; " + "; ".join(detail))


def _validate_update_contract(
    rows: list[DataRow],
    *,
    spec: dict[str, Any] | None,
    task: str | None,
    user_keys_by_component: dict[str, tuple[str, ...]],
    reference_results: tuple[ReferenceResult, ...] | None,
) -> None:
    if not isinstance(spec, dict) or spec.get("intent") != "update":
        return
    contract = spec.get("update_contract")
    if not isinstance(contract, dict) or not contract:
        raise DatValidationError("update intent requires a non-empty update_contract object")
    evidence_context = _validation_evidence(spec)
    if evidence_context is None or task is None:
        raise DatValidationError("update intent requires validation evidence and a task")
    evidence, evidence_ids = evidence_context

    raw_states = evidence.get("update_state_results")
    if not isinstance(raw_states, list) or not raw_states:
        raise DatValidationError(
            "update intent requires non-empty validation_evidence.update_state_results"
        )
    expected_state_resolver = {
        "question-library": "resolve_question_existing_identity",
        "questionnaire-templates": "resolve_template_existing_identity",
        "questionnaires": "resolve_questionnaire_existing_identity",
    }[task]
    parsed_states: list[dict[str, Any]] = []
    state_identities: set[tuple[str, tuple[tuple[str, str], ...]]] = set()
    for index, raw_state in enumerate(raw_states):
        path = f"spec.validation_evidence.update_state_results[{index}]"
        if not isinstance(raw_state, dict):
            raise DatValidationError(f"{path} must be an object")
        component = raw_state.get("component")
        row_key = raw_state.get("row_key")
        if not isinstance(component, str) or not component:
            raise DatValidationError(f"{path}.component must be a non-empty string")
        expected_keys = user_keys_by_component.get(component)
        if (
            expected_keys is None
            or not isinstance(row_key, dict)
            or set(row_key) != set(expected_keys)
            or any(not isinstance(value, str) or not value for value in row_key.values())
        ):
            raise DatValidationError(
                f"{path}.row_key must equal the complete portable {component} key"
            )
        identity = (component, tuple(sorted(row_key.items())))
        if identity in state_identities:
            raise DatValidationError(f"{path} duplicates an update-state row")
        state_identities.add(identity)
        if raw_state.get("resolver") != expected_state_resolver:
            raise DatValidationError(
                f"{path}.resolver must be {expected_state_resolver!r}"
            )
        evidence_id = raw_state.get("evidence_id")
        if not isinstance(evidence_id, str) or evidence_id not in evidence_ids:
            raise DatValidationError(
                f"{path}.evidence_id must reference validation_evidence.evidence_ids"
            )
        _require_sha256(
            raw_state.get("source_fingerprint"),
            path=f"{path}.source_fingerprint",
        )
        match_count = raw_state.get("match_count")
        if isinstance(match_count, bool) or not isinstance(match_count, int) or match_count < 0:
            raise DatValidationError(f"{path}.match_count must be a nonnegative integer")
        if raw_state.get("complete") is not True:
            raise DatValidationError(f"{path}.complete must be true")
        if raw_state.get("operation") != "MERGE":
            raise DatValidationError(f"{path}.operation must be 'MERGE'")
        mutable_fields = _require_string_list(
            raw_state.get("mutable_fields", []), path=f"{path}.mutable_fields"
        )
        addable_fields = _require_string_list(
            raw_state.get("addable_fields", []), path=f"{path}.addable_fields"
        )
        current_values = raw_state.get("current_values")
        if not isinstance(current_values, dict) or any(
            not isinstance(name, str)
            or not name
            or not isinstance(value, str)
            for name, value in current_values.items()
        ):
            raise DatValidationError(
                f"{path}.current_values must be an object of string values"
            )
        parsed_states.append(
            {
                **raw_state,
                "component": component,
                "row_key": dict(row_key),
                "evidence_id": evidence_id,
                "match_count": match_count,
                "mutable_fields": mutable_fields,
                "addable_fields": addable_fields,
                "current_values": dict(current_values),
            }
        )

    def state_for(row: DataRow) -> dict[str, Any]:
        matches = [
            state
            for state in parsed_states
            if state["component"] == row.component
            and _row_matches_key(row, state["row_key"])
        ]
        if len(matches) != 1:
            raise DatValidationError(
                f"update state for emitted {row.component} row must resolve exactly once; "
                f"found {len(matches)}",
                line_number=row.line_number,
            )
        return matches[0]

    def validate_state_fields(
        row: DataRow,
        state: dict[str, Any],
        *,
        changed: list[str],
        preserved: list[str],
        path: str,
    ) -> None:
        mutable = set(state["mutable_fields"])
        unproven = sorted(set(changed) - mutable)
        if unproven:
            raise DatValidationError(
                f"{path} changed field(s) lack live mutability evidence: "
                + ", ".join(unproven)
            )
        current_values = state["current_values"]
        missing = sorted((set(changed) | set(preserved)) - set(current_values))
        if missing:
            raise DatValidationError(
                f"{path} current readback omits field(s): " + ", ".join(missing)
            )
        mismatched = sorted(
            name for name in preserved if current_values[name] != row.attributes.get(name)
        )
        if mismatched:
            raise DatValidationError(
                f"{path} preserved field(s) differ from exact current readback: "
                + ", ".join(mismatched)
            )
        unchanged = sorted(
            name for name in changed if current_values[name] == row.attributes.get(name)
        )
        if unchanged:
            raise DatValidationError(
                f"{path} changed field(s) are no-ops against current readback: "
                + ", ".join(unchanged)
            )

    if contract.get("existing_identity_status") != "passed":
        raise DatValidationError("update_contract.existing_identity_status must be 'passed'")
    if contract.get("update_allowed") is not True:
        raise DatValidationError("update_contract.update_allowed must be true")
    current_state_id = contract.get("current_state_evidence_id")
    if not isinstance(current_state_id, str) or current_state_id not in evidence_ids:
        raise DatValidationError(
            "update_contract.current_state_evidence_id must reference validation_evidence.evidence_ids"
        )
    _require_timestamp(
        contract.get("current_state_checked_at"),
        path="update_contract.current_state_checked_at",
    )

    root_component = {
        "question-library": "Question",
        "questionnaire-templates": "QuestionnaireTemplate",
        "questionnaires": "Questionnaire",
    }[task]
    root_rows = [row for row in rows if row.component == root_component]
    if len(root_rows) != 1:
        raise DatValidationError(
            f"update_contract requires exactly one emitted {root_component} root; "
            f"found {len(root_rows)}"
        )
    root = root_rows[0]
    root_state = state_for(root)
    if root_state["match_count"] != 1:
        raise DatValidationError("root update_state_results.match_count must be 1")
    if root_state.get("update_allowed") is not True:
        raise DatValidationError("root update_state_results.update_allowed must be true")
    if root_state["evidence_id"] != current_state_id:
        raise DatValidationError(
            "update_contract.current_state_evidence_id must identify the exact root update state"
        )

    if task == "question-library":
        changed_name = "changed_fields"
        preserved_name = "preserved_fields"
    else:
        full_status_name = (
            "full_template_readback_status"
            if task == "questionnaire-templates"
            else "full_questionnaire_readback_status"
        )
        if contract.get(full_status_name) != "passed":
            raise DatValidationError(f"update_contract.{full_status_name} must be 'passed'")
        mutability_id = contract.get("mutability_evidence_id")
        if not isinstance(mutability_id, str) or mutability_id not in evidence_ids:
            raise DatValidationError(
                "update_contract.mutability_evidence_id must reference "
                "validation_evidence.evidence_ids"
            )
        if mutability_id != root_state["evidence_id"]:
            raise DatValidationError(
                "update_contract.mutability_evidence_id must identify the exact root update state"
            )
        lifecycle = root_state.get("lifecycle")
        if not isinstance(lifecycle, dict):
            raise DatValidationError(
                "root update_state_results.lifecycle must be an object"
            )
        for name in ("in_use", "seeded", "locked", "impact_complete"):
            if not isinstance(lifecycle.get(name), bool):
                raise DatValidationError(
                    f"root update_state_results.lifecycle.{name} must be boolean"
                )
        if contract.get("in_use") != lifecycle["in_use"]:
            raise DatValidationError(
                "update_contract.in_use must equal the exact root lifecycle evidence"
            )
        if lifecycle["locked"] or lifecycle["seeded"]:
            raise DatValidationError("seeded or locked root state blocks update")
        if lifecycle["in_use"] and lifecycle["impact_complete"] is not True:
            raise DatValidationError(
                "an in-use update requires complete impact evidence"
            )
        if task == "questionnaires":
            if not isinstance(lifecycle.get("latest_version"), bool):
                raise DatValidationError(
                    "root update_state_results.lifecycle.latest_version must be boolean"
                )
            if contract.get("latest_version") != lifecycle["latest_version"]:
                raise DatValidationError(
                    "update_contract.latest_version must equal exact lifecycle evidence"
                )
            if contract.get("latest_version") is not True:
                raise DatValidationError("update_contract.latest_version must be true")
            if contract.get("template_linkage_intent") not in {"preserve", "change"}:
                raise DatValidationError(
                    "update_contract.template_linkage_intent must be 'preserve' or 'change'"
                )
            if not isinstance(lifecycle.get("responses_exist"), bool):
                raise DatValidationError(
                    "root update_state_results.lifecycle.responses_exist must be boolean"
                )
            if contract.get("responses_exist") != lifecycle["responses_exist"]:
                raise DatValidationError(
                    "update_contract.responses_exist must equal exact lifecycle evidence"
                )
            if lifecycle["responses_exist"] and lifecycle["impact_complete"] is not True:
                raise DatValidationError(
                    "a response-bearing update requires complete impact evidence"
                )
        changed_name = "root_changed_fields"
        preserved_name = "root_preserved_fields"

    root_changed = _require_string_list(
        contract.get(changed_name, []), path=f"update_contract.{changed_name}"
    )
    root_preserved = _require_string_list(
        contract.get(preserved_name, []), path=f"update_contract.{preserved_name}"
    )
    status_only_inactivation = (
        task == "question-library"
        and root_changed == ["Status"]
        and not any(row.component != root_component for row in rows)
        and root_state["current_values"].get("Status") == "A"
        and root.attributes.get("Status") == "I"
    )
    if status_only_inactivation:
        review = evidence.get("inactivation_review")
        if not isinstance(review, dict):
            raise DatValidationError(
                "status-only Question inactivation requires validation_evidence.inactivation_review"
            )
        if review.get("status") != "approval_retained":
            raise DatValidationError(
                "inactivation_review.status must be 'approval_retained' after fresh revalidation"
            )

        lifecycle = root_state.get("lifecycle")
        if not isinstance(lifecycle, dict):
            raise DatValidationError(
                "status-only Question inactivation requires root lifecycle evidence"
            )
        for name in ("latest_version", "in_use", "seeded", "locked"):
            if not isinstance(lifecycle.get(name), bool):
                raise DatValidationError(
                    f"root update_state_results.lifecycle.{name} must be boolean for inactivation"
                )
        if lifecycle["latest_version"] is not True:
            raise DatValidationError(
                "status-only Question inactivation requires latest_version=true"
            )
        conflicts = [
            name for name in ("in_use", "seeded", "locked") if lifecycle[name]
        ]
        if conflicts:
            raise DatValidationError(
                "status-only Question inactivation has lifecycle conflict(s): "
                + ", ".join(conflicts)
            )

        approved_snapshot = review.get("approved_snapshot")
        revalidated_snapshot = review.get("revalidated_snapshot")
        approved_basis_value = _inactivation_approval_basis(
            approved_snapshot,
            path="validation_evidence.inactivation_review.approved_snapshot",
        )
        revalidated_basis_value = _inactivation_approval_basis(
            revalidated_snapshot,
            path="validation_evidence.inactivation_review.revalidated_snapshot",
        )
        approved_basis = _canonical_sha256(approved_basis_value)
        revalidated_basis = _canonical_sha256(revalidated_basis_value)
        basis = _require_sha256(
            review.get("approval_basis_sha256"),
            path="validation_evidence.inactivation_review.approval_basis_sha256",
        )
        declared_approved_basis = _require_sha256(
            review.get("approved_basis_sha256"),
            path="validation_evidence.inactivation_review.approved_basis_sha256",
        )
        if (
            approved_basis != revalidated_basis
            or declared_approved_basis != approved_basis
            or basis != revalidated_basis
        ):
            raise DatValidationError(
                "inactivation_review approved and revalidated snapshots must recompute "
                "to the identical declared approval-basis hash"
            )
        if review.get("coverage") != "partial" or review.get(
            "visible_usage_match_count"
        ) != 0:
            raise DatValidationError(
                "inactivation_review must retain partial coverage and zero visible usages"
            )
        review_key = review.get("question_key")
        expected_review_key = {
            "SubscriberName": root.attributes.get("SubscriberName", ""),
            "QuestionCode": root.attributes.get("QuestionCode", ""),
            "QstnVersionNum": int(root.attributes.get("QstnVersionNum", "0")),
        }
        if review_key != expected_review_key:
            raise DatValidationError(
                "inactivation_review.question_key must equal the exact emitted Question key"
            )
        if review.get("change") != {"Status": {"from": "A", "to": "I"}}:
            raise DatValidationError(
                "inactivation_review.change must be the exact approved Status A to I change"
            )

        for snapshot_name, snapshot in (
            ("approved_snapshot", approved_snapshot),
            ("revalidated_snapshot", revalidated_snapshot),
        ):
            assert isinstance(snapshot, dict)
            snapshot_path = f"validation_evidence.inactivation_review.{snapshot_name}"
            if snapshot.get("environment") != evidence.get("target"):
                raise DatValidationError(
                    f"{snapshot_path}.environment must equal validation_evidence.target"
                )
            if snapshot.get("question_key") != expected_review_key:
                raise DatValidationError(
                    f"{snapshot_path}.question_key must equal the emitted Question key"
                )
            expected_release = (
                {"status": "verified", "value": evidence.get("release")}
                if isinstance(evidence.get("release"), str)
                else {"status": "unavailable", "value": None}
            )
            if snapshot.get("release_evidence") != expected_release:
                raise DatValidationError(
                    f"{snapshot_path}.release_evidence must equal the build's release evidence"
                )
            main_template = evidence.get("main_template")
            release_evidence = evidence.get("release_evidence")
            live_contract = (
                release_evidence.get("current_target_contract")
                if isinstance(release_evidence, dict)
                else None
            )
            expected_contract_hash = (
                live_contract.get("component_contract_sha256")
                if isinstance(live_contract, dict)
                else _canonical_sha256(evidence.get("component_contract"))
            )
            snapshot_template = snapshot.get("template")
            if (
                not isinstance(main_template, dict)
                or not isinstance(snapshot_template, dict)
                or snapshot_template.get("sha256") != main_template.get("sha256")
                or snapshot_template.get("contract_sha256") != expected_contract_hash
            ):
                raise DatValidationError(
                    f"{snapshot_path}.template must bind the exact build template and component contract"
                )

        approved_checked_at = _require_timestamp(
            approved_snapshot.get("checked_at"),
            path="validation_evidence.inactivation_review.approved_snapshot.checked_at",
        )
        revalidated_checked_at = _require_timestamp(
            revalidated_snapshot.get("checked_at"),
            path="validation_evidence.inactivation_review.revalidated_snapshot.checked_at",
        )
        if approved_snapshot.get("scan_id") == revalidated_snapshot.get("scan_id"):
            raise DatValidationError(
                "inactivation_review revalidation must use a fresh scan_id"
            )
        review_evidence_id = review.get("evidence_id")
        if not isinstance(review_evidence_id, str) or review_evidence_id not in evidence_ids:
            raise DatValidationError(
                "inactivation_review.evidence_id must reference validation_evidence.evidence_ids"
            )
        current_snapshot_hash = _canonical_sha256(revalidated_snapshot)
        if _require_sha256(
            review.get("source_fingerprint"),
            path="validation_evidence.inactivation_review.source_fingerprint",
        ) != current_snapshot_hash:
            raise DatValidationError(
                "inactivation_review.source_fingerprint must hash the exact revalidated snapshot"
            )
        revalidated_at = _require_timestamp(
            review.get("revalidated_at"),
            path="validation_evidence.inactivation_review.revalidated_at",
        )
        approval = review.get("business_approval")
        if not isinstance(approval, dict) or approval.get("status") != "approved":
            raise DatValidationError(
                "inactivation_review.business_approval must record status 'approved'"
            )
        if approval.get("approval_basis_sha256") != basis:
            raise DatValidationError(
                "business approval must bind the exact inactivation approval basis"
            )
        if not isinstance(approval.get("approval_id"), str) or not approval[
            "approval_id"
        ]:
            raise DatValidationError(
                "inactivation_review.business_approval.approval_id must be non-empty"
            )
        approved_at = _require_timestamp(
            approval.get("approved_at"),
            path="validation_evidence.inactivation_review.business_approval.approved_at",
        )
        if approved_at < approved_checked_at:
            raise DatValidationError(
                "business approval must not predate the approved live review snapshot"
            )
        if revalidated_at <= approved_at:
            raise DatValidationError(
                "inactivation review revalidation must occur after business approval"
            )
        if revalidated_checked_at != revalidated_at:
            raise DatValidationError(
                "inactivation_review.revalidated_at must equal the fresh snapshot checked_at"
            )
        current_state_checked_at = _require_timestamp(
            contract.get("current_state_checked_at"),
            path="update_contract.current_state_checked_at",
        )
        if current_state_checked_at != revalidated_at:
            raise DatValidationError(
                "update_contract current state must come from the fresh post-approval revalidation"
            )

        current_snapshot_state = revalidated_snapshot.get("current_state")
        assert isinstance(current_snapshot_state, dict)
        if (
            current_snapshot_state.get("InUse") != "N"
            or current_snapshot_state.get("Seeded") is not False
            or current_snapshot_state.get("Locked") is not False
        ):
            raise DatValidationError(
                "fresh inactivation snapshot must prove no in-use, seeded, or locked conflict"
            )

        usage_result = _require_reference_result(
            root,
            "resolve_question_downstream_usage",
            results=reference_results,
            expected_reference_key={
                "SubscriberName": root.attributes.get("SubscriberName", ""),
                "QuestionCode": root.attributes.get("QuestionCode", ""),
                "QstnVersionNum": root.attributes.get("QstnVersionNum", ""),
            },
            passed_only=True,
        )
        if usage_result.match_count != 0:
            raise DatValidationError(
                "status-only Question inactivation requires zero visible downstream matches"
            )
        expected_usage_fingerprint = _canonical_sha256(
            revalidated_snapshot.get("visible_usage")
        )
        if usage_result.source_fingerprint != expected_usage_fingerprint:
            raise DatValidationError(
                "downstream-usage evidence must hash the exact revalidated two-endpoint scan"
            )
    elif task == "question-library" and "Status" in root_changed:
        lifecycle = root_state.get("lifecycle")
        if not isinstance(lifecycle, dict):
            raise DatValidationError(
                "a non-exception Question Status update requires complete lifecycle evidence"
            )
        for name in ("latest_version", "in_use", "seeded", "locked", "impact_complete"):
            if not isinstance(lifecycle.get(name), bool):
                raise DatValidationError(
                    f"root update_state_results.lifecycle.{name} must be boolean for a Status update"
                )
        if lifecycle["seeded"] or lifecycle["locked"]:
            raise DatValidationError("seeded or locked Question state blocks Status update")
        if not lifecycle["latest_version"] or not lifecycle["impact_complete"]:
            raise DatValidationError(
                "Question Status update requires latest-version and complete impact evidence"
            )
    if task == "questionnaires":
        linkage_intent = contract.get("template_linkage_intent")
        if linkage_intent == "preserve" and "TemplateQstnrCode" in root_changed:
            raise DatValidationError(
                "template_linkage_intent='preserve' forbids changing TemplateQstnrCode"
            )
        if linkage_intent == "change":
            if "TemplateQstnrCode" not in root_changed or not root.attributes.get(
                "TemplateQstnrCode"
            ):
                raise DatValidationError(
                    "template_linkage_intent='change' requires a nonblank changed TemplateQstnrCode"
                )
            if root_state.get("lifecycle", {}).get("impact_complete") is not True:
                raise DatValidationError(
                    "template linkage change requires complete impact evidence"
                )
    _validate_changed_and_preserved_fields(
        root,
        changed=root_changed,
        preserved=root_preserved,
        user_keys=user_keys_by_component[root_component],
        path="update_contract root",
    )
    validate_state_fields(
        root,
        root_state,
        changed=root_changed,
        preserved=root_preserved,
        path="update_contract root",
    )

    raw_children = contract.get("affected_child_rows", [])
    if not isinstance(raw_children, list):
        raise DatValidationError("update_contract.affected_child_rows must be an array")
    child_rows = [row for row in rows if row.component != root_component]
    covered_rows: set[int] = set()
    aggregate_change_count = len(root_changed)
    for index, child in enumerate(raw_children):
        path = f"update_contract.affected_child_rows[{index}]"
        if not isinstance(child, dict):
            raise DatValidationError(f"{path} must be an object")
        component = child.get("component")
        if not isinstance(component, str) or component == root_component:
            raise DatValidationError(f"{path}.component must name a supported child component")
        row_key = child.get("row_key")
        expected_keys = user_keys_by_component.get(component)
        if not isinstance(row_key, dict) or expected_keys is None or set(row_key) != set(
            expected_keys
        ):
            raise DatValidationError(f"{path}.row_key must equal the complete portable child key")
        matches = [
            row
            for row in child_rows
            if row.component == component and _row_matches_key(row, row_key)
        ]
        if len(matches) != 1:
            raise DatValidationError(
                f"{path} must bind exactly one emitted child row; found {len(matches)}"
            )
        row = matches[0]
        child_state = state_for(row)
        if row.line_number in covered_rows:
            raise DatValidationError(f"{path} duplicates an affected emitted child row")
        covered_rows.add(row.line_number)
        row_intent = child.get("row_intent", child.get("intent"))
        if row_intent in {"existing", "update"}:
            normalized_intent = "existing"
        elif row_intent in {"new", "create"}:
            normalized_intent = "new"
        else:
            raise DatValidationError(
                f"{path} must declare row_intent existing/new (or intent update/create)"
            )
        if normalized_intent == "existing":
            child_state_id = child.get("current_state_evidence_id")
            if not isinstance(child_state_id, str) or child_state_id not in evidence_ids:
                raise DatValidationError(
                    f"{path}.current_state_evidence_id must reference validation evidence"
                )
            if child_state["evidence_id"] != child_state_id:
                raise DatValidationError(
                    f"{path}.current_state_evidence_id must identify that exact child row"
                )
            if child_state["match_count"] != 1:
                raise DatValidationError(
                    f"{path} existing child update state must have match_count 1"
                )
            if task == "question-library" and child.get(
                "existing_identity_status"
            ) != "passed":
                raise DatValidationError(
                    f"{path}.existing_identity_status must be 'passed'"
                )
        else:
            if child_state["match_count"] != 0:
                raise DatValidationError(
                    f"{path} new child update state must have match_count 0"
                )
            if child_state.get("add_through_merge") is not True:
                raise DatValidationError(
                    f"{path} new child requires add_through_merge=true evidence"
                )
        changed = _require_string_list(
            child.get("changed_fields", []), path=f"{path}.changed_fields"
        )
        if not changed:
            raise DatValidationError(f"{path}.changed_fields must be non-empty")
        preserved = _require_string_list(
            child.get("preserved_fields", []), path=f"{path}.preserved_fields"
        )
        _validate_changed_and_preserved_fields(
            row,
            changed=changed,
            preserved=preserved,
            user_keys=expected_keys,
            path=path,
        )
        if normalized_intent == "existing":
            validate_state_fields(
                row,
                child_state,
                changed=changed,
                preserved=preserved,
                path=path,
            )
        else:
            if preserved:
                raise DatValidationError(
                    f"{path} new child must not declare preserved_fields"
                )
            if child_state["current_values"]:
                raise DatValidationError(
                    f"{path} new child update state must have empty current_values"
                )
            unproven = sorted(set(changed) - set(child_state["addable_fields"]))
            if unproven:
                raise DatValidationError(
                    f"{path} new child field(s) lack live add-through-MERGE evidence: "
                    + ", ".join(unproven)
                )
        aggregate_change_count += len(changed)
    if len(covered_rows) != len(child_rows):
        raise DatValidationError(
            "update_contract must declare every emitted child row in affected_child_rows"
        )
    if aggregate_change_count == 0:
        raise DatValidationError("update_contract must declare at least one changed field")
    if len(parsed_states) != 1 + len(child_rows):
        raise DatValidationError(
            "update_state_results must bind exactly the emitted root and affected child rows"
        )


def _validate_task_semantics(
    rows: list[DataRow],
    *,
    task: str | None,
    intent: str | None,
    catalogs: tuple[FieldValueCatalog, ...] | None,
    reference_results: tuple[ReferenceResult, ...] | None,
) -> None:
    if task is None:
        return
    for row in rows:
        _validate_field_value_catalogs(row, task=task, catalogs=catalogs)
        _validate_numeric_shapes(row, task=task)
        if intent == "create" and row.attributes.get("UpdateAllowed"):
            raise DatValidationError(
                f"{row.component}.UpdateAllowed is target-owned and must be blank on create",
                line_number=row.line_number,
            )
        if task == "question-library" and row.attributes.get("AdhocFlag"):
            raise DatValidationError(
                "Question.AdhocFlag is outside the supported create/update contract",
                line_number=row.line_number,
            )
        if row.component == "QuestionnaireTranslation":
            if row.attributes.get("TemplateFlag") != "N":
                raise DatValidationError(
                    "QuestionnaireTranslation.TemplateFlag must be N for an ordinary questionnaire",
                    line_number=row.line_number,
                )
            if intent == "update":
                raise DatValidationError(
                    "QuestionnaireTranslation update is outside the current task safe scope",
                    line_number=row.line_number,
                )
        if intent == "create" and task == "question-library" and row.component == "Question":
            if row.attributes.get("QstnVersionNum") != "1":
                raise DatValidationError(
                    "a new Question identity must start at QstnVersionNum 1; later-version "
                    "creation requires a separately proven predecessor workflow",
                    line_number=row.line_number,
                )
        if intent == "create" and task == "questionnaires" and row.component == "Questionnaire":
            if row.attributes.get("QstnrVersionNum") != "1":
                raise DatValidationError(
                    "a new Questionnaire identity must start at QstnrVersionNum 1",
                    line_number=row.line_number,
                )
        if task == "questionnaires" and _is_direct_question_row(row, task=task):
            if row.attributes.get("QstnVersionNum") != "1":
                raise DatValidationError(
                    "a direct Questionnaire Question must use QstnVersionNum 1",
                    line_number=row.line_number,
                )
        _validate_conditional_reference_evidence(
            row, task=task, intent=intent, results=reference_results
        )
        if row.component == "Question" and any(
            row.attributes.get(attribute, "")
            for attribute in ("CandidateCode", "ClassificationCode")
        ):
            if row.attributes.get("SubscriberName") != "Recruiting":
                raise DatValidationError(
                    "Question.CandidateCode and ClassificationCode are supported only "
                    "for the exactly resolved Recruiting subscriber",
                    line_number=row.line_number,
                )
        if task == "questionnaire-templates" and row.component == "Section":
            for attribute in ("QuestionOrder", "ResponseOrder"):
                value = row.attributes.get(attribute, "")
                if value and value not in {"V", "R"}:
                    raise DatValidationError(
                        f"Section.{attribute} must be the target code V or R; "
                        f"{value!r} is not accepted as a stored code",
                        line_number=row.line_number,
                    )
        if row.component in {"QuestionnaireTemplate", "Questionnaire"}:
            max_score = row.attributes.get("MaxPossibleScore", "")
            scoring_key = {
                name: row.attributes[name]
                for name in ("MaxPossibleScore", "CalcRuleCode", "RatingModelCode", "ScoredFlag")
                if row.attributes.get(name)
            }
            if scoring_key:
                resolver = (
                    "resolve_template_scoring"
                    if task == "questionnaire-templates"
                    else "resolve_questionnaire_scoring"
                )
                _require_reference_result(
                    row,
                    resolver,
                    results=reference_results,
                    expected_reference_key=scoring_key,
                    passed_only=True,
                )
            qstns_per_page = row.attributes.get("QstnsPerPage", "")
            page_layout = row.attributes.get("PageLayout", "")
            if qstns_per_page and not page_layout:
                raise DatValidationError(
                    f"{row.component}.QstnsPerPage requires a target-proven PageLayout",
                    line_number=row.line_number,
                )
            if page_layout:
                page_catalogs = [
                    catalog
                    for catalog in catalogs or ()
                    if catalog.component == row.component
                    and catalog.attribute == "PageLayout"
                    and _row_matches_key(row, catalog.row_key)
                ]
                if len(page_catalogs) != 1:
                    raise DatValidationError(
                        f"{row.component}.PageLayout requires exactly one applicability-bound catalog",
                        line_number=row.line_number,
                    )
                applicability = page_catalogs[0].qstns_per_page_applicability
                if applicability == "prohibited" and qstns_per_page:
                    raise DatValidationError(
                        f"{row.component}.QstnsPerPage must be blank for the selected PageLayout",
                        line_number=row.line_number,
                    )
                if applicability == "required" and not qstns_per_page:
                    raise DatValidationError(
                        f"{row.component}.QstnsPerPage is required for the selected PageLayout",
                        line_number=row.line_number,
                    )
    _validate_unique_sequences(rows, task=task)
    _validate_parent_child_integrity(rows, task=task)
    _validate_recruiting_context_flags(rows, task=task)
    _validate_direct_question_answer_contract(rows, task=task)
    _validate_question_library_answer_contract(rows, task=task)
    _validate_question_design_semantics(
        rows,
        task=task,
        results=reference_results,
    )
    _validate_create_hierarchy_cardinality(rows, task=task, intent=intent)
    _validate_random_section_samples(rows, task=task)
    _validate_required_task_references(
        rows,
        task=task,
        intent=intent,
        results=reference_results,
    )


def validate_candidate_bytes(
    candidate: bytes,
    template: bytes,
    *,
    candidate_name: str,
    template_name: str,
    expected_filename: str | None = None,
    spec: dict[str, Any] | None = None,
    expected_rows: Iterable[tuple[str, dict[str, str]]] | None = None,
) -> dict[str, Any]:
    if expected_filename and Path(candidate_name).name != expected_filename:
        raise DatValidationError(
            f"candidate filename must be exactly {expected_filename!r}, not {Path(candidate_name).name!r}"
        )

    contract = parse_template(template, source_name=template_name)
    expected_file_contract = EXPECTED_FILE_ROOTS.get(Path(candidate_name).name)
    if expected_file_contract is not None:
        expected_task, expected_root = expected_file_contract
        declared_task = _task_from_spec(spec)
        if declared_task is not None and declared_task != expected_task:
            raise DatValidationError(
                f"{Path(candidate_name).name} belongs to task {expected_task!r}, not "
                f"{declared_task!r}"
            )
        if contract.section_order[0] != expected_root:
            raise DatValidationError(
                f"{Path(candidate_name).name} live template must begin with root "
                f"component {expected_root!r}, not {contract.section_order[0]!r}"
            )
    candidate_text = _decode_utf8(candidate, candidate_name)
    candidate_lines = tuple(candidate_text.splitlines())
    if len(candidate_lines) < len(contract.lines) or candidate_lines[: len(contract.lines)] != contract.lines:
        raise DatValidationError(
            "candidate must preserve the exact live template COMMENT, METADATA, and blank lines"
        )

    required_by_component = _required_attributes_from_spec(spec)
    required_references_by_component = _required_reference_types_from_spec(spec)
    user_keys_by_component = _user_keys_from_spec(spec)
    task = _task_from_spec(spec)
    field_value_catalogs = _field_value_catalogs_from_spec(spec)
    reference_results = _reference_results_from_spec(spec)
    response_type_pairs = _response_type_pairs_from_spec(spec)
    recruiting_question_contexts = _recruiting_question_contexts_from_spec(spec)
    rows: list[DataRow] = []
    section_counts = {component: 0 for component in contract.section_order}
    allowed_components = FILE_ALLOWED_COMPONENTS.get(Path(candidate_name).name)
    for line_number, line in enumerate(
        candidate_lines[len(contract.lines) :], start=len(contract.lines) + 1
    ):
        if not line:
            raise DatValidationError(
                "blank lines are not allowed after the first data row", line_number=line_number
            )
        parts = line.split("|")
        if len(parts) < 2:
            raise DatValidationError("malformed data row", line_number=line_number)
        operation, component = parts[0], parts[1]
        if operation != ALLOWED_OPERATION:
            raise DatValidationError(
                f"unsupported data instruction {operation!r}; only MERGE is permitted",
                line_number=line_number,
            )
        attributes = contract.attributes.get(component)
        if attributes is None:
            raise DatValidationError(
                f"data row uses unknown component {component!r}", line_number=line_number
            )
        if allowed_components is not None and component not in allowed_components:
            raise DatValidationError(
                f"component {component!r} is outside the safe scope for "
                f"{Path(candidate_name).name}",
                line_number=line_number,
            )
        values = parts[2:]
        if len(values) != len(attributes):
            raise DatValidationError(
                f"{component} has {len(values)} values but its METADATA declares "
                f"{len(attributes)} attributes",
                line_number=line_number,
            )
        mapping = dict(zip(attributes, values, strict=True))
        row = DataRow(line_number, operation, component, mapping)
        _validate_portable_values(row)
        _validate_component_semantics(
            row, task=task, response_type_pairs=response_type_pairs
        )
        _validate_recruiting_question_context(
            row, canonical_contexts=recruiting_question_contexts
        )
        required_names = tuple(
            dict.fromkeys(
                required_by_component.get(component, ())
                + user_keys_by_component.get(component, ())
            )
        )
        missing = [name for name in required_names if not mapping.get(name)]
        if missing:
            raise DatValidationError(
                f"{component} is missing required attribute(s): {', '.join(missing)}",
                line_number=line_number,
            )
        rows.append(row)
        section_counts[component] += 1

    if not rows:
        raise DatValidationError("candidate contains no MERGE data rows")
    if rows[0].component != contract.section_order[0]:
        raise DatValidationError(
            f"candidate must begin with live root component {contract.section_order[0]!r}"
        )

    populated_components = [component for component in contract.section_order if section_counts[component]]
    actual_component_order: list[str] = []
    for row in rows:
        if not actual_component_order or actual_component_order[-1] != row.component:
            actual_component_order.append(row.component)
    if actual_component_order != populated_components:
        raise DatValidationError(
            "data components must be contiguous and follow live template parent-before-child order"
        )

    _validate_task_semantics(
        rows,
        task=task,
        intent=spec.get("intent") if isinstance(spec, dict) else None,
        catalogs=field_value_catalogs,
        reference_results=reference_results,
    )
    _validate_update_contract(
        rows,
        spec=spec,
        task=task,
        user_keys_by_component=user_keys_by_component,
        reference_results=reference_results,
    )
    _validate_reference_result_bindings(
        rows,
        required_by_component=required_references_by_component,
        results=reference_results,
    )
    _validate_field_catalog_bindings(rows, catalogs=field_value_catalogs)
    _validate_response_type_pair_bindings(rows, pairs=response_type_pairs)
    _validate_evidence_row_key_profiles(
        catalogs=field_value_catalogs,
        results=reference_results,
        response_type_pairs=response_type_pairs,
        user_keys=user_keys_by_component,
    )

    if expected_rows is not None:
        expected = list(expected_rows)
        actual = [(row.component, row.attributes) for row in rows]
        if actual != expected:
            raise DatValidationError(
                "round-trip validation failed: parsed DAT rows differ from the build specification"
            )

    evidence_checks = (
        [
            "evidence_bound_field_values",
            "evidence_bound_references",
            "positive_unique_sequences",
            "canonical_recruiting_question_context",
        ]
        if spec is not None
        else [
            "evidence_bound_field_values_not_requested",
            "evidence_bound_references_not_requested",
            "positive_unique_sequences_not_requested",
            "canonical_recruiting_question_context_not_requested",
        ]
    )
    return {
        "status": "passed",
        "failure_class": None,
        "file_name": Path(candidate_name).name,
        "sha256": sha256_bytes(candidate),
        "template_sha256": sha256_bytes(template),
        "row_count": len(rows),
        "section_row_counts": {
            component: count for component, count in section_counts.items() if count
        },
        "checks": [
            "utf8",
            "exact_filename",
            "exact_template_preamble",
            "registered_component",
            "registered_operation",
            "metadata_value_parity",
            "portable_attribute_boundary",
            "questionnaire_semantics",
            *evidence_checks,
            "required_attributes",
            "parent_before_child_order",
            "round_trip" if expected_rows is not None else "round_trip_not_requested",
        ],
    }


def _atomic_write_new(path: Path, content: bytes) -> None:
    if path.exists():
        raise DatValidationError(f"refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, path)
        except FileExistsError as exc:
            raise DatValidationError(f"refusing to overwrite existing file: {path}") from exc
    finally:
        temporary.unlink(missing_ok=True)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DatValidationError(f"unable to read JSON specification {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise DatValidationError("JSON specification root must be an object")
    return value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a Questionnaire-family HDL DAT against its exact live template."
    )
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--spec", type=Path)
    parser.add_argument("--expected-filename")
    parser.add_argument("--report", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        spec = _read_json(args.spec) if args.spec else None
        template_bytes = args.template.read_bytes()
        expected_rows = None
        evidence_sha = None
        expected_filename = args.expected_filename
        if spec is not None:
            try:
                from questionnaire_dat_serializer import (
                    evidence_bundle_sha256,
                    normalize_render_rows,
                )
            except ModuleNotFoundError:
                from scripts.questionnaire_dat_serializer import (  # type: ignore[no-redef]
                    evidence_bundle_sha256,
                    normalize_render_rows,
                )
            evidence_sha = evidence_bundle_sha256(spec)
            evidence = spec.get("validation_evidence")
            main_template = evidence.get("main_template") if isinstance(evidence, dict) else None
            if not isinstance(main_template, dict):
                raise DatValidationError(
                    "validation_evidence.main_template must be an object"
                )
            registered_filename = main_template.get("file_name")
            if not isinstance(registered_filename, str) or not registered_filename:
                raise DatValidationError(
                    "validation_evidence.main_template.file_name must be a non-empty string"
                )
            if expected_filename and expected_filename != registered_filename:
                raise DatValidationError(
                    "--expected-filename conflicts with validation_evidence.main_template.file_name"
                )
            expected_filename = registered_filename
            if Path(args.template).name != registered_filename:
                raise DatValidationError(
                    f"live template path must use the exact registered filename {registered_filename!r}"
                )
            if main_template.get("sha256") != sha256_bytes(template_bytes):
                raise DatValidationError(
                    "live template SHA-256 differs from validation_evidence.main_template.sha256"
                )
            template_contract = parse_template(
                template_bytes, source_name=str(args.template)
            )
            expected_rows = normalize_render_rows(
                spec,
                template_contract.attributes,
                template_contract.section_order,
            )
        report = validate_candidate_bytes(
            args.candidate.read_bytes(),
            template_bytes,
            candidate_name=str(args.candidate),
            template_name=str(args.template),
            expected_filename=expected_filename,
            spec=spec,
            expected_rows=expected_rows,
        )
        if evidence_sha is not None:
            report["evidence_bundle_sha256"] = evidence_sha
        output = json.dumps(report, indent=2, sort_keys=True) + "\n"
        if args.report:
            _atomic_write_new(args.report, output.encode("utf-8"))
        print(output, end="")
        return 0
    except (OSError, ValueError) as exc:
        failure = {
            "status": "blocked",
            "stage": "questionnaire-dat-validation",
            "failure_class": "input_validation",
            "message": str(exc),
            "recommended_action": "Correct the build specification or live template; do not publish or upload the DAT.",
        }
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
