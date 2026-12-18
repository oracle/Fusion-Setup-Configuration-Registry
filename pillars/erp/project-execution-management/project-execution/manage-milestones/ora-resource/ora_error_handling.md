# Error Handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| MILESTONE_PARENT_UNVERIFIED | Report that the fixed parent could not be verified. The environment owner resolves access or confirms the delivered lookup. Code checks are unassessed. |
| MILESTONE_LOOKUP_UNVERIFIED | Identify incomplete paging, an unavailable snapshot, or ambiguous exact identity. The lookup owner resolves the cause and repeats the read. |
| MILESTONE_CODE_CONFLICT for repeated input rows | Identify the exact code and both row numbers. Hold the whole batch before packaging. Ask the user to keep one intended row or give the other milestone a unique code, then replan the corrected batch. |
| MILESTONE_CODE_CONFLICT with a saved code | Identify the exact code and explain that the saved values differ. Offer a separate explicit update or ask the user to correct the create request. |
| MILESTONE_CODE_NOT_FOUND | Identify the code absent from the complete read. Ask the user to confirm the intended code and operation. |
| MILESTONE_INVALID_INPUT or MILESTONE_UNSUPPORTED_INPUT | Identify the missing or out-of-scope input. Ask the operator for the supported field or exact identity. |
| MILESTONE_TEMPLATE_INVALID | Identify the failed member, field, release, or checksum without showing setup values. The export owner confirms the native template before another attempt. |
| MILESTONE_CANDIDATE_INVALID | The final archive or digest differs from the validated operation. The task runner resolves the difference before generating a new preview. |
| MILESTONE_BASELINE_CHANGED | Report changed field names, a create key that is now present, or an expected saved row that is missing. Identify affected bulk rows by position. Hold the whole submission, retire the prior approval, and use fresh evidence to replan and obtain approval for any remaining change. |
| MILESTONE_SUBMISSION_HELD | Hold before upload if the route cannot pause for the milestone gate or if the target, task, Run Book binding, window or fresh evidence is unavailable. Retain the preview and candidate digest. If the baseline or approval no longer applies, retire the approval and restart preflight under a valid window. |
| MILESTONE_ARTIFACT_PATH | Use canonical paths in the selected project and a new filename in the existing task exports directory. Hold if the selected artifacts cannot be opened or published safely. |
| MILESTONE_DFF_UNVERIFIED for a populated context-specific segment | Identify the populated fields and hold the context preview. If an explicit clear is supported, offer a separate field-only preview. Require fresh saved evidence of empty fields before previewing the context change. |
| MILESTONE_REST_METADATA_UNVERIFIED or other MILESTONE_DFF_UNVERIFIED | Hold the whole preview and explain the unresolved target, field metadata, context or current DFF item. Include the row number for a row-specific bulk failure. |
| Failed, partial or uncertain process | Report the native diagnostic and known process identifier. Reconcile each requested code, its parent and the other saved rows before a new plan or approval. |
| Native saved, DFF pending or partially saved | Record the verified native process and rows, the planned and verified DFF items, and the exact pending or uncertain code. Compare fresh evidence with the retained intent and approved item proposals. Continue only the outstanding DFF items with valid approval and matching preconditions. Hold a changed proposal for new approval and reconcile uncertain writes before retrying. |

## Error Classifications

| Result Category | When Used | Next Action |
| --- | --- | --- |
| Input validation or catalog mismatch | Invalid request, task scope, or package mapping | Correct the input or establish the exact template and target. |
| Auth or authz, transport or environment, or Fusion API | Read or process evidence is unavailable | Resolve the failure through the workflow that produced it. Treat affected code eligibility as unassessed. |
| Process timeout or process failed | Terminal success is missing | Reconcile the existing process and keep native errors visible. |
| Artifact persistence or approval blocker | Project path is invalid, file already exists, or live route is held | Use a new valid project path or resolve the execution gate with the task owner. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.CHECK_EXECUTION_CONTEXT | decision | 25 | execution_gate | eligible->PJT.MILESTONE.CHECK_ARCHIVE;held->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | Require an explicit native-only code create or update request, the active Run Book for the exact project and task, the verified target and the owning Loader preflight. Hold lookup type and DFF intent. |
| PJT.MILESTONE.CHECK_DFF_CONTINUATION | decision | 27 | execution_gate | eligible->PJT.MILESTONE.RESOLVE_DEFERRED_SAVED;held->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | Require a retained staged DFF request, exact project and target, and current write window. If the plan requires a native phase, require the owning Loader's terminal success and verified native saved state for the approved archive and retain its request identifier. |
| PJT.MILESTONE.DELEGATE_EXPORT | terminal | 75 | terminal | none | PJT.MILESTONE.CHECK_EXPORT | stop | Hand the exact task to Task Level Export in template-only mode. |
| PJT.MILESTONE.PREVIEWED | terminal | 80 | terminal | none | PJT.MILESTONE.PLAN_ROW | stop | Return the exact operation, code and planned fields. |
| PJT.MILESTONE.ALREADY_MATCHES | terminal | 90 | terminal | none | PJT.MILESTONE.PLAN_ROW | stop | The independently read values satisfy the request. Return ALREADY_MATCHES before preparing a ZIP. |
| PJT.MILESTONE.PREPARED | terminal | 100 | terminal | none | PJT.MILESTONE.CHECK_TEMPLATE | stop | Return the local candidate and SHA-256 for review. |
| PJT.MILESTONE.ARCHIVE_CHECKED | terminal | 105 | terminal | none | PJT.MILESTONE.CHECK_ARCHIVE | stop | Retain the validated archive digest and hand the actual ordered results back to Task Hook for its approval workflow. |
| PJT.MILESTONE.EXTENSION_PREVIEWED | terminal | 106 | terminal | none | PJT.MILESTONE.PLAN_EXTENSION | stop | Return the read-only preview or full-request no-op. |
| PJT.MILESTONE.SUBMISSION_RECHECKED | terminal | 107 | terminal | none | PJT.MILESTONE.CHECK_SUBMISSION | stop | Return RECHECKED and the approved digest for the unchanged archive while the reserved window is current. |
| PJT.MILESTONE.EXTENSION_STAGE_PREPARED | terminal | 108 | terminal | none | PJT.MILESTONE.PLAN_EXTENSION | stop | Return the verified native-only request and deferred DFF intent for orchestration. A preparation result establishes neither approval nor completion. |
| PJT.MILESTONE.VERIFIED | terminal | 110 | terminal | none | PJT.MILESTONE.COMPARE_SAVED_STATE | stop | Return the saved-state comparison alongside any separate process outcome. |
| PJT.MILESTONE.DFF_READY | terminal | 111 | terminal | none | PJT.MILESTONE.COMPARE_DEFERRED_STATE | stop | Return the remaining exact item proposals for separate approval or return the rechecked approved proposals. Apps Common Lookups owns the external write. |
| PJT.MILESTONE.DFF_MATCHED | terminal | 112 | terminal | none | PJT.MILESTONE.COMPARE_DEFERRED_STATE | stop | Return the independently verified matching DFF items alongside the native phase result. A matching item requires no further write. |
| RETURN_ISSUES | terminal | 120 | terminal | none | none | stop | Consolidate issues by cause and identify dependent checks that remain unassessed. |
