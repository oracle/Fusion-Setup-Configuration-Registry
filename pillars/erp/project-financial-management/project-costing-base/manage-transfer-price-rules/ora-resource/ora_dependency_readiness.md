# Transfer Price Rule Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and task schema | Bind current task metadata, native template and current-rule baseline to the same environment |
| 2 | Calculation codes | Resolve the current supported Type, Basis and method codes |
| 3 | Conditional schedule | Verify only the schedule required by the selected method; Basis Only needs neither |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TPR.BASELINE | Current rules and task template | Yes | Every proposal | Verify | Current task exports | inspect_transfer_price_rule_baseline | Prevent unintended existing-record mutation | Obtain complete current target evidence before preview | Absence/no-op/conflict and baseline |
| TPR.CODES | Supported current calculation choices | Yes | Every new rule | Verify | Current target lookup codes | resolve_transfer_price_rule_codes | Serialize supported enabled choices | Supply explicit Type and Basis; resolve method/default | Type, basis and method codes |
| TPR.BURDEN | Existing standard burden schedule | Conditional | CalcMethodCode B | Verify | Current standard schedule dataset | resolve_transfer_price_burden_schedule | Method requires one active standard schedule | Supply exact eligible existing name; no prerequisite creation or compilation | IndSchName and active/global-scope evidence |
| TPR.RATE | Existing typed rate schedule | Conditional | CalcMethodCode R | Verify | Current rate schedule collection | resolve_transfer_price_rate_schedule | Rate type must agree with Labor/Nonlabor | Supply exact compatible existing name | RateScheduleName and type evidence |
| TPR.BASIS_ONLY | No schedule reference | No | CalcMethodCode A | Satisfied | Validated empty schedule fields | | Basis Only needs no schedule | Leave both schedule names empty | Empty RateScheduleName and IndSchName |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required reference is uniquely verified or method requires none | Declared read-only lookup only; no prerequisite create |
| Missing | Required identifier or reference dataset is absent | Obtain the missing input/export scope; no import |
| Blocked | Ambiguous, incompatible, inactive, incomplete or failed evidence | Stop; do not repair a prerequisite inside this task |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFTPR.DESIGN;issues->PJFTPR.ERROR | PJFTPR.REFERENCES | stop | New names with resolved current references |
