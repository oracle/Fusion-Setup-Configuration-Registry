# Project Priority Values Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Active Manage Project Priority Values task context | Bind the project, environment, active Run Book and task PJF_MANAGE_PROJECT_PRIORITY_VALUES under Project Foundation |
| 2 | Standard Lookup parent | Establish identity, configuration level and protected controls |
| 3 | Current codes | Read the applicable code collection completely for code operations |
| 4 | DFF deployment | Resolve deployed requirements and applicable contexts before presenting a new code or explicit DFF change |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFPR.DEP_PARENT | Parent evidence | Yes | All operations | Verify at runtime | Fusion Standard Lookups | resolve_project_priority_lookup | Fix the exact resource in scope | Select the Manage Project Priority Values task and verify access | Target and parent baseline |
| PJFPR.DEP_CODES | Current codes | Yes | Code operations | Verify at runtime | Fusion Standard Lookup codes | read_project_priority_codes | Establish absence, identity, uniqueness and preserved state | Complete all applicable reads | Complete collection and applicable item evidence |
| PJFPR.DEP_DFF | Deployed DFF contract | Yes | Any absent code or explicit DFF intent | Verify at runtime | Fusion describe and enabled context list | read_project_priority_dff_metadata | Resolve actual writable fields | Resolve the exact deployed field and context | Schema, segment name and context |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Applicable evidence and selected workflow checks passed | Preview only. Live writes require exact approval |
| Blocked | Missing, stale, ambiguous or inaccessible prerequisite | Reconcile through allowed reads |

Explicit native maintenance uses the owning task's genuine original export,
complete before-state and supported schema. Its native contract defines the
source, identity and integrity checks. It does not select the standard DFF
metadata branch and it never serves as a retry after a failed REST operation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.NATIVE_INPUT | step | 26 | resolve_dependency | ready->PJFPR.NATIVE_CHECK;missing->PJFPR.BLOCKED | PJFPR.ROUTE | stop | Verify the explicit native contract, active task context, genuine original exports and complete baseline |
| PJFPR.DEPENDENCIES | step | 50 | resolve_dependency | ready->PJFPR.DESIGN;missing->PJFPR.BLOCKED | PJFPR.DFF | stop | Check that applicable resolver results and the active Run Book workflow are established |
