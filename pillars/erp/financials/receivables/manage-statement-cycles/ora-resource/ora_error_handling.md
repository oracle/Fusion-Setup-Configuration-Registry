# Statement cycle error handling

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Ambiguous cycle, interval or date | Target scope, requested identity and match count |
| Invalid calendar | Row number, rejected field and corrective action without exposing customer data |
| Stale baseline or wrong package | Task code, expected shape and evidence needed to resume |
| Submitted work | Owning loader or export process ID, last status and safe next check |

Correct the input or acquire fresh evidence before retrying validation. For an
authorized external job, use the owning workflow's process-status and log
retrieval route. After a partial or uncertain result, obtain a new current
export and reconcile it before proposing changes.

The root application module can commit interval records before it reads and commits the header/date object. On an error, inspect both batches through a new export before retry. The date entity sets Printed to Y when PrintDate is set to a non-null value. Preserve both fields and verify each separately during reconciliation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STCY.RETURN_PLAN | terminal | 40 | terminal | none | STCY.REVIEW_CHANGE | stop | Return the checked planning result with target scope and unresolved execution gates |
| STCY.HANDLE_ERROR | step | 50 | error_handler | reported->STCY.RETURN_ISSUES | none | stop | Return the failure class and the next evidence or input needed |
| STCY.RETURN_ISSUES | terminal | 60 | terminal | none | STCY.HANDLE_ERROR | stop | Return unresolved issues with readyForSubmission false |
