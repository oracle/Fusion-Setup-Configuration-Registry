# Manage Funds Capture Profile Options Defaulting Rules

Core owns scope defaults. Preserve the supplied value for prepare/set requests
and every selected create, update, or User create-or-update operation. For
Product, User, definition-only and effective-session requests no task default applies; continue normally.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) owns scope defaults.
- [Core level-specific guidance](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#level-specific-child-resources) owns the Site scope identity and hidden key defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Site scope identity | Apply only the documented core Site default | Requested level is Site and no explicit scope key is supplied | No | |

Delegate Site identity and serialization to core. Preserve an explicit scope key
and validate it against core's contract; a conflicting key takes the invalid
outcome. Do not default the business value or another requested target.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCP.DEFAULTS | step | 6 | apply_default | applied->FCP.DESIGN_GATE;invalid->FCP.ERROR | FCP.DEPENDENCIES | stop | Direct profile request has satisfied its applicable dependencies; rows with no applicable default continue normally |
