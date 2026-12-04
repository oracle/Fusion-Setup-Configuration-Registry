# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile option code | PJC_DERIVE_WORK_TYPE | Every run | No | |
| Profile level and key | SITE / SITE | Every run | No | |
| Stored proposed value | Y for enable; N for disable | A nonblank explicit desired action is supplied | No | |
| Existing configured value | Preserve current value; no mutation on an exact match | Desired stored value equals current Site value | No | resolve_pjc_work_type_profile |
| Product seed | N | Never use as a requested-change default or evidence of current customer state | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.APPLY_DEFAULT | decision | 4 | apply_default | applied->PJCWT.DESIGN_GATE;not_applicable->PJCWT.DESIGN_GATE;blocked->PJCWT.ERROR | PJCWT.DEPENDENCY_READINESS | stop | For view, take not_applicable without mapping or defaulting a desired value; otherwise map only an explicit Set/enable/disable value and preserve removal/no-op semantics |
