# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid intent or unsupported operation | Return the exact field or scope issue and stop before write |
| Failed, partial or inconsistent read | Report the observed identity, authorization, transport, or API issue. Never interpret a failed read as absence. |
| Verified absence | Report unconfigured for view. For set, report the missing existing SITE row and stop before approval. |
| Approval missing or target state changed | Hold dispatch. Reconcile an already satisfied target as a no-op or issue a fresh exact preview. |
| Rejected or uncertain PATCH | Preserve sanitized outcome and reconcile through read-only verification before considering any new approved attempt. No automatic replay or restoration. |
| Readback fails or differs | Report unverified state and preserve evidence. Do not replay the write. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.PREVIEW_GATE | step | 11 | execution_gate | ready->PJFFUTURE.UPDATE_READY;blocked->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.READ_PATCH_CAPABILITY | stop | Require a validated existing-row delta and no unresolved dispatch before handing off to preview and approval |
| PJFFUTURE.VIEW_READY | terminal | 12 | terminal | none | PJFFUTURE.CLASSIFY_REQUEST | stop | Return the configured Site value or verified absence |
| PJFFUTURE.NOOP_READY | terminal | 13 | terminal | none | PJFFUTURE.CLASSIFY_REQUEST | stop | Return verified no-op for the requested value already stored |
| PJFFUTURE.UPDATE_READY | terminal | 14 | terminal | none | PJFFUTURE.PREVIEW_GATE | stop | Return the delta for exact preview and approval. No write has occurred. |
| PJFFUTURE.HANDLE_ERROR | step | 15 | error_handler | handled->PJFFUTURE.RETURN_ISSUES | none | stop | Classify the issue and stop before dispatch |
| PJFFUTURE.RETURN_ISSUES | terminal | 16 | terminal | none | PJFFUTURE.HANDLE_ERROR | stop | Return the issue category, observed stage and safe next action |
