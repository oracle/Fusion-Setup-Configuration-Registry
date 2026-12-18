# Source Application Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fixed parent and maintenance access | Resolve existing extensible lookup and authorized reads |
| 2 | Complete current codes for a code request | Establish absence, exact no-op and protected baseline |
| 3 | Selected DFF metadata | Resolve deployed requirements and applicable contexts before any new code or explicit DFF change |
| 4 | Routed live task context | Active project Run Book and exact task identity before any live phase; obtain through owners |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SRCAPP.PARENT_DEP | Existing extensible parent | Yes | Every request | Verify | Selected Fusion target | resolve_source_application_parent | No alternate parent creation | Restore access; no role changes | Verified parent and controls |
| SRCAPP.STATE_DEP | Complete code collection | Yes | Code requests | Verify | Selected Fusion target | inspect_source_application_codes | Protect every existing row | Complete all pages | Current code/meaning index and protected state |
| SRCAPP.DFF_DEP | Deployed DFF and context contract | Yes | Any absent code or explicit DFF intent | Verify | Selected target metadata and context options | inspect_source_application_dff_metadata | Prevent unsupported values and context loss before creation | Resolve all metadata and required values | Validated DFF contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every required resolver and selected workflow prerequisite succeeds | Continue to design/preview only |
| Missing | Missing, failed, denied or contradictory evidence | Read-only resolution only; no implicit parent, role or Run Book creation |
| Unsupported | Code renames or deletion, fields outside the approved code or lookup type contract, DFF clears or deployment, and downstream setup | Return the specific unsupported operation |

Integration-owner agreement is enforced by the design rules. The invoking
project workflow owns active Run Book/task context on all routes. For REST
creates with DFF, the exact staged approval covers the base creates and DFF
values. Verify every saved base before the staged DFF PATCHes. For an existing
code, verify the target and use the explicit code or DFF update route. Use the
active task context supplied by the project workflow.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DEPENDENCIES | step | 50 | resolve_dependency | ready->SRCAPP.DESIGN;missing->SRCAPP.ISSUES | SRCAPP.DFF_META | stop | Evaluate required resolver outputs and selected workflow prerequisites without creating prerequisites |
