# Assistance Listing Number Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task, environment and project | Confirm the invoking workflow's authoritative selection and initialized project before acquisition |
| 2 | Native contract and saved state | Confirm the owner workflow's scoped export, destination checks and completeness before deriving record changes |
| 3 | Import context | Verify the active Run Book and matching task context for Data Loader preflight |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ALN.NATIVE | Completed same-task template or data export | Yes | Package preparation and review | Satisfied | Owning task-level export workflow | verify_aln_native_package | The native metadata and columns depend on the selected task and environment | The implementation owner restores the correct export evidence when it is missing | Native schema and acquisition provenance |
| ALN.SAVED | Complete saved parent and language state | Yes | Configuration reconciliation and completion check | Satisfied | Authorized populated task-level export | find_aln_exact_number | A complete match or verified absence is necessary for safe preparation | Ask for a discriminator only when the business identity is genuinely ambiguous | Exact parent and language matches or verified absence |
| ALN.CREATE_LANGUAGE | Target language catalog and source code | Conditional | Create needs a native code or verification of generated rows | Lookup in preparation | Selected Fusion target | resolve_create_languages | Identifies installed languages and source code when needed | Hold dependent preparation or verification on incomplete evidence | Catalog and qualified package strategy |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.CONTEXT | decision | 20 | resolve_dependency | ready->ALN.BASELINE;blocked->ALN.ISSUES | ALN.INPUT | stop | Confirm the selected task, environment, initialized project, and the owning workflow's destination evidence. For import review confirm the active Run Book and exact task context. Treat failed or missing evidence as a dependency issue. |
