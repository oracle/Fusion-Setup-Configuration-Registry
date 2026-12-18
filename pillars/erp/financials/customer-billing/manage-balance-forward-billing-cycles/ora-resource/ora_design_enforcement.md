# Balance forward billing cycle design enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Each inspection | Error |  | Requested parent, date or language identities do not reconcile | Record the discrepancy and re-export | No |
| Every mutation request | Error |  | No mutation is qualified, including description-only updates; changing a header can delete its dates | Return a read-only design and refer the request for separate qualification | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.DESIGN | decision | 50 | design_enforcement | reviewed->ARBFB.PLAN;blocked->ARBFB.ERROR | ARBFB.DEFAULT | stop | Authorize only a read-only review |
