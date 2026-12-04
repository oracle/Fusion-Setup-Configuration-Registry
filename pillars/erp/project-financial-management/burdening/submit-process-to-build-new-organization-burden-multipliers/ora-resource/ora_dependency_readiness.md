# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and target | Select the active project and configured target. |
| 2 | Organization identity | Resolve the exact active expenditure organization through the declared lookup. A profile, baseline or assertion matrix is not a submission prerequisite. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| BNM_CONTEXT | Selected project and target | Yes | Every invocation | Verify | Selected workflow context | verify_process_context | Bind this task to one approved target before lookup or tracking | Select the existing project and target; organization lookup runs at BNM.REFERENCES | VerifiedTask, VerifiedTarget |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.DEPENDENCIES | step | 3 | resolve_dependency | passed->BNM.REFERENCES;failure->BNM.ISSUES | BNM.DEFAULTS | stop | Resolve project and target; proceed to BNM.REFERENCES for the submit-specific identity lookup |
