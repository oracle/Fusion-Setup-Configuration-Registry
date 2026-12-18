# Preview, failure and reconciliation

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Missing or invalid inputs | Return per-row field errors before candidate generation. Keep accepted answers for the next attempt. |
| Duplicate or coverage unknown | Identify the proposed Name and the evidence class. Block preview until every key is clear. |
| Wrong task, scope, target or archive shape | Block with the offending contract and ask for current evidence or a corrected package. |
| Target comparison failed, has conflicting keys or cannot verify all candidate rows | Block preview. Preserve the process ID and row findings. Correct the design or obtain complete evidence by comparing the exact candidate against the selected target. |
| Candidate or target changes, or concurrent-write control is unavailable or lapses | Invalidate affected evidence and any existing preview. Establish the control and complete a new target comparison before seeking new Data Loader approval. If submission already occurred, monitor and reconcile the existing job. |
| Upload accepted or job running | Record initiation and monitor through Data Loader. |
| Timeout or unknown result | Report target, task and process or request ID, elapsed time, last status and the owning status-check path. Resume polling the existing job. |
| Partial or failed import | Retrieve the owning status and available ProcessLog, reconcile the target and retain partial results. Only consider another approved CREATE for names conclusively still absent. |

## Error Classifications

| Failure | Category |
| --- | --- |
| Invalid inputs or duplicate key | input validation |
| Task, template or view mapping differs | catalog mismatch |
| Missing authorization | auth/authz |
| Failed source access or incomplete proof | transport/environment |
| Import errors and terminal process failure | Fusion API or process failed, according to the reported stage |
| Status unavailable beyond the polling bound | process timeout |
| Candidate cannot be published safely | artifact persistence |
| Data Loader write approval absent | approval blocker |

## Disclosure Rules

Keep exact tenant values and receipts in the active project. Retain the target,
task, process IDs, archive fingerprints and per-row outcomes. Exclude secrets
and tokens from diagnostics. A successful terminal job still needs task data
readback. Reconcile the parent values and explicitly requested translations.
Account for target-generated language copies without treating them as requested
children.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.GATE | decision | 90 | execution_gate | ready->SM.READY;blocked->SM.ERROR | SM.PACKAGE | stop | Bind the successful rule results, exact archive digest, source-only comparison receipt and active concurrency control to the Data Loader preview |
| SM.ERROR | step | 100 | error_handler | handled->SM.BLOCKED | none | stop | Persist classified findings and return the safe resume point |
| SM.BLOCKED | terminal | 110 | terminal | none | none | stop | Stop with actionable findings |
| SM.READY | terminal | 120 | terminal | none | SM.GATE | stop | Return the validated candidate to Data Loader for its approval flow |
