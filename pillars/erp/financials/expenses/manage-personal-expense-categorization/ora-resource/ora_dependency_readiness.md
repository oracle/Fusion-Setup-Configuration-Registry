# Dependency readiness

Use the selected Fusion environment and the project’s matching FSM current-data export and template. Require setup-read privileges and successful collection of all three standard lookup lists.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_DEP | step | 2 | resolve_dependency | success->PE_LOOKUP | PE_INPUT | stop | Use the selected Fusion environment and the project’s matching FSM current-data export and template |
