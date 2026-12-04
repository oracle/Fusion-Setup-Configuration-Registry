# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix task boundary | Use only PJC_ZERO_QTY_NONBILL at SITE / SITE |
| 2 | Normalize decision | For enable/disable only, require explicit intent mapped to Y/N; view needs no desired value |
| 3 | Select operation | For changed enable/disable only, update an existing Site row or separately approve create-repair for verified absence |
| 4 | Preserve unrelated state | Do not change definition fields, level flags, audit fields, or any other profile value |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | resolve_zero_quantity_nonbill_profile | Fixed profile/scope identity conflicts, identity is ambiguous, or required reads are incomplete | Stop on identity/read failures; view reports verified configured-value absence and capability flags without requiring a writable row | Yes, by correcting request or evidence |
| Immediately before delegated execution: Changed existing Site value | Error | resolve_zero_quantity_nonbill_profile | Exact update approval is absent, stale, or mismatched | Obtain new explicit approval immediately before delegated update | Yes, by renewing approval |
| Immediately before delegated execution: Enable/disable with verified missing Site row | Error | resolve_zero_quantity_nonbill_profile | Create-repair approval does not explicitly disclose absent row, SITE key, and Y/N value | Prepare a distinct create preview and obtain separate approval | Yes, by approving the repair |
| Every change | Error |  | Request proposes delete, end-date, null clearing, definition edits, level edits, or automatic retry | Use N to disable and limit the action to the allowed configured value | Yes, by narrowing scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_zero_quantity_nonbill_profile | Every view, preview, update, or create-repair | Exact definition, Site capability, current value or absence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.DESIGN_GATE | decision | 5 | design_enforcement | pass->PJCZQ.VALIDATED;fail->PJCZQ.ERROR | PJCZQ.APPLY_DEFAULT | stop | Evaluate pre-preview scope, identity, value and business policy now; approval rules apply only immediately before delegated execution, never to preparing preview |
