"""Feed one resolved Wage Basis maintenance operation into core's native load session.

The host completes the routed release, identity and operation-scoped eligibility
checks first. Supply one preparation contract as the first JSON line on stdin,
then use the unchanged core rules/preview/approve/cancel protocol on that same
connection. The host must obtain approval for core's exact preview before it
sends approve. No generated DAT, ZIP or approval state is written to disk.

--dry-run checks only the supplied contract and makes no external calls.
"""
from __future__ import annotations

import argparse
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import sys


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
CONTRACT_PATH = (SCRIPT_DIRECTORY / "wbr_contract.py").resolve(strict=True)
if CONTRACT_PATH.parent != SCRIPT_DIRECTORY:
    raise RuntimeError("WBR_CONTRACT_OUTSIDE_SKILL")
_contract_spec = importlib.util.spec_from_file_location(
    "fdos_wbr_contract", CONTRACT_PATH)
if _contract_spec is None or _contract_spec.loader is None:
    raise RuntimeError("WBR_CONTRACT_UNAVAILABLE")
_contract = importlib.util.module_from_spec(_contract_spec)
_contract_spec.loader.exec_module(_contract)
ContractError = _contract.ContractError
prepare_maintenance = _contract.prepare_maintenance
require = _contract.require

# Interactive execution uses the task-local contained launcher.
# Dry-run remains directly executable and never imports core.
CORE_SCRIPTS = (Path(__file__).resolve().parents[6]
                / "core/data-loader/scripts").resolve(strict=True)
_CORE_SESSION = None


def _checked_core_spec(name):
    """Validate a fixed core helper, including any cached module, before use."""
    expected = CORE_SCRIPTS / (name + ".py")
    try:
        require(expected.resolve(strict=True) == expected,
                "CORE_SESSION_INTERFACE_UNTRUSTED")
        cached = sys.modules.get(name)
        spec = (cached.__spec__ if cached is not None else
                importlib.machinery.PathFinder.find_spec(name, [str(CORE_SCRIPTS)]))
        require(spec is not None and spec.name == name
                and type(spec.loader) is importlib.machinery.SourceFileLoader,
                "CORE_SESSION_INTERFACE_UNTRUSTED")
        require(Path(spec.origin).resolve(strict=True) == expected
                and Path(spec.loader.path).resolve(strict=True) == expected,
                "CORE_SESSION_INTERFACE_UNTRUSTED")
        if cached is not None:
            require(Path(cached.__file__).resolve(strict=True) == expected,
                    "CORE_SESSION_INTERFACE_UNTRUSTED")
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
        raise ContractError("CORE_SESSION_INTERFACE_UNTRUSTED") from None
    return spec


def load_core_session():
    """Load the public core session only from the trusted launcher directory."""
    global _CORE_SESSION
    if _CORE_SESSION is not None:
        _checked_core_spec("load_session")
        require(sys.modules.get("load_session") is _CORE_SESSION,
                "CORE_SESSION_INTERFACE_UNTRUSTED")
        return _CORE_SESSION
    try:
        search_precedence = Path(sys.path[0]).resolve(strict=True)
    except (OSError, RuntimeError):
        raise ContractError("CORE_TASK_ADAPTER_LAUNCH_REQUIRED") from None
    require(search_precedence == CORE_SCRIPTS, "CORE_TASK_ADAPTER_LAUNCH_REQUIRED")
    # Check the session and its core sibling imports before executing any of
    # them. A cached module or symlink must not substitute another helper.
    for name in ("upload_and_initiate", "cx_import_integrity", "data_loader_report",
                 "data_loader_metadata", "xlsx_sample_workbook"):
        _checked_core_spec(name)
    spec = _checked_core_spec("load_session")
    module = sys.modules.get("load_session")
    if module is None:
        module = importlib.util.module_from_spec(spec)
        sys.modules["load_session"] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            del sys.modules["load_session"]
            raise
    _CORE_SESSION = module
    return _CORE_SESSION

TASK_CODE = "PAY_MANAGE_PAYROLL_DEDUCTIONS"
TASK_NAME = "Payroll Calculation Information"


