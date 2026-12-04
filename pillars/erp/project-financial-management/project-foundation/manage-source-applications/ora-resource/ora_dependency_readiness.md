# Source Application Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fixed parent and maintenance access | Resolve existing extensible lookup and authorized reads |
| 2 | Complete current codes | Establish absence, exact no-op and protected baseline |
| 3 | Selected DFF metadata | Resolve supported deployed segments and contexts before any DFF-bearing phase |
| 4 | Native originals and captured input | Verify exact-task native package and original-source mapping for FSM only |
| 5 | Routed live task context | Active project Run Book and exact task identity before any live phase; obtain through owners |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SRCAPP.PARENT_DEP | Existing extensible parent | Yes | Every request | Verify | Selected Fusion target | resolve_source_application_parent | No alternate parent creation | Restore access; no role changes | Verified parent and controls |
| SRCAPP.STATE_DEP | Complete code collection | Yes | Every request | Verify | Selected Fusion target | inspect_source_application_codes | Protect every existing row | Complete all pages | Current code/meaning index and protected state |
| SRCAPP.PACKAGE_DEP | Exact-task native originals or captured source mapping | Yes | Only when FSM creates absent rows; native preparation and Loader Task Hook | Verify | Selected export workflow and retained Loader session | inspect_source_application_package | Prevent schema, scope or source substitution | Restore genuine originals and consistent state | Native schema and preserved parent |
| SRCAPP.DFF_DEP | Deployed DFF and context contract | Yes | DFF intent exists | Verify | Selected target metadata and context options | inspect_source_application_dff_metadata | Prevent unsupported values and context loss before creation | Resolve all metadata and required values | Validated DFF contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every required resolver and selected workflow prerequisite succeeds | Continue to design/preview only |
| Missing | Missing, failed, denied or contradictory evidence | Read-only resolution only; no implicit parent, role or Run Book creation |
| Unsupported | Standard-field lifecycle changes, DFF clears/deployment, unsupported DFF contracts or downstream work requested | Use a separately reviewed owning workflow |

Integration-owner agreement is enforced by the design rules. The invoking
project workflow owns active Run Book/task context on all routes; the REST phase
requires its own explicit approval, while the owning Loader checks
execution prerequisites. Do not manufacture task context or substitute a run ID.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DEPENDENCIES | step | 50 | resolve_dependency | ready->SRCAPP.DESIGN;missing->SRCAPP.ISSUES | SRCAPP.PACKAGE | stop | Evaluate required resolver outputs and selected workflow prerequisites without creating prerequisites |
