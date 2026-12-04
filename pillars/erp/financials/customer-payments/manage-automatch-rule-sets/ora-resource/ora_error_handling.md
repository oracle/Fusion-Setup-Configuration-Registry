# Preview and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input or design fails | Report the set, field or string side and position, entered value, violated rule and missing decision. Retain valid inputs. |
| Reference set unknown or duplicate name | Return the exact business identity and evidence. Request a different name for CREATE or resolve the set. Never convert the request to an update. |
| REST cannot establish absence | Persist a redacted primary receipt and automatically evaluate a fresh same-target FSM DATA export. A qualified empty primary response ends duplicate checking. |
| Package fails validation | Report member, key and field difference. Rebuild from the verified target template. Invalidate prior preview when bytes or target change. |
| Import fails or times out | Persist original process ID, last status, elapsed time, log when available, redacted error and safe next check. Reconcile partial results per header and child before any retry. |

## Error Class Mapping

| Error Class | Situation | Response |
|---|---|---|
| input_validation or catalog_mismatch | Bad design, incorrect task flags, wrong schema or reference mismatch | Correct inputs or obtain a compatible target template |
| auth/authz or transport/environment | Wrong audience, privilege, visibility or transport failure | Use the owning client's bounded read retry, then the recorded fallback when applicable |
| fusion_api, process_timeout or process_failed | Target rejection, unknown completion or failed process | Follow the original job and reconcile before considering resubmission |
| artifact_persistence or approval_blocker | Evidence lost, candidate changed, approval missing | Repair persistence or renew Data Loader approval for the precise target and bytes |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target, task, SetCode, Name, Active, both dates including same-day expiry, all thresholds, lookback days, three weights and total, optional exceptions, ordered lines and both expressions. Show defaults, duplicate source and time, counts and candidate hash. |
| Concurrency | A duplicate read and a later FSM import are separate operations. RODS can lag and the import resolves alternate keys. Qualify freshness before building the preview. At submission verify the retained artifact and approval binding as Data Loader requires. A changed target or candidate requires a new preview. |
| Completion | Require terminal successful import and matching fresh target data. Compare every requested header field and both complete ordered lists. Exclude session audit values. Report missing, unexpected and mismatched rows per name. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Existing name, ambiguous scope or incomplete source | Never treat failed lookup as absence or replay an export as the candidate |
| Failed or uncertain import | Never resubmit blindly or delete partial rows to compensate |
| Changed payload or destination | Never reuse approval for different bytes or another environment |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.GATE | decision | 80 | execution_gate | ready->AM.READY;blocked->AM.ERROR | AM.PACKAGE | stop | Return validated candidate and ordered results to Data Loader for its approval preview |
| AM.ERROR | step | 90 | error_handler | handled->AM.ISSUES | none | stop | Record failure class, evidence and resume action |
| AM.ISSUES | terminal | 100 | terminal | none | none | stop | Return actionable issues |
| AM.READY | terminal | 110 | terminal | none | AM.GATE | stop | Return success to the owning Task Hook |
