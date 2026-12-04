# Report outcomes and execution blockers

LBOX_GATE separates a completed read-only assessment from a request requiring candidate construction. Return LBOX_REVIEWED only for a completed local review. Return LBOX_BLOCKED for an attempted write or a material unresolved requirement. Neither terminal authorizes a loader or import handoff.

| Condition | Outcome and recovery |
|---|---|
| Missing parent, unknown column or ambiguous identity | Input validation. Identify the entity and requirement; clarify the specific format, record and field. |
| Wrong environment, release, task or changed member/header shape | Catalog mismatch. Bind a fresh exact-task export and matching template through the declared workflow. |
| Missing grant or authentication | Auth/authz blocker. Re-establish approved access through the project workflow. |
| Unverified key, write semantics or cross-release compatibility | Evidence blocker. Record the missing source and return a local assessment; no candidate construction, upload, submission or rollback. |
| Unknown prior import outcome | Recover status through the governing workflow using the original process ID. Preserve diagnostics, obtain a fresh export and reconcile before considering a separately approved repair. Never resubmit the original candidate. |

Capture task code, environment, stage, failure class, affected entity, sanitized message, process ID when present and next evidence needed. Export receipt, uploaded file or accepted request alone does not prove import success.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_GATE | decision | 50 | execution_gate | reviewed->LBOX_REVIEWED;blocked->LBOX_BLOCKED | LBOX_DESIGN | stop | true |
| LBOX_REVIEWED | terminal | 60 | terminal | none | LBOX_GATE | stop | true |
| LBOX_BLOCKED | terminal | 70 | terminal | none | LBOX_GATE | stop | true |
