# Employee matching defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Lookup scope | EXM_EMP_MATCH_RULE | Every workbook | No | |
| Blank update cells | Preserve current target values | Existing code | No | |

Confirm all import-managed values against the exact FSM contract before building a candidate. Collect business intent for new entries from the workbook.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_DEFAULTS | step | 4 | apply_default | success->EMP_MATCH_DESIGN | EMP_MATCH_LOOKUP | stop | Always |
