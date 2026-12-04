# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Business input | Complete applicable required inputs and reject known invalid values |
| 2 | Package and current state | Verify task contract and exact identity |
| 3 | Calendar and additional information | Resolve selected periods and applicable header configuration |
| 4 | Design and parent handoff | Validate change scope and continue through the existing parent gates |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PINDEX.PACKAGE | Current task package | Yes | Package preparation | Verify | Reference Lookups: Import Contract | resolve_price_index_fsm_contract | Prevent wrong-task or stale schema use | Verify current exact-task package | Verified contract |
| PINDEX.IDENTITY | Existing index and periods | Yes | Create/compare/update | Lookup | Reference Lookups: Existing Index Retrieval | resolve_price_index_identity | Establish absence, no change, conflict and usage state | Review exact comparison | Current state and differences |
| PINDEX.CALENDAR | Calendar and period coverage | Conditional | New index/period scope | Lookup | Reference Lookups: Calendar and Period Resolution | resolve_price_index_calendar | Bind dates and names to real selected periods | Supply intended calendar and scope | Verified calendar and periods |
| PINDEX.DFF | Header additional information | Conditional | Create/applicable fields | Lookup | Reference Lookups: Additional Information | resolve_price_index_dff | Satisfy configured mandatory segments | Supply missing business values after discovery | Scoped mapping and values |
| PINDEX.USAGE | Unused affected period | Conditional | Index-value update | Verify | Reference Lookups: Existing Index Retrieval | resolve_price_index_identity | Prevent an ineffective or unsafe change to used values | Keep used values unchanged | Current UsedFlag and eligible exact row |

## Package Source Readiness

Require valid input, verified applicable references, complete internal mappings,
same-task/target template and a supported change scope. Do not create missing
calendars, fiscal years, periods, DFF definitions or value-set members. Route
an explicit prerequisite change to its owning skill separately.

Distinguish missing after a complete lookup, ambiguous matches, and unverified
because retrieval failed. Return the exact failed dependency and next action.
Only a complete exact comparison can return no change without import.

## Parent Workflow Continuation

Follow Shared Fixed Assets Preview and Approval Gates and CSV Encoding Fidelity.
The parent/Run Book owns package preparation and final review; Data Loader owns
submission approval. Preserve accepted submission context and process IDs.
The parent owns terminal status, ProcessLog review and fresh exact-state
verification. A task handoff or accepted import is not completed setup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | ready->PINDEX.ENFORCE_DESIGN;blocked->PINDEX.HANDLE_DEPENDENCIES;no_change->PINDEX.NO_CHANGE | PINDEX.APPLY_DEFAULTS | stop | Evaluate applicable dependency results and complete exact comparison; do not create prerequisites. |
