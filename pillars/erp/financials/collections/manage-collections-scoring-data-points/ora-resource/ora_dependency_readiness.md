# Scoring Data Points dependencies

Sources resolve in ora_input_validation.md. This exact task transports IEX scoring components and translations. E25 CreditCollectionsDataPointEO maps the distinct AR_CMGT_DATA_POINTS_VL shared object, absent from this package. Related metadata is not a requirement to create a shared definition or mutate another task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing exact target and authoritative transport | Verify one primary match and complete linked preservation baseline before preparing any update |
| 2 | Consumer relationships | Preserve existing formula references; establish approved formula/input/result only for later business-consumption qualification |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|
| SDP_EXISTING | Existing scoring data point | Yes | Every update | Lookup | Fresh same-task target evidence through the named resolver | find_existing_scoring_data_point | No missing-target insert fallback is supported | Resolve identity without guessing; otherwise stop | Existing identity and preservation baseline |
| SDP_CONSUMER | Approved consuming formula and controlled business input | Conditional | Business-result qualification | Verify | Developer-approved controlled consumer evidence |  | Saved metadata alone does not prove the formula received expected input | Keep qualification NOT RUN until consumer/input/result can be verified; do not change formulas or run jobs implicitly | Expected and observed consumer input/result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Existing reference required | Exact primary target missing, ambiguous or stale | Lookup only through an established read contract; never create |
| Related metadata | AR_CMGT source and UI lookup metadata | Read evidence only; no prerequisite mutation inferred |
| Qualification pending | Consumer/input/result or release-matched live behavior absent | Stop affected qualification; no unrelated-task changes |

No additional required FSM task has been established for this narrow update scope. Do not invent task dependencies from module names. Sources: SDP-SCOPE, SDP-CODE, SDP-TRANSPORT, SDP-EDM.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_DEPENDENCIES | step | 3 | resolve_dependency | success->SDP_DEFAULTS;failure->SDP_ISSUES | SDP_TARGET | stop | Every update; SDP-SCOPE, SDP-CODE |
