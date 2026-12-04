# Effective period failures and handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Date order violation | Report FND_CMN_END_ERLY_EQ_STRT_DATE when returned or attributable to reviewed EO validation |
| Duplicate dates/name | Report FND_CMN_OBJECT_NAME_EXISTS when returned; FSM may match existing dates rather than insert |
| Unresolved field or lookup | Retain field-specific gap; never invent acceptance, defaults or blanket unsupported-task status |
| Unknown or partial import outcome | Preserve errors and partial successes; no automatic retry or assumed transactional rollback |
| Live initiation accepted | Return initiation immediately under active Data Loader; later status uses the original identity |
| Timeout | Report environment, task, process/request id, last status, elapsed time and next-check path |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Invalid required value, shape or type | Correct exact input; rerun offline validation |
| catalog mismatch | Task or package identity mismatch | Obtain exact-task evidence |
| auth/authz | Login or privilege failure | Use routed authentication and execution safeguards; stop the invocation on a second authorization URL |
| transport/environment | Unreachable or mismatched environment | Diagnose before any retry |
| Fusion API | Service rejects request | Preserve redacted response and operation identity |
| process timeout | Status window expires | Stop; retain process id for authorized next check |
| process failed | Fusion job fails | Retrieve process log through declared route; retain partial results |
| artifact persistence | Required artifact cannot be saved | Stop before dependent operation |
| approval blocker | Exact action lacks required approval | Use active Data Loader approval contract |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Execution | Exact environment, operation, intended changes and known limits; Data Loader owns the current governed approval and persistence contract |
| Diagnostics | Persist permitted redacted status and artifact refs under project; no credentials, tokens or unauthorized sensitive values |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing Run Book or unsupported loader transport | Do not substitute direct REST, browser submission, SQL or legacy approval files |
| Import retry | No automatic mutation retry without idempotency or explicit approval. The governing Loader's one HTTP 400/27503 retry requires the exact fallback disclosure and consent in the normal approval, as described in [execution safeguards](../references/execution-safeguards.md); otherwise stop before submission |
| Cleanup | No deletion or key-changing end-date without evidenced route and approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.EXECUTION_GATE | step | 60 | execution_gate | success->SSP_EFF_PRD.DONE;failure->SSP_EFF_PRD.RETURN_ISSUES | SSP_EFF_PRD.DESIGN | stop | always |
| SSP_EFF_PRD.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | on failure |
| SSP_EFF_PRD.DONE | terminal | 70 | terminal | none | SSP_EFF_PRD.EXECUTION_GATE | stop | on success |
