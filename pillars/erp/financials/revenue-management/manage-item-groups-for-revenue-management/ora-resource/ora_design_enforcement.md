# Item Groups Design enforcement

## Design Rules

| Condition | Required Action |
| --- | --- |
| Before handoff | Verify environment, task, release, full CSV widths, unchanged rows, business identity, and the exact approved candidate |
| Rename, reassignment, deletion by omission, or unqualified field change | Hold the affected operation until source and target-release behavior are established |
| Import or cleanup | Route through Run Book and Data Loader. Obtain candidate-specific approval and verify fresh persisted state. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IG.DESIGN | decision | 40 | design_enforcement | ready->IG.HANDOFF;blocked->RETURN_ISSUES | IG.READINESS | stop | Before candidate handoff |
