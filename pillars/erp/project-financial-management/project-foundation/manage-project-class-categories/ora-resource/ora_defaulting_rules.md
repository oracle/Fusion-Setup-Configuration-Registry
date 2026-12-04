# Project Class Category Create Defaults

Apply only to previously absent categories and their new codes. Emit all resulting values explicitly; disclose them before approval. Supplied valid values take precedence except for fixed scope. Contradictory flags are rejected by design enforcement, never silently changed. Start dates and set codes have no inferred default.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| MandatoryFlag, AutoaccountingFlag, PickOneCodeOnlyFlag, AllowPercentFlag, Total100PercentFlag, AllTypesValidFlag | N | New category and flag omitted | No | |
| ObjectType | PA_PROJECTS | This project-classification create scope | Conflicting supplied value blocks | |
| Description | Blank | New category/code and omitted | No | |
| EndDateActive | Blank/open-ended | New category/code and omitted | No | |
| Repeated parent columns | Exact new ClassCategory and ClassCode | Native child rows | Conflicting supplied parent blocks | |
| SetName | Resolved current SetName | New set row | Supplied conflicting name blocks | resolve_project_class_code_sets |
| Set-row Description and EState | Blank | Constructing new set rows | Customer input refused; these are joined/read-only or system-managed fields | |
| Translation and DFF cells | No rows for translations; blank DFF cells in native base rows | This bounded create scope | Customer values refused | |

EState is exported entity lifecycle information, not a customer create/update/delete command. Preserve its column but do not invent a lifecycle instruction. Category/code descriptions are separate from the reference-set description.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.DEFAULTS | step | 50 | apply_default | applied->PJFCC.DESIGN;issues->PJFCC.ERROR | PJFCC.DEPENDENCIES | stop | Apply explicit omitted-create defaults and disclose final values |
