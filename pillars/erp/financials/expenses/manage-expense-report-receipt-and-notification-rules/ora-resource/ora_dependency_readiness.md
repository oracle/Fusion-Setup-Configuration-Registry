# Receipt rule dependencies

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RECEIPT.DEPENDENCY | step | 30 | resolve_dependency | pass->RECEIPT.DEFAULT;fail->RECEIPT.ISSUES | RECEIPT.LOOKUP | stop | Receipt rule task validation |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment and task identity | Bind the exact authorized environment and task; template and current export must belong to the selected task. |
| 2 | Business unit | Resolve the existing business-unit name in the session enterprise before assignment validation. |
| 3 | Current rule and assignment state | Obtain authoritative current state and account for the historical export exclusion. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RECEIPT.BU | Existing business unit | Conditional | Assignment requested | Lookup | Fusion | resolve_business_unit_name | Fusion resolves the business unit name within the selected enterprise; SRC-RECEIPT-AMIMPL | Provide the exact existing business unit. Stop when the business unit cannot be verified. | Verified business unit name |
| RECEIPT.LIFECYCLE | Qualified import operation | Yes | Create or update requested | Verified source | Exact receipt rule and assignment keys |  | Resolve alternate keys before create or update | SRC-RECEIPT-AMIMPL, SRC-FSCORE-MIGRATOR-HELPER and SRC-ADF-READXML establish source capability | Qualified create/update mechanism |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Lookup | Existing authoritative value must be resolved | Read-only lookup only after its exact contract is qualified |
| Blocked | Identity, lifecycle or required lookup remains unresolved | No executable handoff; never create prerequisite business units implicitly |
