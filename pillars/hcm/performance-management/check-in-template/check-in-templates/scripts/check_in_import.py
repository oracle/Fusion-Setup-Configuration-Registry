#!/usr/bin/env python3
"""Run Check-In semantic gates inside the core Data Loader memory-only session.

The pillar adds validation, not an approval service. Core owns the JSON-lines
protocol, preview, approval, expiry, integrity checks, upload and initiation.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from runpy import run_path
import sys
from typing import Any

TASK_ROOT = Path(__file__).resolve().parents[1]
FSCR_ROOT = TASK_ROOT.parents[4]
LOADER_SCRIPTS = FSCR_ROOT / "core/data-loader/scripts"
RUNBOOK_SCRIPTS = FSCR_ROOT / "core/runbook/scripts"
sys.path.insert(0, str(FSCR_ROOT))
sys.path.insert(0, str(LOADER_SCRIPTS))
# Spawned workers inherit the validator path. Keep Run Book's identically
# named task_rule_execution module behind the Data Loader validator.
if str(RUNBOOK_SCRIPTS) not in sys.path:
    sys.path.append(str(RUNBOOK_SCRIPTS))
sys.path.insert(0, str(TASK_ROOT / "scripts"))

from validate_check_in_configuration import TASK_CODE, validate_final_data  # noqa: E402


load_repo_module = run_path(str(
    FSCR_ROOT / "pillars/hcm/goal-management/goal-management-common/scripts/repository_module.py"
))["load_repo_module"]
load_session = load_repo_module("core/data-loader/scripts/load_session.py")
_runbook_guard = load_repo_module("core/runbook/scripts/runbook_guard.py")
server_identity = _runbook_guard.server_identity

RETIRED = "File-based Check-In previews and approvals are retired. Start a fresh --interactive-session with --check-in-configuration."


class CheckInImportError(ValueError):
    """The local Check-In import workflow cannot continue."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckInImportError(message)


def _object(value: Any, label: str) -> dict[str, Any]:
    _require(isinstance(value, dict), label + " must be a JSON object.")
    return value


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _check_plan(plan: dict[str, Any]) -> None:
    _require(plan.get("taskCode") == TASK_CODE, "The selected task must be Check-In Templates.")
    _require(plan.get("taskValidationStatus") in ("ready", "overridden"),
             "Check-In import requires available task guidance; skipped validation cannot continue.")
    path = plan.get("skillPath")
    _require(isinstance(path, str) and bool(path.strip()), "Check-In task guidance is missing.")
    _require((FSCR_ROOT / path).resolve() == TASK_ROOT / "SKILL.md",
             "The selected task must use the Check-In Templates skill.")


