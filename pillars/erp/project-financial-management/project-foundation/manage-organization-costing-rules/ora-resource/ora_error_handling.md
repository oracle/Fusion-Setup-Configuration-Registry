# Organization Costing Rule Error Handling

## Error Handling Rules

| Situation | What Happens | User Guidance |
|---|---|---|
| Input, catalog or unsupported-operation error | Stop before preview/import; disclose the exact field/task/scope conflict | Correct the proposal; updates/deletes stay held |
| Missing/ambiguous reference or incomplete contract | Return blocked; failed reads never prove absence | Finish the named resolver or source/presence contract |
| Auth/authz or transport failure | Use the declared client's bounded authentication behavior; no mutation retry or alternate execution route | Preserve target/task/stage and redacted diagnostics |
| Invalid reference row | Treat batch outcome as potentially partial; valid rows may be processed | Read every row independently and inspect the saved process/log |
| Failed, timed-out or unknown import | Retain original ProcessId/request identity and last state; do not resubmit | Poll/reconcile the original process through its owner |
| Readback mismatch | Do not report success or automatically delete/repair | Compare the exact new key, defaults and unrelated rows; obtain a separately approved recovery |
| Sensitive diagnostics | Redact credentials, tokens and unnecessary customer payloads | Persist only permitted sanitized runtime evidence in project records |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFOCR.GATE | decision | 60 | execution_gate | ready->PJFOCR.READY;issues->PJFOCR.ERROR | PJFOCR.DESIGN | stop | Validate the prepared artifact, selected task/target and normal immutable approval boundary; allow preview only, never treat earlier broad approval as artifact approval |
| PJFOCR.READY | terminal | 70 | terminal | none | PJFOCR.GATE | stop | Return read-only validation ready for preview; this is not an import or business completion signal. The owning loader still requires exact approval, one submission and independent matching readback |
| PJFOCR.VERIFIED | terminal | 80 | terminal | none | PJFOCR.VERIFY | stop | Return the observed saved row or confirmed not-found result with evidence; perform no package preparation, approval or mutation |
| PJFOCR.MULTI_REVIEW | terminal | 90 | terminal | none | PJFOCR.MULTI_PREVIEW | stop | Return all one-row proposal outcomes and blockers in a consolidated no-write review; no approval, submission or mutation |
| PJFOCR.ERROR | terminal | 100 | terminal | none | none | stop | Return blocked or failed with the exact stage, failure class and safe next action; never claim create success |
