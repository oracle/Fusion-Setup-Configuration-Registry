# Default Benefits Relationship Handoff and Errors

## Error Situations

| Situation | What Should Happen |
|---|---|
| Recommendation decision or final warning acceptance is pending | Classify as approval blocker; persist the displayed proposal, evidence, pending stage, and safe resume action. Pause before loader preview; resume with matching acknowledgements retained. |
| A best practice still fails after an explicit decision and final warning acceptance | Continue to the Core Data Loader handoff; never convert that failure to a hard validation error. |
| Input, identity, reference, or artifact contract fails | Classify as input validation or catalog mismatch as applicable; disclose the independent blocker and correction, retaining completed recommendation decisions. |
| Selected export or reference workflow fails | Classify as auth/authz, transport/environment, Fusion API, process timeout, or process failed as applicable; retain the workflow's diagnostics and retry policy. Never substitute a guessed API or browser route. A missing or incomplete data export blocks create/update matching; never infer create from export failure. Advisory uniqueness remains limited to submitted rows. |
| Multiple exported rows match, or native update identity is unsupported | Stop before package preparation. Classify ambiguous row identity as input validation and unsupported native update metadata as catalog mismatch. Retain sanitized match/export references and request the specific identity or metadata correction; never select the first row or fall back to create. |
| Decision or artifact persistence fails | Classify as artifact persistence; stop handoff and restore the durable record before resuming. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Issue | Task identity, status, stage, failure class, sanitized evidence references, selected environment, recommended action, and safe resume node; never secrets or sensitive payloads. |
| Handoff | Per-row create/update classification, matched-row and data-export references, current and resulting values, exact decisions, revalidation result, final warning acknowledgements, and artifact references. Core Data Loader owns its preview and separate approval bound to the environment, operation, and immutable artifact. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEFAULT_REL.HANDOFF | decision | 50 | execution_gate | ready->DEFAULT_REL.READY_FOR_LOADER;blocked->DEFAULT_REL.HANDLE_ISSUE | DEFAULT_REL.FINAL_WARNINGS | stop | Confirm all recommendation decisions, exact Apply revalidation, final warning acknowledgements, and independent task contracts before handing final inputs to core.data-loader for its preview and separate approval; do not upload or initiate here |
| DEFAULT_REL.HANDLE_ISSUE | step | 90 | error_handler | recorded->DEFAULT_REL.RETURN_ISSUES | none | stop | Disclose and persist the independent blocker or pending decision without replaying external actions |
| DEFAULT_REL.READY_FOR_LOADER | terminal | 100 | terminal | none | DEFAULT_REL.HANDOFF | stop | Recommendation workflow complete; return to the invoking workflow for the existing Core Data Loader route, preview, and separate approval |
| DEFAULT_REL.RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Return sanitized issues and safe resume context; no loader preview while decisions or final acknowledgements are pending |
