# Errors and reconciliation

Task: Manage Accounting and Reporting Sequences. Source-backed create and matching update are supported; field certainty is independent. Run Book owns task inputs and orchestration; core.data-loader owns payload processing, preview, approval and writes.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing target reference warning | Preserve application diagnostics. A skipped context/assignment is an unsatisfied requested requirement even if the process completes. SRC-CODE-IMPORT-AM. |
| Partial XML-group commit or processing error | Capture exact task/process identity and partial outcomes. Freshly export and reconcile requested and unaffected rows before deciding any recovery. No automatic retry. SRC-CODE-IMPORT-AM. |
| Input or reference evidence unavailable | Stop the affected design with exact missing field/contract and next evidence action. Never invent a default or current configured value. |
| End-date then disable without a qualified FSCR maintenance route | Report catalog_or_metadata_mismatch at operation-contract-validation. Preserve both requested operations and their order; perform neither an unsafe end-date import nor the subsequent disable. Identify the missing independent existing-assignment identity/new-date contract and persisted-state verification. Do not replace the missing route with a browser or direct internal service call. SRC-SEQ-LIFECYCLE-20261203. |
| Transport, auth or timeout | Use the active core error handling route and preserve accepted process identity. Do not replay a live import. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation result | Requested entity/operation, exact identity, source-backed and unresolved fields, reference ambiguity and every blocking requirement. |
| Post-import verification | Process result plus fresh persisted-state reconciliation for all requested rows and unaffected baseline. Process completion alone is insufficient. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unapproved write | Do not submit outside Run Book / core.data-loader approval. |
| Identity or audit failure | Do not waive key, audit, package-integrity or authorization controls. |
| Recovery uncertainty | Do not call end-date or disable a physical delete, and do not claim baseline restoration without evidence. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SEQ.ERROR_GATE | step | 60 | execution_gate | success->RETURN_SUCCESS;failure->SEQ.RETURN_ISSUES | SEQ.DESIGN | stop | create or update validation results |
| RETURN_SUCCESS | terminal | 65 | terminal | none | SEQ.ERROR_GATE | stop | All applicable validation checks passed; no import completion is implied |
| SEQ.RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | Any failed validation gate |

