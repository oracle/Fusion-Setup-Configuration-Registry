# Accounting Methods: Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AccountingMethodCode | Propose uppercase name with spaces replaced by underscores. Validate allowed characters, length and exact type/code uniqueness before preview. | Omitted short code on create | No | find_accounting_method |
| AccountingMethodTypeCode and EnabledFlag | Preserve the target's authorized owner profile and verified create default for enabled status. The reviewed model defaults to enabled. | New method with omitted values | No | verify_accounting_method_contract |
| AmbContextCode | The reviewed assignment model defaults to DEFAULT. Verify target context and leave the hidden field server-owned. | New assignment | No | resolve_jers |
| Assignment event scope | Use the selected JERS scope only after verifying it is an eligible assignment scope for the application and method. | Omitted scope on new assignment | No | resolve_jers |
| AccountingCOAId | No universal default. Keep generic intent blank and leave existing values unchanged on omission. | New method or unrelated update | No | resolve_coa |
| Assignment dates and ExcludeAccountingFlag | Omitted fields remain unset on create and unchanged on PATCH. The reviewed model has no universal false default for exclusion. | Assignment create or change | No | find_accounting_method |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.APPLY_DEFAULTS | step | 40 | apply_default | passed->AM.ENFORCE_DESIGN;blocked->AM.HANDLE_ERROR | AM.CHECK_DEPENDENCIES | stop | Only applicable create defaults |
