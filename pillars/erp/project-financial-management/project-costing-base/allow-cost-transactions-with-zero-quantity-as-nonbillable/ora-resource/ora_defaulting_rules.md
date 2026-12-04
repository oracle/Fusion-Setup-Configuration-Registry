# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile option code | PJC_ZERO_QTY_NONBILL | Every run | No | |
| Profile level and key | SITE / SITE | Every run | No | |
| Stored proposed value | Y for enable; N for disable | A nonblank explicit desired action is supplied | No | |
| Existing configured value | Preserve; return no-op when it matches desired state | Existing Site value matches request | No | resolve_zero_quantity_nonbill_profile |
| Product seed | N | Never use as customer current-state evidence or a requested-change default | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.APPLY_DEFAULT | decision | 4 | apply_default | applied->PJCZQ.DESIGN_GATE;not_applicable->PJCZQ.DESIGN_GATE;blocked->PJCZQ.ERROR | PJCZQ.DEPENDENCY_READINESS | stop | For view, take not_applicable without mapping or defaulting a desired value; otherwise map only an explicit Set/enable/disable value and preserve removal/no-op semantics |
