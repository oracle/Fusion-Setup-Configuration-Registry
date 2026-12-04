# Labor Costing Rule Dependencies


## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current rule and references | Verify exact state before proposing a write |
| 2 | Costing method conversion | Resolve the supplied method meaning to its native target code when applicable |
| 3 | Overtime task-number conversion | Resolve only the project/task names needed to derive native ElementNumber; pass name-only references through to Fusion |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| LCR.CURRENT | New-rule absence and complete baseline | Yes | Every new-rule create | Verify | Same-target native task export | find_labor_rule_context | Establish new-name absence and unrelated-state preservation; no upsert permission | Require complete own populated export; incomplete reads cannot prove absence | New-name absence, all parent/child baseline rows and original metadata |
| LCR.METHOD | Labor costing method lookup | Conditional | Explicit method supplied or create-only method policy applied during preparation | Verify | Target standard lookup | resolve_labor_costing_method | Native FSM stores a code and its target meaning; default policy never supplies a hardcoded code | Resolve effective meaning/code dynamically; hold ambiguity/incomplete reads | Verified CostingMethod, LookupCode, Meaning and LookupType tuple plus original presence/default provenance |
| LCR.DEFAULT | Task number derived from project and task names | Conditional | Default assignment has a supplied nonblank task | Verify | Target project/task name-to-number response | resolve_overtime_default | Native ElementNumber requires conversion only for supplied task; BU/project-only shapes retain blank Name1/ElementNumber | Require BU and project for supplied task, resolve within exact project and hold conversion failure. Blank task skips conversion; blank project also leaves Name blank. No ID/number request or first-match substitution | Supplied names and derived TaskNumber only for task branch; paired blank task/number for other branches |

## Task Nodes


Evaluate dependencies for every selected row in the same verified target environment. A missing or failed applicable state/conversion check stops that dependent load; no task-specific skipped-lookup mode is supported. Unused child conversions do not block a parent without children.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCR.DEPENDENCIES | step | 3 | resolve_dependency | resolve->LCR.REFERENCES | LCR.DEFAULTS | stop | Locally valid proposal |
