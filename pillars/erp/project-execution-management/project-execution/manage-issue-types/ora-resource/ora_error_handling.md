# Error Handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| `PJE_ISSUE_TYPE.MISSING_INPUT` | Return VALIDATION_FAILED with the missing business field or operation. |
| `PJE_ISSUE_TYPE.INVALID_INPUT` | Return VALIDATION_FAILED with the affected fields and the expected input. Preserve original values. |
| `PJE_ISSUE_TYPE.PROTECTED_TYPE` | Return VALIDATION_FAILED for a proposal targeting or conflicting with General. |
| `PJE_ISSUE_TYPE.INVALID_TEMPLATE` | Return VALIDATION_FAILED with the archive scope, structure or header mismatch. Obtain the exact task template through Task Level Export. |
| `PJE_ISSUE_TYPE.INVALID_PROJECT_PATH` | Return VALIDATION_FAILED for the affected path. Use the active project directory, select existing ZIP inputs inside it, and choose a new output in an existing project directory. |
| `PJE_ISSUE_TYPE.ROUTE_HELD` | Return BLOCKED for an out-of-scope operation. |
| `PJE_ISSUE_TYPE.EXPORT_UNVERIFIED` | Return BLOCKED when the selected export did not complete or its receipt or artifact cannot be verified. |
| `PJE_ISSUE_TYPE.NAME_CONFLICT` | Return VALIDATION_FAILED if a create would target an existing name. |
| `PJE_ISSUE_TYPE.EXISTING_TYPE_REQUIRED` | Return VALIDATION_FAILED if the update cannot identify one saved type by exact name. |
| `PJE_ISSUE_TYPE.UPDATE_SCOPE` | Return VALIDATION_FAILED if the proposed package changes an unsupported attribute or exceeds the verified one-field update. Use a fresh source-language export for a Description change. |
| `PJE_ISSUE_TYPE.BULK_NOT_SUPPORTED` | Say that creating multiple issue types in one import is not supported. Ask which single type to process and stop before upload. |
| `PJE_ISSUE_TYPE.TRANSLATION_NOT_SUPPORTED` | Say that editing the requested translation is not supported. For a supported base operation, use a ZIP with only the required display-language row. |
| `PJE_ISSUE_TYPE.READBACK_MISMATCH` | Return RECONCILE and identify each absent or mismatched requested row. Check known process status and saved state before any authorized retry. |
| `PJE_ISSUE_TYPE.BASELINE_DRIFT` | Return RECONCILE when a previously present parent or translation group differs from the baseline. Use the owning process history to establish what changed. |

## Error Classifications

| Result Category | When Used | Next Action |
| --- | --- | --- |
| Input validation | The supplied operation, business values or archive inventory fails a local check | Return all established independent issues and leave dependent checks unassessed. |
| Catalog or metadata mismatch | The task or native template scope disagrees with the selected task | Confirm the exact catalog identity and retain the actual mismatch. |
| Authentication, environment, or export process failure | The owning export workflow cannot authenticate, submit, poll, or download | Keep the owner's classification, process ID, safe log reference and elapsed time. Reconcile the same process before a new export. |
| Run Book binding unavailable | The owning workflow has no confirmed active binding for the project | Retain any checked package. Report the import blocked before submission and saved-state verification not executed. Refer an indeterminate creation to the owning Run Book workflow. |
| Business-object failure | FSM import history shows an object error, including `JBO-25050`, despite successful detail statuses | Report the exact object diagnostic, import results and independent saved-state evidence. Keep partial or unknown outcomes visible. |
| Native product gap | The native format cannot express the operation or verified FSM behavior establishes it is unsupported | Report the unsupported capability with its evidence. Classify invalid data and undiagnosed failures separately. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.RETURN_VALIDATION | terminal | 90 | terminal | none | PJE.IT.CHECK_OMISSIONS | stop | Return VALIDATED for local checks or the Task Hook result for the selected Data Loader workflow. A passing package check does not establish submission or saved state. |
| PJE.IT.RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return BLOCKED or VALIDATION_FAILED with evidence and the affected checks. For an input conflict stop the entire batch before preview or approval. |
