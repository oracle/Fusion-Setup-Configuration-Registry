# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix task boundary | Use only PJC_DERIVE_BILL_WORK_TYPE at SITE / SITE |
| 2 | Validate prerequisite | Require PJC_DERIVE_WORK_TYPE=Y for an enable request |
| 3 | Protect configuration | Preserve definition, level metadata, audit fields, and unrelated values |
| 4 | Prepare exact preview | For a changed enable/disable request, bind approval to environment, both profile states, desired value and one Site update |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | resolve_work_type_billability_profiles | Fixed profile/scope identity conflicts, identity is ambiguous, or required reads are incomplete | Stop on identity/read failures; view reports verified configured-value absence and capability flags without requiring a writable row | Yes, by correcting request or evidence |
| Enable request | Error | resolve_work_type_billability_profiles | PJC_DERIVE_WORK_TYPE is not Y | Hold; obtain a separately approved prerequisite change if desired | Yes, through separate task |
| Immediately before delegated execution: Changed request | Error | resolve_work_type_billability_profiles | Exact approval is absent, stale, or mismatched | Obtain new approval immediately before execution | Yes, by renewing approval |
| Every mutation | Error |  | Request clears/deletes Site, changes definition/level metadata, or retries automatically | Limit operation to existing Site ProfileOptionValue | Yes, by narrowing scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_work_type_billability_profiles | Every operation | Both profile identities, Site capability, and current values | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.DESIGN_GATE | decision | 5 | design_enforcement | pass->PJCBILL.VALIDATED;fail->PJCBILL.ERROR | PJCBILL.APPLY_DEFAULT | stop | Evaluate pre-preview scope, identity, value and business policy now; approval rules apply only immediately before delegated execution, never to preparing preview |
