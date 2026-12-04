# Project Unit Set Assignment Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project unit organization | Verify one active currently effective classified project unit |
| 2 | Current assignments | Read both keyed reference groups; distinguish absence from failed reads |
| 3 | Project-unit default | Verify the option row when a missing assignment has no supplied code |
| 4 | Reference data sets | Verify every supplied or applied-default SetCode |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| unit | Manage Project Unit Organizations | Yes | Always | Verify | Fresh selected-target organization export | find_project_unit_identity | This task cannot create its owning unit | Correct/create the unit through its owning task, then re-read | UnitName, UnitCode, OrganizationId, active/effective state |
| assignments | Current project-unit assignments | Yes | Always | Verify | Current task-native export and assignment GET | find_project_unit_assignments | Existing values must be preserved and keyed absence confirmed | Reconcile duplicates or failed/inconsistent reads | Current groups, SetCodes, SetIds and existence |
| default | Manage Project Unit Options | Conditional | A required group is missing and its code is omitted | Verify | Current selected-unit option export | find_project_unit_default_set | Only the owning unit's default may initialize a missing row | Configure/verify the default under the owning task if absent | DefaultSetCode |
| sets | Manage Reference Data Sets | Conditional | A supplied or defaulted code is used | Verify | Current target set collection | resolve_project_unit_sets | A valid existing set is required | Correct the code or separately create the set through its owning task | Canonical SetCodes and membership |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable reference is uniquely verified | Continue within this task |
| Blocked | Missing/ambiguous unit, default or set; unavailable reads | Read/reconcile only; no prerequisite creation in this task |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PUSA.DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->PUSA.DEFAULTS;blocked->PUSA.ISSUES | PUSA.LOOKUPS | stop | Evaluate every applicable prerequisite without creating related setup |
