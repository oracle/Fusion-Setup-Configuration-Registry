# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=view, enable, disable, export, validate, or import | Stop before preview or action | Select one supported operation | Every run | |
| Fixed task identity | task_code=PJC_DERIVE_BILLABLE_STATUS_OF_EXPENDITURE_ITEMS_FROM_WORK_TYPE | Stop before preview | Use the enclosing catalog-backed task identity | Every run | |
| Fusion environment | fusion_environment_context | Stop before lookup, preview, or execution | Select one configured environment | Every external operation | |
| Desired setting | desired_work_type_billability_setting=enable or disable | Stop before change preview | Ask whether the setting should be enabled or disabled | Enable or disable | |
| Exact approval | Approval matching environment, both profile states, task, Site scope, current value, and proposed value | Stop before mutation | Display exact preview and obtain fresh explicit approval | Immediately before delegated execution of a changed request; not read-only preview | |

## Operation Applicability

Select the requested operation first. View reports the exact observed values,
verified configured-value absence and capability flags without a desired value,
management privilege or mutation approval. Failed, incomplete, ambiguous or
wrong-target reads remain blockers, never proof of absence. Writable capability
and exact change approval apply only to a proposed mutation. Export, validate
and import follow the manifest's FSM workflow and its own inputs and gates.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Enable/disable: billability profile and existing Site value resolve with enabled/updatable capability; enable also requires prerequisite Y | Satisfied | Continue to readiness gates | resolve_work_type_billability_profiles |
| Enable/disable: billability profile, Site value or capability is missing, ambiguous, disabled or non-updatable | Blocked | Stop; do not select another profile or level | resolve_work_type_billability_profiles |
| Enable request and PJC_DERIVE_WORK_TYPE is not Y | Blocked | Hold the request; do not change the prerequisite implicitly | resolve_work_type_billability_profiles |
| Desired value matches configured billability Site value | Satisfied | Return verified no-op without mutation | resolve_work_type_billability_profiles |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Fixed profile code | Require PJC_DERIVE_BILL_WORK_TYPE | Every run | |
| Site-only scope | Require SITE / SITE; reject Product and User | View, enable, or disable | resolve_work_type_billability_profiles |
| Enable/disable mapping | Map enable to Y and disable to N only | Enable or disable | |
| Blank/null desired setting | Reject; do not interpret as disable | Enable or disable | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.VALIDATE_CONTEXT | step | 1 | validate_input | valid->PJCBILL.READ_PROFILES;invalid->PJCBILL.ERROR | none | stop | Before review, preview, export, or execution |
