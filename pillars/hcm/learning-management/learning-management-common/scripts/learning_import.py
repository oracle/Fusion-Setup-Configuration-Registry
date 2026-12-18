#!/usr/bin/env python3
"""Start the supported core Data Loader session for a Learning task.

The loader runs in this process, preserving its live stdin/stdout
connection and its in-memory preview and approval. No Fusion write is made here.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[5]
LEARNING = ROOT / "pillars/hcm/learning-management"
LOADER = Path(__file__).with_name("learning_data_loader.py")
TASK_VALIDATOR = ROOT / "core/data-loader/task-validator/scripts"


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--source", type=Path, action="append", required=True,
                       help="Repeat for files belonging to the same load.")
    value.add_argument("--task-context", type=Path, required=True)
    value.add_argument("--task-name", required=True)
    value.add_argument("--sequence", type=int, required=True)
    value.add_argument("--properties", type=Path, required=True)
    value.add_argument("--run-config", type=Path, required=True)
    value.add_argument("--business-object")
    value.add_argument("--path-number-override", action="append", default=[], help="Explicit user correction for a customer workbook Path key: KEY=NUMBER.")
    value.add_argument("--ignore-path-numbers", action="store_true", help="On explicit user request, omit customer workbook path numbers and let Fusion generate them.")
    value.add_argument("--mapping-edit", action="append", default=[])
    value.add_argument("--accept-mapping-review", action="store_true")
    value.add_argument("--token-cache", type=Path)
    value.add_argument("--no-open-browser", action="store_true")
    value.add_argument("--waive-task-readiness", action="store_true",
                       help="Only after an explicit user waiver; the loader still requires rule results and approval.")
    return value


def build_command(args: argparse.Namespace) -> list[str]:
    if args.sequence < 1 or not args.task_name.strip():
        raise ValueError("Select a Learning task name and positive sequence.")
    if not LOADER.is_file():
        raise ValueError("The core Data Loader interactive session is unavailable.")
    if str(TASK_VALIDATOR) not in sys.path:
        sys.path.insert(0, str(TASK_VALIDATOR))
    from task_context import TaskContextError, resolve_task_context
    try:
        task = resolve_task_context(args.task_context, args.task_name, args.sequence)
    except TaskContextError as error:
        raise ValueError(f"The selected task context is invalid: {error}") from error
    skill = task.get("skill_path")
    if not isinstance(skill, str) or not skill.startswith("pillars/hcm/learning-management/"):
        raise ValueError("The selected task is not routed to a Learning Management skill.")
    if not (ROOT / skill).resolve().is_relative_to(LEARNING.resolve()):
        raise ValueError("The selected Learning skill path is unsafe.")
    sources = [source.expanduser().resolve(strict=True) for source in args.source]
    if any(not source.is_file() for source in sources):
        raise ValueError("Every selected source must be a file.")
    if not args.properties.is_file() or not args.run_config.is_file():
        raise ValueError("Select readable target properties and Run Book run-config files.")
    command = [sys.executable, "-B", str(LOADER), "--interactive-session",
               "--task-context", str(args.task_context.resolve()),
               "--task-name", args.task_name, "--sequence", str(args.sequence),
               "--properties", str(args.properties.resolve()),
               "--run-config", str(args.run_config.resolve())]
    for source in sources:
        command.extend(("--ide-file", str(source)))
    if args.business_object:
        command.extend(("--business-object", args.business_object))
    if getattr(args,"ignore_path_numbers",False):
        if args.task_name!="Manage Learning Paths" or getattr(args,"path_number_override",[]):
            raise ValueError("Ignoring path numbers requires Manage Learning Paths without number overrides.")
        command.append("--ignore-path-numbers")
    for correction in getattr(args,"path_number_override",[]):
        if args.task_name!="Manage Learning Paths":raise ValueError("Path number corrections apply only to Manage Learning Paths.")
        command.extend(("--path-number-override",correction))
    for edit in args.mapping_edit:
        command.extend(("--mapping-edit", edit))
    if args.accept_mapping_review:
        command.append("--accept-mapping-review")
    if args.token_cache:
        cache = 'auto' if str(args.token_cache) == 'auto' else str(args.token_cache.expanduser().resolve())
        command.extend(("--token-cache", cache))
    if args.no_open_browser:
        command.append("--no-open-browser")
    if args.waive_task_readiness:
        command.append("--allow-readiness-override")
    return command


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        command = build_command(args)
    except (OSError, ValueError) as error:
        print(f"Learning import could not start: {error}", file=sys.stderr)
        return 2
    # Windows execv can reinterpret the venv interpreter path when it contains
    # spaces. Keep the validated argv and live approval channel in this process.
    if str(LOADER.parent) not in sys.path:
        sys.path.insert(0, str(LOADER.parent))
    import learning_data_loader
    return learning_data_loader.main(command[3:])


if __name__ == "__main__":
    raise SystemExit(main())