class CheckInSession(load_session.LoadSession):
    """Extend validation while retaining core's approval and submission boundary."""

    def __init__(self, *args, check_in_configuration, **kwargs):
        self.check_in_configuration = copy.deepcopy(_object(check_in_configuration, "Check-In configuration"))
        self.evaluated_at = _now()
        super().__init__(*args, **kwargs)
        _check_plan(self.plan)
        _require(len(self.sources) == len(self.loads) == 1
                 and self.loads[0].source_type == load_session.loader.FSM_SOURCE_TYPE
                 and self.loads[0].native == self.sources[0].content
                 and self.loads[0].sources == (self.sources[0].name,),
                 "Check-In import requires one captured native FSM ZIP.")

    def execution_record(self):
        record = super().execution_record()
        # Core's digest binds business intent, evidence and assessment time too.
        record["checkInConfiguration"] = copy.deepcopy(self.check_in_configuration)
        record["checkInEvaluatedAt"] = self.evaluated_at.isoformat()
        return record

    def require_connection(self):
        super().require_connection()
        # Core calls this after approval integrity checks and before each write.
        # Reuse its guard on branches that do not yet recheck the binding here.
        try:
            self.hook.require_runbook_binding(self.binding)
        except (OSError, ValueError):
            self.finish("failure")
            raise

    def _validate_check_in(self):
        _check_plan(self.plan)
        context = self.check_in_configuration
        _require(context.get("stage") == "import", "Check-In session requires stage import.")
        _require(server_identity(context.get("target_environment")) == server_identity(self.binding.get("serverUrl")),
                 "Check-In target environment must match the selected Run Book server.")
        archive = _object(context.get("archive"), "checkInConfiguration.archive")
        captured = self.sources[0].content
        _require(archive.get("sha256") == hashlib.sha256(captured).hexdigest(),
                 "Check-In context must cover the exact captured archive SHA-256.")
        findings = validate_final_data(context, evaluated_at=self.evaluated_at, archive_bytes=captured)
        errors = [item for item in findings if item.get("severity") == "error"]
        if errors:
            details = "; ".join("{code}{field}: {message}".format(
                code=item["code"], field=" (" + item["field"] + ")" if item.get("field") else "",
                message=item["message"]) for item in errors)
            raise CheckInImportError("Check-In import validation failed: " + details)
        return findings

    def _handle(self, command):
        if (not self.check_expiry() and self.state == "awaiting_task_rules"
                and isinstance(command, dict) and command.get("command") in ("rules", "preview")):
            findings = self._validate_check_in()
            if command["command"] == "rules" and isinstance(command.get("ruleResults"), list):
                command = copy.deepcopy(command)
                for result in command["ruleResults"]:
                    if (isinstance(result, dict) and result.get("source") == "ora_design_enforcement.md"
                            and isinstance(result.get("issues"), list)):
                        result["issues"].extend(item for item in findings if item not in result["issues"])
        return super()._handle(command)

    def release(self):
        self.check_in_configuration = None
        self.evaluated_at = None
        super().release()


def create_session(args, configuration):
    """Use core's normal capture, auth, Run Book, source and rule-plan preflight."""
    base = load_session.create_session(args)
    try:
        return CheckInSession(
            base.sources, base.loads, base.config, base.run_id, base.plan, base.binding,
            check_in_configuration=configuration, audit=base.audit,
            supports_task_code=base.supports_task_code, hook=base.hook,
            clock=base.clock, timeout=base.timeout, poster=base.poster, uploader=base.uploader,
            allow_override=base.allow_override, schemas=base.schemas,
        )
    finally:
        base.release()


# Saved receipts cannot authorize a new process.
def build_preview(value):
    raise CheckInImportError(RETIRED)


def approve_preview(value):
    raise CheckInImportError(RETIRED)


def verify_archive(value, archive):
    raise CheckInImportError(RETIRED)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("build-preview", "approve-preview", "verify-archive"):
        print(RETIRED, file=sys.stderr)
        return 1
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     epilog="Remaining arguments use core Data Loader's --interactive-session interface.")
    parser.add_argument("--check-in-configuration", required=True, type=Path,
                        help="Reviewed import-stage context; captured once, never an approval file.")
    local, remaining = parser.parse_known_args(argv)
    args = load_session.loader.parse_args(remaining)
    try:
        _require(args.interactive_session and not any((args.preflight_envelope_output,
                 args.approved_preflight_envelope, args.task_validation_envelope, args.approved_sha256,
                 args.approve_upload, args.project_root, args.review_output_dir, args.skip_business_object)), RETIRED)
        _require(args.task_context and args.task_name and args.sequence and args.sequence > 0,
                 "An interactive load requires --task-context, --task-name, and a positive --sequence.")
        _require(args.source_path and Path(args.source_path).suffix.lower() == ".zip" and not args.ide_file,
                 "Check-In import requires one explicit native FSM ZIP source.")
        _require(not any((args.mapping_edit, args.accept_mapping_review, args.business_object,
                          args.cx_import, args.cx_import_object_code, args.cx_import_high_volume_load)),
                 "Check-In FSM imports do not accept DAT mapping, business-object or CX overrides.")
        configuration = _object(json.loads(local.check_in_configuration.read_text(encoding="utf-8")), "Check-In configuration")
        return load_session.run_session(args, factory=lambda options: create_session(options, configuration))
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
