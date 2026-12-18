# Credit scoring model dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Target scope | Match one existing header in the fresh exact-task current-data export and validate all expected package members. |
| 2 | Target baseline | Use the current scoped data export for the exact task |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| current_record | Current scoped record | Yes | Review of an update | Lookup | Current exact-task baseline | find_existing_model | Match the record and preserve existing values | Supply the fresh baseline for this design | Existing identity and values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCSM.DEPENDENCIES | decision | 20 | resolve_dependency | ready->ARCSM.REFERENCE;missing->ARCSM.ERROR | ARCSM.INPUT | stop | Verify business context and availability of target evidence |
