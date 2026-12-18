# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or invalid input | Name the ceiling, affected amount row and failed Input Validation rule. Ask for the required corrections together. |
| No amount row | Require at least one amount row; source diagnostic FA_CEIL_NO_CEILINGS. |
| Missing expense year | Request the year of life for the identified amount; source diagnostic FA_CEIL_EXPENSE_NO_YEAR. |
| Invalid amount or dates | Identify the negative amount or reversed date range; source diagnostics include FA_CEIL_NEGATIVE_LIMIT and FA_SHARED_FROM_TO_DATE. Do not correct silently. |
| Overlap, open range or duplicate | Compare the complete relevant schedule before diagnosis. FA_SHARED_LAST_DATE_NULL, FA_SHARED_NO_OVERLAP and FA_CEIL_WRONG_AMOUNT can indicate different violations. |
| Existing or used record | Reconcile the exact identity or use evidence for FA_SHARED_EXISTS or FA_SHARED_CANT_DEL_USED; never choose a new identity or replay automatically. |
| Wrong task or invalid package | Classify catalog mismatch or input validation and stop preparation. |
| Reference failure | Distinguish auth/authz, transport/environment and Fusion API failure from a proven missing or multiple match. Follow core recovery policy. |
| Verified empty DFF configuration | Return NO_CONFIGURED_DFF and continue other setup checks. Omit unconfigured fields and their supplied values from user-facing previews and results; retain unapplied input only in internal evidence, leave new-record DFF fields blank and preserve existing values. This resolved outcome is not a reference failure. |
| Incomplete contract | Report the affected lookup or field and the required next evidence. Do not invent a mapping or API. |
| Artifact cannot be saved | Classify artifact persistence; preserve the original package and stop handoff. |
| Approval missing or stale | Classify approval blocker and resume the owning parent/Data Loader gate without adding another approval flow. |
| Failed or partial import | Classify process failed; retain available status, ProcessLog and errors. Report successful and failed scope separately. |
| Timeout or uncertain outcome | Report target, task, process ID, last status, elapsed wait and next-check path. Do not automatically resubmit. |

## Customer Response

Explain the failed business rule and one safe next action. Retain valid input
and completed checks. Keep credentials, internal identifiers and payloads out
of the customer response; persist sanitized diagnostics in the project.

The parent owns import status and fresh read-back verification. Accepted means
pending verification. Use core timeout and recovery rules, including at most
one cached-token refresh when the owning auth workflow selects it. Never bypass
failure with SQL, a browser or an undeclared API.

## Parent Handoff

Return verified task facts only after applicable input, reference, dependency,
defaulting and design checks pass. The parent then applies its package review
and approval gates; Data Loader owns submission. A handoff is neither an import
receipt nor completed setup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.PARENT_GATE | step | 60 | execution_gate | handoff->CEIL.READY_FOR_PARENT | CEIL.ENFORCE_DESIGN | stop | Return validated facts for parent review and its existing gates. This node never assembles or submits an import. |
| CEIL.HANDLE_INPUT | step | 70 | error_handler | reported->CEIL.INPUT_PENDING | CEIL.VALIDATE_INPUT | stop | Apply Error Situations for missing/invalid input. |
| CEIL.HANDLE_REFERENCES | step | 71 | error_handler | reported->CEIL.REFERENCES_BLOCKED | CEIL.RESOLVE_REFERENCES | stop | Apply the exact reference/DFF blocker or missing-input diagnostic. |
| CEIL.HANDLE_DEFAULTS | step | 72 | error_handler | reported->CEIL.DEFAULTS_BLOCKED | CEIL.APPLY_DEFAULTS | stop | Explain unresolved or unaccepted proposed default. |
| CEIL.HANDLE_DEPENDENCIES | step | 73 | error_handler | reported->CEIL.DEPENDENCIES_BLOCKED | CEIL.CHECK_DEPENDENCIES | stop | Explain the applicable dependency blocker. |
| CEIL.HANDLE_DESIGN | step | 74 | error_handler | reported->CEIL.DESIGN_BLOCKED | CEIL.ENFORCE_DESIGN | stop | Explain the failed design check with exact affected business scope. |
| CEIL.NO_CHANGE | terminal | 80 | terminal | none | CEIL.CHECK_DEPENDENCIES | stop | Return no change only after qualified complete exact comparison; no package/import. |
| CEIL.READY_FOR_PARENT | terminal | 81 | terminal | none | CEIL.PARENT_GATE | stop | Task facts ready for parent review only; no setup mutation or verification has occurred. |
| CEIL.INPUT_PENDING | terminal | 82 | terminal | none | CEIL.HANDLE_INPUT | stop | Return missing/invalid input and safe resume context. |
| CEIL.REFERENCES_BLOCKED | terminal | 83 | terminal | none | CEIL.HANDLE_REFERENCES | stop | Return unresolved reference/DFF readiness and next action. |
| CEIL.DEFAULTS_BLOCKED | terminal | 84 | terminal | none | CEIL.HANDLE_DEFAULTS | stop | Return unresolved default/acceptance requirement. |
| CEIL.DEPENDENCIES_BLOCKED | terminal | 85 | terminal | none | CEIL.HANDLE_DEPENDENCIES | stop | Return unresolved dependency requirement. |
| CEIL.DESIGN_BLOCKED | terminal | 86 | terminal | none | CEIL.HANDLE_DESIGN | stop | Return failed design check and safe correction path. |
