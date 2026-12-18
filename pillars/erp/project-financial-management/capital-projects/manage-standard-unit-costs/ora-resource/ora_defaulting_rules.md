# Manage Standard Unit Costs defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| Standard Unit Cost | Request a positive amount | New pair without supplied amount | No |  |
| Missing amount on existing pair | Return no change | Existing pair with amount omitted | No |  |
| Currency and category structure | Derive from the confirmed target book and Fixed Assets category structure | Every proposal | No |  |

Record the origin of each value in the proposal. Omission does not authorize sending null, resetting stored configuration or applying a user-interface default to an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SUC.DEFAULTS | step | 3 | apply_default | recorded->SUC.DESIGN | SUC.DEPENDENCIES | stop | Record only the applicable proposal defaults and preserved existing values |
