# Corporate Card Usage Policy Dependencies


SRC-AMIMPL resolves BuName within the current enterprise; SRC-EO validates active business-unit and enabled category references. A prior policy export proves its recorded identity, not that a reference remains active today. No independent setup-creation operation belongs to this task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Business unit | Require the exact-name active business-unit preflight before preview. The FSM migrator then verifies enterprise scope. |
| 2 | Expense category | Obtain an enabled EXM_EXPENSE_TYPE_CATEGORY lookup code. |
| 3 | Existing policy for update | Locate exactly one baseline row by both business keys. |


## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CC_BU | Active business unit | Yes | All rows | Verify | Mandatory exact-name REST preflight; FSM enterprise resolution | resolve_business_unit | Names resolve within enterprise scope | Supply exact business unit name | BuName |
| CC_CATEGORY | Enabled category | Yes | All rows | Verify | Authoritative lookup context or FSM validation | resolve_expense_category | Category must be an enabled expense type lookup | Supply exact code | ExpenseTypeCategoryCode |
| CC_EXISTING | Existing policy | Conditional | Update | Lookup | Fresh task baseline | find_existing_policy | Updates must target exactly one row | Export current task data | Existing policy row |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_DEPENDENCIES | step | 20 | resolve_dependency | pass->CC_USAGE_LOOKUPS;fail->CC_USAGE_ERROR | CC_USAGE_VALIDATE | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.

## Business-unit resolution gate

Before preview, require the PASS result from the [business-unit preflight](ora_reference_lookups.md) for the exact candidate name and environment. An unresolved BU is a blocker even when the same-task baseline has no policy row for that name. A policy baseline proves policy existence only; it does not prove that a new target BU exists.
