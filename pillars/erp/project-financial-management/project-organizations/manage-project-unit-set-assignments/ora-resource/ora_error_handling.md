# Project Unit Set Assignment Errors and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid/missing input or unavailable prerequisite | Return exact field/dependency and correction; no write |
| Missing or ambiguous owning default required for initialization | Surface verbatim: Establish the owning project unit’s default through Manage Project Unit Options, then request assignment initialization again. |
| Expected-current guard differs | Surface verbatim: Please provide refreshed intent based on the verified current assignments before a new change can be prepared. |
| Missing/ambiguous unit or set | Report field, value and target; distinguish proven absence from request failure |
| Duplicate keyed group | Stop as a data conflict; do not pick first or delete duplicates |
| Blank/null set or delete intent | Set Code cannot be blank, null or deleted for the named group; preserve current assignments |
| Stale state or altered artifact | Invalidate approval and regenerate current-state preview/checksum |
| Failed FSM job | Retain process/status/log and actionable row errors; completion is unverified |
| Partial import | Independently verify both groups and the baseline; disclose accepted and failed rows; do not claim full rollback or replay |
| Unknown submission outcome | Reconcile the recorded process and fresh composite-key reads before any further mutation; no blind retry |
| Missing process receipt after possible acceptance | Stop at reconciliation; no replacement submission |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact target, operation, unit code/name/identifier, both current/proposed groups, default origins and immutable package checksum |
| Handoff | Local ORIGINAL_INPUT_PREPARED for a change, then the owning Data Loader validation/Task Hook and approval preview; ALREADY_CONFIGURED for verified equal state; verified state/absence for read/export; unresolved errors otherwise |
| Completion | Terminal operation/process result plus independently read actual values and unchanged unit/default/non-target assignments |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Evidence unavailable | No guessed default/ID, fixture substitution, static set membership or creation based on failed reads |
| Approval unavailable/stale | No upload, import, direct REST write or alternate-route execution |
| Failed/uncertain/partial write | No automatic retry, full-package replay, silent transport fallback or success from HTTP acceptance |
| Package prepared | No claim of completed sandbox update from local validation/checksum alone |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PUSA.GATE | decision | 6 | execution_gate | ready->PUSA.READY;blocked->PUSA.ISSUES | PUSA.DESIGN | stop | Return verified state/no-op or preparation ready for the declared Run Book/Data Loader approval workflow; never execute a mutation from this graph |
| PUSA.READY | terminal | 7 | terminal | none | PUSA.GATE | stop | Return task-scoped preparation disposition and safe next action; live completion still requires independent verification |
| PUSA.ISSUES | terminal | 8 | terminal | none | none | stop | Return actionable issues, verified partial facts and safe resume stage; no write |
