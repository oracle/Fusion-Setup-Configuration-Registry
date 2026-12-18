# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target | Selected Fusion environment and project context | Block external calls | Resolve through the active implementation workflow | Every request |  |
| Change request | profile_uom_changes: zero to two records with ProfileOptionName and UOMCode | View both profiles without writing | Supply exact profile/code pairs only when requesting changes | Every request |  |
| Approval | Provider's exact operation approval | No mutation | Present each changed profile through the common Profile Options workflow | Mutation handoff only; not validation |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Profile identity | Allow only PJB_AR_INVOICE_UOM and ORA_PJB_AR_INVOICE_LABOR_UOM_HOURS; reject unknown or duplicate profile records | Each supplied record |  |
| Scope | Only SITE accepted; no User, Product, BU, item or organization scope | Every request |  |
| Code shape | Require one nonblank string UOMCode per supplied profile; reject null, empty, whitespace-only, arrays, numbers and surrounding whitespace; do not trim or uppercase | Each supplied record |  |
| Code identity | A label-only request lacks the required code; clarify it without guessing from duplicate labels | Supplied label without code |  |
| Omission | Omitted profile means preserve; omitted/empty change list means view, not clear or reset | Every request |  |
| Execution route | Only common Profile Options Site create or update selected from confirmed state; reject conflicting or unsupported routes before dispatch | Change request |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.VALIDATE_INPUT | step | 1 | validate_input | valid->PJBUOM.READ_SCHEMA;invalid->PJBUOM.HANDLE_ERROR | none | stop | Every request |
