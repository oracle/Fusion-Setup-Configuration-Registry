# Approval Limit Errors and Execution Gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business choices | Return MISSING with one consolidated question and preserved intake |
| AR_NO_SELF_APPR_LIMIT | Report self-maintenance prohibition; do not switch credentials or try another transport to bypass it |
| AR_SU_APPV_LIMIT_DUP | Stop CREATE for the existing triple; never retry with a new reason or changed amounts |
| AR_SU_VAL_FROM_TO_AMT | Minimum exceeds maximum; ask for corrected explicit bounds |
| AR_ATTR_NOT_EXISTS_TARGET_INS | Username resolution in FSM found zero/multiple matches; preserve row diagnostics and any successful rows |
| REST duplicate source unavailable or failed | Record exact failure and delegate the full task FSM fallback; no guessed request or false zero |
| Failed/partial fallback | Remain unknown and block CREATE; historical attachment cannot repair absence evidence |
| Target metadata or DFF drift | Stop before preview and obtain reviewed contract; never fill invented fields |
| Uncertain or partial import | Persist per-row results and process log; reconcile before any retry; no automatic replay |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing values, invalid decimals, unsupported choice | Correct intake and revalidate affected rows |
| catalog_or_metadata_mismatch | Wrong task/BO, package shape or changed release contract | Resolve through owning catalog/template workflow |
| auth_expired_or_invalid | Cached token rejected | Owning auth provider may refresh once; changed principal requires requalification |
| authorization_or_privilege | Required read/write access remains unavailable after refresh | Stop and resolve target privileges; never infer missing data from denied access |
| transport_or_environment | Connectivity, endpoint deployment or incomplete response | Preserve evidence; only documented recoverable read retries |
| fusion_api_error | Oracle validation or HTTP operation failure | Preserve sanitized service error and affected row |
| process_timeout | Shared export or loader polling window exhausted | Stop and report task, environment, process ID, last status, elapsed wait and owning next-check command |
| process_failed | Terminal failed/warning/partial export or import | Retrieve ProcessLog through owning provider; disclose successful and failed rows |
| artifact_persistence | Unsafe path, overwrite, missing archive or failed evidence write | Stop before next side effect; choose new project-contained path |
| approval_blocker | Exact validated artifact lacks required approval | Return to Data Loader preview; do not submit |

Use the selected provider's bounded timeouts. For shared task exports use a
300-second maximum wait and 15-second interval; on timeout do not resubmit or
continue polling without the provider's prescribed user-requested next check.
Retry only known recoverable reads and the owning client's one rejected-cache
refresh. Never automatically retry POST, PATCH, DELETE, import, ESS or loader
submission. No task-local authentication, HTTP, retry or ZIP engine is added.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before creation approval | Exact environment/operator, recipient, activity, currency, both signed bounds, NA/N defaults, DFFs, duplicate-source receipt/as-of, warnings and immutable artifact fingerprint |
| Failure | Task, stage/node, failure class, affected input rows, sanitized error, evidence locations and one safe next step |
| Completion | Initiated versus terminal success versus reconciled creation; verified rows, partial successes and unresolved values |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unapproved or changed candidate | No UCM upload or import; Data Loader owns immutable approval binding |
| Self-maintenance blocked | No identity spoofing, direct database write or alternate endpoint bypass |
| Missing duplicate authority | No guessed empty result, fabricated REST call or template-as-data substitution |
| Sensitive diagnostics | No credentials, tokens, private keys, full private user responses or customer export rows in tracked files |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APL.EXECUTION_GATE | decision | 90 | execution_gate | ready->APL.READY_FOR_LOADER;blocked->APL.HANDLE_ERROR | APL.ENFORCE_DESIGN | stop | Return validated task results to Data Loader Task Hook for final immutable preview; this gate does not submit or grant approval |
| APL.HANDLE_ERROR | step | 100 | error_handler | reported->APL.RETURN_ISSUES | none | stop | Classify and disclose the reached failure without retrying a mutation |
| APL.RETURN_ISSUES | terminal | 110 | terminal | none | APL.HANDLE_ERROR | stop | Return MISSING, UNSUPPORTED or FAILED with blockers, evidence and safe resume stage |
| APL.READY_FOR_LOADER | terminal | 120 | terminal | none | APL.EXECUTION_GATE | stop | Task validation passed; caller continues the separately governed Data Loader workflow; no creation is claimed |
