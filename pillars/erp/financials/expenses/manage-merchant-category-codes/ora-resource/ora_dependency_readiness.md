# Merchant code readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MCC_TYPE_SET | Existing task lookup and reference sets | Yes | Workbook generation and candidate preflight | Lookup | Destination evidence | resolve_merchant_references | Import resolves SetCode and can skip a missing-set row | Resolve missing or ambiguous setup; never assume COMMON | Type view, SetId and SetCode |
| MCC_EXPORT | Exact task template and current export | Yes | Packaging | Satisfied | Fresh shared task export | | Verifies metadata, release and preservation | Refresh same-task exports; seeded rows may be absent | Package hashes and current schema |
| MCC_LOADER | Active project Run Book and core Data Loader | Yes | Submission | Verify | Core retained immutable preflight | resolve_merchant_preflight | No task-local submission route | Complete core prerequisites | Immutable artifact, ordered rule results and current preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_DEP | step | 2 | resolve_dependency | success->MCC_LOOKUP | MCC_INPUT | stop | Validate declared readiness and evidence |
