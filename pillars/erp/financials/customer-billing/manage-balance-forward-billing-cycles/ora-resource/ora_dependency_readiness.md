# Balance forward billing cycle dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Exact-task export | Verify the source environment, completed status, release and exact task in the authorized export. |
| 2 | Downstream payment term | Record dependent payment-term assignments separately from the cycle. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.DEP | decision | 20 | resolve_dependency | ready->ARBFB.REF;missing->ARBFB.ERROR | ARBFB.INPUT | stop | Verify baseline and scope |
