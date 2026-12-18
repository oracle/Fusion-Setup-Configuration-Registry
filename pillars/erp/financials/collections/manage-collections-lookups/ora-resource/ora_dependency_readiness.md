# Collections Lookups dependency readiness

Run Book owns business input/orchestration and core.data-loader owns immutable package processing, preview, approvals and every Fusion mutation. These rules do not authorize a direct write. Source IDs resolve in ora_input_validation.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment and exact task | Verify selected actor and fresh same-task package contract |
| 2 | Parent/set | Complete CLOOK_REFS for exact allowed parent and reference set |
| 3 | Translation/DFF | Qualify only explicitly requested language or segment context |
| 4 | Execution | Active Run Book and Data Loader retain their separate approval workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CLOOK_BASELINE | Exact fresh task baseline | Yes | After CLOOK_INPUT passes | Satisfied | Validated routed task export |  | Preserve every unrequested row | Refresh if absent, stale or wrong target | Baseline keys and values |
| CLOOK_CONTEXT | Requested target evidence | Yes | After applicable CLOOK_REFS checks pass | Satisfied | Reviewed target-bound evidence |  | No missing material identity or privilege | Stop if applicable evidence review fails | Exact parent/set/code/language |
| CLOOK_MISSING | Related setup missing | Conditional | A required parent, set or language is unavailable | Blocked | Failed prerequisite review |  | No automatic related-setup creation | Route separately scoped setup; no fallback value | None |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLOOK_DEPENDENCIES | step | 3 | resolve_dependency | success->CLOOK_DEFAULTS;failure->CLOOK_ISSUES | CLOOK_REFS | stop | After applicable evidence review |
