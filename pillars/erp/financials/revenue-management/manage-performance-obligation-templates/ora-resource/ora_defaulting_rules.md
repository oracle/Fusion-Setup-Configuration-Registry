# Performance obligation templates: defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Unspecified existing attributes | Preserve baseline | partial update | No |  |
| Create inputs | Request unresolved values | create | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.DEFAULTS | step | 40 | apply_default | success->POT.DESIGN;failure->POT.RETURN_ISSUES | POT.DEPENDENCIES | stop | always |
