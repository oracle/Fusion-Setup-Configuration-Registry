# Award Purpose Codes Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Active Grants task context | Bind the project, environment, active Run Book and task ORA_GMS_MANAGE_AWARD_PURPOSE_CODES under Grants Management Foundation |
| 2 | Standard Lookup parent | Establish identity, configuration level and protected controls |
| 3 | Current codes | Read the applicable code collection completely for code operations |
| 4 | DFF deployment | Resolve deployed requirements and applicable contexts before presenting a new code or explicit DFF change |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| GMS.AWARD_PURPOSE_CODES.DEP_PARENT | Parent evidence | Yes | All operations | Verify at runtime | Fusion Standard Lookups | resolve_award_purpose_code_lookup | Fix the exact resource in scope | Select the Grants task and verify access | Target and parent baseline |
| GMS.AWARD_PURPOSE_CODES.DEP_CODES | Current codes | Yes | Code operations | Verify at runtime | Fusion Standard Lookup codes | read_award_purpose_code_codes | Establish absence, identity, uniqueness and preserved state | Complete all applicable reads | Complete collection and applicable item evidence |
| GMS.AWARD_PURPOSE_CODES.DEP_DFF | Deployed DFF contract | Yes | Any absent code or explicit DFF intent | Verify at runtime | Fusion describe and enabled context list | read_award_purpose_code_dff_metadata | Resolve actual writable fields | Resolve the exact deployed field and context | Schema, segment name and context |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Applicable evidence and selected workflow checks passed | Preview only. Live writes require exact approval |
| Blocked | Missing, stale, ambiguous or inaccessible prerequisite | Reconcile through allowed reads |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.AWARD_PURPOSE_CODES.DEPENDENCIES | step | 50 | resolve_dependency | ready->GMS.AWARD_PURPOSE_CODES.DESIGN;missing->GMS.AWARD_PURPOSE_CODES.BLOCKED | GMS.AWARD_PURPOSE_CODES.DFF | stop | Check that applicable resolver results and the active Grants workflow are established |
