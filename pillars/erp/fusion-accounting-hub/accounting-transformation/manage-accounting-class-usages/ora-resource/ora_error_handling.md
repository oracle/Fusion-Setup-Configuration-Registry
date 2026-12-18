# Accounting Class Usages Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| XLA_ACU_NO_DELETE | Report the rejected delete with the process or usage key |
| XLA_AB_NO_UPDATE_ASSIGNMENT | Report the rejected change with the usage and class keys |
| XLA_ACU_INVALID_ENABLEDFLAG | Report the FSM rejection with the exact process, usage, ledger and requested status. Preserve the original request diagnostics and sibling states |
| XLA_ACU_ACCCLASSASS_NOT_UNIQUE or XLA_COMMON_DUP_NAME | Report conflicting class/name and parent scope; no automatic removal/rename |
| XLA_AB_SETUP_PRE_IMPORT_ERROR | Inspect target application short-name/ledger-name resolution; service may exclude a process. Accepted request does not prove object success |
| HTTP 400/failed migration | Report the request ID, status and available redacted log or row/object errors. Identify a failing field only when the diagnostics name it. A recovery record may reference the request ID and core's protected preflight evidence for the retained archive. Keep archive contents, hashes and approval envelopes out of the user-facing error report. |
| Partial success/unknown outcome | Return core status and available diagnostics for the original request and stop. On a separate recovery request, reconcile affected rows from a fresh authorized scoped baseline before proposing a correction. Preserve confirmed successes |
| Missing native contract | Report exact operation/null/delete gap; no invented marker or manual UI-confirmation prerequisite |
| Timeout | Report ID, last status, elapsed wait and next-check route; no resubmission |
| Failed readback/restore | Keep verification/cleanup unresolved; retain original/actual evidence and respect concurrent changes |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Invalid value/identity or duplicate | Correct source/intent and revalidate |
| Catalog mismatch | Native task/operation/spec differs | Resolve target contract |
| Auth/authz | Core reports authorization failure | Core auth policy; no identity substitution |
| Transport/environment | Connectivity/availability | Retain diagnostics; owning workflow recovery |
| Fusion API | Request/application rejection | Retrieve diagnostics; prove correction |
| Process timeout | Completion unknown | Stop; explicit status request |
| Process failed | Terminal/object/row errors | Reconcile before fresh load |
| Artifact persistence | Unsafe path/missing immutable source | Stop; correct persistence |
| Approval blocker | Core approval needed or binding changed | Follow core's approval for the exact preview. A changed binding requires fresh preflight and Task Hook validation before approval. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Field/key, rule, evidence gap and correction; separate facts from hypotheses |
| Core preview | Core's required preview verbatim; detailed immutable plan remains internally bound to approval |
| Result | Separate submission, terminal status, row/object result, fresh FSM verification and cleanup; validation is not execution success |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Failed/unknown request | No automatic upload/import retry, alternate endpoint, SQL or duplicate submission |
| Missing package row | No inferred deletion/cascade |
| Correction after preflight | Prepare a corrected input separately and repeat core preflight, Task Hook validation and approval. Preserve the previously reviewed archive. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.VALIDATED | terminal | 60 | terminal | none | ACU.ENFORCE_DESIGN | stop | Return VALIDATED_FOR_CORE, not approval/submission/completion |
| ACU.HANDLE_ERROR | step | 90 | error_handler | handled->ACU.BLOCKED | none | stop | Classify failure and retain actionable evidence |
| ACU.BLOCKED | terminal | 100 | terminal | none | ACU.HANDLE_ERROR | stop | Return issues without external action |
