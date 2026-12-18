# Manage Capitalized Interest Rates dependency readiness

## Baseline Readiness

A first-use proposal may start from a verified empty rate set. It still needs eligible posting expenditure type, business unit and supplied or verified delivered choices. For partial setup, plan a missing detail or exclusion only within the intended rate and business unit, retain other rows, and do not reset previous selections.

Accept supplied evidence only if its target and task scope match the planned operation and the relevant rows are complete. Mark downstream checks not assessed when a necessary dependency is missing. Route missing setup to its owner. Never infer that an empty, failed or incomplete export proves no rows exist.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.DEPENDENCIES | decision | 2 | resolve_dependency | verified->CIR.DEFAULTS;unresolved->CIR.HOLD | CIR.INPUT | stop | Check target, prerequisite and existing object evidence supplied to the plan |
