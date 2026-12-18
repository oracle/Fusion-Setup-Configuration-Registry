"""Source/template-qualified family routing; no external calls or import writes."""
from collections.abc import Mapping
from copy import deepcopy
import json
from pathlib import Path

CONTRACT = Path(__file__).resolve().parents[1] / "references/assignment-family-contracts.json"


class RouteError(ValueError):
    """Unsupported or ambiguous assignment routing input."""


def family_contract(family):
    contracts = json.loads(CONTRACT.read_text(encoding="utf-8"))["families"]
    if not isinstance(family, str) or family not in contracts:
        raise RouteError("Identify one supported assignment family: AUDIT_RULE, AUDIT_LIST, EXPENSE_TYPE or RECEIPT. Receipt and notification share RECEIPT.")
    return deepcopy(contracts[family])


def plan_routes(records):
    """Partition explicit family requests into owning-task preparation groups.

    This does not map fields, certify history, authorize setup changes or infer
    scope from extra objects in an export. Validate the whole collection before
    returning any groups. Records remain in input order within each task.
    """
    if isinstance(records, (str, bytes, Mapping)):
        raise RouteError("Provide a collection of assignment records.")
    try:
        records = list(records)
    except TypeError as exc:
        raise RouteError("Provide a collection of assignment records.") from exc
    if not records:
        raise RouteError("No assignment records were supplied.")
    groups = {}
    for number, record in enumerate(records, 1):
        if not isinstance(record, Mapping):
            raise RouteError(f"Assignment {number} must contain named fields.")
        family = record.get("RuleSetType")
        contract = family_contract(family)
        code = contract["task_code"]
        group = groups.setdefault(code, {"task_code": code, "family": family,
                                       "assignment_object": contract["assignment_object"],
                                       "records": [], "import_ready": False})
        group["records"].append({"record_number": number, "source": deepcopy(dict(record))})
    overlap = []
    selected = list(groups.values())
    for index, left in enumerate(selected):
        left_files = family_contract(left['family'])['files']
        for right in selected[index + 1:]:
            right_files = family_contract(right['family'])['files']
            affected = sorted({g['assignment_object'] + '.csv' for g in (left, right)}
                              & set(left_files) & set(right_files))
            if affected:
                overlap.append({'families': [left['family'], right['family']],
                                'shared_assignment_members': affected,
                                'requires_baseline_refresh_between_imports': True})
    return {"groups": selected, "import_ready": False,
            "overlapping_packages": overlap,
            "required_before_import": ["fresh compatible owning-task template and full baseline",
                                       "refresh overlapping full-package baselines after preceding imports; do not batch stale candidates",
                                       "verified target references and complete relevant BU history",
                                       "validated assignment-only delta and preservation checks",
                                       "governed Data Loader preview and subsequent approval"]}
