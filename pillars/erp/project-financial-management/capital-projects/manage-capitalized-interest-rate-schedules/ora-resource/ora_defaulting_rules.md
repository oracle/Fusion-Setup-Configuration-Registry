# Manage Capitalized Interest Rate Schedules defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Version hierarchy and start organization | Inherit the resolved schedule selections, including the resolved no-hierarchy values when the schedule uses None | New version with no override | No |  |
| Hold from Build | No for a new version. A new version starts unbuilt. | New version with no explicit hold | No |  |
| Omitted existing fields or children | Record preservation intent against current state | Update proposal | No |  |

Record the origin of each value in the proposal. Omission does not authorize sending null, resetting stored configuration or applying a user-interface default to an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIRS.DEFAULTS | step | 3 | apply_default | recorded->CIRS.DESIGN | CIRS.DEPENDENCIES | stop | Record only the applicable proposal defaults and preserved existing values |
