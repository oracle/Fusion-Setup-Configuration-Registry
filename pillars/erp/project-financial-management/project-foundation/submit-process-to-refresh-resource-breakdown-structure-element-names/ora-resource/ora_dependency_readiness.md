# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and target | Select the active project and exact configured target. Fusion enforces access during execution; advance privilege evidence or role confirmation is not required. No saved rename or fixture is required. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RBN_CONTEXT | Project and target | Yes | Always | Verify | Active project and configured target | verify_process_context | Bind the request and receipt to one environment | Select the active project and target | VerifiedTask, VerifiedTarget |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.DEPENDENCIES | step | 3 | resolve_dependency | passed->RBN.REFERENCES;failure->RBN.ISSUES | RBN.DEFAULTS | stop | Resolve the selected project and target; no rename or fixture prerequisite |
