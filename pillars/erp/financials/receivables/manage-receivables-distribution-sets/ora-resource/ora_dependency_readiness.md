# Dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Business unit and set | Match the current header by both BU name and set name. |
| 2 | Full target baseline | Check existing allocations of affected sets before generating. Preserve unrelated existing discrepancies. |
| 3 | Accounting combination | Line work needs positive evidence of an existing enabled combination in the ledger chart. Never trigger dynamic combination creation as a prerequisite. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.DEPENDENCIES | decision | 20 | resolve_dependency | ready->ARDS.REFERENCE;missing->ARDS.ERROR | ARDS.INPUT | stop | Verify current evidence and dependencies |
