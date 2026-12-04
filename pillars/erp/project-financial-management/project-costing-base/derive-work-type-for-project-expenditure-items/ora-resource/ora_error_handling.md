# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, identity, required reads, capability or business prerequisite fails | Stop before preview and report the unresolved fact; missing approval alone must not prevent read-only preview |
| Direct Site update has a timeout, connection failure, or uncertain response | Stop and re-read the exact SITE item; never replay PATCH automatically |
| Direct Site update succeeds | Independently re-read the exact SITE item before reporting verified completion |
| Readback differs from the approved value | Stop; persist sanitized evidence and do not issue a compensating mutation automatically |
| FSM import is requested | Route only through the declared Data Loader workflow; do not submit a direct update and an import for the same approved change |

Missing, stale or mismatched approval stops delegated execution only. Produce or
refresh the read-only preview, then obtain exact approval before any mutation.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Operation, target, desired action, fixed identity, or Site scope is invalid | Correct the input and restart validation |
| catalog_or_metadata_mismatch | Profile definition or Site capability disagrees with the fixed contract | Stop and resolve the authoritative metadata |
| authorization_or_privilege | Identity lacks the profile-value management privilege | Restore the required privilege; do not retry the write |
| transport_or_environment | Reliable read or write result cannot be established | Reconcile by exact read; do not replay PATCH |
| fusion_api_error | Fusion rejects a lookup or configured-value change | Preserve sanitized response facts and correct the request |
| approval_blocker | Execution requested without approval bound to the exact current preview | Keep execution pending; show the preview and obtain approval before delegation |
| artifact_persistence | Required run, diagnostic, or validation artifact cannot be saved | Preserve external evidence and retry persistence only |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before update approval | Target environment, task, profile code, SITE key, current value, proposed value, Site capability, and one-value update effect |
| Verified completion | Environment, operation, prior/current values, and independent readback result |
| Uncertain response | Last known value, sanitized request evidence, and required read-only reconciliation action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Profile evidence is missing, ambiguous, disabled, or not updatable | Do not infer a value, create a Site row, or select Product/User scope |
| Exact approval is missing | Do not initiate a write |
| Write result is uncertain | Do not resubmit PATCH automatically |
| Sensitive material is present | Do not persist or disclose credentials, tokens, Authorization headers, or token-cache contents |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.ERROR | step | 6 | error_handler | handled->PJCWT.ISSUES | none | continue | Any validation, lookup, dependency, design, approval, execution, verification, or persistence failure |
| PJCWT.VALIDATED | terminal | 7 | terminal | none | PJCWT.DESIGN_GATE | continue | Return verified view/no-op facts or changed-request facts ready for exact preview; this terminal proves neither approval nor mutation completion |
| PJCWT.ISSUES | terminal | 8 | terminal | none | none | continue | The request has unresolved validation, execution, or verification issues |
