# Manage Capitalized Interest Rates defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Organization source and threshold basis | Project Owning Organization and Total CIP | New business unit detail, applicable target choices verified | No |  |
| Current period convention, method and spread | None, Simple and Spread evenly | New business unit detail, applicable target choices verified | No |  |
| Omitted update fields | Retain the current value in the proposal | Any update | No |  |

Record the origin of each value in the proposal. Omission does not authorize sending null, resetting stored configuration or applying a user-interface default to an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.DEFAULTS | step | 3 | apply_default | recorded->CIR.DESIGN | CIR.DEPENDENCIES | stop | Record only the applicable proposal defaults and preserved existing values |
