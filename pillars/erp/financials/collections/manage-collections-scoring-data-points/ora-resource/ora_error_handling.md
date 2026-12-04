# Scoring Data Points errors and execution gate

Sources SDP-SCOPE, SDP-TRANSPORT and SDP-CODE resolve in ora_input_validation.md. No task resource or adapter performs a Fusion write. Active Run Book and core.data-loader own the immutable preview, approval, submission and status protocol. Import errors from the generic XML path are application-owned; exact target message text is unqualified.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid scope, identity, flag, transport or preserved value | Return issues before candidate submission; do not guess, clear, truncate or create |
| Missing resolver or import contract | Keep affected capability blocked; never claim static evidence proves live success |
| Approval context changes | Revalidate and obtain fresh exact-candidate approval through active Core; no transplanted approval keyword or envelope |
| Process failure, warning, partial or unknown outcome | Preserve permitted diagnostics and original request/process identity; inspect persisted state before proposing correction |
| Timeout, expired session or lost response | Use authorized status workflow for the original request; never resubmit automatically |
| Successful process | Require fresh same-task export/read-back, requested flag delta and other-field/translation/unrelated-row preservation; process success alone is insufficient |
| Run Book synchronization failure after successful import | Preserve actual Fusion success separately and leave task In Progress with recovery action; never erase or replay successful attempt |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before preview | Exact existing identity, explicit old/new state, preservation scope, source/target release and unresolved capabilities |
| Before mutation | Core-owned immutable candidate preview and required current approval; changed package or context invalidates it |
| After attempt | Exact attempt/status and diagnostics, persisted-state result, unrelated-value/translation preservation and separate Run Book result |
| Completion | Human Completed, In Progress or evidence-backed Not Applicable disposition; no automatic retry |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported operation or other-field edit | No candidate, live negative probe, generated creation dataset or delete cleanup |
| Unknown consumer result | No claim that a formula received expected input based only on saved metadata or job completion |
| Missing qualification | No 26D live-ready or merge-ready claim from another release's export or offline checks |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_GATE | step | 6 | execution_gate | success->SDP_DONE;failure->SDP_ISSUES | SDP_DESIGN | stop | Return validated rule results to invoking Run Book; never submit; SDP-SCOPE |
| SDP_DONE | terminal | 7 | terminal | none | SDP_GATE | stop | Rule validation complete; not a Fusion completion claim |
| SDP_ISSUES | terminal | 8 | terminal | none | none | stop | Any failed or blocked rule; disclose exact issue |
