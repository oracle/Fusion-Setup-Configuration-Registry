# Corporate card submission policy design enforcement

| Applies When | Severity | Required Lookup | What Blocks Preview | Fix Allowed? | User Guidance |
| --- | --- | --- | --- | --- | --- |
| Before packaging | Error | Active business units and age-limit enforcement | Missing or stale references, duplicate policy keys, invalid days or a changed target | Yes | Refresh references and correct workbook rows |
| Existing override and inherit selected | Error | Active business units and age-limit enforcement | Inheritance requires removing the existing override | UI | Remove the override in the Fusion setup UI through the appropriate change workflow |
| Candidate generation | Error | Both collections | Unexpected FSM task, columns, member, setting code or audit input | Yes | Regenerate through the task workflow |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_DESIGN | step | 5 | design_enforcement | success->CCSP_GATE | CCSP_DEFAULT | stop | Enforce policy lifecycle, package identity and candidate scope |
