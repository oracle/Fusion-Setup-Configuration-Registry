# Revenue policy defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Undeclared policy settings | Preserve current values | Changes to an existing policy | No |  |

Record any accepted default in the design. Obtain an explicit choice if an omission could represent a requested clear.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.DEFAULTS | step | 40 | apply_default | reviewed->ARPOL.DESIGN | ARPOL.REFERENCE | stop | Disclose any default in the proposed design |
