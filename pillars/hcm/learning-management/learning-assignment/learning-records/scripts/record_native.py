"""Prepare an immutable Core input table for one eligible HDL stage.

This constructs business source rows, never DAT/ZIP payloads or load approvals.
Only a host with the current Core schema, independently obtained baseline and
a reached Core task route may use its output for a load.
"""

from __future__ import annotations

from pathlib import Path
from contextlib import contextmanager
from dataclasses import replace
import sys

from record_stages import NeedsInput, next_steps, resolve
from record_evidence import require_export_chain

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "core/data-loader/scripts"))
import data_loader_metadata as metadata
import xlsx_sample_workbook

OBJECTS = {
    "LearningRecord",
    "LearningRecordActivityAttemptV3",
    "LegacyLearningItem",
    "NoncatalogLearningItem",
}


def source_table(plan, stage_id, observations, schema, *, context_fields=None):
    require_export_chain(plan, [stage_id], observations)
    return _source_table(
        plan, stage_id, observations, schema, context_fields, next_steps(plan, observations)
    )


def _source_table(plan, stage_id, observations, schema, context_fields, results):
    stage = plan["steps"][stage_id]
    obj = stage["object"]
    if obj not in OBJECTS or stage["action"] not in {"update", "create-or-reuse"}:
        raise NeedsInput("This step uses the profile workflow or independent readback.")
    result = results[stage_id]
    if result["status"] != "Needs approved execution":
        raise NeedsInput("Resolve the baseline and dependencies for this exact stage first.")
    if (
        schema.discriminator != obj
        or schema.object_type != "ADF_VO"
        or schema.schema_source != "UCM_TEMPLATE"
        or not schema.ucm_content_id
    ):
        raise NeedsInput("Obtain the current native template for this exact object.")
    values = dict(result["values"])
    expected = resolve(stage["expected"], results)
    if "ParentLearningItemNumber" in expected:
        # Field(s) and values must come from the qualified child-to-parent mapping.
        if (
            not context_fields
            or context_fields.get("parent") != expected["ParentLearningItemNumber"]
            or context_fields.get("child") != expected.get("LearningItemNumber")
            or context_fields.get("target") != plan["target"]
            or not context_fields.get("mappingReference")
        ):
            raise NeedsInput("Resolve the native parent context for this child enrollment.")
        fields = context_fields.get("fields")
        if context_fields.get("mode") == "derived-course":
            if (
                context_fields.get("relatedCourseNumber") != expected["ParentLearningItemNumber"]
                or fields
            ):
                raise NeedsInput(
                    "Verify the target item's source course before using its automatic relationship."
                )
            fields = {}
        elif not fields:
            raise NeedsInput("Resolve the native parent fields for this relationship.")
        if not isinstance(fields, dict) or any(
            k in {"LearningRecordPurgeFlag", "DataLoaderAction", "RestAction", "$operation"}
            or k in values
            and values[k] != v
            for k, v in fields.items()
        ):
            raise NeedsInput("Resolve conflicting native parent context fields.")
        values.update(fields)
    section = schema.sections_by_discriminator.get(obj)
    if section is None:
        raise NeedsInput("The requested native component is missing.")
    header = tuple(name for name in section.attribute_names if name in values)
    metadata.validate_source_sections((metadata.SourceSection(obj, tuple(values)),), schema)
    if len(header) != len(values):
        raise NeedsInput("Map every requested field to an exact current template column.")
    return {
        "object": obj,
        "header": header,
        "rows": [tuple(values[k] for k in header)],
        "directive": "MERGE",
        "binding": result["binding"],
        "proposalRevision": plan["revision"],
    }


def staged_workbook(plan, stage_id, observations, schema, *, context_fields=None):
    return staged_batch(
        plan, [stage_id], observations, schema, context_fields={stage_id: context_fields}
    )


def batch_table(plan, stage_ids, observations, schema, *, context_fields=None):
    if not stage_ids or len(set(stage_ids)) != len(stage_ids):
        raise NeedsInput("Select distinct rows from this proposal.")
    require_export_chain(plan, stage_ids, observations)
    results = next_steps(plan, observations)
    tables = [
        _source_table(plan, key, observations, schema, (context_fields or {}).get(key), results)
        for key in stage_ids
    ]
    obj = tables[0]["object"]
    columns = tables[0]["header"]
    keys = set()
    for table in tables:
        if table["header"] != columns:
            raise NeedsInput(
                "Keep rows with different supplied fields in separate batches to preserve omissions."
            )
        data = dict(zip(columns, table["rows"][0]))
        if obj == "LearningRecordActivityAttemptV3":
            key = (
                data["LearningRecordNumber"],
                data.get("ActivityNumber"),
                data.get("ActivityAttemptNumber"),
                data.get("TaskOwner"),
            )
        else:
            key = data["LearningRecordNumber" if obj == "LearningRecord" else "LearningItemNumber"]
        if key in keys:
            raise NeedsInput("Reconcile two proposed operations on the same native record.")
        keys.add(key)
    return obj, columns, tuple(table["rows"][0] for table in tables)


@contextmanager
def staged_batch(plan, stage_ids, observations, schema, *, context_fields=None):
    """Capture independent eligible rows with the same columns in one Core preview."""
    from record_input import learning_workbook

    storage = learning_workbook.private_storage
    obj, columns, values = batch_table(
        plan, stage_ids, observations, schema, context_fields=context_fields
    )
    header = ("DataLoaderAction", *columns)
    rows = tuple(("MERGE", *row) for row in values)
    with storage.temporary_directory(prefix="learning-records-") as directory:
        path = directory / (obj + ".xlsx")
        # A root-only source does not need empty worksheets for optional children.
        workbook_schema = replace(schema, sections=(schema.sections_by_discriminator[obj],))
        xlsx_sample_workbook.write_sample_workbook(workbook_schema, {obj: (header, rows)}, path)
        storage.secure_file(path)
        yield path
