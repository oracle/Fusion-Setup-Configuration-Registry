# Project Unit Set Assignment Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Project Definition Set Code | Verified selected-unit DefaultSetCode | PJF_DEFINITION is confirmed missing and its requested code is omitted | No; supplied valid code takes precedence | find_project_unit_default_set |
| Project Transaction Types Set Code | Verified selected-unit DefaultSetCode | PJF_TRANSACTION_TYPES is confirmed missing and its requested code is omitted | No; supplied valid code takes precedence | find_project_unit_default_set |
| Existing Set Code and Set ID | Persisted current values | The keyed row exists and its requested code is omitted | No | find_project_unit_assignments |
| Determinant Type | PU | Every assignment | No; user cannot override |  |
| Determinant Value | Resolved OrganizationId | After unit identity is verified | No; do not infer an ID from text | find_project_unit_identity |

Defaulting prepares a proposed assignment; it never creates it before approval. Blank/null are rejected rather than defaulted. Do not reapply defaults to existing rows or change the project-unit default. No date fields are defaulted for this task. For read/export return actual absence without manufacturing persisted rows; a validation may report a proposed missing-row default separately from current state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PUSA.DEFAULTS | step | 4 | apply_default | applied->PUSA.DESIGN;failure->PUSA.ISSUES | PUSA.DEPENDENCIES | stop | Derive proposed values under the missing-row, omission and supplied-value precedence rules |
