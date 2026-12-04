# Approval Limit Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ReasonCode | NA | Supported new ADJ, CMREF or WRTOFF row omits reason | No | |
| PrimaryFlag | N | Supported new row omits flag | No | |
| Context, AttributeCategory and Attribute1..15 | Blank independently | No DFF requested and target metadata does not require segments | No | |

The UI view explicitly defaults PrimaryFlag N and ReasonCode NA; the entity
forces ReasonCode NA on insert/update. An explicit conflicting request is
rejected by input validation, never silently overwritten. Username, document
type, currency and both bounds have no default. Existing export amounts,
currency frequency, negative/positive symmetry and the logged-in operator do
not establish defaults. No automatic conversion, rounding, range widening,
primary-approver promotion or user provisioning is allowed.

Source: UI view and entity implementation linked in ora_reference_lookups.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APL.APPLY_DEFAULTS | step | 10 | apply_default | applied->APL.VALIDATE_INPUT;failure->APL.HANDLE_ERROR | none | stop | Fill documented omission-only constants and disclose each applied default |
