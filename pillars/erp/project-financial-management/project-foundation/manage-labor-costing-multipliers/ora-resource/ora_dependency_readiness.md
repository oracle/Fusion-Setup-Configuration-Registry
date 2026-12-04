# Labor Costing Multiplier Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current multiplier state | Establish identity, all same-name periods and repeat-request status |
| 2 | Downstream references | Establish use before a rename/delete/value/date change |
| 3 | Documented executor workflow | Require the installed Data Loader and export workflows to support the requested handoff before executing it; never add a framework dependency by importing its internals |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| current_state | Current multipliers | Yes | Every proposal or repeat | Verify | Current populated same-task FSM export | find_labor_multiplier_current_state | Require wholly unused name and reconcile repeats | Request the documented task export workflow, verify target/process evidence and inspect all same-name periods before preparation | Exact name absence and same-name periods; after import exact independent readback |
| downstream_use | Overtime rule, task and expenditure use | Conditional | Rename, delete or value/date change | Verify | Current target | find_labor_multiplier_references | Usage restricts operations and affects impact review | Resolve every reference class before evaluating a change | Referenced state and use classes |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verified | Declared current read succeeds with complete scope | Read only through the active certified workflow; no prerequisite creation |
| Missing or ambiguous | Exact identity or current state cannot be established | Hold and correct scope; do not overwrite or infer absence |
| Unsupported operation | Requested branch needs an existing-row reference/read contract | No; hold branch and re-author before execution |
| Workflow unavailable | The selected framework workflow cannot provide the required validation, approval, status or export evidence | Hold the affected stage and report the missing documented capability; no internal-function call, framework modification or alternate route |

## Downstream Handoff

Creating a multiplier alone does not require an overtime expenditure type or a labor costing rule. For later consumption, the owning Manage Labor Costing Rules task verifies an expenditure type with the Overtime class and uses a created, independently verified multiplier. Those dependent objects are not created or sequenced by this task's registry.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.DEPENDENCIES | decision | 3 | resolve_dependency | applicable->LCM.REFERENCES;missing->LCM.ISSUES | LCM.DEFAULTS | stop | Evaluate applicable reads and ownership without creating prerequisites |
