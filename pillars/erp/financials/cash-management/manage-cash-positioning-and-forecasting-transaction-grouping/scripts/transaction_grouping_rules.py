"""Offline transaction-grouping semantics for the registered FSM protocol.

Sources: SRC-CS-IMPORT/PEO/CEO/BO/LOOKUPS/UIAM; SRC-DOC-HELP.
No network client or live setup operation is implemented here.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

import fsm_task_adapter as core

PARENT = "ORA_CE_CP_TRANSACTION_GROUPING"
CHILD = "ORA_CE_CP_DIMENSION_SOURCE"
PARENT_REF = PARENT + ".InterfaceColumn"
SLOT = re.compile(r"EXT_DIM_ATTRIBUTE([1-9][0-9]*)\Z")
TABLES = {
    "ORA_CE_CP_AP_INVOICE_SRC_TBLS": {"ORA_AP_INVOICES_ALL", "ORA_AP_PAYMENT_SCHEDULES_ALL"},
    "ORA_CE_CP_AP_PAYMENT_SRC_TBLS": {"ORA_AP_CHECKS_ALL", "ORA_CE_BANK_ACCOUNTS"},
    "ORA_CE_CP_AR_INVOICE_SRC_TBLS": {"ORA_AR_PAYMENT_SCHEDULES_ALL", "ORA_RA_CUSTOMER_TRX_ALL"},
    "ORA_CE_CP_AR_RECEIPT_SRC_TBLS": {"ORA_AR_CASH_RECEIPTS_ALL", "ORA_CE_BANK_ACCOUNTS"},
    "ORA_CE_CP_BANK_STMT_SRC_TBLS": {"ORA_CE_BANK_ACCOUNTS", "ORA_CE_STATEMENT_LINES"},
    "ORA_CE_CP_EXTN_TRX_SRC_TBLS": {"ORA_CE_BANK_ACCOUNTS", "ORA_CE_EXTERNAL_TRANSACTIONS"},
    "ORA_CE_CP_HR_PAYROLL_SRC_TBLS": {"ORA_CE_BANK_ACCOUNTS", "ORA_PAY_PAYROLL_ACTIONS", "ORA_PAY_PRE_PAYMENTS"},
}
_validate_core = core._validate_blueprint
_normalize_core = core.normalize_design


def check_import_precision(entity, values):
    """Reject clear precision violations without inventing a length unit.

    UTF-8 is the package encoding, not a declaration of database length
    semantics. A multibyte value crossing the recorded precision is retained
    as an unresolved boundary, rather than called an invalid business value.
    """
    limits = ({"InterfaceColumn": 100, "Name": 80, "Description": 360}
              if entity == PARENT else
              {PARENT_REF: 100, "Source": 30, "SourceSystemType": 30,
               "SourceTable": 30, "SourceColumn": 30, "SourceDefaultValue": 80})
    for field, precision in limits.items():
        if field not in values:
            continue
        value = values[field]
        if len(value) > precision:
            raise core.AdapterError(f"{entity}.{field} exceeds reviewed import precision {precision} under either byte/character interpretation.")
        if len(value.encode("utf-8")) > precision:
            raise core.AdapterError(f"{entity}.{field} crosses the import precision in UTF-8; database length unit remains unresolved. Review before creating a candidate; no unit is assumed.")


def next_slot(baseline) -> int:
    """Reviewed UI allocator is count+1; never guess around a gap or collision."""
    raw = [row["InterfaceColumn"] for row in baseline.rows[PARENT]]
    numbers = [int(m.group(1)) for value in raw if (m := SLOT.fullmatch(value))]
    if len(numbers) != len(raw) or sorted(numbers) != list(range(1, len(raw) + 1)):
        raise core.AdapterError("Slot allocation requires a complete contiguous fresh baseline; review gaps or collisions.")
    return len(raw) + 1


def prepare_design(contract, baseline, design):
    """Derive technical slots; bind friendly parent names to one exact root."""
    design = copy.deepcopy(design)
    operations = design.get("operations", [])
    creates = [op for op in operations if op.get("entity") == PARENT and op.get("action") == "create"]
    first = next_slot(baseline) if creates else 0
    for index, op in enumerate(creates):
        expected = "EXT_DIM_ATTRIBUTE" + str(first + index)
        target = op.setdefault("targetKey", {})
        if "InterfaceColumn" in target and target["InterfaceColumn"] != expected:
            raise core.AdapterError("Create slot must equal the baseline-derived allocation; arbitrary slots are not accepted.")
        target["InterfaceColumn"] = expected
    names = [(row["Name"], row["InterfaceColumn"]) for row in baseline.rows[PARENT]]
    names += [(op.get("values", {}).get("Name"), op["targetKey"]["InterfaceColumn"]) for op in creates]
    for op in operations:
        if op.get("entity") != CHILD or "parentName" not in op:
            continue
        name = op.pop("parentName")
        matches = [slot for label, slot in names if label == name]
        if len(matches) != 1:
            raise core.AdapterError("Parent name must identify exactly one existing or explicit same-candidate grouping.")
        target = op.setdefault("targetKey", {})
        if PARENT_REF in target and target[PARENT_REF] != matches[0]:
            raise core.AdapterError("Parent name contradicts the exact parent-reference key.")
        target[PARENT_REF] = matches[0]
    return design


def validate_blueprint(contract, blueprint, baseline=None):
    """Add task semantics after the complete canonical key/audit/type checks."""
    _validate_core(contract, blueprint, baseline)
    if baseline is None:
        raise core.AdapterError("Task semantics require the exact fresh baseline.")
    operations = blueprint["operations"]
    creates = [op for op in operations if op["entity"] == PARENT and op["action"] == "create"]
    first = next_slot(baseline) if creates else 0
    for index, op in enumerate(creates):
        if op["targetKey"]["InterfaceColumn"] != "EXT_DIM_ATTRIBUTE" + str(first + index):
            raise core.AdapterError("Create slot differs from the baseline-derived allocation; refresh and review.")
    entities = core._entity_map(contract)
    final = {name: dict(core._row_index(baseline, entity)) for name, entity in entities.items()}
    for op in operations:
        entity = entities[op["entity"]]
        key = core._target_tuple(entity, op["targetKey"])
        row = dict(final[op["entity"]].get(key, {}))
        row.update(op["targetKey"])
        row.update(op["values"])
        # Check requested fields only; unrelated historical values are not
        # reclassified or rewritten by a narrow update.
        check_import_precision(op["entity"], {**op["targetKey"], **op["values"]})
        final[op["entity"]][key] = row
        if op["entity"] == CHILD:
            if row.get("SourceDefaultValue", "") == "":
                raise core.AdapterError("SourceDefaultValue is required by the import entity; explicit clearing is not supported.")
            if row.get("SourceSystemType") == "ORA_OTHER_APPLICATIONS":
                raise core.AdapterError("Other application Source/null/NOVALUE identity remains unresolved; no invented import mapping.")
            if op["action"] == "create" and row.get("SourceTable") not in TABLES.get(row.get("Source"), set()):
                raise core.AdapterError("SourceTable is not an enabled table for the selected Source.")
    parent_slots = {row["InterfaceColumn"] for row in final[PARENT].values()}
    names = [row.get("Name", "") for row in final[PARENT].values()]
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise core.AdapterError("Grouping Name is required and must not be blank.")
    if len(set(names)) != len(names):
        raise core.AdapterError("Grouping Name must be unique in the resulting grouping set.")
    for row in final[CHILD].values():
        if row[PARENT_REF] not in parent_slots:
            raise core.AdapterError("Source mapping has no exact existing or same-candidate parent grouping.")


def normalize_design(contract, baseline_path, request_path, design_path):
    """Use canonical normalization after source-backed technical allocation."""
    baseline = core._read_package(baseline_path, contract)
    design = prepare_design(contract, baseline, core._read_json(design_path))
    # No temporary input file or network operation: bind only this invocation's
    # reviewed derived design, leaving the generic normalizer algorithms intact.
    original = core._read_json
    def read_bound(path):
        return design if Path(path) == Path(design_path) else original(path)
    core._read_json = read_bound
    try:
        return _normalize_core(contract, baseline_path, request_path, design_path)
    finally:
        core._read_json = original


def preflight_outputs(args):
    """Only explicit CLI paths select destinations; design values never do.

    Reject aliases, existing files and symlink ancestors before any output.
    Run Book/Data Loader owns selecting project-contained artifact locations.
    """
    outputs = [getattr(args, name, None) for name in
               ("output", "blueprint_output", "preview_output", "requirements_output", "report")]
    outputs = [Path(path) for path in outputs if path is not None]
    inputs = [getattr(args, name, None) for name in
              ("contract", "baseline", "template", "request", "design", "blueprint", "requirements", "package", "before", "current", "forward_blueprint", "candidate", "export")]
    inputs = [Path(path) for path in inputs if path is not None]
    for path in outputs:
        absolute = path.absolute()
        if any(part.is_symlink() for part in (absolute, *absolute.parents)):
            raise core.AdapterError("Output path must not use a symlink or linked ancestor.")
    core._validate_new_outputs(outputs, inputs)


def main(argv=None):
    # Generic functions remain unit-testable separately. Every published CLI
    # command uses the registered extension, including build/validate/reconcile.
    core._validate_blueprint = validate_blueprint
    core.normalize_design = normalize_design
    try:
        preflight_outputs(core.parse_args(argv))
    except core.AdapterError as exc:
        print(json.dumps({"status": "FAIL", "message": str(exc)}), file=sys.stderr)
        return 2
    return core.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
