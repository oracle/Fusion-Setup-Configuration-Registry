# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ProfileOptionName | PJF_TM_PROJ_MEMBER | Every request; fixed task identity | No; conflicting input is unsupported |  |
| Profile Level and scope key | SITE / SITE | Every request; required UI field is derived | No; alternate scopes are unsupported |  |
| Operation | View | No explicit operation and membership_required is absent | Explicit set still requires a supplied value |  |
| Requested value | Preserve current configured value without a write | Membership intent is omitted for view | No reset to the product initial default | resolve_task_manager_site_value |
| Normalized desired code | Yes or Y becomes Y; No or N becomes N | Valid explicit set value supplied | No; preserve the explicit choice |  |
| Delivered initial configuration | No / N | Explain the seeded product default only; creation is not supported | Never use this to overwrite current state |  |
| Unrequested attributes | Preserve definition, levels and other fields; audit is server-managed | Any update | No |  |

Blank/null is rejected by input validation rather than defaulted. No dates,
numbers, workforce identities, project memberships or extra payload fields are
invented. The profile default is distinct from update-preservation policy.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.APPLY_DEFAULTS | step | 8 | apply_default | applied->PJFTM.ENFORCE_DESIGN;failure->PJFTM.HANDLE_ERROR | PJFTM.CHECK_DEPENDENCIES | stop | Apply fixed identity, intent normalization and omission preservation only |
