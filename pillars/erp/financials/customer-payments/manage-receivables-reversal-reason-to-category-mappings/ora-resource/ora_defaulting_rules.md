# New mapping defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnableFlag | Y | Enabled omitted on a new row, matching the checked UI default | No | |
| PaymentStandard | Empty CSV cell | Payment Standard omitted, matching the empty new-row field | No | |

Reason and category require explicit choices. Preserve an explicit No even when other rows are enabled. An established payment standard may be useful for a bank rejection workflow. Never infer its identifier or category from another row in an export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.DEFAULT | step | 10 | apply_default | applied->RMAP.INPUT;failure->RMAP.ERROR | none | stop | Record defaults only for omitted optional values in the current requested rows |
