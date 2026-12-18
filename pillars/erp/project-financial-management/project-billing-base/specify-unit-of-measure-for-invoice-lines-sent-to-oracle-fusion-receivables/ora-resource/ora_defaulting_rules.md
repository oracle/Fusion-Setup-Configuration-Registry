# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Operation | View both profiles | profile_uom_changes omitted or empty | No |  |
| Scope | SITE | Every accepted request | No; reject a conflicting supplied scope |  |
| Route | Common Profile Options Site create or update from confirmed state | Explicit nonempty change request | No; unsupported route blocks |  |
| Unrequested profile | Preserve current value or absence | Only one profile supplied | No |  |
| Requested UOMCode | No default | Each supplied profile | No; missing/blank/null blocks |  |

Never infer a desired value from seed EA, preparation fallback Ea, Hours, a
current configured code, another profile or a display label. Preserve exact
code case. A null value on an existing row is an observation, not absence or permission to clear. Confirmed absence plus an explicitly supplied eligible code selects create; never default a value to fill an absent row.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.APPLY_DEFAULTS | step | 8 | apply_default | applied->PJBUOM.ENFORCE_DESIGN;failure->PJBUOM.HANDLE_ERROR | PJBUOM.CHECK_DEPENDENCIES | stop | Apply request/scope routing defaults only; never default a requested code |
