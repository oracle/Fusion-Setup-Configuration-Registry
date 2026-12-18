"""Source-backed CE tolerance rules; offline validation, never Fusion transport.

Sources: BankStmtReconToleranceRuleEO Rule_0..3, UI flag bindings and
ViewToleranceRuleBean editability. Unknown one-sided/null behavior requires
clarification; this helper does not assert that Fusion rejects it.
"""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

ENTITY = "CE_RECONCILIATION_TOLERANCE"
PAIRS = (
    ("AmountEnabledFlag", "AmountAbove", "AmountBelow"),
    ("PercentEnabledFlag", "PercentAbove", "PercentBelow"),
    ("DateEnabledFlag", "DaysAfter", "DaysBefore"),
)


def validate_effective_rows(blueprint, baseline, error_type):
    """Validate the entire request before any candidate bytes are written."""
    indexed = {row["ToleranceRuleName"]: row for row in baseline.rows[ENTITY]}
    for operation in blueprint["operations"]:
        name = operation["targetKey"]["ToleranceRuleName"]
        before = indexed.get(name, {}) if operation["action"] == "update" else {}
        row = {**before, **operation["targetKey"], **operation["values"]}
        enabled = [pair for pair in PAIRS if row.get(pair[0]) == "Y"]
        if not enabled:
            raise error_type(f"{name}: select at least one enabled tolerance dimension (EO Rule_3).")
        for flag, above, below in enabled:
            values = [row.get(field, "") for field in (above, below)]
            if any(value is None or str(value).strip() == "" for value in values):
                raise error_type(
                    f"{name}: clarify explicit {above} and {below}; one-sided/null behavior "
                    "requires separate governed application validation, not an inferred zero."
                )
            try:
                numbers = [Decimal(str(value)) for value in values]
            except InvalidOperation as exc:
                raise error_type(f"{name}: {above}/{below} must be numeric.") from exc
            if any(not number.is_finite() or number < 0 for number in numbers):
                raise error_type(f"{name}: {above}/{below} must be finite and nonnegative.")
            if not any(number > 0 for number in numbers):
                raise error_type(f"{name}: enabled {flag} requires a positive bound (EO Rules_0..2).")
        if before and row.get("ActiveFlag") != before.get("ActiveFlag"):
            _assignment_receipt(blueprint, baseline, name, error_type)


def _assignment_receipt(blueprint, baseline, name, error_type):
    """Require an observation bound to the same snapshot; no fabricated resolver."""
    for receipt in blueprint.get("prerequisites", []):
        if not isinstance(receipt, dict) or receipt.get("resolver") != "CETOL.ASSIGNMENT":
            continue
        if (receipt.get("status") != "satisfied"
                or receipt.get("ToleranceRuleName") != name
                or receipt.get("environment") != baseline.metadata["ProcessEnv"]
                or receipt.get("baselineSha256") != baseline.archive_sha256
                or receipt.get("bankAccountAssignments") != 0
                or receipt.get("ruleSetAssignments") != 0
                or not receipt.get("evidence")):
            continue
        try:
            observed = datetime.fromisoformat(receipt["observedAt"].replace("Z", "+00:00"))
            if observed.tzinfo is None or observed > datetime.now(timezone.utc):
                continue
        except (KeyError, ValueError, TypeError):
            continue
        # Snapshot binding makes a newly exported baseline require new proof.
        return
    raise error_type(
        f"{name}: ActiveFlag change requires fresh exact-rule UI/report evidence of "
        "zero bank-account and rule-set assignments, bound to this environment and baseline SHA."
    )
