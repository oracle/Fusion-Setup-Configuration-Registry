#!/usr/bin/env python3
"""Import a native Benefits plan ZIP with the existing Plan Copy REST engine."""

from __future__ import annotations

import argparse
from html import escape
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Any
from urllib.parse import urlsplit


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
BENEFITS_DIR = SKILL_DIR.parent
REPOSITORY_ROOT = SKILL_DIR.parents[4]
ELIGIBILITY_SCRIPTS = (
    REPOSITORY_ROOT
    / "pillars"
    / "hcm"
    / "benefits-configuration"
    / "benefits-eligibility"
    / "eligibility-profiles"
    / "scripts"
)
TEMPLATES = {
    "401k": SKILL_DIR / "assets" / "plan-copy" / "Greenfield 401k Plan.zip",
    "commuter": SKILL_DIR / "assets" / "plan-copy" / "Greenfield Commuter Benefits Plan.zip",
}
DEFAULT_ZIP = TEMPLATES["401k"]
DEFAULT_OPENAPI = SKILL_DIR / "references" / "plan-copy.openapi.json"
DEFAULT_PROPERTIES = REPOSITORY_ROOT / "core" / "auth" / "fusionEnv.properties"
DEFAULT_TOKEN_CACHE = Path("auto")
PREVIEW_OBJECT_TYPES = (
    ("Plan", "Plan"),
    ("PlanType", "Plan Type"),
    ("Option", "Option"),
    ("YearPeriod", "Year Period"),
    ("EligibilityProfile", "Eligibility Profile"),
    ("BenefitsGroup", "Benefit Group"),
    ("AgeFactor", "Age Factor"),
)


def _default_auth_path(default: Path, *override_variables: str) -> Path:
    """Use the repository OAuth default unless the caller configured an override."""
    for variable in override_variables:
        override = os.environ.get(variable)
        if override:
            return Path(override).expanduser()
    return default

for module_path in (SCRIPT_DIR, ELIGIBILITY_SCRIPTS):
    if str(module_path) not in sys.path:
        sys.path.insert(0, str(module_path))

import plan_configuration_package  # noqa: E402


from eligibility import plan_copy_import  # noqa: E402
from plan_object_report import (  # noqa: E402
    MAX_IMPORT_LOG_BYTES, ReportValidationError, build_object_report, render_markdown,
)

USAGE = """Benefits native plan import over a retained Data Loader approval session.

Start one process:
  --interactive-session (--template {401k,commuter} | --zip FILE)
  --task-context FILE --sequence POSITIVE_INTEGER
  [--properties FILE] [--token-cache FILE] [--run-config FILE]
  [--task-name 'Benefit Programs'] [--effective-date YYYY-MM-DD]
  [--import-name NAME] [--wait-seconds INTEGER] [--poll-interval INTEGER]
  [--timeout INTEGER] [--callback-timeout INTEGER] [--no-open-browser]

Send rules, preview, then approve with the current previewId on the same
stdin/stdout connection after contextual user approval. Saved approval files
and a second submission invocation are unsupported.

Offline tools:
  validate --zip FILE
  report --zip FILE --import-log FILE --report-output FILE
         [--import-status STATUS]
"""


def _option_value(arguments: list[str], option: str) -> str | None:
    for argument in arguments:
        if argument.startswith(option + "="):
            return argument.split("=", 1)[1]
    try:
        index = arguments.index(option)
    except ValueError:
        return None
    if index + 1 >= len(arguments):
        raise SystemExit(f"ERROR: {option} requires a value.")
    return arguments[index + 1]


def _write_object_report(path: Path, report: dict[str, Any]) -> tuple[Path, Path]:
    """Persist parsed object rows, never the raw RequestLogs body."""
    path = path.expanduser().resolve()
    json_path = path.with_suffix(".json")
    if path == json_path or path.exists() or json_path.exists():
        raise OSError("Object report destination already exists; choose a new path.")
    if not path.parent.is_dir():
        raise OSError("Object report parent directory does not exist.")

    def write_atomic(destination: Path, contents: str) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent,
            prefix="." + destination.name + ".", delete=False,
        ) as stream:
            temp_path = Path(stream.name)
            stream.write(contents)
        try:
            os.replace(temp_path, destination)
        finally:
            temp_path.unlink(missing_ok=True)

    write_atomic(json_path, json.dumps(report, indent=2, sort_keys=True) + "\n")
    try:
        write_atomic(path, render_markdown(report))
    except OSError:
        json_path.unlink(missing_ok=True)
        raise
    return path, json_path


