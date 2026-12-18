# User-Defined Tables Dependency Readiness

SourceSystemOwner and SourceSystemId are not required inputs or dependencies. Their DAT columns are optional and any included values must be empty. Never request, default, generate, or copy them. Resolve table, column, row, and cell relationships using the existing supported business keys or freshly validated identifiers. Follow Blank Source-System Values Policy in ora_input_validation.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Operation and current capability | Confirm MERGE or DELETE through resolve_user_defined_table_hdl_metadata; do not treat historical samples as action capability. |
| 2 | Operation-specific design | For MERGE, confirm the table design and compatible row/cell dates. For DELETE, resolve the exact persisted target, scope and destructive effect; never apply MERGE defaults or silently add child deletes. |
| 3 | HDL source validation | Validate the UserDefinedTable hierarchy and source fields before preparation for import. |
| 4 | Core Data Loader handoff | Use core.data-loader as the sole route for the HDL archive validation, preview, approval, upload, and initiation workflow. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| UDT_TABLE_DESIGN | Approved table design | Yes | MERGE preparation | Verify | User-approved functional requirements | | The row mode determines the required row attributes and the column design determines the cell matrix. | Confirm the intended table purpose, matched or range row model, columns, and values. | RangeOrMatch, UserRowTitle, UserColumnCode, UserColumnName |
| UDT_EFFECTIVE_DATES | Effective-date design | Yes | MERGE preparation | Verify | User-approved functional requirements | | Rows and cell values are date effective. | Provide the effective dates for the table rows and column instances. | EffectiveStartDate, EffectiveEndDate |
| UDT_HDL_ROUTE | Core Data Loader route | Yes | Every Fusion load | Satisfied | Task skill metadata and user instruction | | Setup data must be loaded through the Data Loader route. | Route the validated HDL source to core.data-loader; do not use a direct Fusion API or a manual UI data-entry route to load it. | dataloader_import_mode=HDL, businessObject=UserDefinedTable |

DELETE readiness depends on resolve_user_defined_table_hdl_metadata and
resolve_user_defined_table_delete_target from ora_reference_lookups.md. A
capability result alone does not establish child removal or date semantics.
Child-record presence or unverified cascade is not a table-only DELETE
prerequisite or blocker. Standalone child DELETE contracts and their date
requirements remain gated by the existing rules. Checking whether other objects
reference the UDT is not a DELETE prerequisite; missing external-usage evidence
does not block readiness. MERGE
column, cell-value and flex-entry requirements do not apply to key-only table
DELETE. The reference gate must resolve live prerequisites before preview.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | MERGE design or DELETE identity/scope checks are complete, current component capability supports the operation, and the Core Data Loader route is retained. | No |
| Blocked | Any required design value or the Core Data Loader route is missing or replaced by another execution route. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| UDT.DEPENDENCY_GATE | step | 5 | resolve_dependency | ready->UDT.DESIGN_GATE;blocked->UDT.RETURN_ISSUES | UDT.APPLY_DEFAULTS | stop | Confirm MERGE design or DELETE target/scope prerequisites and the Core Data Loader route; resolve current capabilities and targets through the subsequent reference gate before preview. |

## Live Metadata Source

- Authenticated read-only UserDefinedTable Data Loader object detail, current UCM template, all four childBusinessObjects components and their attributes in HCM_FSCR_BRONZE_2701B on 2026-10-16 (release 11.13.27.01.0): all components report SupportedActionsCode MERGE_DELETE. See Live DELETE Metadata Evidence in ora_reference_lookups.md for per-component keys, date-effectivity and limits. No mutation was used to test deletion.
