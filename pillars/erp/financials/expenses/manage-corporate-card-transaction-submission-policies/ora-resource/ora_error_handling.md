# Corporate card submission policy errors and handoff

| Situation | What Happens |
| --- | --- |
| Invalid workbook or ambiguous reference | Stop before packaging and report the affected row or collection |
| Export, authentication or transport failure | Retain the classified diagnostic and stop before preview |
| No changed policy rows | Return no changes and skip the loader |
| Completed import | Reconcile a fresh target export before reporting persisted results |
| Import timeout or failure | Use the originating loader status and logs and preserve the attempt for review |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_GATE | step | 6 | execution_gate | success->CCSP_DONE | CCSP_DESIGN | stop | Package locally, validate shape, and route any live operation through the native approval workflow |
| CCSP_DONE | terminal | 7 | terminal | none | CCSP_GATE | stop | Return local preview readiness or no changes |