def create_session(args, contract):
    """Use core's normal preflight and session with an in-memory native source.

    This is the source-input adapter for run_session's factory seam. Core's
    default factory captures files; this factory captures the task builder's
    bytes and retains all environment/runbook/schema/task checks.
    """
    core = load_core_session()
    require(args.task_context is not None and isinstance(args.sequence, int)
            and args.sequence > 0, "TASK_CONTEXT_REQUIRED")
    prepared = prepare_maintenance(contract)
    source = core.SourceSnapshot(Path("TaxabilityRule.dat"), prepared.pop("dat").encode("utf-8"))
    config = core.loader.read_config(args.properties, **core.metadata.oauth_kwargs(args))
    run_id = core.metadata.read_run_id(args.run_config)
    hook = core.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    if (str(run_id) != binding["workerJourneyId"]
            or hook.require_runbook_binding(binding)["serverUrl"].rstrip("/")
            != config["host"].rstrip("/")):
        raise core.Error("task-validation", "Selected project does not match the configured environment and Run Book.")
    plan = hook.data_load(args.task_context, TASK_NAME, args.sequence, False)["taskValidation"]
    if (plan.get("taskCode") != TASK_CODE or plan.get("taskName") != TASK_NAME
            or not plan.get("ruleResources") or plan.get("taskValidationStatus") == "skipped"):
        raise core.Error("task-validation", "Wage Basis Rules requires its selected task and registered task rules.")
    loads, audit, schemas = core.prepare_loads((source,), config, run_id, args)
    # Bind the independently resolved expectations as well as the native bytes
    # to the existing execution/approval digest. The hook checks nativeSources
    # against these values, including the complete expected timeline.
    plan = {**plan, "wbrMaintenance": prepared}
    # Core's public LoadSession default omits the optional runBookTaskCode.
    # Its documented runID-only fallback applies because this in-memory
    # adapter has no public capability probe. A release number is not evidence
    # of action support; never reach into core's private detection helpers.
    return core.LoadSession((source,), loads, config, run_id, plan, binding,
                            audit=[item.__dict__ for item in audit], schemas=schemas,
                            hook=hook)


def parse_args(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Offline contract check; no DAT or archive files.")
    mode.add_argument("--interactive-session", action="store_true", help="Use core's governed JSON-lines session.")
    parser.add_argument("--task-context", type=Path)
    parser.add_argument("--sequence", type=int)
    core = None
    if "--interactive-session" in argv:
        try:
            core = load_core_session()
        except ContractError as error:
            parser.error(str(error))
    if core is not None:
        core.metadata.add_oauth_arguments(parser)
    parser.add_argument("--run-config", type=Path,
                        default=core.loader.DEFAULT_RUN_CONFIG if core is not None else None)
    # Fixed native route: no source files, arbitrary object overrides, mapping
    # edits, task-rule waivers, saved approvals or task-owned dispatch options.
    parser.set_defaults(business_object=None, cx_import=False,
                        cx_import_object_code=None, cx_import_high_volume_load=False)
    args = parser.parse_args(argv)
    if args.interactive_session and (not args.task_context or not args.sequence or args.sequence < 1):
        parser.error("--interactive-session requires --task-context and a positive --sequence")
    return args


def main(argv=None, *, input_stream=None, output_stream=None):
    args = parse_args(argv)
    input_stream = input_stream or sys.stdin
    output_stream = output_stream or sys.stdout
    try:
        line = input_stream.readline(1024 * 1024 + 1)
        require(bool(line) and len(line) <= 1024 * 1024, "PREPARATION_INPUT_REQUIRED")
        contract = json.loads(line)
        # Validate before starting any core preflight; invalid input cannot
        # cause an auth or metadata call. Do not echo sensitive input on error.
        prepare_maintenance(contract)
    except (ContractError, OSError, ValueError, TypeError, KeyError) as error:
        code = str(error) if isinstance(error, ContractError) else "INVALID_PREPARATION_INPUT"
        output_stream.write(json.dumps({"state": "failure", "stage": "input-validation", "code": code}) + "\n")
        output_stream.flush()
        return 1
    if args.dry_run:
        output_stream.write(json.dumps({"status": "PASS", "operation": contract["operation"],
                                       "rows": 1, "scope": "offline_contract_only"}) + "\n")
        output_stream.flush()
        return 0
    core = load_core_session()
    return core.run_session(args, input_stream=input_stream, output_stream=output_stream,
                            factory=lambda selected: create_session(selected, contract))


if __name__ == "__main__":
    raise SystemExit(main())
