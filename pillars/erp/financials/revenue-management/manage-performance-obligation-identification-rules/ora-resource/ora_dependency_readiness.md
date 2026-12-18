# Performance obligation identification rules — dependency readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| POIR.TYPE | Source document type | Conditional | Detail requested | Lookup | Target environment | resolve_document_type | The import hook resolves the document type identifier by name | Supply an eligible source document type | Name |
| POIR.COLUMN | Grouping attribute | Conditional | Detail requested | Lookup | Target environment | resolve_source_column | The import hook resolves the column identifier by name and level | Confirm the selected grouping attribute and level | SourceColumnName and ObjectLevel |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.DEPENDENCIES | step | 30 | resolve_dependency | success->POIR.DEFAULTS;failure->POIR.RETURN_ISSUES | POIR.LOOKUPS | stop | always |
