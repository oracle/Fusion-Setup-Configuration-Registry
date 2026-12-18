"""Check the current Core task event against the independently reviewed business stages."""

from pathlib import Path
import sys

from record_evidence import instant
from record_input import COMMON
from record_native import batch_table
from record_receipts import RecordBatch
from record_stages import NeedsInput, digest

ROOT = Path(__file__).resolve().parents[6]
TASK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core/data-loader/task-validator/scripts"))
from task_rule_execution import resolve_task_rules, validate_rule_results

sys.path.insert(0, str(COMMON))
from catalog_import import native_sections


def captured_section(event, source):
    records = event.get("records")
    native = event.get("nativeSources")
    if (
        not isinstance(records, (list, tuple))
        or len(records) != 1
        or not isinstance(native, (list, tuple))
    ):
        raise NeedsInput("Select the single reviewed Records source in the current Core session.")
    capture = records[0]
    if capture.get("source") != source or capture.get("setCommands") not in ([], ()):
        raise NeedsInput("Reconcile the captured source and its loader instructions.")
    sections = capture["sections"]
    if native:
        if (
            sections
            or len(native) != 1
            or native[0].get("source") != source
            or set(native[0]) != {"source", "text"}
            or Path(source).suffix.lower() != ".dat"
        ):
            raise NeedsInput("Review each native source and its original proposal before capture.")
        # Parse the current Core event only. The common reader accepts unmodified
        # MERGE rows. Escaped fields are compared via the normal staged workbook.
        if "\\|" in native[0]["text"]:
            raise NeedsInput(
                "Use the staged workbook to preserve a literal delimiter in a native field."
            )
        sections = native_sections(native[0]["text"])
    elif Path(source).suffix.lower() not in {".xlsx", ".csv"}:
        raise NeedsInput("Supply a captured native DAT, CSV or staged workbook.")
    if len(sections) != 1:
        raise NeedsInput("Reconcile every captured section with the approved business operation.")
    return sections[0]


def review_capture(
    event,
    plan,
    stage_ids,
    observations,
    schema,
    *,
    session_scope,
    source,
    fresh_since,
    now,
    rule_results,
    context_fields=None,
):
    """Return the owner's actual rule results only after all captured rows match."""
    task = event.get("taskValidation", {})
    selected = resolve_task_rules(
        repository_root=ROOT,
        skill_path=str(TASK / "SKILL.md"),
        task_name="Learning Records",
        task_code="CUSTOM_LEARNING_RECORDS",
    )
    if (
        event.get("state") != "awaiting_task_rules"
        or selected["taskValidationStatus"] != "ready"
        or {k: v for k, v in task.items() if k != "sequence"} != selected
        or session_scope != {"target": plan["target"], **plan["scope"]}
    ):
        raise NeedsInput("Use the current Records task, target, principal and business date.")
    obj, columns, rows = batch_table(
        plan, stage_ids, observations, schema, context_fields=context_fields
    )
    if any(
        not instant(fresh_since) <= observations[key].observed_at <= instant(now) for key in stage_ids
    ):
        raise NeedsInput("Refresh the affected baseline for the current Core session.")
    section = captured_section(event, source)
    headers = tuple(section["headers"])
    if (
        section["discriminator"] != obj
        or len(headers) != len(columns)
        or set(headers) != set(columns)
        or len(section["rows"]) != len(rows)
    ):
        raise NeedsInput("The captured object, fields or row count differ from the reviewed stages.")
    directives = section.get("directives", ["MERGE"] * len(rows))
    if tuple(directives) != ("MERGE",) * len(rows):
        raise NeedsInput("The selected lifecycle operation requires MERGE for every row.")
    indexes = tuple(columns.index(h) for h in headers)
    for actual, expected in zip(section["rows"], rows):
        if tuple(actual) != tuple(str(expected[i]) if expected[i] is not None else "" for i in indexes):
            raise NeedsInput(
                "The captured learner, record or field values differ from the reviewed stages."
            )
    checked = validate_rule_results(task, rule_results)
    for rule in checked:
        if rule["status"] == "not_applicable" and (
            rule["source"] not in {"ora_dependency_readiness.md", "ora_defaulting_rules.md"}
            or not rule["issues"]
        ):
            raise NeedsInput(
                "Evaluate every mandatory Records rule and explain each inapplicable condition."
            )
    return checked


def preview_session(
    session,
    plan,
    stage_ids,
    observations,
    *,
    principal,
    business_date,
    fresh_since,
    now,
    rule_results,
    context_fields=None,
):
    """Attach the checks to the actual Core session and return its normal approval preview."""
    if (
        session.state != "awaiting_task_rules"
        or session.allow_override
        or len(session.sources) != 1
        or len(session.loads) != 1
        or len(session.schemas) != 1
        or session.loads[0].companions
        or session.loads[0].native is not None
    ):
        raise NeedsInput("Use the single native Records stage captured by the selected Core session.")
    if plan["target"] not in (session.config.get("host"), session.config.get("environment")):
        raise NeedsInput("The Core session is connected to a different target.")
    event = session.event()
    checked = review_capture(
        event,
        plan,
        stage_ids,
        observations,
        session.schemas[0],
        session_scope={"target": plan["target"], "principal": principal, "businessDate": business_date},
        source=session.sources[0].name,
        fresh_since=fresh_since,
        now=now,
        rule_results=rule_results,
        context_fields=context_fields,
    )
    section = captured_section(event, session.sources[0].name)
    row_digests = tuple(digest([section["discriminator"], *row]) for row in section["rows"])
    session.handle({"command": "rules", "ruleResults": checked})
    preview = session.handle({"command": "preview"})
    session.learning_records_batch = RecordBatch(
        session.config["host"],
        principal,
        session.loads[0].name,
        session.sources[0].name,
        tuple((key, observations[key]["binding"]) for key in stage_ids),
        row_digests=row_digests,
    )
    return preview
