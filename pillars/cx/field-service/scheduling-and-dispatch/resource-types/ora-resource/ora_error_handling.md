# Resource Types Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Workbook input is missing, ambiguous, or invalid | Stop before preview, identify the affected worksheet, label, or conflicting selection, and request correction. |
| A Resource Type design rule blocks preview | Return the rule ID, blocking condition, and permitted correction; do not release the preview. |
| REST execution contract is incomplete | Stop before mutation and request the endpoint, API version, method, payload mapping, identity rule, preview contract, and read-back query. |
| A REST mutation result is uncertain | Do not retry automatically; require documented read-back reconciliation before any further mutation. |
| A PUT succeeds but its GET verification fails | Stop the sequence immediately, preserve a redacted partial-failure record, and do not send any remaining PUT. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Workbook intake is missing or invalid | Correct the workbook and rerun validation. |
| design_enforcement | An RT rule blocks the proposed model | Correct the model before preview. |
| execution_contract_missing | REST behavior is not documented | Supply the missing contract; do not infer it. |
| mutation_uncertain | A REST mutation outcome cannot be verified | Reconcile with documented read-only verification; do not replay the mutation. |
| partial_execution | A request failed or verification failed after an earlier request may have applied | Stop; read back the affected object; prepare an approved recovery or continuation preview. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A design rule blocks preview | Do not bypass the rule or replace it with a generic recommendation. |
| REST contract is incomplete | Do not construct an endpoint, payload, browser workflow, or substitute import route. |
| A write outcome is uncertain | Do not automatically POST, PATCH, PUT, or DELETE again. |
| A partial execution is detected | Do not send later requests, auto-rollback, or reuse the prior approval checksum. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RT.RETURN_SUCCESS | terminal | 12 | terminal | none | RT.CHECK_CONTRACTOR_SEPARATION | stop | The applicable Resource Type design rules pass |
| RT.RETURN_ISSUES | terminal | 13 | terminal | none | none | stop | Workbook validation or design enforcement returns a blocker |

## Diagnostic retention

The runner returns exit status 2 on handled errors and emits one JSON record on
stderr. Ordinary blocked and partial-failure records contain `status`, `taskCode`,
and `message`. Partial failures retain
completed progress and errors in that same record. Labels and control characters
are escaped in diagnostic text, including duplicate-detail and missing-English-name
errors. Consumers should parse the JSON rather than depend on the former
plain-text error prefix. Escaping diagnostics does not alter workbook payloads.

If execution finishes but project evidence cannot be persisted, the runner emits
the retained progress record instead. It includes `status`, `stage`,
`failureClass`, `sha256`, `completedCount`, `completedSequences`, `errors`, and
`recommendedAction`, but has no top-level `taskCode` or `message`. Consumers must
read the cause from `errors` and preserve completed progress without replaying
writes to repair evidence storage.

The shared runner saves allow-listed HTTP status/code/field and standard problem titles before temporary execution cleanup, including a failure at the first write. Project evidence includes the approval digest, failing sequence, completed count and failure class; no raw request or response body is copied there. A bounded, redacted problem-detail record is retained separately in a fresh private directory outside the repository, with directory mode 0700 and file mode 0600. The failure message identifies this private troubleshooting path. Request values, URLs and credential patterns are masked; do not publish this diagnostic as a reusable repository artifact. If the client provides no structured response, record responseAvailable=false and do not invent an API cause. No failed write is retried automatically. Previously discarded responses cannot be reconstructed by this fix.
