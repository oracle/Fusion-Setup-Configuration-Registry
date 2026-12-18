# Revenue policy dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Target scope | Confirm the selected business unit, its current Receivables system options row, and every proposed classification in the target business context. |
| 2 | Target baseline | Use the current scoped data export for the exact task |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| current_record | Current scoped record | Yes | Review of an update | Lookup | Current exact-task baseline | find_policy_business_unit | Match the record and preserve existing values | Supply the fresh baseline for this design | Existing identity and values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.DEPENDENCIES | decision | 20 | resolve_dependency | ready->ARPOL.REFERENCE;missing->ARPOL.ERROR | ARPOL.INPUT | stop | Verify business context and availability of target evidence |
