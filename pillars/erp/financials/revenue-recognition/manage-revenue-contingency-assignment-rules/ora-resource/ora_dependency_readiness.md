# Contingency assignment rule dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Target scope | Match the AR context, enclosing query group and exact QueryName. Retain the qualified parent columns in the child CSVs and preserve sibling queries and default results. |
| 2 | Target baseline | Use the current scoped data export for the exact task |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| current_record | Current scoped record | Yes | Review of an update | Lookup | Current exact-task baseline | find_assignment_query | Match the record and preserve existing values | Supply the fresh baseline for this design | Existing identity and values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARASSIGN.DEPENDENCIES | decision | 20 | resolve_dependency | ready->ARASSIGN.REFERENCE;missing->ARASSIGN.ERROR | ARASSIGN.INPUT | stop | Verify business context and availability of target evidence |
