"""Business summaries from a live owner's validated Data Loader capture."""
from __future__ import annotations

import html
import re


TASKS = {
    "questionnaire-templates": ("QuestionnaireTemplate", "Create questionnaire template"),
    "questionnaires": ("Questionnaire", "Create questionnaire"),
    "pulse-survey-configuration": ("Checklist", "Create survey journey"),
    "pulse-survey-schedule": ("ChecklistSchedule", "Configure survey schedule"),
}
LABELS = {
    "Name": "Name", "QuestionnaireName": "Questionnaire", "SubscriberName": "Subscriber",
    "Status": "Status", "PrivacyFlag": "Privacy", "ScoredFlag": "Scoring",
    "ScoreQuestionnaireFlag": "Scoring", "CalcRuleCode": "Calculation",
    "CalculationRule": "Calculation", "QuestionText": "Question",
    "QuestionType": "Question type", "ShortText": "Answer", "LongText": "Answer detail",
    "Score": "Score", "ScoreWeight": "Score weight", "Mandatory": "Required",
    "TaskName": "Survey task", "AnalysisPeriod": "Analysis period",
    "ThresholdScore": "Low-score threshold",
    "ChecklistName": "Journey", "ChecklistTaskName": "Survey task",
    "ChecklistCategory": "Category", "SubCategory": "Survey subtype",
    "ActiveInactiveFlag": "Status", "ActionType": "Task type",
    "QuestionnaireCode": "Questionnaire reference", "MandatoryFlag": "Required",
    "RecurrentFlag": "Recurring survey", "ArchiveOffset": "Archive after months",
    "PurgeOffset": "Purge after months",
    "ScheduleStartDate": "Start date", "ScheduleEndDate": "End date",
    "ScheduleType": "Frequency", "RepeatFrequency": "Repeat every",
    "WeeklyDayOfWeek": "Day", "ScheduleRunsPerPeriod": "Runs per period",
    "ScheduleEndType": "End recurrence", "AnalysisPeriodUom": "Analysis period unit",
}
MEANINGS = {
    "Status": {"A": "Active", "D": "Draft", "I": "Inactive"},
    "PrivacyFlag": {"N": "Public", "Y": "Private"},
    "ScoredFlag": {"Y": "Enabled", "N": "Disabled"},
    "ScoreQuestionnaireFlag": {"Y": "Enabled", "N": "Disabled"},
    "CalcRuleCode": {"SUM": "Sum"}, "CalculationRule": {"SUM": "Sum"},
    "QuestionType": {"1CHOICE": "Single choice"},
    "Mandatory": {"Y": "Yes", "N": "No"},
    "MandatoryFlag": {"Y": "Yes", "N": "No"},
    "RecurrentFlag": {"Y": "Enabled", "N": "Disabled"},
    "ActiveInactiveFlag": {"ORA_CHK_DRAFT": "Draft", "ORA_CHK_TASK_ACTIVE": "Active"},
    "ChecklistCategory": {"ORA_SURVEY": "Survey"},
    "SubCategory": {"ORA_CHK_TOUCHPOINT_SURVEY": "Touchpoints"},
    "ActionType": {"ORA_CHK_SURVEY": "Survey"},
    "ScheduleType": {"20_WEEK": "Week"},
    "WeeklyDayOfWeek": {"2": "Monday"},
    "ScheduleRunsPerPeriod": {"ONCE": "Once per period"},
    "ScheduleEndType": {"DATE": "Specific date"},
    "AnalysisPeriodUom": {"W": "Weeks"},
}


def _cell(value):
    text = html.escape(str(value), quote=False).replace("\n", " ").replace("\r", " ")
    return re.sub(r"([\\|`*_[\]{}()])", r"\\\1", text)


def with_business_summary(preview, event, specification, *, environment):
    """Attach informational text without changing Core's preview or authorizing I/O.

    The caller supplies the same owner's serializer-validated create specification
    used for this live session. Equality with the capture is checked before display.
    """
    if (preview.get("state") != "awaiting_approval" or not preview.get("previewId")
            or event.get("state") != "awaiting_task_rules" or not environment):
        raise ValueError("A live captured source, environment and pending Core preview are required")
    task = specification.get("task")
    if task not in TASKS or specification.get("intent") != "create" or specification.get("operation") != "MERGE":
        raise ValueError("Unsupported Touchpoints summary operation")
    if specification.get("validation_evidence", {}).get("target") != environment:
        raise ValueError("Summary environment differs from the validated owner target")
    root, action = TASKS[task]
    expected = [(section["component"], row["attributes"])
                for section in specification["render_sections"] for row in section["rows"]]
    sections = [section for record in event.get("records", []) for section in record.get("sections", [])]
    native = event.get("nativeSources", [])
    if native and sections:
        raise ValueError("Mixed captured source representations")
    actual = []
    if native:
        if len(native) != 1:
            raise ValueError("One captured native DAT is required")
        headers = {}
        for line in native[0]["text"].lstrip("\ufeff").splitlines():
            if not line.strip() or line.startswith(("COMMENT", "SET ")):
                continue
            parts = line.split("|")
            if len(parts) < 3:
                raise ValueError("Invalid captured DAT line")
            operation, component, *values = parts
            if operation == "METADATA":
                if component in headers or len(set(values)) != len(values):
                    raise ValueError("Duplicate captured metadata")
                headers[component] = values
            elif operation == "MERGE" and component in headers and len(values) == len(headers[component]):
                actual.append((component, dict(zip(headers[component], values))))
            else:
                raise ValueError("Unsupported captured directive or row width")
    else:
        for section in sections:
            headers = section["headers"]
            rows = section["rows"]
            if len(headers) != len(set(headers)) or section.get("directives") != ["MERGE"] * len(rows):
                raise ValueError("Invalid captured metadata or operation")
            for row in rows:
                if len(row) != len(headers):
                    raise ValueError("Invalid captured row width")
                actual.append((section["discriminator"], dict(zip(headers, row))))

    def normalized(rows):
        return [(component, {key: str(value) for key, value in values.items()
                             if value is not None and value != ""}) for component, values in rows]

    if not expected or expected[0][0] != root or normalized(actual) != normalized(expected):
        raise ValueError("Captured source differs from the validated owner specification")
    lines = ["**Load summary: " + action + "**", "", "Environment: " + _cell(environment),
             "Business records: " + str(len(actual)), ""]
    for component, values in actual:
        lines.extend(["**" + _cell(component) + "**", "", "| Field | Proposed value |", "|---|---|"])
        for field, label in LABELS.items():
            if values.get(field) not in (None, ""):
                value = MEANINGS.get(field, {}).get(str(values[field]), values[field])
                lines.append("| " + label + " | " + _cell(value) + " |")
        lines.append("")
    lines.append("Prepared change. Application is verified after the load completes.")
    return dict(preview, businessSummary="\n".join(lines))
