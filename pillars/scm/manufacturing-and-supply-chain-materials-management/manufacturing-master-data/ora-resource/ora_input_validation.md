# Manufacturing Plant Data Access Handoff Inputs

## Required Groups

These rows apply only to the named flat task. ERP remains the owner of assignment
semantics, method selection and validation. This resource checks the local
handoff evidence supplied by the invoking workflow and prepared Data Loader
artifact; it defines no additional Fusion lookup or mutation.

| Task Code | Task Name | Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Originating task | Generated SCM task context, exact task code/name, sequence and active project Run Book binding | Block preview | Retain the selected SCM task context; do not substitute an ERP Run Book task | Current task's Data Loader validation | |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Retained assignment request | Original normalized Grant/Revoke request, Manufacturing Plant context and exact supplied values, selected method and method-selection evidence, environment and applicable planning evidence | Block preview | Resume the ERP skill's preparation workflow for the same request and environment; never reconstruct intent or routing count from example/generated rows | Current task's Data Loader validation | |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Prepared load evidence | Final immutable archive, archiveSha256, persisted core preflight, current registered schema evidence and retained ERP request and planning evidence | Block preview | Complete core preparation and preflight before Task Validation; use the exact prepared archive and digest for ERP artifact validation and the Task Hook preview | Current task's Data Loader validation | |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | MPDA.HANDOFF_INPUT | step | 10 | validate_input | valid->MPDA.ERP_VALIDATION;invalid->MPDA.BLOCKED | none | stop | Validate the local retained request, originating SCM identity and prepared artifact evidence before ERP rule evaluation |
