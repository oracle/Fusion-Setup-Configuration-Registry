# Tolerance Rule Errors and Handoff

<!-- fscr-supported-operations: create, update -->

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business value or exact target | Ask only the bounded missing-value question and create no candidate |
| EO validation rejection | Retain the exact attempt and source error; classify CE_INVALID_DATE_TOL, CE_INVALID_AMOUNT_TOL, CE_INVALID_PERCENT_TOL, CE_ENABLE_TOLERANCE_RULE or FND_CMN_RCRD_VAL as reported, not invented |
| Failed or unknown import outcome | Preserve attempt identity; obtain fresh exact-task export to detect partial persistence; never resubmit that candidate |
| Restoration | Derive reversal from the fresh exact baseline; validate and approve a new immutable artifact |
| Physical deletion or end-date request | Explain the selected CSV workflow has no qualified delete or end-date operation; do not substitute a direct service or UI write |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Data Loader | Environment, exact task, complete normalized design, defaults, baseline/candidate bindings, row counts, changes, validation and limitations |
| After submission | Original request/process identity, terminal status, failed-row count, warnings/errors and exact fresh-export reconciliation |
| Completion | Requested values, preservation, unrelated-row checks and cleanup or retained-data outcome; upload acceptance is not success |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing live authority, material input, effective access or field-specific assignment evidence | No live candidate/handoff |
| Changed design, candidate bytes or evidence | No reuse of prior approval |
| Unknown outcome, stale baseline or failed attempt | No automatic resubmission |
| Direct task write requested | No bypass of core.data-loader or core.runbook |

Customer approval follows active Run Book, Task Hook and core.data-loader contracts. Developer test keywords are not customer runtime requirements. No task-level file performs an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.HANDOFF | decision | 60 | execution_gate | valid->CETOL.DONE;blocked->RETURN_ISSUES | CETOL.DESIGN | stop | Return validated task-rule results to the active Run Book/Data Loader workflow |
| CETOL.DONE | terminal | 70 | terminal | none | CETOL.HANDOFF | stop | Task-rule evaluation succeeded; this is not live import success |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | A preceding task rule reports an issue |
