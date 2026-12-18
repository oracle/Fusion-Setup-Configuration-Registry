# Time Balance Definitions Error Handling

## Source Basis

- User-approved message wording and availability from release 27B, 3 November 2026.
- knowledge/setup-task-catalog/effective/setupTasksAll.json declares AvailableFlag, ExportImportSupportedFlag, and CSVExportImportSupportedFlag as Y for ORA_HWM_MANAGE_TIME_BALANCE_DEFINITIONS. The retained FSM mode and blank Business Object do not establish a supported 27B execution route.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| The target current release is before 27B | Display the exact Unsupported release message from Disclosure Rules verbatim and stop before any further task processing |
| Current-release details are missing, conflicting, or uncomparable | Display the Release unavailable guidance and stop; do not infer support or report a confirmed unsupported release |
| The target current release is 27B or later | Release eligibility passes; return the Execution route unavailable blocker because this task has no confirmed configuration execution contract |
| The environment-information lookup fails | Classify the failure safely and stop; do not classify a failed lookup as unsupported release |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Target identity is missing or current-release evidence is missing, conflicting, or uncomparable | Verify the exact target and retrieve comparable current-release evidence through the shared skill |
| Catalog mismatch | The release is before 27B, or the release passes but the supported execution route is not authored and verified | Disclose the corresponding message; do not execute another route |
| Auth/authz | Shared environment lookup reports authentication or authorization failure | Follow the shared client's permitted safe-read recovery once; stop if access remains rejected |
| Transport/environment | The selected target cannot be reached or the read times out | Report target, stage, safe failure details, and the next authorized check; do not infer eligibility |
| Fusion API | The shared API rejects the environment-information request | Report the safe API failure and resolve it before another declared attempt |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Unsupported release | Display verbatim: Time Balance Definitions can't be configured through FSCR in the current Release. Configure Time Balance Definitions in the application's user interface. |
| Release unavailable | Time Balance Definitions release eligibility could not be verified for the target environment. Verify the environment's current release before continuing. |
| Execution route unavailable | Time Balance Definitions meets the minimum release requirement, but its supported FSCR configuration workflow has not been verified. Confirm and author the supported execution route before continuing. |
| Lookup failure | Exact task name and code, target environment, failure class, current node, sanitized failure details, and one safe next action; never include credentials or tokens |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Release is before 27B or release eligibility is unverified | Do not perform task validation, task lookups, sample generation, preview, approval, export, import, or configuration |
| Release is 27B or later but execution route is unverified | Do not invoke the retained FSM route, invent a REST endpoint or Business Object, or infer a supported operation from catalog flags |
| The message directs the user to the application UI | Do not navigate or configure through the browser as an alternate FSCR route |
| The environment-information lookup fails | Do not display a confirmed unsupported-release message, fabricate release values, or retry beyond the shared client's permitted safe-read policy |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TBLDEF.RETURN_UNSUPPORTED_RELEASE | terminal | 10 | terminal | none | TBLDEF.CHECK_RELEASE_SUPPORT | stop | The current release is before 27B; display the exact Unsupported release message from Disclosure Rules and return UNSUPPORTED without further task processing |
| TBLDEF.RETURN_RELEASE_UNAVAILABLE | terminal | 20 | terminal | none | TBLDEF.CHECK_RELEASE_SUPPORT | stop | Current-release evidence is missing, conflicting, or uncomparable; display Release unavailable guidance and return MISSING |
| TBLDEF.RETURN_ROUTE_REQUIRED | terminal | 30 | terminal | none | TBLDEF.CHECK_RELEASE_SUPPORT | stop | The current release is 27B or later; display Execution route unavailable guidance and return FAILED with catalog mismatch; no configuration route is authorized |
| TBLDEF.HANDLE_ERROR | terminal | 40 | terminal | none | none | stop | A declared lookup failure or blocker occurs; return FAILED with the safe failure classification and one next action |
