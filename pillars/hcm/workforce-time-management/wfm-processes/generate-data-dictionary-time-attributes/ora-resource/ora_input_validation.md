# Input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target environment | fusion_environment_context | Block preview | Supply the configured target environment | Every ESS request | |
| Include Payroll Time Type | include_payroll_time_type | Apply default | Use the documented default | Every ESS request | |
| Legislative Data Group scope | Optional ldg_scope equals all or specific; optional LDG name or ID | Apply documented scope default | Do not ask for a scope choice when no LDG input is supplied | Every ESS request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Include Payroll Time Type is Y or N | Accept only Y or N; any other supplied value blocks preview | A value is supplied | |
| All LDGs selection | Set display.attribute4.value to null; include submit.argument4 with paramType STRING and JSON value null, not the string "null" or an empty string | ldg_scope is all | |
| Specific Legislative Data Group selection | Require an LDG name or ID; ask only when the specific selection has no value. Resolve supplied values without forcing another selection; do not use the display value as the ESS argument | ldg_scope is specific | resolve_legislative_data_group |
| LDG scope enum | Reject supplied scopes other than all or specific; an invalid scope must not receive a default | A scope is supplied | |
| Conflicting LDG input | Block preview and ask the user to resolve the conflict | Explicit all scope is supplied with a specific LDG name or ID | |
| Scheduler parameter types | Require submit.argument1 and submit.argument4 exactly once, both with paramType STRING; for specific scope, the resolved LDG ID value must be a string | Every resolved payload | |
| Unsupported Scheduler arguments | Omit submit.argument2 and submit.argument3; do not create blank or additional arguments | Every resolved payload | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDL.DDTA.VALIDATE_INPUTS | decision | 10 | validate_input | valid->TDL.DDTA.APPLY_DEFAULT;invalid->RETURN_ISSUES | none | stop | Every ESS request |
