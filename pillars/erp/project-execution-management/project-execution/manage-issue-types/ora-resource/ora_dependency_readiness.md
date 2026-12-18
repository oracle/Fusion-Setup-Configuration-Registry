# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Task and project scope | Resolve the exact task in Project Execution. For project artifacts, resolve the canonical paths under the selected project and verify ownership before reading or writing. |
| 2 | Export provenance | For an explicit export, select one authorized target through Task Level Export. Before reporting a new export validated, require the owning workflow's matching receipt and completed download. |
| 3 | Import reference data | For a create or update package require a complete, unfiltered populated task export in the intended display language. Resolve one enterprise and the language groups covered by that export. Check its target and release against the selected workflow context. |
| 4 | Import and verification | For live load require Data Loader preflight and its applicable Run Book and approval checks. Use a separately completed populated export for saved-state verification. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.TASK_SCOPE | Exact task and artifact scope | Yes | Every task invocation | Satisfied | Selected task and supplied project context | | Another task's archive or project artifact can have similar fields | Resolve the exact task and artifact before validating | Task code and artifact reference |
| PJE.IT.EXPORT_RECEIPT | Completed template-only export | Conditional | A new template has been requested | Satisfied | Task Level Export result for the selected target and project | | The ZIP alone does not establish receipt provenance for a new export | Reconcile the known export process and retain its receipt | Process ID, terminal status, and artifact reference |
| PJE.IT.IMPORT_BASELINE | Populated same-task baseline | Conditional | Preparing or checking a single-type package | Satisfied | Exact target's completed task-level export and retained receipt | | A header-only template does not establish target enterprise, display language, or existing identities | Resolve a fresh authorized export before package preparation. Block incomplete or ambiguous scope. | Enterprise, display language, existing parent identities and unchanged values |
| PJE.IT.NATIVE_WRITE | Data Loader task preflight | Conditional | A live import is requested | Satisfied | Owning workflow preflight, Task Hook result and immutable package digest | | Local package creation does not establish authorization or saved state | Follow the selected Data Loader workflow and its run context and approval checks | Approved package and returned load identity |

Use the native populated export as the reference for both base and localized
setup. A complete export containing only the delivered General issue type can
provide the context for the first custom type. If several of General's
translations match the base values, confirm the export's display language
before preparing the package. Preserve General and its translations.
The documented Project Issues REST resource lists transaction records.
The documented ProjectIssueType extract does not provide the complete native
language groups required by this import check.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.CHECK_CONTEXT | decision | 20 | resolve_dependency | resolved->PJE.IT.CHECK_INPUT;blocked->PJE.IT.RETURN_ISSUES | PJE.IT.CHECK_OPERATION | stop | Confirm the exact task, applicable artifact scope and export receipt. A package preparation or Task Hook check requires one verified target enterprise and complete base and translation evidence. |
