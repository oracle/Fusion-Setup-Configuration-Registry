#!/usr/bin/env python3
"""Delegate native Profile Management sources to Core's live load session.

Core owns schema discovery, source capture, mapping, approval and submission.
This adapter does not generate ZIP/DAT files or maintain a section whitelist.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
CORE_SCRIPT = REPOSITORY_ROOT / "core/data-loader/scripts/upload_and_initiate.py"
SOURCE_SUFFIXES = frozenset({".xlsx", ".csv", ".dat", ".txt", ".zip"})


def session_command(source: Path, task_context: Path, task_name: str, sequence: int,
                    business_object: str | None = None) -> list[str]:
    """Build the existing Core command; no authentication or Fusion calls here."""
    source = source.expanduser().resolve(strict=True)
    context = task_context.expanduser().resolve(strict=True)
    if not source.is_file() or source.suffix.casefold() not in SOURCE_SUFFIXES:
        raise ValueError("Supply a native Data Loader XLSX, CSV, DAT, TXT or ZIP source; structured intake is not a load file")
    if source.stat().st_size == 0:
        raise ValueError("The Data Loader source is empty")
    if not context.is_file() or context.name != "task-context.json":
        raise ValueError("Supply the project's generated task-context.json")
    if not isinstance(task_name, str) or not task_name.strip():
        raise ValueError("Select the exact persisted task name")
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 1:
        raise ValueError("Select a positive persisted task sequence")
    command = [sys.executable, "-B", str(CORE_SCRIPT), "--interactive-session",
               str(source), "--task-context", str(context), "--task-name", task_name,
               "--sequence", str(sequence)]
    if business_object is not None:
        if not business_object.strip():
            raise ValueError("An explicit business-object discriminator must be nonempty")
        command.extend(["--business-object", business_object])
    return command


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--task-context", required=True, type=Path)
    parser.add_argument("--task-name", default="Talent Profile")
    parser.add_argument("--sequence", required=True, type=int)
    parser.add_argument("--business-object", help="Exact server discriminator, only to resolve a source ambiguity")
    parser.add_argument("--dry-run", action="store_true", help="Show the delegation command without validation, login or submission")
    args = parser.parse_args(argv)
    try:
        command = session_command(args.source, args.task_context, args.task_name,
                                  args.sequence, args.business_object)
        if args.dry_run:
            print(json.dumps({"status": "delegation-ready", "command": command,
                              "validation": "not-run", "execution": "not-authorized"}))
            return 0
        # Preserve the host's same stdin/stdout handle across Core's approval gate.
        os.execv(command[0], command)
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "blocked", "stage": "source-selection", "message": str(error)}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
