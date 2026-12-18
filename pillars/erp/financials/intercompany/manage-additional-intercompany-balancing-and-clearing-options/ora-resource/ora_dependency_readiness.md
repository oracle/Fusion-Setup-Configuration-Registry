# Manage Additional Intercompany Balancing and Clearing Options: dependencies

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| native_contract | Task-supported target CSV package | Yes | Always | Verify | Selected target native export | resolve_balancing_package | Task identity alone does not prove column compatibility | Refresh export when release or schema differs | Validated task/header/member contract |
| reference_identity | Referenced ledger, COA, LE and journal/type/account definitions | Conditional | Reference used | Verify | Target read/export evidence | resolve_balancing_references | Names alone do not establish portable key or eligibility | Resolve ambiguity; missing setup is a separate routed task | Unique matching portable values and eligibility evidence |
| existing_scope | Complete current scope and native matching key | Yes | Every create | Verify | Fresh selected-target export | resolve_balancing_baseline | Check for existing or overlapping rules | Block incomplete evidence or conflicts | Verified new, exact repeat or conflict classification |

This task does not create ledger/COA/legal-entity prerequisites. Cross-task ordering belongs to the parent orchestration.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBO.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->ICBO.ENFORCE_DESIGN;blocked->ICBO.ERROR | ICBO.DERIVE_DEFAULTS | stop | Every create request; applicable evidence must pass |
