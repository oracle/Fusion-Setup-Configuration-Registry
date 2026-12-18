#!/usr/bin/env python3
"""Benefits-owned native Plan Copy adapters in the Benefits Common area.

Ordinary ZIP validation remains DAT-only. This route delegates native archive,
OpenAPI, task, target, and immutable approval validation to the maintained
Benefits adapter; it never repackages a Plan Copy archive as HDL or sends it
to UCM/initiateDataLoad.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
SKILL_ROOT = REPOSITORY_ROOT / "pillars/hcm/benefits-configuration/benefits-eligibility/eligibility-profiles"
TASK_CODE = "BEN_MANAGE_ELIGIBILITY_PROFILES"
PLAN_SKILL_ROOT = REPOSITORY_ROOT / "pillars/hcm/benefits-configuration/benefits-program-and-plan-hierarchy/benefit-programs"


def load_plan_adapter():
    spec = importlib.util.spec_from_file_location(
        "benefits_native_plan_adapter", PLAN_SKILL_ROOT / "scripts/import_plan_configuration.py"
    )
    if spec is None or spec.loader is None:
        raise ValueError("The maintained Benefits plan adapter is unavailable.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_session_adapter():
    scripts = SKILL_ROOT / 'scripts'
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    import eligibility_session
    return eligibility_session


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if any(arg == "--openapi" or arg.startswith("--openapi=") for arg in arguments):
        print("ERROR: This route uses the maintained Plan Copy OpenAPI contract.", file=sys.stderr)
        return 1
    if arguments and arguments[0] == "plan":
        return load_plan_adapter().native_import_main(arguments[1:])
    return load_session_adapter().main(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
