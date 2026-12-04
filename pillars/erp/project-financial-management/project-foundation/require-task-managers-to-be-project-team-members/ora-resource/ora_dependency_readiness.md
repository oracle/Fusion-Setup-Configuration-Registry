# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fixed profile | Resolve the exact active profile |
| 2 | Site capabilities | Resolve actual level rows and preserve scope |
| 3 | Existing configured Site value | Resolve collection cardinality and agreeing exact item |
| 4 | Writable capability | For set, verify advertised Site PATCH and value mutability |
| 5 | Request readiness | Evaluate the resolver evidence before applying defaults or preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFTM.PROFILE | Fixed active profile | Yes | Every request | Lookup | Target profile definition | resolve_task_manager_profile | Prevent wrong-profile work | Resolve the registered target's delivered profile; do not recreate it | Profile identity and active definition |
| PJFTM.LEVELS | Site capability | Yes | Every request; Site enabled/updatable required for set | Verify | Target profile levels | resolve_task_manager_profile_levels | Preserve the task's Site-only boundary | Stop set if Site is disabled or not updatable | Site capability and level baseline |
| PJFTM.SITE | One existing Site row | Yes | Every request | Verify | Target configured Site collection | resolve_task_manager_site_collection | Avoid duplicate creation and false absence | Resolve missing/ambiguous current state outside this task | Cardinality and current code |
| PJFTM.ITEM | Exact agreeing Site item | Yes | Every request | Verify | Target configured Site item | resolve_task_manager_site_value | Establish exact baseline and readback key | Resolve inconsistent or unreadable item state | Current Y/N and exact identity |
| PJFTM.PATCH | Advertised Site PATCH | Conditional | Set request | Verify | Target service metadata | resolve_task_manager_profile_capabilities | GET alone cannot establish mutability | Resolve unavailable operation/field support before preview | PATCH and field capability |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Required reads succeeded and set capabilities are satisfied where applicable | Declared GET lookups only |
| Missing | Required identity, row or selected target is absent | Stop; no automatic prerequisite creation |
| Failed | A read, pagination or authorization check failed | Reconcile the read; do not treat failure as absence |
| Unsupported | Target scope contradicts the fixed Site task contract | Stop; do not enable alternate levels |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.CHECK_DEPENDENCIES | step | 7 | resolve_dependency | ready->PJFTM.APPLY_DEFAULTS;blocked->PJFTM.HANDLE_ERROR | PJFTM.READ_CAPABILITIES | stop | Evaluate completed read evidence without repeating lookup mechanics |
