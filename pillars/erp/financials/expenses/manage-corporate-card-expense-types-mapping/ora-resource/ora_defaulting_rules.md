# Corporate Card Expense Types Mapping Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Omitted update business field | Matched baseline value | Update | No | |
| Create fields | No invented business default | Create | No | |
| Keys and audit fields | No generated user values or audit timestamps | Every request | No | |

Blank workbook cells preserve existing values on update; they never request clearing.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.DEFAULTS | step | 40 | apply_default | success->CCETM.DESIGN | CCETM.REFERENCES | stop | Preserve omitted update values; record no inferred create defaults |
