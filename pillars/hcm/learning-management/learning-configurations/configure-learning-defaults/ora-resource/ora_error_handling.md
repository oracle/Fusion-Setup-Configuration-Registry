# Configuration execution gate and recovery

## Calendar Templates branch

For Calendar Templates require all preceding LCD nodes to pass against the captured calendar rows, verified Site profile Yes, current template baseline, supported registered update/translation operations and operation-specific access. Bind Core Data Loader to the existing Configure Learning Defaults task; do not introduce a new task identity. Use the retained session's single final approval and never substitute browser/direct REST writes. After accepted initiation automatically monitor the original receipt, then read back each attempted recipient-language-format plus preserved counterparts. Compare plain line breaks exactly and rich content/tokens semantically. Report Confirmed saved, Failed or Outcome unknown per target and profile step; preserve independent successes. Timeout requires reconciliation before any freshly approved retry, never write replay or automatic rollback. Future events use changes; existing activity updates remain separately requested.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Ready for preview | Require passed input, current metadata/reference and design checks plus operation-specific role-access evidence; return validated captured delta to Core Data Loader for its one approval |
| Input validation or catalog mismatch | Identify only affected fields and correct before preview; do not replace unsupported values with guessed defaults |
| Auth/authz or transport/environment failure | Use core recovery; a successful GET alone does not prove update privilege |
| Fusion API or process failed | Report load errors and verified partial results; never claim the whole configuration applied |
| Process timeout | Report environment, request ID, last status and elapsed time; resume status lookup on the original request |
| Readback or artifact persistence failure | Mark unverified or artifact persistence failure separately from the server result; do not replay a write |
| Approval blocker | Stay in preview; do not submit or treat file contents as approval |
| Uncertain mutation | No automatic retry; inspect original receipt/current values before proposing a newly approved delta |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Configuration update | No direct REST mutation, create/delete, automatic ESS job, registration editing, privilege grant or restoration of an entire old snapshot |
| Diagnostics | No credentials, tokens, private keys or customer-sensitive payloads in tracked or project artifacts |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCD.GATE | step | 5 | execution_gate | pass->LCD.DONE;fail->RETURN_ISSUES | LCD.COORDINATE | stop | Selected configuration update |
| LCD.DONE | terminal | 6 | terminal | none | LCD.GATE | stop | Validated update returned to loader |
| RETURN_ISSUES | terminal | 7 | terminal | none | none | stop | Validation failed |
