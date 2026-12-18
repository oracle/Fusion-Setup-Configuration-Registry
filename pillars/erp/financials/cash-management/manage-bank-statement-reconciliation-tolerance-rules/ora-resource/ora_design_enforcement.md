# Tolerance Rule Design Enforcement

<!-- fscr-create-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag, CE_RECONCILIATION_TOLERANCE::ToleranceRuleName -->
<!-- fscr-update-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag -->

<!-- fscr-supported-operations: create, update -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Effective row | Combine explicit update fields with the exact matched baseline, or apply only confirmed create defaults |
| 2 | Tolerance dimensions | Require an enabled dimension and valid explicit paired bounds |
| 3 | Preservation | Compare every requested and unrequested field before immutable preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every effective row | Error | | AmountEnabledFlag, PercentEnabledFlag and DateEnabledFlag are all N | Select the intended dimension and supply its complete bounds | Only with explicit business input |
| An enabled dimension | Error | | A supplied bound is negative, neither side is positive, both are zero, or numeric intent is unresolved | Ask for missing side; do not infer zero, absolute values or a percentage cap | No silent repair |
| Update | Error | | A service-owned field or portable identity change is requested | Preserve service ownership and exact original name | No |
| Any candidate | Error | | Requested values differ from normalized intent, unrequested values drift, or unrelated rows change | Rebuild from a fresh exact baseline | No automatic retry |
| Disabled dimension | Error | | The implementation clears or changes a paired field without explicit requested intent | Preserve it; UI-only clearing is not proof of FSM behavior | No silent clearing |
| All business rows | Error | | One invalid row or conflicting identity exists in a bulk or mixed request | Clarify before any candidate is created | No partial submission |

Sources: SRC-CE-EO Rule_0 through Rule_3, SRC-CE-UI-TOGGLES and the approved preservation contract. One-sided/null acceptance remains unqualified; preserve supplied values and use bounded clarification or the active governed application-validation path rather than labeling an unevidenced value invalid. This uncertainty does not waive hard identity, key, service-owned, package, approval or known-invalid checks.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.DESIGN | decision | 50 | design_enforcement | valid->CETOL.HANDOFF;blocked->RETURN_ISSUES | CETOL.DEFAULTS | stop | Validate complete source-backed business design and preservation |
