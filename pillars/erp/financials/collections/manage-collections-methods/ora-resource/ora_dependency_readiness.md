# Collections Methods dependency readiness

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment and exact task | Use authorized identity and fresh exact-task template/baseline. |
| 2 | Reference-data set | Choose explicit existing set; do not infer BU or COMMON. |
| 3 | Changed references | Review applicable target receipts; preserve unchanged references. |
| 4 | Treatment route | Check intended method and strategy-only defaults; do not create an engine by adding a code. |
| 5 | Execution ownership | Active project Run Book and Data Loader must pass their own checks. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CMETH_BASELINE | Current exact-task export | Yes | Every request | Satisfied | Routed shared export output validated by CMETH_INPUT |  | Baseline is prerequisite; this status applies only after CMETH_INPUT passed | Refresh export; do not execute on missing/stale evidence | Preserved rows and exact composite keys |
| CMETH_REFS_CHECKED | Changed reference evidence | Conditional | Method, strategy or collector is changed or created | Satisfied | Target evidence reviewed by CMETH_REFS |  | Applicable receipts have already passed or this dependency is inapplicable | If review fails, stop that design and request bounded evidence | Requested stored value only |
| CMETH_NO_AUTO_CREATE | Missing related setup | Conditional | Required set/strategy/collector absent | Blocked | Missing prerequisite identified by prior checks |  | No related-setup creation is authorized by this task | Route a separately scoped prerequisite task; do not invent data | None |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable prior evidence checks succeeded | No new external call from this node |
| Blocked | Missing/ambiguous prerequisite or unresolved request | No automatic create; return exact missing decision |
| Not Applicable | Reference remains unchanged in fresh target baseline | No new resolution |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_DEPENDENCIES | step | 3 | resolve_dependency | success->CMETH_DEFAULTS;failure->CMETH_ISSUES | CMETH_REFS | stop | Every request after applicable reference evidence review |
