# Revenue scheduling rule defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Fixed schedule percentage distribution | Equal across the defined periods | Creating a fixed schedule when the implementor accepts the product default | No |  |

Record any accepted default in the design. Obtain an explicit choice if an omission could represent a requested clear.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARSCH.DEFAULTS | step | 40 | apply_default | reviewed->ARSCH.DESIGN | ARSCH.REFERENCE | stop | Disclose any default in the proposed design |
