# Journal Reversal Criteria Sets Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project, exact task and source schema | Confirm selected context and compatible native task package |
| 2 | Current definition/category/code evidence | Execute the applicable named lookup contracts |
| 3 | Complete desired state | Preserve baseline values, apply only permitted defaults and validate final dependent values |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| JRC_PARENT | Exact criteria-set state | Yes | Create collision check, update or comparison | Verify | Fresh target native task export supplied by the shared export workflow | resolve_criteria_set | Parent global name is alternate identity; update requires complete state | Select intended exact name; acquire a fresh complete baseline | Parent present/absent identity and all children |
| JRC_CATEGORY | Existing journal category | Yes | Each requested child and required initialization/comparison | Lookup | Current target BOSS | resolve_journal_category_key | Native key differs from display/internal identity | Supply exact key or displayed category, and explicitly disambiguate | Native key, internal name and display |
| JRC_METHOD | Reversal method | Conditional | Supplied/defaulted method | Lookup | Current target ERP BOSS lookup type | resolve_reversal_method | Require native eligible method | Choose approved method meaning/code | Method code |
| JRC_PERIOD | Reversal period | Conditional | Supplied/defaulted period | Lookup | Current target ERP BOSS lookup type | resolve_reversal_period | Period drives date behavior | Choose period for the requested category | Period code |
| JRC_DATE | Reversal date rule | Conditional | Nonblank date rule | Lookup | Current target ERP BOSS lookup type | resolve_reversal_date | Visible date choices do not prove pair validity | Choose a period-compatible date or retain its native state | Date code |
| JRC_AUTO | Automatic reversal option | Conditional | Supplied/defaulted option | Lookup | Current target ERP BOSS lookup type | resolve_automatic_reversal | Single choice controls two stored flags | Choose None, Reverse Automatically, or Reverse and Post Automatically | UI option code |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Complete exact evidence and coherent dependent values | No implicit create; continue task validation |
| Lookup | Explicit required reference awaits its authoritative resolver | Declared read-only lookup only |
| Blocked | Missing, conflicting, ambiguous, stale or incomplete evidence | Stop dependent preview/mutation |
| Separate task | Ledger assignment or impact assessment explicitly requested | Route to Specify Ledger Options; do not require a ledger to define a reusable set |

Average-balance ledger context affects NEXT_DAY/SAME_DAY and date interpretation at assignment/use. A set may be shared: do not invent a ledger requirement for standalone definition creation. No journal-category or ledger dependency is created implicitly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JRC.DEPENDENCIES | decision | 30 | resolve_dependency | valid->JRC.DEFAULTS;invalid->JRC.RETURN_ISSUES | JRC.LOOKUPS | stop | Apply the documented dependency rows whose conditions hold; confirm lookup evidence completeness |
