# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=view, enable, disable, export, validate, or import | Stop before preview or action | Select one supported operation | Every run | |
| Fixed task identity | task_code=ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK | Stop before preview | Use the enclosing catalog-backed task identity | Every run | |
| Fusion environment | fusion_environment_context | Stop before lookup, preview, or execution | Select exactly one configured environment | Every external operation | |
| Desired setting | desired_zero_quantity_nonbillable_setting=enable or disable | Stop before change preview | Ask whether the setting should be enabled or disabled | Enable or disable | |
| Exact approval | Approval matching environment, task, PJC_ZERO_QTY_NONBILL, SITE, before state, proposed value, and operation | Stop before mutation | Display the exact preview and obtain fresh explicit approval | Immediately before delegated execution of a changed request; not read-only preview | |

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
| Enable/disable: exact definition and enabled/updatable Site resolve with one configured value or explicit absence | Satisfied | Continue to readiness and preview gates | resolve_zero_quantity_nonbill_profile |
| Enable/disable: definition is missing/ambiguous or Site is disabled/not updatable | Blocked | Stop; do not select another profile or level | resolve_zero_quantity_nonbill_profile |
| Enable/disable: desired value matches existing configured Site value | Satisfied | Return verified no-op without mutation | resolve_zero_quantity_nonbill_profile |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Fixed profile code | Require PJC_ZERO_QTY_NONBILL; reject caller override | Every run | |
| Site-only scope | Require SITE / SITE; reject Product and User scopes | View, enable, or disable | resolve_zero_quantity_nonbill_profile |
| Enable/disable mapping | Map enable to Y and disable to N only | Enable or disable | |
| Blank or null desired setting | Reject; do not treat it as disable | Enable or disable | |
| Execution ownership | Require Apps Common for direct profile CRUD and Core Data Loader for FSM import | External action | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.VALIDATE_CONTEXT | step | 1 | validate_input | valid->PJCZQ.READ_PROFILE_OPTION;invalid->PJCZQ.ERROR | none | stop | Before review, preview, export, or execution |
