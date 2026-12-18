# Mapping Rule Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current task baseline and template | Obtain fresh exact-task exports through the task export workflow |
| 2 | Expenses-owned source type and codes | Refresh complete lookup evidence before issuing the workbook and before candidate preparation |
| 3 | Corporate card expense types | Validate selected/defaulted target codes |
| 4 | Governed execution | Select the active project Run Book task and current Data Loader contract before submission |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CMR.BASELINE | Exact task baseline | Yes | Create or Edit | Verify | Fusion export | resolve_mapping_baseline | Identities and preservation require current target state | Refresh selected task export | Existing rules and mappings |
| CMR.SOURCE | Source lookup type | Yes | Every rule | Lookup | Fusion | resolve_mapping_source_type | Type must belong to the Expenses domain | Select its code | FromLookupType |
| CMR.CODE | Source lookup code | Conditional | Mapping supplied | Lookup | Fusion | resolve_mapping_source_code | Feed code must exist in the selected type | Select the exact source code | FromLookupCode |
| CMR.CARD | Card expense type | Conditional | Target/default supplied or default applied | Lookup | Fusion | resolve_mapping_card_type | Destination domain is fixed | Select a current code | ToLookupCode or DefaultLookupCode |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.DEPENDENCIES | step | 30 | resolve_dependency | ready->CMR.DEFAULTS;blocked->CMR.ISSUES | CMR.LOOKUPS | stop | Resolve parent identity and complete reference evidence |
