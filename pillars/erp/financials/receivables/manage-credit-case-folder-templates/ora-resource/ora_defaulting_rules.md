# Credit case folder template defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Unrequested setup fields | Preserve current values | Existing header update | No |  |

Record any accepted default in the design. Obtain an explicit choice if an omission could represent a requested clear.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCFT.DEFAULTS | step | 40 | apply_default | reviewed->ARCFT.DESIGN | ARCFT.REFERENCE | stop | Disclose any default in the proposed design |
