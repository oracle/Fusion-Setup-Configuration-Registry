# Outcomes and error handling for clearing accounts reconciliation

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required input or ambiguous scope | Return the field, intended operation and the smallest clarification needed. Preserve the original request |
| Wrong chart, disabled ledger or missing account eligibility | Identify the failed prerequisite, evidence source and affected scope. Provide its owning setup task |
| Permission, transport or incomplete export | Return unknown for uncovered facts. Keep an authorized inventory scoped. Require complete evidence before asserting global absence |
| Existing identical type or update | Return no_change with identity, scope and comparison evidence. Skip candidate preparation, upload and import |
| Name collision, changed create-only field or unknown native operation | Return the conflicting identity or field-level difference. Preserve the existing definition |
| Submission timeout, warning, partial success or row error | Keep the original process ID, status, sanitized messages and affected keys. Check that process through the selected executor and independently reread affected definitions before preparing any correction. An unknown submission must not be repeated automatically |
| Successful process but missing or different readback | Report process completion and list unverified or differing fields. Verify the original identity and candidate digest in the same environment |
| Successful inactivation | Confirm inactive status on fresh readback. Previously reconciled groups retain their history and remain available for reversal through the separate operational workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Inspection or preview | Requested operation, environment, identity, scope, matching rule and filter, start date, active status, manual tolerances, differences and any gaps |
| FSM handoff | Catalog task code, evidence coverage, native package validation, changed fields, immutable archive digest and the loader's own preview/authorization state |
| Reconciliation | Distinguish preparation, submission, process completion and independently verified configuration. Retain process and readback evidence under the selected project's access controls |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAR.EXECUTION_GATE | decision | 60 | execution_gate | pass->CAR.PREVIEW_READY;blocked->CAR.HANDLE_ERROR | CAR.COMPARE | stop | Confirm the task, target, intended differences, native mapping and immutable archive before returning readiness to the calling workflow |
| CAR.REVIEWED | terminal | 70 | terminal | none | CAR.COMPARE | stop | Return the authorized read-only review and its coverage |
| CAR.NO_CHANGE | terminal | 71 | terminal | none | CAR.COMPARE | stop | Return the exact comparison with no import handoff |
| CAR.PREVIEW_READY | terminal | 72 | terminal | none | CAR.EXECUTION_GATE | stop | Return the candidate to the calling workflow for the loader's preview and authorization |
| CAR.HANDLE_ERROR | step | 90 | error_handler | reported->CAR.RETURN_ISSUES | none | stop | Preserve the affected identity, stage, evidence scope, process ID if present and corrective action |
| CAR.RETURN_ISSUES | terminal | 100 | terminal | none | CAR.HANDLE_ERROR | stop | Return unresolved findings and the evidence needed to resume |
