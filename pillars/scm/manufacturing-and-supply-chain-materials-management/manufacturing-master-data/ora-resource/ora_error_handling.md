# Manufacturing Plant Data Access Preview Gate

## Disclosure Rules

| Task Code | Task Name | Gate | What Must Be Shown |
|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Before preview | Applicable ERP validation passed for the exact prepared REST or FSM archive and retained request; planning alone or a skipped check is insufficient |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Missing or failed ERP validation | Report the affected assignment scope, sanitized ERP issue and next action; state that submission has not occurred |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Validation complete | Return the ordered SCM rule results to the current Task Hook preview; do not claim submission, grant completion or effective access |

## Refusal Rules

| Task Code | Task Name | Situation | What Must Not Happen |
|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Missing, failed or mismatched retained request, environment, schema or prepared artifact evidence | Do not return passed, accept skipped validation, infer a valid assignment, or alter supplied values |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Missing ERP guidance or unsuccessful applicable ERP handoff outcome | Do not fall back to another method, a direct Fusion write or a second Data Loader session |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | Corrected request, target or source | Do not reuse stale validation or approval; return to the owning preparation workflow for a fresh prepared artifact |

Apply the existing ERP failure classifications and redaction rules. Preserve
actionable failures in the SCM resource's normal issues without credentials,
opaque identifiers or raw payloads. No external action or retry is owned here.
An explicit later waiver follows core's existing override contract and remains
visible as overridden; it never establishes that the ERP check passed.

MPDA.PREVIEW_GATE is ready only when the handoff inputs and the applicable
ERP artifact checks succeeded in this evaluation. Return blocked otherwise.
The maintenance workflow requires the prepared archive and archiveSha256 before
preview. A changed artifact requires fresh validation and approval. A ready
outcome permits only the current Task Hook preview and its separate approval
step. Neither terminal node submits or polls a load.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | MPDA.PREVIEW_GATE | step | 30 | execution_gate | ready->MPDA.READY;blocked->MPDA.BLOCKED | MPDA.ERP_VALIDATION | stop | Require successful applicable ERP validation of the exact prepared archive before the normal Task Hook preview and separate approval |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | MPDA.READY | terminal | 40 | terminal | none | MPDA.PREVIEW_GATE | stop | Return validation success only to the current Data Loader preview and approval workflow |
| ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS | Manage Manufacturing Plant Data Access for Users | MPDA.BLOCKED | terminal | 50 | terminal | none | none | stop | Return missing or failed validation evidence without preview or submission |