def _report_from_logs(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Compare Benefits plan export and import logs.")
    parser.add_argument("--zip", required=True, type=Path)
    parser.add_argument("--import-log", required=True, type=Path)
    parser.add_argument("--report-output", required=True, type=Path)
    parser.add_argument("--import-status", default="UNKNOWN")
    args = parser.parse_args(arguments)
    try:
        _, _, summary = plan_configuration_package.inspect_path(args.zip)
        with args.import_log.open("rb") as stream:
            log_bytes = stream.read(MAX_IMPORT_LOG_BYTES + 1)
        if len(log_bytes) > MAX_IMPORT_LOG_BYTES:
            raise ReportValidationError("Import log exceeds the size limit.")
        log_text = log_bytes.decode("utf-8-sig", errors="replace")
        if not log_text.strip():
            raise OSError("Import log is empty.")
        report = build_object_report(summary, log_text, import_status=args.import_status)
        report_path, json_path = _write_object_report(args.report_output, report)
    except (OSError, ReportValidationError, plan_configuration_package.PackageValidationError) as exc:
        print(f"ERROR [artifact persistence or input validation]: {exc}", file=sys.stderr)
        return 1
    print(render_markdown(report))
    print(f"Object report: {report_path}\nMachine report: {json_path}")
    return 0


def _preview_object_counts(import_objects: dict[str, Any]) -> list[dict[str, Any]]:
    counts = import_objects["setupObjectCounts"]
    labels = dict(PREVIEW_OBJECT_TYPES)
    object_types = [object_type for object_type, _ in PREVIEW_OBJECT_TYPES]
    object_types.extend(sorted(set(counts) - set(object_types)))
    return [
        {
            "objectType": object_type,
            "label": labels.get(object_type, object_type),
            "count": counts[object_type],
        }
        for object_type in object_types
        if counts.get(object_type, 0) > 0
        and object_type not in plan_configuration_package.SUPPORT_OBJECT_TYPES
    ]


def _print_plan_summary(import_objects: dict[str, Any], indent: str = "  ") -> None:
    print(f"{indent}Object counts from {import_objects['objectCountSource']}:")
    for item in _preview_object_counts(import_objects):
        print(f"{indent}  - {item['label']}: {item['count']}")


def _preview_text(value: Any) -> str:
    """Keep captured package names as text within the preview Markdown."""
    text = escape(str(value), quote=False).replace('\\', '\\\\')
    for character in ('`', '*', '_', '[', ']', '|'):
        text = text.replace(character, '\\' + character)
    return text.replace('\r', ' ').replace('\n', ' ')


def _user_facing_result(
    result: dict[str, Any], *, plan_copy_name: str
) -> dict[str, Any]:
    displayed: dict[str, Any] = {
        "planCopyName": plan_copy_name,
        "status": result.get("mappingStatus") or "UNKNOWN",
    }
    if result.get("errorDetails"):
        displayed["errorDetails"] = result["errorDetails"]
    return displayed


def _print_plan_import_result(
    result: dict[str, Any], *, plan_copy_name: str
) -> None:
    displayed = _user_facing_result(result, plan_copy_name=plan_copy_name)
    print(json.dumps(displayed, indent=2, sort_keys=True))


import eligibility_session as live_session  # noqa: E402


class PlanConfigurationSession(live_session.PlanCopySession):
    """Use the shared approval lifecycle with the native plan ZIP contract."""
    def preview_report(self):
        """Render captured plan scope; shared validation and approval stay enforced."""
        names = ', '.join(_preview_text(name) for name in self.inventory['planNames'])
        target = _preview_text(urlsplit(self.config['host']).netloc)
        lines = [
            '## Benefits Plan Import Preview', '',
            f'Plan: {names}  ',
            f'Target: {target}  ',
            f'Effective date: {_preview_text(self.metadata["EffectiveDate"])}', '',
            'All setup objects in the validated package:', '',
            '| Object | Count |', '|---|---:|',
        ]
        for item in _preview_object_counts(self.inventory):
            lines.append(f'| {_preview_text(item["label"])} | {item["count"]} |')
        lines.extend(['', 'Support mapping objects are included in the same package.', '',
                      'Do you want to proceed with the data load?'])
        return '\n'.join(lines)

    def validate_archive(self, contents):
        return plan_configuration_package.inspect_plan_package(contents)

    def execute_import(self, **kwargs):
        original = plan_copy_import._request_log_evidence
        self.object_report = None
        def capture_log(*args, **options):
            evidence = original(*args, **options)
            try:
                self.object_report = build_object_report(
                    self.inventory, evidence['text'], import_status='SUCCESS')
            except ReportValidationError as exc:
                raise plan_copy_import.PlanCopyImportError(
                    'input validation', 'plan-copy-report', str(exc)) from exc
            return evidence
        plan_copy_import._request_log_evidence = capture_log
        try:
            return super().execute_import(**kwargs)
        finally:
            plan_copy_import._request_log_evidence = original

    def completed_result(self, result, inventory):
        if self.object_report is None:
            raise live_session.core.Error('plan-copy-result', 'Import log evidence is unavailable; reconcile the existing import without resubmitting.')
        return {'markdown': 'Benefits plan import completed successfully.\n\n' + render_markdown(self.object_report),
                'importResult': {**plan_copy_import._user_facing_import_result(result),
                                 'effectiveDate': self.metadata['EffectiveDate'],
                                 'objectReport': self.object_report}}

    def release(self):
        self.object_report = None
        super().release()


def create_plan_session(args):
    # This adapter runs in its own retained process. Keep the Plan Copy engine's
    # product-specific metadata contract fixed for its entire lifetime.
    plan_copy_import.COMPONENT_OBJECT_TYPE = "PLN"
    plan_copy_import.TASK_CODE = "BEN_MANAGE_BENEFIT_PROGRAMS_DETAILS"
    plan_copy_import.TASK_NAME = "Benefit Programs"
    try:
        return live_session._create_session(
            args, task_name="Benefit Programs",
            task_code="BEN_MANAGE_BENEFIT_PROGRAMS_DETAILS", skill_root=SKILL_DIR,
            inspect_source=plan_configuration_package.inspect_plan_package,
            session_class=PlanConfigurationSession,
        )
    except plan_configuration_package.PackageValidationError as exc:
        raise live_session.core.Error('file-validation', str(exc)) from exc
    except plan_copy_import.PlanCopyImportError as exc:
        raise live_session.core.Error(exc.stage, exc.message,
            response=plan_copy_import._user_facing_import_error(exc)) from exc


def native_import_main(argv: list[str]) -> int:
    """Capture a plan ZIP and approve it only on the retained live connection."""
    if any(argument in {'--help', '-h'} for argument in argv):
        print(USAGE)
        return 0
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--template', choices=tuple(TEMPLATES))
    selection.add_argument('--zip', type=Path)
    selected, remaining = parser.parse_known_args(argv)
    source = TEMPLATES[selected.template] if selected.template else selected.zip
    if _option_value(remaining, '--properties') is None:
        remaining.extend(['--properties', str(_default_auth_path(
            DEFAULT_PROPERTIES, 'FUSION_PROPERTIES', 'FUSION_OAUTH_PROPERTIES'))])
    if _option_value(remaining, '--token-cache') is None:
        remaining.extend(['--token-cache', str(_default_auth_path(
            DEFAULT_TOKEN_CACHE, 'FUSION_TOKEN_CACHE'))])
    args = live_session.parse_args(
        [*remaining, '--zip', str(source)], task_name='Benefit Programs', native_only=True)
    return live_session.run_session(args, factory=create_plan_session)


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == 'report':
        return _report_from_logs(arguments[1:])
    return native_import_main(arguments)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'validate':
        raise SystemExit(plan_configuration_package.main(sys.argv[2:]))
    raise SystemExit(main())
