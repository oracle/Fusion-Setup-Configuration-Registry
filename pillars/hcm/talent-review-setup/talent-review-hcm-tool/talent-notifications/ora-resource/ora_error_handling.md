# Error Handling

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Export or import prerequisite missing | Stop, preserve diagnostic and required next action; no exploratory transport fallback |
| No exact HRR target | Report unsupported_by_current_fsm_provider or out_of_scope_notification |
| Multiple exact matches | Report candidate_selection_required and ask which exported target |
| Auth/authz or transport failure | Return routed service diagnostic; retry only its declared recoverable policy |
| Failed Fusion process | Persist status and available ProcessLog, IDs and partial errors; do not replay |
| Polling timeout | Stop with target, task, process/request ID, last status, elapsed wait and next status-check path |
| Persistence or overwrite conflict | Stop before upload; choose safe new versioned artifact path |
| Import accepted but not verified | Return pending_readback with recorded request; monitor existing process |
| Readback mismatch | Return readback_failed, preserve actual versus desired states; never claim verified |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation / catalog mismatch | Malformed context/artifact, scope, selection or unsupported catalog flags | Correct input/catalog, regenerate evidence and reconfirm |
| auth/authz / transport/environment / Fusion API | Selected adapter rejects request | Follow declared service recovery; no unapproved mutation retry |
| process timeout / process failed | Export or loader job times out or fails | Persist diagnostic and inspect recorded request/log |
| artifact persistence / approval blocker | Unsafe/conflicting destination or missing current approval | Resolve safe path or obtain exact required approval |
| inspected / no_change / verified | Resolved inspection, no changed rows, or successful independent readback | Report result appropriate to mode |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Each export dispatch | Exact configured target, task, current-data or template export request, purpose and side effect; obtain approval immediately before dispatch |
| Business selection | HRR inventory, labels/events, keys with provisional fallback disclosed, current and explicitly desired states; selection is not upload approval |
| Core Data Loader | Immutable package path/hash, task/mode, changed row count and exact states; its own validation/preview/approval governs upload and initiation |
| Completion | pending_readback until successful recorded job plus independent fresh same-key state verification |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Inspection | Do not default state, create import ZIP or invoke loader |
| Other products or missing workflows | Do not change Profile provider or substitute REST/browser/another product |
| Retry / continuation | Do not automatically repeat live POST/PATCH/DELETE, export/import initiation or loader upload |
| Verification failure | Do not report business success merely from process acceptance |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.EXECUTION | decision | 6 | execution_gate | completed->TRN.READBACK;pending->TRN.PENDING;blocked->TRN.BLOCKED | TRN.DESIGN | stop | Invoke selected core.data-loader FSM contract only after its authoritative validation, preview and approval; monitor existing request. |
| TRN.GUIDANCE | terminal | 8 | terminal | none | TRN.INPUT | continue | Guidance-only request; no external calls. |
| TRN.INSPECTED | terminal | 9 | terminal | none | TRN.INVENTORY | continue | Report inspected HRR current state, no import. |
| TRN.NO_CHANGE | terminal | 10 | terminal | none | TRN.DESIGN | continue | Explicit selection already matches current state or contains no changes; no import. |
| TRN.PENDING | terminal | 11 | terminal | none | none | continue | Existing request not yet verified; persist pending_readback and status-check path. |
| TRN.VERIFIED | terminal | 12 | terminal | none | TRN.READBACK | continue | Successful import plus independent same-key fresh-export verification. |
| TRN.BLOCKED | terminal | 13 | terminal | none | none | continue | Preserve classified failure/blocker and next action. |
