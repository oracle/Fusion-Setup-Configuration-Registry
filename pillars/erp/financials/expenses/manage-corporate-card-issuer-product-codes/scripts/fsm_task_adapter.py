#!/usr/bin/env python3
"""Task entry point for the Expenses offline FSM runtime."""
from importlib.machinery import SourceFileLoader
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from issuer_artifact_publication import SUPPORTED as SAFE_OUTPUT_IO, publish_files as publish_artifacts

task_dir = Path(__file__).resolve().parents[1]
provider = task_dir.parent / 'scripts/fsm_typed_lookup_runtime.py'
if not provider.is_file() or provider.resolve() != provider:
    raise ImportError('The contained Expenses FSM runtime is required.')
SourceFileLoader(__name__, str(provider)).exec_module(sys.modules[__name__])


if __name__ == "__main__":
    # A confirmed workbook blueprint selects its task-owned semantic extension.
    # Generic blueprints retain the unchanged mechanical protocol. Never fall
    # back after detecting business context, including malformed context.
    if len(sys.argv) > 1 and sys.argv[1] in {"validate", "determinism"}:
        probe = parse_args()
        try:
            selected_blueprint = _read_json(probe.blueprint)
        except AdapterError:
            selected_blueprint = None
        if isinstance(selected_blueprint, dict) and "productCodesContext" in selected_blueprint:
            from product_codes_protocol import main as business_protocol_main
            raise SystemExit(business_protocol_main())
    raise SystemExit(main())
