# Manage Standard Unit Costs dependency readiness

## Baseline Readiness

A greenfield plan can start with no costs for a verified asset book and category. Missing book, ledger, category or category structure belongs to Fixed Assets setup and holds the affected pair. An existing unrelated pair stays untouched. Existing identity changes, delete and cost clearing remain held.

Accept supplied evidence only if its target and task scope match the planned operation and the relevant rows are complete. Mark downstream checks not assessed when a necessary dependency is missing. Route missing setup to its owner. Never infer that an empty, failed or incomplete export proves no rows exist.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SUC.DEPENDENCIES | decision | 2 | resolve_dependency | verified->SUC.DEFAULTS;unresolved->SUC.HOLD | SUC.INPUT | stop | Check target, prerequisite and existing object evidence supplied to the plan |
