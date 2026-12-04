# Burden Structure Error Handling and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input/reference/design failure | Return all findings and affected header/base/code/expenditure identities. Block parent preview/import; do not package only passing children |
| Importer rejects a structure or child | Retain processing and row errors and exact IDs; child-name/type failures may reject the entire structure hierarchy. Do not assume atomic rollback or that nothing changed |
| Approval/artifact mismatch | Stop before upload; recompute preview and obtain new approval through the owning workflow |
| Accepted or In Progress | Continue the owning status workflow; do not mark create passed |
| Timeout, lost response, receipt failure or partial result | Classify and retain last status/logs; reconcile persisted request/process/content IDs and current task export before another attempt. Never resubmit automatically |
| Terminal success | Fresh independent export must verify the exact new header, all children/defaults and unchanged baseline rows; missing/mismatched readback keeps completion blocked |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target/project/task, create scope, exact hierarchy, supplied/defaulted values, reference findings, complete ZIP SHA-256 and preservation expectations |
| Outcome | Terminal status, request/process/content IDs, row errors, exact verified values and preserved rows; distinguish passed, failed, blocked and not-run |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing route or unsupported operation | No REST CRUD, FBDI, HDL, ESS or browser fallback |
| Existing-row or unknown child behavior | No upsert, deletion inference, null clearing, omitted-child replacement or defaulting of existing values |
| Uncertain import | No retry, renamed test object, new package or second submission before reconciliation and fresh authorization |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.HANDOFF | step | 70 | execution_gate | ready->PJFBS.FSM_READY;blocked->PJFBS.ERROR | PJFBS.DESIGN | stop | Return complete validation/package requirements to owning Task Hook and task-routed Data Loader. This rule performs no upload/import and its ready result is not configuration success |
| PJFBS.FSM_READY | terminal | 80 | terminal | none | PJFBS.HANDOFF | stop | Validated create hierarchy ready for immutable Task Hook preview and normal Data Loader approval; not approved or imported |
| PJFBS.ERROR | terminal | 90 | terminal | none | none | stop | Return blocked/failed findings with safe next action; no mutation |
