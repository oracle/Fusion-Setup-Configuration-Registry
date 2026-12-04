# Manufacturing Plant Data Access ERP Validation Gate

## Enforcement Order

| Task Code | Task Name | Sequence | Step | What Must Happen |
|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | 1 | Read owning ERP rules | Read the Manage Data Access for Users skill and its exact ORA_FUN_MANAGE_DATA_ACCESS_FOR_USERS registry entry; require valid, ready applicable guidance |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | 2 | Validate the prepared artifact | Evaluate the applicable ERP REST or FSM artifact rules against the final immutable archive and retained request before the SCM preview |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | 3 | Return findings to SCM gate | Aggregate the applicable ERP outcomes into this resource's rule result in the existing ordered SCM ruleResults; keep redacted failures actionable and block preview when evidence or checks fail |

## Design Rules

| Task Code | Task Name | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Current task's Data Loader validation | Error | | ERP skill/registry is unavailable, inconsistent, skipped or not ready | Stop before preview; correct the referenced ERP guidance through its owning workflow | Yes |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Converted REST assignment load | Error | | Current ERP planning or registered-schema evidence is missing, or ERP final-archive validation failed or is absent | Require successful ERP artifact validation against the exact prepared archive and archiveSha256 before preview | Yes |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | FSM assignment load | Error | | Applicable ERP FSM package, identity, context, method and handoff checks have not passed for the current prepared package and retained request | Apply the ERP FSM Task Hook workflow and require its applicable successful handoff outcome; do not apply the REST branch to FSM artifacts | Yes |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Any delegated validation | Error | | Required ERP evidence is absent, mismatched or stale; an applicable check failed or was not evaluated | Return blocked with the ERP failure in issues; do not mark passed from registry readiness, sample generation, previous approval or planning success | Yes |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Any delegated validation | Error | | Originating SCM task identity, sequence or Run Book binding was replaced with ERP identity | Keep ERP identity as rule-evaluation scope only; preserve the original SCM session context and submission attribution | Yes |

## Evaluation and Result Handling

ERP owns method selection, assignment semantics, identity/membership/context
checks, complete reconciliation, lifecycle decisions and current loader-schema
resolution. Retain their evidence for the same request and environment.

For REST writes, complete ERP planning first. MDA.REST_PREPARE_READY permits
core artifact preparation only. Before Task Hook validation, core prepares the
final immutable archive and persisted preflight under its maintenance workflow.
Evaluate MDA.REST_LOADER_CONTRACT and MDA.REST_VALIDATE_ARTIFACT using
workflow_stage=task_validation, the actual archive and archiveSha256, the
retained request, selected method, schema and current reconciliation evidence.
Read back the actual prepared DAT records under the ERP rules. Require the
successful MDA.REST_READY outcome; planning readiness alone is insufficient.
For FSM packages, apply the owning ERP package, identity, context and handoff
checks to the exact prepared package instead of the REST artifact branch.

Use ERP / Financials / Users and Security, task
ORA_FUN_MANAGE_DATA_ACCESS_FOR_USERS / Manage Data Access for Users as the
in-memory ERP rule-evaluation scope. Carry the original SCM task context,
sequence and Run Book binding separately as submission attribution. Do not
create another Run Book task or replace the persisted SCM context.

Aggregate the evaluated ERP findings into the SCM gate's ordered ruleResults
in the existing Task Hook invocation. Missing, stale or failed evidence returns
blocked with actionable issues; registry readiness, caller-supplied passed
labels and prior planning success do not establish artifact validation.
MPDA.ERP_VALIDATION may pass only after the applicable ERP artifact checks pass.
Then return MPDA.READY to build-data-load-preview with the same archive digest
in finalData.archiveSha256. No validation node submits a load or grants access.

Follow the maintenance Task Hook preview, approval and archive-verification
commands. Obtain user approval before recording it. Pass the returned
preview/approval envelope unchanged to core for the exact approved archive.
Do not reconstruct an envelope, mutate the archive, start a recursive loader,
regenerate samples at Task Hook re-entry or perform a direct assignment write.
A changed artifact or context requires fresh preparation, validation and approval.
Explicit later waivers follow the existing core override contract, retain the
original failure and reason, and never substitute for load approval.

## Sources

- [Manage Data Access for Users](../../../../erp/financials/users-and-security/manage-data-access-for-users/SKILL.md)
- [ERP task registry](../../../../erp/financials/users-and-security/manage-data-access-for-users/ora-resource/ora_rule_registry.json)
- [ERP input and artifact validation](../../../../erp/financials/users-and-security/manage-data-access-for-users/ora-resource/ora_input_validation.md)
- [ERP readiness and failure handling](../../../../erp/financials/users-and-security/manage-data-access-for-users/ora-resource/ora_error_handling.md)
- [Data Loader Task Hook](../../../../../core/data-loader/task-hook/SKILL.md)
- [Prepared artifact and approval workflow](../../../../../core/data-loader/SKILL.md)

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | MPDA.ERP_VALIDATION | step | 20 | design_enforcement | passed->MPDA.PREVIEW_GATE;blocked->MPDA.BLOCKED | MPDA.HANDOFF_INPUT | stop | Require applicable ERP validation of the exact prepared REST or FSM archive before preview; preserve core preparation and approval ownership |
