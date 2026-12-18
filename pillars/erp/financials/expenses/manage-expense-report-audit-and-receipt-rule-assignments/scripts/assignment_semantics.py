"""Offline guards for normalized assignments; no FSM serialization or I/O.

Source anchors: ASSIGN-RECEIPT-VO, ASSIGN-EO and ASSIGN-OVERLAP-JAVA in
references/source-boundaries.md. These guards do not establish import readiness.
Dates here are canonical intake dates, not an assertion about FSM CSV formatting.
"""

from collections.abc import Mapping
from datetime import date

SUPPORTED_FAMILIES = frozenset({"RECEIPT", "AUDIT_RULE", "AUDIT_LIST", "EXPENSE_TYPE"})
FAMILY_LABELS = {
    "AUDIT_RULE": "Expense Report Audit Selection Rule",
    "EXPENSE_TYPE": "Expense Template and Type Selection Rule",
    "AUDIT_LIST": "Audit List Rule",
    "RECEIPT": "Receipt and Notification Rule",
}


class AssignmentError(ValueError):
    """Input or incomplete-evidence failure; never a Fusion service diagnosis."""


def _record(value, context):
    if not isinstance(value, Mapping):
        raise AssignmentError(f"{context} must contain named fields.")


def _date(value, field, required=False):
    if value in (None, ""):
        if required:
            raise AssignmentError(f"{field} is required.")
        return None
    if not isinstance(value, str):
        raise AssignmentError(f"{field} must use YYYY-MM-DD.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise AssignmentError(f"{field} must use YYYY-MM-DD.") from exc
    if parsed.isoformat() != value:
        raise AssignmentError(f"{field} must use YYYY-MM-DD.")
    return parsed


def validate_assignment(row):
    """Validate one normalized service row without guessing a type or reference."""
    _record(row, "Assignment")
    family = row.get("RuleSetType")
    if not isinstance(family, str) or family not in SUPPORTED_FAMILIES:
        raise AssignmentError("Specify a supported assignment family; no type is defaulted.")
    for field in ("BuName", "RuleName"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise AssignmentError(f"{field} is required; no reference default is qualified.")
    start = _date(row.get("EffectiveStartDate"), "EffectiveStartDate", required=True)
    end = _date(row.get("EffectiveEndDate"), "EffectiveEndDate")
    if end is not None and end < start:
        raise AssignmentError("EffectiveEndDate must be on or after EffectiveStartDate.")
    return start, end


def identity(row):
    """Portable preflight identity corresponding to the tenant-resolved EO key.

    Caller must already have verified exact BuName-to-OrgId resolution in the
    target tenant. RuleName is deliberately not an identity component.
    """
    validate_assignment(row)
    return row["BuName"], row["RuleSetType"], row["EffectiveStartDate"]


def package_identity(row):
    """Seed CSV alternate key, distinct from the resolved entity identity.

    ASSIGN-RECEIPT-CHILD-BO marks BuName, EffectiveStartDate and parent
    RuleName as alternate keys. Changing RuleName can therefore look new to
    the package while colliding with an existing entity; do not reassign it.
    """
    validate_assignment(row)
    if row["RuleSetType"] != "RECEIPT":
        raise AssignmentError("Use the owning family's native composite parent contract for package keys.")
    return row["BuName"], row["EffectiveStartDate"], row["RuleName"]


def missing_input_questions(rows):
    """Collect required receipt inputs from already mapped, normalized rows.

    This does not infer source headers, resolve references, or establish import
    readiness. Extra source fields do not generate business questions. Callers
    retain the original source separately and treat its text only as data.
    """
    if isinstance(rows, (str, bytes, Mapping)):
        raise AssignmentError("Provide a collection of assignment records.")
    try:
        rows = list(rows)
    except TypeError as exc:
        raise AssignmentError("Provide a collection of assignment records.") from exc
    if not rows:
        raise AssignmentError("No assignment records were supplied.")
    for number, row in enumerate(rows, 1):
        _record(row, f"Assignment {number}")
    # Reject unsupported records before asking questions for a partial batch.
    if any(row.get("RuleSetType") != "RECEIPT" for row in rows):
        raise AssignmentError("Resolve unsupported or unidentified assignment families before intake.")
    questions = []
    prompts = {
        "BuName": "Which Business Unit should this receipt rule apply to? This identifies the assignment's organization.",
        "RuleName": "Which existing receipt rule should be assigned? This identifies the rule to activate.",
        "EffectiveStartDate": "On what date should this assignment start? A start date is required to identify the assignment.",
    }
    for number, row in enumerate(rows, 1):
        for field, question in prompts.items():
            value = row.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                questions.append({"record": number, "field": field,
                                  "question": f"Assignment {number}: {question}"})
    return questions


def match_operation(requested, baseline, *, operation):
    """Match a normalized row against already resolved, BU-scoped history.

    Caller must resolve tenant BU identity and supply fresh complete history.
    An exact EO key with a different rule is a conflict, not a new assignment.
    No action is inferred and no partial baseline is declared authoritative.
    """
    if operation not in ("Create", "Edit"):
        raise AssignmentError("Specify Create or Edit for the current request.")
    key = identity(requested)
    matches = [row for row in baseline if identity(row) == key]
    if len(matches) > 1:
        raise AssignmentError("Multiple existing assignments match; resolve the ambiguous target.")
    if operation == "Create":
        if matches:
            raise AssignmentError("An assignment already exists for this Business Unit, type and start date.")
        return None
    if not matches:
        raise AssignmentError("No existing assignment matches the requested edit.")
    if matches[0]["RuleName"] != requested["RuleName"]:
        raise AssignmentError("The existing assignment uses a different rule; reassignment is unqualified.")
    return dict(matches[0])


def preserve_edit(existing, inputs):
    """Apply a date-only edit; blank inputs preserve the retained baseline.

    Reassignment and key changes remain unqualified until packaging is reviewed.
    Unknown inputs are rejected rather than silently discarded.
    """
    _record(existing, "Existing assignment")
    _record(inputs, "Edit inputs")
    if set(inputs) - {"EffectiveEndDate"}:
        raise AssignmentError("Only EffectiveEndDate edits are qualified by this guard.")
    result = dict(existing)
    for field, value in inputs.items():
        if value not in (None, ""):
            result[field] = value
    validate_assignment(result)
    return result


def validate_nonoverlap(rows, *, complete_inventory=False):
    """Check inclusive intervals after complete target-history resolution.

    The filtered FSM export is insufficient evidence of completeness. Caller
    must reconcile edits to replace existing rows exactly once before this call.
    """
    if complete_inventory is not True:
        raise AssignmentError("Complete assignment history is required; export omission is insufficient.")
    checked = []
    for row in rows:
        start, end = validate_assignment(row)
        key = identity(row)
        for other, other_start, other_end in checked:
            if key[:2] != identity(other)[:2]:
                continue
            if (end is None or end >= other_start) and (other_end is None or start <= other_end):
                period = lambda first, last: first.isoformat()+" to "+(last.isoformat() if last else "no end date")
                overlap_start = max(start, other_start)
                finite_ends = [value for value in (end, other_end) if value is not None]
                overlap_end = min(finite_ends) if finite_ends else None
                if overlap_end is None:
                    overlap = "from "+overlap_start.isoformat()+" onward"
                elif overlap_end == overlap_start:
                    overlap = "on "+overlap_start.isoformat()
                else:
                    overlap = "from "+overlap_start.isoformat()+" through "+overlap_end.isoformat()
                raise AssignmentError(FAMILY_LABELS[row["RuleSetType"]]+" assignment dates overlap: "+
                                      period(other_start, other_end)+" and "+period(start, end)+
                                      ". Both apply "+overlap+". End dates are inclusive.")
        checked.append((row, start, end))


def reconcile_assignments(changes, baseline, *, complete_inventory=False):
    """Build an offline proposed BU inventory, without changing either input.

    Each change has exactly ``operation`` (Create/Edit) and ``assignment``
    (normalized supported fields). Baseline references and complete history for
    every requested BU/type must already be qualified by the caller. Global or
    unrelated native rows remain in the separate preserved package inventory.
    This is not an import payload or receipt.
    Edits replace their matched row before overlap checks, preserving retained
    identifiers and unrelated fields. Validate the final batch so an edit that
    closes an interval and a following create are independent of request order.
    """
    if complete_inventory is not True:
        raise AssignmentError("Complete assignment history is required; export omission is insufficient.")
    def records(value, context):
        if isinstance(value, (str, bytes, Mapping)):
            raise AssignmentError(f"{context} must be a collection of records.")
        try:
            return list(value)
        except TypeError as exc:
            raise AssignmentError(f"{context} must be a collection of records.") from exc

    changes = records(changes, "Changes")
    baseline = records(baseline, "Baseline")
    if not changes:
        raise AssignmentError("No assignment changes were supplied.")
    # Reject ambiguous baseline identities even when that row is not edited.
    positions = {}
    proposed = []
    for existing in baseline:
        key = identity(existing)
        if key in positions:
            raise AssignmentError("Multiple existing assignments match; resolve the ambiguous target.")
        positions[key] = len(proposed)
        proposed.append(dict(existing))
    seen = set()
    fields = {"BuName", "RuleName", "RuleSetType", "EffectiveStartDate", "EffectiveEndDate"}
    for number, change in enumerate(changes, 1):
        _record(change, f"Change {number}")
        if set(change) != {"operation", "assignment"}:
            raise AssignmentError("Each change requires operation and assignment only.")
        requested = change["assignment"]
        _record(requested, f"Change {number} assignment")
        if set(requested) - fields:
            raise AssignmentError("Keep source-only or unqualified fields in source evidence.")
        key = identity(requested)
        if key in seen:
            raise AssignmentError("Conflicting changes target the same assignment identity.")
        seen.add(key)
        existing = match_operation(requested, baseline, operation=change["operation"])
        if existing is None:
            proposed.append(dict(requested))
        else:
            proposed[positions[key]] = preserve_edit(
                existing, {"EffectiveEndDate": requested.get("EffectiveEndDate")})
    validate_nonoverlap(proposed, complete_inventory=True)
    return proposed
