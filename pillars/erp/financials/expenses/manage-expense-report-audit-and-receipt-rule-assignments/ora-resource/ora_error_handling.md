# Assignment diagnostics and governed handoff

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required supported mapping, date or reference is missing or invalid | Ask all identifiable missing supported inputs together with affected assignment and reason. |
| Catalog or metadata mismatch | Task, family, package or field contract conflicts or remains incomplete | Stop dependent execution and retain the evidence gap. |
| Auth/authz | Authentication fails or Fusion denies access | Delegate to the governed authentication or security workflow. Do not broaden access. |
| Transport/environment | Connectivity or transport prevents a verified response | Report the failed operation without declaring business input invalid. |
| Fusion API | Fusion returns an API error, including HTTP 500 | Retain redacted diagnostics; HTTP 500 is not proof of invalid Business Unit or rule. |
| Process timeout | An existing export or import job has not completed within its approved window | Save environment, task code, process ID, last status and elapsed wait. Obtain approval before further polling under the export contract; never resubmit to check status. |
| Process failed | Fusion reports a terminal failed job | Retrieve available ProcessLog and status evidence through its declared core/shared service; preserve partial results. |
| Artifact persistence | Evidence or package cannot be safely written | Stop before the next side effect and report the intended workspace destination. |
| Approval blocker | Run Book binding, complete validation or immutable Data Loader preview approval is missing | Do not upload or initiate import. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before import | Exact environment, operation, supported assignments, preservation scope and Data Loader final immutable preview. A later approval is required by the current Data Loader session contract. |
| After failure or timeout | Actual status, affected operation, redacted diagnostics, external identifiers, known upload/import effects and a safe next action. |
| Recovery | No automatic retry of an export creation or live mutation. Delegate only permitted authentication and safe-read retries to core services; reconcile uncertain outcomes before any separately approved retry. |
| Sensitive evidence | No credentials, token material, private keys, authorization headers or sensitive raw payloads in diagnostics or commits. |

The reviewed importer captures processing failures in MigratorStatus; it does
not turn a client-side validation change into a Fusion server repair. Sources:
ASSIGN-RECEIPT-AM and the governing export, Run Book and Data Loader contracts.

A UCM check-in denial is an upload authorization failure, separate from task,
Business Unit and Data Loader metadata access. Preserve the returned account,
status and safe error details. Report confirmed uploads and whether initiation
was attempted; without a returned import request, there is no import job to
monitor. Do not retry the upload, change its UCM account, impersonate another
user or add an author override. Access remediation belongs to the customer's
separate security administration workflow, outside this skill. After access is
resolved, use a fresh Data Loader validation session and approval preview.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASSIGN_HANDOFF | step | 4 | execution_gate | success->ASSIGN_DONE;failure->ASSIGN_ERRORS | ASSIGN_DESIGN | stop | All qualification and validation gates passed; return to governing workflow only |
| ASSIGN_DONE | terminal | 5 | terminal | none | ASSIGN_HANDOFF | stop | Return validated facts; no live submission by this resource |
| ASSIGN_ERRORS | step | 6 | error_handler | failure->ASSIGN_RETURN_ISSUES | none | stop | An upstream gate fails or remains incomplete |
| ASSIGN_RETURN_ISSUES | terminal | 7 | terminal | none | ASSIGN_ERRORS | stop | Return unresolved facts and verified effects |
