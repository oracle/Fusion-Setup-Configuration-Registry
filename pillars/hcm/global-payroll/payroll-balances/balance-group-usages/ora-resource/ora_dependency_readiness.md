# Balance Group Usages Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Operation and target metadata | Classify Create, Update, or Delete; retain the documented MERGE shape for Create and confirm target-supported actions and keys for Update or Delete. |
| 2 | Legislative Data Group | Establish one accessible LDG and use its exact name in HDL. |
| 3 | Balance group for Create or Update | Verify the exact supplied code in the verified LDG; stop on zero matches without name reinterpretation. Resolve a supplied name only when the user explicitly authorizes that mapping |
| 4 | Format and matrix items for Create or Update | Select TABLE or MATRIX before first save/load; for MATRIX, establish every intended dimension and position. |
| 5 | Report sort for Create or Update | For a new sort, require separately supplied or explicitly approved identical name/code fields; never fill a missing counterpart automatically. Confirm exact-source success before BGU submission; use confirmed existing-reference checks when available, otherwise defer optional reference validation; required items for a newly requested Static Order sort remain mandatory inputs |
| 6 | Report type for Create or Update | When a user-defined report type is required, establish the PAY_BALANCE_REPORT_TYPE lookup code and target HDL value contract. |
| 7 | Authorization and execution handoff | Require authorized HCM Data Loader access, a validated frozen preview, automatic release under the explicit HDL load request, and an available result-review path before a live load; actual terminal results are checked after submission or before a dependent stage. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| legislative_data_group | Accessible Legislative Data Group | Yes | Create, Update, or Delete using an LDG name | Lookup | Supplied LegislativeDataGroupName | find_legislative_data_group_by_exact_name | The usage and referenced objects must be in the same LDG | Provide the exact accessible LDG name | LegislativeDataGroupName: exact confirmed name |
| balance_group | Environment-confirmed Balance Group Code | Yes | Create or Update parent usage preparation | Lookup | Exact supplied BalanceGroupCode, or an explicitly supplied name with authorization for name-to-code resolution, and verified LDG | resolve_balance_group_reference_in_ldg | HDL must identify an existing balance group in the verified LDG context (exact LDG, matching legislation-wide, or applicable global scope) using its actual code | Verify the supplied code without replacement; stop on zero, unresolved, ambiguous, or conflicting evidence. Request the code or explicit authorization for name resolution when only a name is supplied | BalanceGroupCode: unchanged verified supplied code, or separately derived code under explicit mapping authorization; original inputs and provenance |
| matrix_balance_dimension | Complete mapped dimension item in LDG context | Yes | Create or Update with FormatType MATRIX | Validate in Fusion when local precheck unavailable | Exact supplied BalanceDimensionCode, SourceType and Position plus verified LDG; target metadata |  | Matrix items define output columns | Use a confirmed code lookup if available. With complete mapped inputs and valid schema/types, record unavailable optional reference/position prechecks and continue to HDL submission; request input only for actual mapping/conflict issues | Exact supplied child values; reference/position validation deferred when not available locally |
| report_sort_type | Established report sort reference | Conditional | ReportSortCode or ReportSortTypeId is supplied | Verify | For new sorts: validated source with separately supplied or explicitly approved identical SortName/ReportSortCode and terminal successful load evidence in the verified LDG. For existing sorts: supplied code and LDG, with actual reference evidence when a confirmed precheck exists; otherwise reference validity is deferred to Fusion |  | The user-confirmed aligned-key pattern establishes new-sort linkage only after that exact source finishes successfully; mismatched name/code sources and initiation responses are insufficient | Obtain both sort identity fields or explicit authorization for an identical pair; never copy automatically. Confirm exact-source success before dependent BGU submission; use confirmed existing-reference checks when available, otherwise defer optional reference validation; required items for a newly requested Static Order sort remain mandatory inputs | Exact new aligned sort key and successful source evidence, or existing supplied code/ID and LDG with confirmed lookup evidence when available, otherwise explicit deferred-validation evidence |
| user_defined_report_type | PAY_BALANCE_REPORT_TYPE lookup code and supported HDL value | Conditional | A user-defined balance report type is requested | Blocked | Target configured lookup and View Business Objects metadata | | The supplied evidence doesn't confirm the exact BalanceReportType HDL value format | Export target metadata and provide the configured lookup code | BalanceReportType value contract |
| target_hdl_metadata | Target metadata for selected BalanceGroupUsage or BalanceGroupUsageItem components | Conditional | Update, Delete, or any HDL shape outside the supplied example is requested | Verify | Target-environment View Business Objects or equivalent selected-environment component/action/key/attribute metadata | | Required attributes, field types, supported actions and selected keys must be established; optional position-runtime prechecks follow the Fusion-validation handoff | Review only selected components; require both parent and child metadata when both components are selected | Supported actions, selected key alternatives, required attributes and field types; available value/position checks or explicit deferred-runtime findings |
| hdl_merge_contract | HCM Data Loader MERGE contract | Conditional | Create uses the supplied example shape | Satisfied | Developer-provided BalanceGroupUsage-HDL.md | | The supplied source documents BalanceGroupUsage and BalanceGroupUsageItem MERGE rows | Prepare only the documented parent and applicable child rows | Business object, MERGE action, parent fields, matrix child fields |
| loader_authorization | Authorized HCM Data Loader execution access | Conditional | A live load is requested | Blocked | Target user authentication, privileges, and LDG data security | | This resource does not establish credentials or mutation authority | Obtain authorized access before live execution | Approved environment and permitted business-object scope |
| loader_result | Terminal import result and error log | Conditional | A load was submitted by an authorized workflow | Blocked | HCM Data Loader import result and error log | | Submission does not establish a successful load | Review terminal result and sanitized errors before reporting success or preparing correction | Terminal status and relevant errors |

