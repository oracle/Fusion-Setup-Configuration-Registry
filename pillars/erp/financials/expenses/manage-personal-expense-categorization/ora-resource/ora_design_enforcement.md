# Design enforcement

Prepare only changes to the intended type/code pair and Personal flag. Preserve other rows and system-managed metadata. Confirm the task identity from the package metadata. Use the existing Run Book and Data Loader for approval and execution. An existing classification changed to No requires live FSM qualification and fresh export reconciliation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_DESIGN | step | 5 | design_enforcement | success->PE_GATE | PE_DEFAULT | stop | Prepare only changes to the intended type/code pair and Personal flag |
