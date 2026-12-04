# Error Handling and Execution Gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, reference or catalog mismatch | Return the exact invalid/missing fact and stop before preview or business effects. |
| 401 or 403 | Core owns authentication and its documented retry policy. If the command fails, stop the task adapter, preserve consumed approval and any accepted request ID, and add no task retry. Resume only through the same bound request. |
| Transport failure or lost submit response | If acceptance is possible, mark indeterminate and reconcile read-only. Never resubmit automatically. |
| Terminal error or report error | Persist the request/status/output evidence, disclose partial effects and return FAILED or PARTIAL. |
| Failed job reason | Delegate to Core ESS diagnostics and retained output when available. Explain the returned reason without inferring a privilege issue from status alone. Advance privilege confirmation is not required; provide privilege names only when explicitly asked. |
| Process output reports no work | Report no work without claiming a business change. |
| Output or verification unavailable | Retain TERMINAL_SUCCESS separately from business verification; do not claim VERIFIED. |
| Receipt persistence failure | Stop the next step. Preserve safe diagnostics and reconcile the possibly accepted request without replay. |
| Timeout | Return PENDING with last state, elapsed wait and resume command for the same ID. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Task, target, environment-wide impact, defaults, complete payload, checksum and receipt destination. |
| Before live submission | Current approval bound to the exact preview; the preparation graph alone grants none. |
| Completion | Request/job identity, terminal state and available output; distinguish scheduler success from independently verified business effects. |

## Preparation Gate

For submit, validate the fixed parameterless payload with the task's local
preview, then evaluate verify_request_preview from ora_reference_lookups.md.
Return PREVIEW_READY without implying approval. The separately approved submit
step invokes the supported Core ESS command with --submit-only and the configured --properties file. The task checks target
identity before and after dispatch and validates the returned environment/host. It never calls internal framework Python
functions. Persist acceptance before the separate output receipt. On a lost
command result, retain the consumed approval and reconcile without replay. For
resume, validate the accepted ledger or receipt, then invoke Core with
--request-id and no payload. Require the returned request ID to match. Reject
a conflicting jobDefinitionId; if absent or null, use the authoritative accepted
receipt's job binding and disclose that evidence source. Persist sanitized
identity evidence on conflict and retain Core classification without an override.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.GATE | step | 6 | execution_gate | passed->RBN.READY;failure->RBN.ISSUES | RBN.DESIGN | stop | Submit: require the exact local task preview and prepared evidence, then return PREVIEW_READY without a write. Resume: require captured request identity and return TRACK_READY; runtime tracking uses core. |

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.READY | terminal | 7 | terminal | none | RBN.GATE | stop | Return PREVIEW_READY or TRACK_READY; not business completion |
| RBN.ISSUES | terminal | 99 | terminal | none | none | stop | Return MISSING, UNSUPPORTED or FAILED with the current blocker; no mutation |
