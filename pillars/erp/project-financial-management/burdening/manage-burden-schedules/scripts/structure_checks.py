"""Resolve structure/code inputs from verified native export records.

The caller must independently establish target, task, freshness, export
completeness and schema before passing the records. No Fusion calls are made.
"""
from datetime import date, datetime
import re


def _date(value, field, *, optional=False):
    if optional and value == "":
        return None
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", value):
        raise ValueError(f"Invalid {field}")
    try:
        return datetime.strptime(value, "%Y/%m/%d").date()
    except ValueError as exc:
        raise ValueError(f"Invalid {field}") from exc


def _active(row, day):
    start = _date(row.get("StartDateActive"), "StartDateActive")
    end = _date(row.get("EndDateActive"), "EndDateActive", optional=True)
    if end is not None and end < start:
        raise ValueError("Invalid effective interval")
    return start <= day and (end is None or day <= end)


def resolve_structure(structures, assignments, associations, codes, *, structure, code, as_of):
    """Return exact selected cost-base/code/precedence associations.

    The current date controls eligibility. This function does not check a
    future requested application date, global impact, or authorize a load.
    """
    if not all(isinstance(group, list) and all(isinstance(row, dict) for row in group)
               for group in (structures, assignments, associations, codes)):
        raise ValueError("Malformed export records")
    if not isinstance(structure, str) or not structure or not isinstance(code, str) or not code:
        raise ValueError("Exact structure and cost code are required")
    try:
        day = date.fromisoformat(as_of)
    except (TypeError, ValueError) as exc:
        raise ValueError("A real ISO target date is required") from exc
    matches = [row for row in structures if row.get("IndStructureName") == structure]
    if len(matches) != 1 or not _active(matches[0], day):
        raise ValueError("Structure missing, ambiguous or inactive")
    selected_codes = [row for row in codes if row.get("IndCostCode") == code]
    if len(selected_codes) != 1 or not _active(selected_codes[0], day):
        raise ValueError("Cost code missing, ambiguous or inactive")
    selected_bases = [row for row in assignments if row.get("PJF_BURDEN_STRUCTURE.IndStructureName") == structure]
    bases = set()
    for row in selected_bases:
        base = row.get("CostBase")
        if not isinstance(base, str) or not base or row.get("IndStructureName") != structure or base in bases:
            raise ValueError("Invalid or duplicate cost base assignment")
        bases.add(base)
    if not bases:
        raise ValueError("Structure has no cost base assignment")
    selected = []
    keys = set()
    for row in associations:
        if row.get("PJF_BURDEN_STRUCTURE.IndStructureName") != structure:
            continue
        base, item, precedence = row.get("CostBase"), row.get("IndCostCode"), row.get("Precedence")
        if (base not in bases or row.get("ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase") != base
                or row.get("IndStructureName") != structure or not isinstance(item, str) or not item
                or not isinstance(precedence, str)
                or not re.fullmatch(r"[+-]?[0-9]{1,18}", precedence)):
            raise ValueError("Invalid cost-base/code association")
        if (base, item) in keys:
            raise ValueError("Duplicate cost-base/code association")
        keys.add((base, item))
        selected.append({"cost_base": base, "cost_code": item, "precedence": precedence})
    if not any(item["cost_code"] == code for item in selected):
        raise ValueError("Cost code is not included in structure")
    return {"structure": structure, "cost_code": code, "cost_bases": sorted(bases),
            "associations": sorted(selected, key=lambda item: (item["cost_base"], item["cost_code"]))}
