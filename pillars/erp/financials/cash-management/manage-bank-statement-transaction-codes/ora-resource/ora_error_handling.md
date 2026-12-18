# Bank Statement Transaction Code Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required input or exact target | Ask a bounded business question; do not build a candidate |
| Required value fails import validation | Preserve the exact Fusion message and attempted design; correct the owning required-input rule and regression before a new attempt |
| FND_CMN_INVALID_ATTRB_API_SERV | Treat the applicable TrxType/SeededFlag value as rejected by Fusion; retain evidence and ask for a valid value |
| FND_CMN_OBJECT_CODE_EXISTS | Investigate exact TrxCode uniqueness using a fresh task export |
| CE_INVALID_TRX_CODE_COMBI | Investigate requested Domain/Family/SubFamily combination and actual persisted state; do not rewrite unrelated historical tuples |
| Overlength code or description | Show field, actual length, maximum 30 or 240 characters respectively; request corrected text; never silently truncate |
| ZIP, schema, task, environment, release, source hash or stale-baseline mismatch | Reject before submission; obtain fresh matching evidence and regenerate |
| Import fails or outcome is unknown | The reviewed import hook permits partial failures. Preserve attempt, process/log evidence, obtain a fresh exact-task export and detect partial persistence before any correction |
| Successful upload without terminal import success | Do not claim success; require terminal process success, zero failed rows, no unresolved warnings and fresh-export reconciliation |
| Requested value or preservation mismatch | Record exact requirement failure and stop; a successful process alone does not prove the business result |

Source messages: SRC-PRIMARY-EO, SRC-PRIMARY-EO-IMPL. Partial persistence: SRC-SERVICE-AM-IMPL. A mapped message is diagnostic evidence, not a substitute for preserving the actual server result.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design review | Complete normalized business design, operations, identities, defaults, changed values, unresolved application-validation boundaries |
| Data Loader approval | Environment, exact task, immutable filename/hash, row counts, complete business changes and validation results under its active contract |
| Completion | Terminal process evidence, warning/error counts, fresh exact-task export and requested-value/preservation reconciliation |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Material input is unresolved | No candidate and no guessed business value |
| Supplied nonblank ISO value is absent from its pinned seed list | No affected candidate; report unsupported by this snapshot, not invalid in Oracle. Ask for a listed code or evidence-backed snapshot update; do not query an invented service |
| Failed or unknown candidate | No reuse, automatic retry or resubmission |
| Delete, lifecycle dates or rename requested | No fabricated CSV operation; explain the unsupported package shape |
| Credentials or environment data in diagnostics | Do not ship secrets, raw setup exports, personal paths or environment-specific business values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.CHECK_HANDOFF | decision | 60 | execution_gate | ready->BTCC.READY_FOR_HANDOFF;blocked->RETURN_ISSUES | BTCC.ENFORCE_DESIGN | stop | Confirm exact-source, immutable-design and active Data Loader governance before handoff |
| BTCC.READY_FOR_HANDOFF | terminal | 70 | terminal | none | BTCC.CHECK_HANDOFF | stop | Return validated task-rule results; this is not an import or success claim |
| RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return missing, invalid, unsupported or blocked facts and one safe next action |
