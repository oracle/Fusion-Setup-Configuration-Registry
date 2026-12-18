# Errors and recovery

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Unresolved BU, ledger or account | Identify the missing context and retain the original values. |
| Requested and existing allocations do not sum to 100 | Show the affected set and computed total. Do not rebalance unrelated lines automatically. |
| A submitted job has an unknown result | Keep its job identity and record the latest status. Obtain fresh evidence before constructing a distinct candidate. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.ERROR | terminal | 60 | terminal | none | none | stop | Return the evidence and blocker |
| ARDS.PLAN | terminal | 70 | terminal | none | ARDS.DESIGN | stop | Return validated design for the Run Book |
