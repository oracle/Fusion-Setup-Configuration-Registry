#!/usr/bin/env python3
"""Benefits eligibility workflow over statically imported Benefits components.

Imports use a persistent interactive session. Conversion, package generation,
and evaluation remain available through the existing subcommands and exports.
"""
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
REPOSITORY_ROOT = SKILL_ROOT.parents[4]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from benefits_rest_client_compat import rest_client_compat  # noqa: E402
import excel_to_plan_copy_xml  # noqa: E402
import excel_to_plan_copy_derived_factor_xml  # noqa: E402
import excel_to_plan_copy_additional_derived_factor_xml  # noqa: E402
import excel_to_plan_copy_service_area_xml  # noqa: E402
import excel_to_plan_copy_map_xml  # noqa: E402
import excel_to_plan_copy_package  # noqa: E402
import generate_eligibility_package  # noqa: E402
import plan_copy_import  # noqa: E402
import eligibility_evaluator  # noqa: E402


def run_workflow(argv=None):
    """Compatibility entry point for the current native live-session workflow."""
    sys.modules.setdefault('eligibility', sys.modules[__name__])
    from eligibility_session import main as session_main
    return session_main(argv)


COMMANDS = {
    'generate': generate_eligibility_package.main,
    'import': run_workflow,
    'evaluate': eligibility_evaluator.main,
    'convert-profiles': excel_to_plan_copy_xml.main,
    'convert-map': excel_to_plan_copy_map_xml.main,
    'convert-factors': excel_to_plan_copy_derived_factor_xml.main,
    'legacy-package': excel_to_plan_copy_package.main,
}


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] in COMMANDS:
        return COMMANDS[arguments.pop(0)](arguments)
    if arguments and arguments[0] == 'workflow':
        arguments.pop(0)
    return run_workflow(arguments)


if __name__ == '__main__':
    raise SystemExit(main())
