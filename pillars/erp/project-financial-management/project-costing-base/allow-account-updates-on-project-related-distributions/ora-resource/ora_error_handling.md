# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, identity, required reads, capability or business prerequisite fails | Stop before preview and report the unresolved fact; missing approval alone must not prevent read-only preview |
| Create, update, or delete response is uncertain | Stop and read exact Site/User identity; never replay automatically |
| User removal succeeds | Verify User-row absence and the preserved Site fallback |
| Persisted User state differs from effective expectation | Re-read exact User override and Site state; do not overwrite another precedence level |
| FSM import is requested | Use Core Data Loader only; do not combine direct CRUD and import for one approved change |

Missing, stale or mismatched approval stops delegated execution only. Produce or
refresh the read-only preview, then obtain exact approval before any mutation.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Operation, scope, desired value, or UserName is invalid | Correct input and restart validation |
| catalog_or_metadata_mismatch | Definition, level, or identity conflicts with contract | Stop and resolve authoritative evidence |
| authorization_or_privilege | Identity cannot manage profile values | Restore privilege; do not retry mutation |
| transport_or_environment | Read/write result cannot be established | Reconcile with exact reads; do not replay mutation |
| fusion_api_error | Fusion rejects lookup or CRUD | Preserve sanitized facts and correct request |
| approval_blocker | Execution requested without approval bound to the exact current preview | Keep execution pending; show the preview and obtain approval before delegation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Site/User Set approval | Environment, task, profile, scope/identity, current value, proposed value, capability, and exact mutation effect |
| Before User removal approval | Environment, exact User identity, current override, resulting Site fallback, and deletion effect |
| Verified completion | Environment, operation, prior/final exact User or Site state, Site fallback when relevant, and independent readback |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| User identity is not exact | Do not choose a prefix/display-name match or reuse a GUID |
| Scope is PRODUCT, disabled, or non-updatable | Do not enable it or choose an alternate level |
| Exact approval is missing | Do not create, update, or delete |
| Mutation result is uncertain | Do not resubmit automatically |
| Sensitive material is present | Do not persist or disclose credentials, tokens, Authorization headers, or token-cache contents |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.ERROR | step | 7 | error_handler | handled->PJCAO.ISSUES | none | continue | Any validation, lookup, dependency, design, approval, execution, verification, or persistence failure |
| PJCAO.VALIDATED | terminal | 8 | terminal | none | PJCAO.DESIGN_GATE | continue | Return verified view/no-op facts or changed-request facts ready for exact preview; this terminal proves neither approval nor mutation completion |
| PJCAO.ISSUES | terminal | 9 | terminal | none | none | continue | Request has unresolved validation, execution, or verification issues |
