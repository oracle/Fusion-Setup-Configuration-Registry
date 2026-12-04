# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, identity, required reads, capability or business prerequisite fails | Stop before preview and report the unresolved fact; missing approval alone must not prevent read-only preview |
| Update or create has timeout, connection failure, or uncertain response | Stop and re-read the exact SITE item; never replay POST or PATCH automatically |
| Update or approved create succeeds | Independently re-read the exact SITE item before reporting verified completion |
| Readback differs from approved value | Stop and persist sanitized evidence; do not issue compensating mutation automatically |
| FSM import is requested | Route only through Core Data Loader; do not combine direct CRUD and import for the same approved change |

Missing, stale or mismatched approval stops delegated execution only. Produce or
refresh the read-only preview, then obtain exact approval before any mutation.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Operation, target, desired action, identity, or scope is invalid | Correct input and restart validation |
| catalog_or_metadata_mismatch | Definition or Site capability conflicts with fixed contract | Stop and resolve authoritative metadata |
| authorization_or_privilege | Identity cannot manage the profile value | Restore required privilege; do not retry mutation |
| transport_or_environment | Read or write outcome is not reliable | Reconcile by exact read; do not replay mutation |
| fusion_api_error | Fusion rejects lookup, update, or repair create | Preserve sanitized facts and correct request |
| approval_blocker | Execution requested without approval bound to the exact current preview | Keep execution pending; show the preview and obtain approval before delegation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before update approval | Environment, task, profile, SITE key, current value, proposed value, capability, and one-value update effect |
| Before create-repair approval | Environment, task, profile, confirmed Site absence, SITE key, proposed Y/N value, and create effect |
| Verified completion | Environment, operation, prior state, final value, and independent readback result |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Definition or Site capability is missing, ambiguous, disabled, or non-updatable | Do not infer state, create a definition, enable a level, or select Product/User |
| Exact approval is missing | Do not initiate create or update |
| Mutation outcome is uncertain | Do not resubmit automatically |
| Sensitive material is present | Do not persist or disclose credentials, tokens, Authorization headers, or token-cache contents |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.ERROR | step | 6 | error_handler | handled->PJCZQ.ISSUES | none | continue | Any validation, lookup, dependency, design, approval, execution, verification, or persistence failure |
| PJCZQ.VALIDATED | terminal | 7 | terminal | none | PJCZQ.DESIGN_GATE | continue | Return verified view/no-op facts or changed-request facts ready for exact preview; this terminal proves neither approval nor mutation completion |
| PJCZQ.ISSUES | terminal | 8 | terminal | none | none | continue | Request has unresolved validation, execution, or verification issues |
