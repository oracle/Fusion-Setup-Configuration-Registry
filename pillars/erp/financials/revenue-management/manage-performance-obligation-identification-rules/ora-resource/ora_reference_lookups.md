# Performance obligation identification rules — reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_document_type | Criterion supplied | Detail Name | Routed exact-task evidence or authorized source document type lookup | Name and DocumentTypeId | Resolve one source document type by its name | Keep the portable name in the CSV | Request an unambiguous document type |
| resolve_source_column | Criterion supplied | SourceColumnName and ObjectLevel | Routed column lookup filtered to obligation-rule eligible columns | Source column name and object level | Both values must identify one eligible attribute | Keep the portable column name and level | Report the unresolved pair |

### Criterion resolver receipt

For each criterion operation, retain the routed lookup results in one blueprint prerequisite with resolver `resolve_criterion_references`, status `satisfied`, the operation ID in `operationId`, the fresh baseline ZIP digest in `baselineSha256`, and the lookup evidence reference in `evidence`. Supply the returned `documentTypes` rows (Name, DocumentTypeId) and eligible `sourceColumns` rows (SourceColumnId, SourceColumnName, ObjectLevel, UsedInObligRuleFlag=Y). Each lookup must return exactly one match. The 26.10 SourceColumnsVVO filters USED_IN_OBLIG_RULE_FLAG and has no document-type bind. Use the target environment lookup results; do not construct evidence from requested values. The parent name and priority must also match the header in the baseline or the same design.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.LOOKUPS | step | 20 | evaluate_result | success->POIR.DEPENDENCIES;failure->POIR.RETURN_ISSUES | POIR.INPUT | stop | always |
