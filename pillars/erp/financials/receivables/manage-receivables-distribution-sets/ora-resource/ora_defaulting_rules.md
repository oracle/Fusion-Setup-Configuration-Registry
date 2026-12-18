# Field ownership and omission

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Unspecified business attributes | Preserve existing baseline values | Update | No |  |
| TotalPercentDistribution | Derived by Fusion from the lines | Designing a set | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.DEFAULTS | step | 40 | apply_default | reviewed->ARDS.DESIGN | ARDS.REFERENCE | stop | Preserve omitted business fields |
