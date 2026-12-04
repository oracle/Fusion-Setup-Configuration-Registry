# Product-code readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CPC_REFERENCES | Task lookup context and reference sets | Yes | Workbook and candidate | Lookup | Destination environment evidence | resolve_product_code_references | Avoid missing-set row warnings and guessed lookup identities | Refresh complete references and correct missing/ambiguous values | Exact type/view/module/set identities |
| CPC_EXPORTS | Exact task template and fresh current-data export | Yes | Candidate | Satisfied | Shared task exports | | Schema and preservation baseline | Refresh same-task packages; do not reuse another task's generic-looking ZIP | Exact schema and package hashes |
| CPC_RUNBOOK | Active project Run Book and Data Loader prerequisites | Yes | Live submission | Satisfied | Active core execution workflow | | This task has no independent write client | Complete the current core prerequisites and approval workflow | Current core preview and captured task-rule results |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_DEP | step | 2 | resolve_dependency | success->CPC_LOOKUP | CPC_INPUT | stop | Check declared dependencies and artifact identity; a declared Satisfied rule still requires actual evidence |