For mapping-complete TABLE/MATRIX Create/Update, a dimension reference or
position runtime check assigned to Fusion is not a missing dependency. Record
the deferred check in Task Hook evidence and use the ready transition when all
applicable local checks pass. No repeated waiver question is required. Preserve
Delete scope-completeness and source-shape checks, plus child-result and fresh-state prerequisites only when separate-stage execution is selected.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Supplied evidence establishes the documented dependency within scope | Continue; no lookup or creation is needed. |
| Lookup | A named read-only resolver must return one applicable result | Run only the documented resolver; do not create related setup. |
| Blocked | Required target schema/action/key metadata, access, operation authorization, a prior-stage execution result, or mandatory mapping/scope evidence is missing | Resolve the actual blocker; optional prechecks assigned to Fusion are not in this category. |
| Unsupported | The requested operation or schema isn't supported by supplied evidence | No; stop without inventing behavior. |

## Delete Dependency Order

These dependencies replace creation dependencies for DELETE rows. They do not require creating or deleting the referenced balance group, dimension, or sort.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| hdl_delete_contract | Supported component deletion and complete key strategy | Yes | Delete | Verify | Selected target View Business Objects or equivalent component/action/key metadata | | Generic loader schema checks alone do not prove DELETE support or key completeness | Confirm support and the exact key alternative for every component to be deleted | Component, DELETE support, ordered identity attributes, and any deletion-required fields |
| existing_delete_scope | Existing usage format and complete child identities | Conditional | Every prompt-driven parent usage deletion, including conditional MATRIX or all-child scope | Lookup | Exact supplied LDG and usage code; derive state through the read/export route in ora_reference_lookups.md | resolve_existing_usage_state | A sample or partial source cannot establish all existing children | Run automatic resolution; missing derived state must not block entry to reference resolution or trigger a request for FormatType | Exact parent, format, complete child identities, provenance, and coverage evidence |
| child_delete_result | Successful removal of every selected child and no remaining children in the requested scope | Conditional | A separate parent load is selected by an explicit user request for separate submissions or a verified BGU-specific requirement | Verify | Terminal child load results and fresh complete child evidence | | Separate-stage execution has a real inter-load dependency | Keep only that separate parent stage blocked until child results and current scope are verified; this is not a prerequisite for a combined source | Child load identifiers, expected/deleted record reconciliation, no applicable errors, and zero remaining children |

At BGU.RESOLVE_DEPENDENCIES, a pending existing_delete_scope lookup permits transition to BGU.RESOLVE_REFERENCES. Only a failed or incomplete resolution blocks preparation at the final design gate.

By default, prepare one BalanceGroupUsage.dat containing every verified child DELETE with SourceType, Position and BalanceDimensionCode, followed by the parent DELETE. Validate the complete source and submit it once through core.data-loader under the explicit HDL request without another approval. “First” and “then” specify source arrangement and do not independently select separate loads. Complete zero-child evidence permits a parent-only file; the format label alone does not.

Use separate stages only when explicitly requested by the user or required by verified BGU-specific evidence; record that instruction or evidence. In this separate-stage mode, use the normal bounded status checks and require terminal child success, no applicable errors and fresh complete zero-child evidence before the parent session. For the default combined source, prior child-load results and post-child zero-child evidence are not preparation prerequisites. Failed, partial, timed-out or uncertain operations are never automatically retried.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BGU.RESOLVE_DEPENDENCIES | decision | 5 | resolve_dependency | ready->BGU.RESOLVE_REFERENCES;blocked->BGU.HANDLE_ERROR;unsupported->BGU.HANDLE_ERROR | BGU.VALIDATE_INPUT | stop | Validated request; Delete rows must first pass BGU.VALIDATE_DELETE |

## Sources

- User-confirmed V2 diagnostic outcome: creating a new report sort with identical SortName and ReportSortCode, then using that exact key in the BGU after the sort load succeeded, resolved the earlier reference failure in the current environment. This evidence does not establish a universal Oracle name/code equality requirement for existing sorts.

- Developer-provided BalanceGroupUsage-HDL.md.

- Current user instruction: preserve supplied field-value pairs exactly. Do not reassign a code to a name field, change identifier punctuation or case, or copy a value into another business field without explicit user authorization. This supersedes earlier automatic name fallback and single-value sort copying; prior diagnostic outcomes are evidence, not mapping authorization.

- User-requested standard HDL Delete support, including explicit child-first removal for MATRIX usages.
- Oracle, The DELETE Instruction: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-delete-instruction.html (DELETE syntax, component support from View Business Objects, and unpredictable instruction processing order).
- Oracle, Example of Loading Payroll Balance Group Usages: https://docs.oracle.com/en/cloud/saas/human-resources/fapus/example-of-loading-payroll-balance-group-usages.html (component and field names; this MERGE example alone does not prove DELETE support or deletion keys).
