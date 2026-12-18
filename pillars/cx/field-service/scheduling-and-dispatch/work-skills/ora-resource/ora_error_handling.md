# Work Skills Design Validation Outcomes

## Error Situations

| Situation | What Should Happen |
|---|---|
| Workbook structure is incomplete | Stop before preview and identify the missing worksheet, column, or condition value |
| A design rule blocks | Stop before preview, identify the failing Work Skills rule, affected skill or condition where supplied, and the permitted correction |
| Routing or optimization evidence is absent for an advanced design | Stop before preview; do not claim end-to-end eligibility or optimization validation from workbook data alone |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| RETURN_ISSUES | Rule ID, blocking condition, affected workbook data when available, recommendation, and whether correction is allowed before preview |
| RETURN_READY_FOR_PREVIEW | The completed validation path and explicit statement that a separate preview and approval are required before any live change |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| RETURN_ISSUES | terminal | 11 | terminal | none | none | stop | A validation rule blocks or required workbook input is invalid |
| RETURN_READY_FOR_PREVIEW | terminal | 12 | terminal | none | WS.ADVANCED_VALIDATION | stop | All applicable design rules pass |

## Diagnostic retention

The runner returns exit status 2 on handled errors and emits one JSON record on
stderr. Ordinary blocked and partial-failure records contain `status`, `taskCode`,
and `message`. Partial failures retain
completed progress and errors in that same record. Group labels and control
characters are escaped in diagnostic text. Consumers should parse the JSON
rather than depend on the former plain-text error prefix. Escaping diagnostics
does not alter workbook payloads or encoded resource paths.

If execution finishes but project evidence cannot be persisted, the runner emits
the retained progress record instead. It includes `status`, `stage`,
`failureClass`, `sha256`, `completedCount`, `completedSequences`, `errors`, and
`recommendedAction`, but has no top-level `taskCode` or `message`. Consumers must
read the cause from `errors` and preserve completed progress without replaying
writes to repair evidence storage.

The shared runner saves allow-listed HTTP status/code/field and standard problem titles before temporary execution cleanup, including a failure at the first write. Project evidence includes the approval digest, failing sequence, completed count and failure class; no raw request or response body is copied there. A bounded, redacted problem-detail record is retained separately in a fresh private directory outside the repository, with directory mode 0700 and file mode 0600. The failure message identifies this private troubleshooting path. Request values, URLs and credential patterns are masked; do not publish this diagnostic as a reusable repository artifact. If the client provides no structured response, record responseAvailable=false and do not invent an API cause. No failed write is retried automatically. Previously discarded responses cannot be reconstructed by this fix.
