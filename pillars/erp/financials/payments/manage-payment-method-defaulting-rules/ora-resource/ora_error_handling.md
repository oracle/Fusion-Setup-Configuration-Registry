# Payment Rule Error Handling

Task: Manage Payment Method Defaulting Rules (IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES). Run Book owns inputs and orchestration. Data Loader owns validation/preview, approval and writes. These resources return task-rule results; they do not submit imports.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required input/reference or Partial resolver | Return MISSING with affected field, exact evidence gap and safe next action. Preserve intent; do not label missing evidence as invalid or unsupported. |
| Invalid package/identity/audit/known unsupported operation | Return FAILED or UNSUPPORTED as appropriate before submission. Explain the violated contract and correction; no readiness override bypass. |
| Read-only preflight unavailable | Disclose availability separately from successful zero/many match and follow the declared fallback only when proven. |
| Import processing or row error | Retain permitted sanitized diagnostics and original process identity. Row errors and partial persistence are possible; atomic rollback is unproved. Reconcile partial/uncertain state before a human retry decision. |
| Accepted initiation | Return the active Data Loader initiation result immediately. Subsequent authorized status/reconciliation uses the original identity and active status workflow. |
| Retry request | A failed/uncertain import is never automatically replayed. Require reconciliation, corrected input if needed, fresh preview and separate governing approval. |
| Fusion success / Run Book synchronization failure | Report independently, keep task In Progress and recover synchronization without resubmitting successful Fusion work. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule handoff | Exact task, operation, validated inputs, missing evidence/warnings, safe next action and verified effects. Follow active Data Loader retention; no persisted memory-only preview/envelope or credentials. |
| Completion | Fresh persisted-state and preservation evidence, restoration/residual-state result, and human completion decision. Never treat process success, graph readiness or automated PASS as semantic approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PMDR.HANDOFF | step | 60 | execution_gate | passed->PMDR.RETURN_RESULTS;failed->PMDR.HANDLE_FAILURE | PMDR.DESIGN | stop | Return complete task-rule results to invoking Run Book/Data Loader; do not submit |
| PMDR.RETURN_RESULTS | terminal | 70 | terminal | none | PMDR.HANDOFF | stop | Return task validation result; not live completion or mutation approval |
| PMDR.HANDLE_FAILURE | step | 80 | error_handler | handled->PMDR.RETURN_ISSUES | none | stop | Any failed/missing task-rule result; classify and disclose |
| PMDR.RETURN_ISSUES | terminal | 90 | terminal | none | PMDR.HANDLE_FAILURE | stop | Return MISSING/FAILED/UNSUPPORTED with exact safe next action |

<!-- E2E-DISCOVERY:PMDR-SDD-20261102-04 -->
## Source contradictions requiring exact handling

For cross-border and currency conditions, preserve the reviewed DOMESTIC, FOREIGN and FOREIGN_AND_DOMESTIC contract; do not normalize these values to Y/N. AMOUNT and PAYMENT_AMOUNT have no proven alias relationship. Amount-based authoring is excluded for this task across entry points; preserve existing rows. Legal-entity exported display text and the required import identifier can differ. Do not treat a name, identifier and local ID as interchangeable; verify the exact portable import identity before an affected mutation. Source IDs: SDD-11, SDD-13, SDD-03, SDD-16, SRC-CODE-20261030-001, SRC-RESOLVER-20261102-005, SRC-PRODUCT-LEAD-AMOUNT-20261104.

<!-- E2E-DISCOVERY:PMDR-AMOUNT-OWNER-20261104 -->
## Product clarification: amount-based authoring

Amount-based rule creation is unavailable through this task by UI, FSM import, service or REST. Do not author such rules or translate AMOUNT to PAYMENT_AMOUNT. Explain this limitation and stop before preparing an amount-based rule. Preserve all existing exported rows and ordinary field, reference, operator, ownership and lifecycle controls. Earlier source-only amount-authoring gaps are superseded by this product clarification for task scope; alias equivalence and global evaluator non-use are not asserted. Source: SRC-PRODUCT-LEAD-AMOUNT-20261104 (product clarification relayed by the developer, 4 November 2026).
