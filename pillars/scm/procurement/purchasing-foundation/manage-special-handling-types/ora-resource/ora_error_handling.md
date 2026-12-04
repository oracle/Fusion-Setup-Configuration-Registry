# Local Preparation and Backend Outcomes

Source: task-owner instructions, developer-provided acceptance criteria, and
[Manage Special Handling Types — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/manage-special-handling-types.html).

## Error Situations

| Situation | What Should Happen |
|---|---|
| A basic client-side check or code-prefix rule fails | Return the affected row, business-facing field, reason, and correction; do not submit data |
| Local checks and requested defaulting complete | Return local preparation results to core.data-loader; this does not prove backend validity or load success |
| The backend rejects supplied setup data | Report its message and affected record or field through the approved Data Loader workflow |
| The backend succeeds | Use the verified downstream result to report acceptance and effective values |
| An operation fails or its outcome is uncertain | Preserve diagnostics and external identifiers through core.data-loader; follow its recovery and retry policy |

## Disclosure and Execution Boundary

Redact credentials, tokens, private keys, and sensitive record contents from
messages and persisted diagnostics. Persist durable results through the owning
core workflow in the active project workspace.

Local task rules do not submit requests or grant approval. Generic Data Loader
preflight, metadata/source checks, immutable preview, approval, submission,
verification, and diagnostic controls remain mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RETURN_ISSUES | terminal | 40 | terminal | none | none | stop | A local input or code-prefix check fails |
| SHT.READY_FOR_DATALOADER | terminal | 50 | terminal | none | SHT.APPLY_DEFAULTS | stop | Local preparation completes; continue only through the approved Data Loader workflow |
