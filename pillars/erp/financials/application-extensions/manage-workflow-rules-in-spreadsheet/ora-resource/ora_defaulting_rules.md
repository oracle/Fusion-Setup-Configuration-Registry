# SRC defaults

Sources: [selection procedure](../references/steps/select-context.md), [upload registration](../references/steps/upload-registration.md), and [ESS contract](../examples/ess-contract.json). These are implementation defaults, not inferred business approval policy.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| template | Selected profile's maintained Basic Template | Assisted preparation omits template | No; validate an explicitly supplied template and pin its identity | resolve_basic_template |
| activeFlag | false | Creating the rule-upload record | No; activation is outside this task's delivery boundary | |
| category | FUN_WF_ZIP | Native workbook-plus-JSON attachment | No; reject other categories instead of falling back | |
| job definition | CreateWorkflowRules in oracle/apps/ess/financials/commonModules/workflow/setup | Bundled ESS contract applies; exact plan matches its application/product and ordered STRING parameters | No; changed bindings require a maintained contract update, not user certification | |

Business units, approvers, amounts, currencies, conditions and workflow identity have no fallback defaults. Missing policy intent remains an input or design blocker.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.DEFAULTS | step | 30 | apply_default | applied->SRC.DEPENDENCIES;conflict->SRC.ERROR | SRC.LOOKUPS | stop | Apply only defaults relevant to the selected stage |
