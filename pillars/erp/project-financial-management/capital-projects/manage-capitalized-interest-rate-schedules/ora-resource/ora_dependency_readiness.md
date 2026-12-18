# Manage Capitalized Interest Rate Schedules dependency readiness

## Baseline Readiness

A first-use plan can start with an independently verified empty schedule set and an eligible named interest rate. Support an explicit hierarchy of None when that is the target's configured organization hierarchy type. Use the target's no-hierarchy version and All Organizations start value for the schedule and version, and resolve the multiplier organization independently. For a named hierarchy, verify the version and branch membership. In partial setup, plan only missing identities and show affected dates and retained children. Copy, deletion and clear remain held.

Accept supplied evidence only if its target and task scope match the planned operation and the relevant rows are complete. Mark downstream checks not assessed when a necessary dependency is missing. Route missing setup to its owner. Never infer that an empty, failed or incomplete export proves no rows exist.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIRS.DEPENDENCIES | decision | 2 | resolve_dependency | verified->CIRS.DEFAULTS;unresolved->CIRS.HOLD | CIRS.INPUT | stop | Check target, prerequisite and existing object evidence supplied to the plan |
