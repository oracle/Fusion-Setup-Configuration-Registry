# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile option code | PJC_DERIVE_BILL_WORK_TYPE | Every run | No | |
| Profile level/key | SITE / SITE | Every run | No | |
| Stored proposed value | Y for enable; N for disable | Explicit nonblank request | No | |
| Existing value | Preserve; no-op on exact match | Desired equals current value | No | resolve_work_type_billability_profiles |
| Product seed | N | Never use as current-state evidence or a requested-change default | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.APPLY_DEFAULT | decision | 4 | apply_default | applied->PJCBILL.DESIGN_GATE;not_applicable->PJCBILL.DESIGN_GATE;blocked->PJCBILL.ERROR | PJCBILL.DEPENDENCY_READINESS | stop | For view, take not_applicable without mapping or defaulting a desired value; otherwise map only an explicit Set/enable/disable value and preserve removal/no-op semantics |
