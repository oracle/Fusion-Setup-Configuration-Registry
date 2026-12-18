# Corporate card submission policy dependencies

| Dependency ID | Related Setup | Mandatory | Applies When | User Guidance |
| --- | --- | --- | --- | --- |
| CCSP_EXPORT_PAIR | Exact-task FSM template and current-data exports | Yes | Candidate preparation | Capture matching exports for the current target and release |
| CCSP_TARGET | Selected Fusion environment and active project | Yes | Workbook generation and candidate preparation | Resolve environment and project before making a read or writing artifacts |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_DEP | step | 2 | resolve_dependency | success->CCSP_LOOKUP | CCSP_INPUT | stop | Require matching target, project and exact-task exports |
