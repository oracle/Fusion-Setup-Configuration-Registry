# Corporate Card Expense Type Error Handling

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input/catalog/identity failure | Stop affected preparation and retain cell/field diagnostics. |
| Auth/transport unavailable | Classify separately; do not retry automatically or infer missing reference. |
| Import warning or partial rows | Retain process/log and attempted/processed counts; missing set can skip a row. Verify persisted state before claiming completion. |
| Timeout or lost response | Report environment, task, process ID, elapsed and last status. Resume monitoring through active status workflow; do not resubmit. |
| Artifact persistence or approval failure | Stop handoff; preserve safe diagnostics and unchanged candidate. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Data Loader | Exact environment, operation, immutable candidate and active approval contract |
| After execution | Separate initiation, process outcome, persisted-state verification and Run Book synchronization; require human completion/retry disposition |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.GATE | step | 60 | execution_gate | ready->CARD.READY;blocked->CARD.ISSUES | CARD.DESIGN | stop | Return prepared code validation results; Data Loader owns code candidate approval and import |
| CARD.ISSUES | terminal | 70 | terminal | none | none | stop | Report input/lookup/design/execution-readiness issues without mutation |
| CARD.READY | terminal | 80 | terminal | none | CARD.GATE | stop | Return validation results to the governed caller; not import authority |
