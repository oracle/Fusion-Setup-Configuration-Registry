# Accounting Methods: Errors and handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing REST contract or unregistered object | Block REST preparation. Record the missing resource, field or operation. Do not switch import mode. |
| Invalid scope or unresolved reference | Return the failed rule and candidate identities. Stop before preview. |
| Load pending or failed | Preserve request ID and row errors. Resume status checks for the same request. Do not resubmit on timeout. |
| Partial load | Reconcile affected objects and children with same-environment readback. Report only verified changes as complete. |
| Invalid code or duplicate method | For XLA_COMMON_INVALID_CODE, validate allowed code characters. For key/name uniqueness failures, resolve the existing type/code or type/name before any retry. |
| Incompatible assignment | For XLA_INVALID_JERS_ASSIGNMENT, return the failed application, context, event scope and COA check. Resolve the correct rule set before creating an assignment. |
| Overlap or gap | For XLA_AB_OVERLAP_DATE_RANGE or XLA_AB_DATE_GAP, identify the affected application/class/type and conflicting dates, including All coverage. Reconcile the whole timeline before preparing a correction. |
| Seeded or ledger-used | Report the exact owner or ledger usage restriction. Never delete a seeded assignment or rewrite history to recover from a rejected change. |
| Activation or compile failure | Read persisted status and errors. Validation can leave a JERS INERROR with compile state E. Treat locks and compiler failures separately. Never infer rollback or retry automatically. |
| Parent-child linkage | For a combined create, prove same-load correlation via the registered keys. When a supported staged route is selected, verify the new parent and prepare the child load with its resolved parent link. Block when neither mapping is verified. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Handoff | Identify accountingMethods, the operation and the method code/type. For JersAssignedToSlam, include the registered parent linkage and the exact assignment key required by the operation. Pass the reviewed delta to core.data-loader for preview and approval. |
| Readback | Compare exact method code/type, child IDs and reviewed date/exclusion values. Verify JERS compile state separately before claiming accounting readiness. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.HANDOFF_GATE | step | 60 | execution_gate | passed->AM.READY_FOR_PREVIEW;blocked->AM.HANDLE_ERROR | AM.ENFORCE_DESIGN | stop | Return the verified object, section, operation and required keys for preview. Block on unresolved keys. |
| AM.READY_FOR_PREVIEW | terminal | 65 | terminal | none | AM.HANDOFF_GATE | stop | Return the reviewed scope to the invoking workflow |
| AM.HANDLE_ERROR | step | 70 | error_handler | reported->AM.RETURN_ISSUES | none | stop | Classify the failure |
| AM.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return issues without readiness |
