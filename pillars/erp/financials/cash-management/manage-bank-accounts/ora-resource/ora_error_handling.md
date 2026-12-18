# Manage Bank Accounts errors and execution boundaries

Task: Manage Bank Accounts / CE_MANAGE_BANK_ACCOUNTS.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing input/reference | Return exact bounded questions; do not create a candidate while material input is unresolved |
| Malformed/wrong package or hash mismatch | Stop before Data Loader; retain input and validation evidence |
| Known invalid application input | Report exact field, row and rule; do not silently default, retry or accept an evidence override |
| Failed or unknown import | Preserve candidate, logs and attempt; obtain a fresh exact-task export for partial persistence; never resubmit the candidate |
| Successful import | Require terminal success, zero failed rows and no unresolved warnings; upload confirmation alone is not success |
| Fresh-export mismatch | Report every requested and preservation mismatch. Repair only owning task artifacts; start a new evidence-bound attempt |
| Hidden downstream state | Task exports do not prove hidden CE_BANK_ACCOUNT_CASH_CCIDS or runtime transaction state. Declare the limit; never infer preservation from UI appearance |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design | Complete normalized business design and all expected effects; current environment, scope and limitations |
| Submission | Immutable package identity/hash, task, row counts, validation and cleanup/retained-state plan through the active Data Loader approval contract |
| Completion | Terminal process evidence, zero failed rows, warnings disposition, fresh export requirement matrix and actual cleanup/residual inventory |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Execution route missing | Do not substitute direct REST writes, a browser import or a task-specific live client |
| Unknown outcome or failure | Do not reuse/resubmit the failed or uncertain candidate |
| Unsupported operation | Do not convert delete to an undisclosed end-date or key rename to create |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEBA.HANDOFF | step | 60 | execution_gate | ready->CEBA.READY;issues->RETURN_ISSUES | CEBA.DESIGN | stop | Validated complete request |
| CEBA.READY | terminal | 70 | terminal | none | CEBA.HANDOFF | stop | Ready for active Run Book/Data Loader preview and approval; not a mutation result |
| RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | A missing fact, failed check or unresolved execution outcome |

<!-- E2E-DISCOVERY:CE4748-NULLABLE-ROOT-CLEAR-SOURCE-20261119 -->
## Explicit clearing of nullable bank-account fields

Omitting a requested edit preserves the fresh exact-account baseline. An explicitly requested clear of the ordinary nullable root Description or EndDate is a different intent: carry an exact empty scalar value and an included empty CSV cell, using the captured FSM explicit-null XML path. Do not coerce missing or whitespace-only customer input into clearing, fabricate a null token, or apply this date exception to keys, StartDate, other date fields, required values, or service-owned controls. EndDate chronology is checked when both dates exist. A baseline-derived reverse update may restore the exact originally blank EndDate through this same field-specific contract. Preserve all other independent values, children and unrelated rows. The supporting framework source is FSCORE_MAIN_GENERIC_221117.0900.S; deployed equivalence and live clearing are not asserted. Source IDs: SRC-FSM-CSV-NULL-221117, SRC-FSM-MODEL-NULL-221117, SRC-FSM-IMPORT-NULL-221117, SRC-FSM-STAGING-VO-NULL-221117, SRC-FSM-STAGING-EO-NULL-221117. The new empty-date allowance is update-only and must be checked using the operation context; key checks and create date validation stay strict. Both EndDate normalization and baseline-derived blank rollback conversion must use the same task-qualified rule.
