# User-Defined Tables HDL Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| SourceSystemOwner | No value; DAT column optional, empty when included | Every supported UserDefinedTable component and operation | No; never request, generate, default, derive, or copy a nonblank value | |
| SourceSystemId | No value; DAT column optional, empty when included | Every supported UserDefinedTable component and operation | No; never request, generate, default, derive, or copy a nonblank value | |
| EffectiveEndDate | Fusion end-of-time date | EffectiveEndDate is omitted from a MERGE UserDefinedTableRow or UserDefinedTableColumnInstance record | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| UDT.APPLY_DEFAULTS | step | 4 | apply_default | applied_or_not_needed->UDT.DEPENDENCY_GATE;blocked->UDT.RETURN_ISSUES | UDT.VALIDATE_INPUT | stop | Apply the documented EffectiveEndDate default only for MERGE; preserve resolved existing DELETE identity, never default DELETE dates, and enforce empty optional source-system columns. |

## Sources

- /scratch/UDT/UserDefinedTableRow.csv (SHA-256 2f7f39ffc2768e12b0cd5b8f5240f6bebe903b67986381a0b9ad86f2ae1f0f98)
- /scratch/UDT/UserDefinedTableColumnInstance.csv (SHA-256 9b74ba8df057f97cb7bad91a21f41dd8541ff3ec40d55e32909e76fea7604f2f)

## Live Metadata Source

- Authenticated read-only UserDefinedTable Data Loader object detail, current UCM template, all four childBusinessObjects components and their attributes in HCM_FSCR_BRONZE_2701B on 2026-10-16 (release 11.13.27.01.0): all components report SupportedActionsCode MERGE_DELETE. See Live DELETE Metadata Evidence in ora_reference_lookups.md for per-component keys, date-effectivity and limits. No mutation was used to test deletion.
