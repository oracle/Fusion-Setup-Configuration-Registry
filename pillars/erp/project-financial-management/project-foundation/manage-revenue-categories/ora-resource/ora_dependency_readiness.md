# Revenue Category Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected task context | Workflow owns project, target, identity and privileges |
| 2 | Existing parent and complete state | Resolve read-only lookups and preserve protected state |
| 3 | Genuine native sources | Verify task/release compatibility and original sources before preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| REVCAT_PARENT | Existing standard parent | Yes | Every request | Verify | Selected Fusion target | resolve_revenue_category_parent | Parent is maintained by product, not created here | Resolve exact existing extensible parent | Protected parent controls |
| REVCAT_STATE | Complete current values | Yes | Every request | Verify | Selected Fusion target | inspect_revenue_category_codes | Prevent conflict, seeded mutation and omitted-field overwrite | Resolve full state and creator/updater provenance | Current index and preservation baseline |
| REVCAT_NATIVE | Native sources | Conditional | Changes require FSM | Verify | Owning export workflow, persisted Loader preflight and immutable final artifact | inspect_revenue_category_package | Native schema and exact baseline cannot be fabricated | Require successful exact-task acquisition of each selected required source; baseline-schema mode requires no separate template | Native schema/source mapping |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verify | Existing prerequisite needs read-only evidence | Only selected read workflow; never create parent |
| Satisfied | All exact prerequisite checks pass | Continue task gates only |
| Blocked | Missing, denied, ambiguous, stale or incompatible evidence | No mutation or substitute route |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| REVCAT.DEPENDENCIES | step | 50 | resolve_dependency | satisfied->REVCAT.DESIGN;issues->REVCAT.ISSUES | REVCAT.PACKAGE | stop | Confirm selected prerequisites without provisioning another setup task |
