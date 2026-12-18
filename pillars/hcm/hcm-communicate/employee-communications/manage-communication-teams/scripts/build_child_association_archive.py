#!/usr/bin/env python3
"""Retain a blank team root header in the unchanged core load session.

Business identities and defaults belong to the task rules. This adapter only
accepts child-create rows for one already resolved team. It never writes a
generated payload, creates a parent record, or implements a submission client.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import importlib.util
import re
import sys


TASK_DIRECTORY = Path(__file__).resolve().parents[1]
REPOSITORY = Path(__file__).resolve().parents[6]
CORE_SCRIPTS = REPOSITORY / "core/data-loader/scripts"
if str(CORE_SCRIPTS) in sys.path:
    sys.path.remove(str(CORE_SCRIPTS))
sys.path.insert(0, str(CORE_SCRIPTS))
try:
    _CORE_SPEC = importlib.util.find_spec("load_session")
    _CORE_PATH = CORE_SCRIPTS / "load_session.py"
    if (_CORE_SPEC is None or _CORE_SPEC.origin is None
            or Path(_CORE_SPEC.origin).resolve() != _CORE_PATH
            or ("load_session" in sys.modules
                and Path(getattr(sys.modules["load_session"], "__file__", "")).resolve() != _CORE_PATH)):
        raise ImportError("Core helper must originate from the repository Data Loader scripts.")
except (ValueError, TypeError, OSError, RuntimeError):
    raise ImportError("Core helper must originate from the repository Data Loader scripts.") from None

import load_session as core  # noqa: E402


ROOT = "communicateUICommTeams"
TASK_NAME = "Manage Communication Teams"
TASK_CODE = "ORA_IRC_EMP_CAMP_COMM_TEAMS"
SKILL_PATH = TASK_DIRECTORY.relative_to(REPOSITORY).as_posix() + "/SKILL.md"
CHILDREN = frozenset({
    "CampaignPurposes", "TeamMembers", "SenderProfiles", "EligibilityProfiles",
    "HCMLists", "ContactPreferences", "Templates", "MsTeamsBots", "SlackApps",
})


def child_rows_with_root(rows, source_sections, schema, team_id):
    """Add only captured root METADATA; preserve validated child tuples exactly."""
    if not isinstance(team_id, str) or re.fullmatch(r"[1-9][0-9]*", team_id) is None:
        raise core.Error("input-validation", "Supply one exact positive persisted TeamId.")
    if (schema.discriminator != ROOT or schema.object_type == "ADF_VO"
            or schema.schema_source != "UCM_TEMPLATE"):
        raise core.Error("business-object-validation", "Use the current registered Communication Teams UCM template.")
    core.metadata.validate_source_sections(source_sections, schema)
    roots = [section for section in source_sections if section.discriminator == ROOT]
    if len(roots) != 1:
        raise core.Error("file-validation", "Keep exactly one empty root worksheet from the current generated workbook.")
    root_header = roots[0].attributes
    if not {"TeamId", "RestAction"}.issubset(root_header):
        raise core.Error("business-object-validation", "The current root header must include TeamId and RestAction.")
    discriminators = [section.discriminator for section in source_sections]
    if len(set(discriminators)) != len(discriminators):
        raise core.Error("file-validation", "Duplicate child or root sections are unsupported.")
    if any(name != ROOT and name not in CHILDREN for name in discriminators):
        raise core.Error("file-validation", "Use only the task's documented direct child worksheets.")
    for name in discriminators:
        if name != ROOT and str(schema.components.get(name, {}).get("ParentBusObjFileDiscriminator") or "").strip() != ROOT:
            raise core.Error("business-object-validation", "Current metadata must register each selected child directly under Communication Teams.")
    row_discriminators = [section[0] for section in rows]
    if len(set(row_discriminators)) != len(row_discriminators):
        raise core.Error("file-validation", "Duplicate captured child sections are unsupported.")
    captured_headers = {section.discriminator: section.attributes for section in source_sections}
    populated = 0
    for section in rows:
        if len(section) != 3:
            raise core.Error("file-validation", "Use ordinary REST child-create records without action directives.")
        discriminator, header, records = section
        if discriminator == ROOT:
            raise core.Error("file-validation", "The root worksheet must have zero parent data rows.")
        if discriminator not in CHILDREN or captured_headers.get(discriminator) != header:
            raise core.Error("file-validation", "Captured child rows do not match the validated worksheets.")
        if not records:
            continue
        if not {"TeamId", "RestAction"}.issubset(header):
            raise core.Error("business-object-validation", "Every populated child worksheet requires TeamId and RestAction.")
        parent_column, action_column = header.index("TeamId"), header.index("RestAction")
        for record in records:
            if len(record) != len(header):
                raise core.Error("file-validation", "A child row does not match its captured header.")
            if record[parent_column] != team_id:
                raise core.Error("input-validation", "Every child row must reference the selected persisted TeamId exactly.")
            if record[action_column] != "POST":
                raise core.Error("input-validation", "This route accepts only POST child-create rows.")
            populated += 1
    if not populated:
        raise core.Error("file-validation", "Populate at least one requested child worksheet.")
    result = ((ROOT, root_header, ()),) + tuple(rows)
    core.metadata.validate_source_sections(
        tuple(core.metadata.SourceSection(section[0], section[1]) for section in result), schema
    )
    return result


def create_child_session(args):
    """Run core setup once, then bind the restored header before any event."""
    if (args.task_name != TASK_NAME or not args.task_context or args.sequence < 1
            or not args.interactive_session or args.business_object != ROOT
            or args.allow_readiness_override or args.ide_file
            or Path(args.source_path).suffix.lower() != ".xlsx"):
        raise core.Error("input-validation", "Select one REST XLSX, the exact task, and a positive task-context sequence.")
    if not isinstance(args.team_id, str) or re.fullmatch(r"[1-9][0-9]*", args.team_id) is None:
        raise core.Error("input-validation", "Supply one exact positive persisted TeamId.")
    bootstrap = core.create_session(args)
    try:
        if (bootstrap.state != "awaiting_task_rules" or bootstrap.preview is not None
                or bootstrap.plan.get("taskName") != TASK_NAME
                or bootstrap.plan.get("taskCode") != TASK_CODE
                or bootstrap.plan.get("skillPath") != SKILL_PATH
                or bootstrap.plan.get("taskValidationStatus") != "ready"):
            raise core.Error("task-validation", "Select the ready Manage Communication Teams task and its current rules.")
        if len(bootstrap.sources) != 1 or len(bootstrap.loads) != 1 or len(bootstrap.schemas) != 1:
            raise core.Error("source-selection", "Use one current child-only Communication Teams workbook.")
        source, load, schema = bootstrap.sources[0], bootstrap.loads[0], bootstrap.schemas[0]
        if (source.suffix.lower() != ".xlsx" or load.native is not None or load.source_type is not None
                or load.cx_files or len(load.members) != 1 or load.sources != (source.name,)):
            raise core.Error("source-selection", "Native archives and other import routes are outside this child session.")
        member = load.members[0]
        if member.name != ROOT + ".dat" or member.content is not None:
            raise core.Error("business-object-validation", "The captured member must be structured Communication Teams records.")
        audit = []
        parsed_rows, sections, _ = core.xlsx.read_xlsx_rows(
            source,
            header_mapper=lambda section, headers: core.metadata.map_source_headers(section, headers, schema),
            mapping_audit=audit,
            root_discriminator=schema.discriminator,
            section_discriminators=tuple(section.discriminator for section in schema.sections),
            object_type=schema.object_type,
        )
        if parsed_rows != member.rows or core.metadata.mapping_requires_review(audit):
            raise core.Error("mapping", "Captured workbook rows or mappings no longer match core validation.")
        restored = child_rows_with_root(member.rows, sections, schema, args.team_id)
        replacement = replace(load, members=(replace(member, rows=restored),))
        return core.LoadSession(
            bootstrap.sources, (replacement,), bootstrap.config, bootstrap.run_id,
            bootstrap.plan, bootstrap.binding, audit=bootstrap.audit,
            supports_task_code=bootstrap.supports_task_code, hook=bootstrap.hook,
            clock=bootstrap.clock, timeout=bootstrap.timeout,
            poster=bootstrap.poster, uploader=bootstrap.uploader,
            allow_override=False, schemas=bootstrap.schemas,
        )
    finally:
        # No event or preview was emitted for this ordinary core validation session.
        bootstrap.release()


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_path", help="Current generated XLSX with an empty root and populated child rows.")
    parser.add_argument("--interactive-session", action="store_true", required=True)
    parser.add_argument("--team-id", required=True, help="Exact persisted parent TeamId, independently verified by the task workflow.")
    parser.add_argument("--task-context", type=Path, required=True)
    parser.add_argument("--task-name", required=True, choices=(TASK_NAME,))
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--run-config", type=Path, default=core.loader.DEFAULT_RUN_CONFIG)
    core.metadata.add_oauth_arguments(parser)
    selected = parser.parse_args(argv)
    args = core.loader.parse_args([])
    vars(args).update(vars(selected))
    args.business_object = ROOT
    return args


def main(argv=None):
    args = parse_args(argv)
    core.metadata.set_mapping_overrides({}, accept_fuzzy=False, preserve_unmapped=False)
    return core.run_session(args, factory=create_child_session)


if __name__ == "__main__":
    raise SystemExit(main())
