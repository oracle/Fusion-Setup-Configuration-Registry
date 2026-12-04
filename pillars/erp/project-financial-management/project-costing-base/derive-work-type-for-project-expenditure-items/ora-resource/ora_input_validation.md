# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=view, enable, disable, export, validate, or import | Stop before preview or external action | Select one supported operation | Every run | |
| Fixed task identity | task_code=PJC_DERIVE_WORK_TYPE_FOR_PROJECT_EXPENDITURE_ITEMS | Stop before preview | Use the enclosing catalog-backed task identity | Every run | |
| Fusion environment | fusion_environment_context | Stop before lookup, preview, or execution | Select exactly one configured target environment | View, enable, disable, export, validate, or import | |
| Desired setting | desired_work_type_derivation=enable or disable | Stop before a change preview | Ask whether derivation should be enabled or disabled | Enable or disable | |
| Exact update approval | Approval matching environment, task, PJC_DERIVE_WORK_TYPE, SITE, current value, and proposed value | Stop before mutation | Display the exact preview and obtain fresh explicit approval | Immediately before delegated execution of a changed request; not read-only preview | |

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
| Enable/disable: exact definition and existing Site value resolve with enabled/updatable capability | Satisfied | Continue to dependency and design gates | resolve_pjc_work_type_profile |
| Enable/disable: definition or Site value is absent, ambiguous, disabled or not updatable | Blocked | Stop; do not select a different profile or level | resolve_pjc_work_type_profile |
| Enable/disable: desired value equals the configured Site value | Satisfied | Return a verified no-op without a mutation | resolve_pjc_work_type_profile |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Fixed profile code | Require PJC_DERIVE_WORK_TYPE; reject a caller override | Every run | |
| Site-only scope | Require SITE / SITE; reject Product and User scope | View, enable, or disable | resolve_pjc_work_type_profile |
| Enable/disable mapping | Map enable to Y and disable to N only | Enable or disable | |
| Blank or null desired setting | Reject; never treat blank or null as disable | Enable or disable | |
| Execution ownership | Require core.fusion-api.apps-common.profile-options for direct configured-value access and core.data-loader for FSM import | External action | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.VALIDATE_CONTEXT | step | 1 | validate_input | valid->PJCWT.READ_PROFILE_OPTION;invalid->PJCWT.ERROR | none | stop | Before review, preview, export, or execution |
