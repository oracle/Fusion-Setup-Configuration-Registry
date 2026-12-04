# Labor Costing Multiplier Errors and Completion

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/invalid input | Name affected field, value and required shape; reject before preview without dropping or rounding input |
| Duplicate or overlap | Identify name, key and conflicting period; preserve existing row |
| Referenced rename/delete | Identify assignment, task or expenditure use; preserve name and row; exact product message text unconfirmed |
| Referenced edit | Disclose warning and before/after impact; hold while FSCR policy is open |
| Unsupported operation or failed current read | Return exact held branch or failed read and no-submission status; each executor preview is restricted to a supported one-row new-name create, while a combined planning proposal may cover multiple such creates |
| Future native row/process failure | Retain IDs, row errors and terminal log; separate partial success from complete failure |
| Unknown submission outcome | Reconcile saved process and independent target state before considering retry |
| Task evidence persistence failure | Stop; recover the returned process identity and target state through the documented owning workflow; do not invent an executor receipt or resubmit |
| Accepted submission awaiting verification | Preserve pending status, return the executor's required submission report and retain a safe resume stage. Use only its permitted status workflow later; do not auto-poll, declare completion or start another row |
| Missing workflow capability | Hold the affected stage, identify the missing documented handoff or evidence and return a safe next action; do not call internal framework functions or modify framework code |
| Ordered multi-create interruption | Stop the sequence; identify completed, failed or uncertain, and pending rows separately. Reconcile an uncertain submission before retry; do not replay completed rows or imply atomicity |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation or catalog mismatch | Wrong shape, task, fields or schema | Correct proposal and regenerate validation |
| Auth/authz or transport/environment | Declared read or route fails | Owning service recovery; failed read is not absence |
| Fusion API, process failed or process timeout | Future process rejects, partially succeeds or remains active | Persist status/log and use safe status/reconciliation checks |
| Artifact persistence or approval blocker | Missing receipt, changed package or unresolved contract | Hold and recover; rebuild exact approval if needed |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Create proposal | Target, exact-name absence, one-row scope, intended values/defaults and native schema/encoding checks; preview readiness is not completed creation |
| Combined multi-create proposal | Show all requested rows, target, separate native archive counts and checksums before submission, plus the ordered individual-operation plan and non-atomic behavior. For preview-only requests, delegate each separate validation and preview to the documented Data Loader workflow and stop before approval or submission. The planning proposal is not an executor preview or approval. Each execution requires its own workflow-owned preview and approval, and the next row waits for verified completion and independent readback. |
| Future import approval | Retain target, exact changes, native members/counts/checksum in the business proposal. Delegate the executor preview and approval to core.data-loader and follow its prescribed user-facing output; no duplicate approval gate |
| Timeout or partial result | Environment, TaskCode, process/request ID, last status, elapsed wait and safe next check; redact secrets |
| Completion | Terminal accepted process and independent exact key/value/dates readback; registry terminal is validation only |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Planner incomplete | No readiness override, invented endpoint, direct REST, browser fallback or live import |
| Unknown prior mutation | No blind POST/import retry |
| Approval stale | No reuse for changed target, action or bytes |
| Downstream setup | No automatic rule assignment, expenditure-type creation or unrelated configuration |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.PROPOSAL | terminal | 6 | terminal | none | LCM.DESIGN | stop | Return new-name sandbox create preparation status; multiple rows use separate one-row executions, each requiring approval and independent readback |
| LCM.ISSUES | terminal | 7 | terminal | none | none | stop | Return blockers, actual side effects and safe next action |
