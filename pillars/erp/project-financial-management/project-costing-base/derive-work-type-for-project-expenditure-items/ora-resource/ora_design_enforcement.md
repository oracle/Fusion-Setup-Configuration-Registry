# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix task boundary | Use only PJC_DERIVE_WORK_TYPE at SITE / SITE; require existing configured value only for enable/disable |
| 2 | Validate business decision | For enable/disable only, require explicit intent mapped to Y/N; view needs no desired value |
| 3 | Protect unrelated configuration | Preserve profile definition, level metadata, audit fields, and all other profile values |
| 4 | Prepare exact preview | For a changed enable/disable request, bind approval to environment, current/proposed values and single Site-value effect |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | resolve_pjc_work_type_profile | Fixed profile/scope identity conflicts, identity is ambiguous, or required reads are incomplete | Stop on identity/read failures; view reports verified configured-value absence and capability flags without requiring a writable row | Yes, by correcting request or evidence |
| Immediately before delegated execution: Enable or disable with a changed current value | Error | resolve_pjc_work_type_profile | Exact preview approval is absent, stale, or mismatched | Obtain a new explicit approval immediately before delegated execution | Yes, by renewing approval |
| Every change | Error |  | Request proposes create, delete, null clearing, parent definition edits, level edits, or an automatic retry | Change only the existing Site ProfileOptionValue through the Core capability | Yes, by narrowing scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_pjc_work_type_profile | Every view, preview, or Site update | Exact definition, Site capability, and configured value | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.DESIGN_GATE | decision | 5 | design_enforcement | pass->PJCWT.VALIDATED;fail->PJCWT.ERROR | PJCWT.APPLY_DEFAULT | stop | Evaluate pre-preview scope, identity, value and business policy now; approval rules apply only immediately before delegated execution, never to preparing preview |
