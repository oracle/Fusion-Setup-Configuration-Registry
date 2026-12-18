# Subledger Journal Entry Rule Sets: Errors and handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing REST contract or unregistered object | Block REST preparation. Record the missing resource, field or operation. Do not switch import mode. |
| Invalid scope or unresolved reference | Return the failed rule and candidate identities. Stop before preview. |
| Load pending or failed | Preserve request ID and row errors. Resume status checks for the same request. Do not resubmit on timeout. |
| Partial load | Reconcile affected objects and children with same-environment readback. Report only verified changes as complete. |
| New parent and children | Require verified same-file correlation at every affected level before a combined load. The presence of JeRuleSetsId or JersJltLinesId in the template alone proves no such correlation. |
| Verified staged route | If the registered route supports staged creation, preview each stage separately. After confirmed success, read the new parent keys, then prepare its children; repeat for line-owned assignments. Preserve generated header rows and PATCH only a verified existing row. |
| Source clone | Page every affected source collection and reconcile all nested assignments. Use the source business values only; never copy its generated IDs, lifecycle flags or inherited display projections into the new object. |
| Unsupported lifecycle or inheritance | Report the exact requested capability and missing routing or metadata. Do not call proposed actions or substitute a status PATCH. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Handoff | Identify accountingJournalEntryRuleSets, the operation and registered section path. For lineAccountRuleAssignments, include the resolved JERS key and its journalLineRuleAssignments parent key. Pass the reviewed delta to core.data-loader for preview and approval. |
| Readback | Compare exact parent and child keys and approved field changes. Report activation separately. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JERS.HANDOFF_GATE | step | 60 | execution_gate | passed->JERS.READY_FOR_PREVIEW;blocked->JERS.HANDLE_ERROR | JERS.ENFORCE_DESIGN | stop | Return the verified section path, operation and required parent keys for preview. Block on unresolved keys. |
| JERS.READY_FOR_PREVIEW | terminal | 65 | terminal | none | JERS.HANDOFF_GATE | stop | Return the reviewed scope to the invoking workflow |
| JERS.HANDLE_ERROR | step | 70 | error_handler | reported->JERS.RETURN_ISSUES | none | stop | Classify the failure |
| JERS.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return issues without readiness |
