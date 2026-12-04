# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, identity, required reads, capability or business prerequisite fails | Stop before preview and report the unresolved fact; missing approval alone must not prevent read-only preview |
| Update returns timeout or uncertain response | Stop and read exact Site item; never replay PATCH automatically |
| Update succeeds | Independently re-read exact Site value and prerequisite before reporting configuration completion |
| Readback differs from requested state | Stop and preserve sanitized evidence; do not compensate automatically |
| FSM import is requested | Use Core Data Loader only; do not combine direct update and import for one change |

Missing, stale or mismatched approval stops delegated execution only. Produce or
refresh the read-only preview, then obtain exact approval before any mutation.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Operation, target, desired setting, identity, or scope invalid | Correct input and restart validation |
| catalog_or_metadata_mismatch | Definition/capability conflicts with fixed contract | Stop and resolve authoritative metadata |
| authorization_or_privilege | Identity cannot manage profile value | Restore privilege; do not retry mutation |
| transport_or_environment | Read/write outcome not reliable | Reconcile by exact read; do not replay mutation |
| fusion_api_error | Fusion rejects lookup or update | Preserve sanitized facts and correct request |
| approval_blocker | Execution requested without approval bound to the exact current preview | Keep execution pending; show the preview and obtain approval before delegation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before update approval | Environment, task, profile, SITE, current/proposed value, Site capability, and prerequisite state |
| Blocked enable | Current prerequisite value and that the task will not alter it automatically |
| Verified completion | Environment, operation, prior/final Site value, prerequisite state, and independent readback result |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Prerequisite is not Y for enable | Do not enable it implicitly or claim effective runtime derivation |
| Scope is not enabled/updateable Site | Do not choose Product/User or change a level definition |
| Exact approval is missing | Do not initiate PATCH |
| Mutation outcome is uncertain | Do not resubmit automatically |
| Sensitive material is present | Do not persist or disclose credentials, tokens, Authorization headers, or token-cache contents |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.ERROR | step | 6 | error_handler | handled->PJCBILL.ISSUES | none | continue | Any validation, lookup, dependency, design, approval, execution, verification, or persistence failure |
| PJCBILL.VALIDATED | terminal | 7 | terminal | none | PJCBILL.DESIGN_GATE | continue | Return verified view/no-op facts or changed-request facts ready for exact preview; this terminal proves neither approval nor mutation completion |
| PJCBILL.ISSUES | terminal | 8 | terminal | none | none | continue | Request has unresolved validation, execution, or verification issues |
