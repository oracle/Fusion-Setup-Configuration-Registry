#!/usr/bin/env python3
"""Task entry point for the Expenses offline FSM runtime."""
from importlib.machinery import SourceFileLoader
from pathlib import Path
import sys

ALLOW_BOOLEAN_FIELDS = True
STRICT_MANIFEST = False
WORKFLOW_LABEL = "MCC"

task_dir = Path(__file__).resolve().parents[1]
provider = task_dir.parent / 'scripts/fsm_lookup_runtime.py'
if not provider.is_file() or provider.resolve() != provider:
    raise ImportError('The contained Expenses FSM runtime is required.')
SourceFileLoader(__name__, str(provider)).exec_module(sys.modules[__name__])


if __name__ == "__main__":
    raise SystemExit(main())
