# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile level and item key | SITE | Every request | No | |
| operation | view | Operation and desired value are both omitted | No | |
| allow_future_people | None. Require an explicit value for set. | Set request | No | |

Normalize Yes or Y to Y and No or N to N from the delivered PJF_YES_NO
mapping. The delivered Site value Y is seed data and has no role in choosing
the requested value.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.NORMALIZE_VALUE | step | 7 | apply_default | applied->PJFFUTURE.ENFORCE_DESIGN;blocked->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.CHECK_DEPENDENCIES | stop | Carry the fixed scope and normalize only the expressly supplied value |
