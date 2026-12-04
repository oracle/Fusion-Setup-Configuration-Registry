# Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_process_context | Always | Task code, target and selected workflow context | Require PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS and exactly one authorized target; verify the payload host matches it | VerifiedTask, VerifiedTarget | Reject conflicting identity or target; unavailable is not absent |
| verify_request_preview | After local payload construction | Payload file, local validation output, target and distinct durable output path | Require a locally validated preview with valid=true and network_call_made=false, exact fixed job and argument shape, retained payload_sha256, no unapproved selectors and a writable task-local receipt destination | PreviewPath, PayloadSha256, ReceiptPath | Hold local mismatch before a business call; do not silently substitute an adapter |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| track_process_request | Resume or post-submit tracking | Captured requestId, expected fixed job and target | GET /ess/rest/scheduler/v1/requests/{requestId}, only through core.fusion-api.ess-job-submitter | requestId, jobDefinitionId, state, processPhase, cause, completion time, errors and ECID when available | Use the documented Core ESS request-id tracking workflow. Require the returned requestId to match the accepted receipt; a present jobDefinitionId must match. When jobDefinitionId is absent or null, bind the job through the authoritative accepted receipt and disclose that source. Persist a sanitized identity diagnostic even on conflict. This resolver cannot submit. | RequestIdentity, StatusReceipt, LatestState | Reject missing/mismatched identity or failed response; timeout is pending, never a new-submit instruction |

No report installation, reporting-profile binding, fixture, or business-object lookup is required for submission. Scheduler status establishes only the process outcome; do not claim independently verified business effects without actual evidence.

Both submission and tracking delegate to the supported Core ESS command, with
approved target bindings checked by Core before authentication. The task's
runtime adapter imports no internal framework Python module. Its local preview
is offline; the live GET described above runs only during receipt-bound resume.

## Retained ESS logs and output

Use core.fusion-api.rest-api-client with the configured target, explicit token cache and `--no-open-browser` to GET `/fscmRestApi/resources/11.13.18.05/erpintegrations`. Query `finder=ESSExecutionDetailsRF;requestId={requestId}` for execution details. For existing retained files use `finder=ESSJobExecutionDetailsRF;requestId={requestId},fileType=LOG`, then `fileType=OUT` for output. These are read-only retrievals; never rerun a report or process to obtain diagnostics.

Require HTTP success and the captured request identity (`ReqstId`) before using the response. For `downloadESSJobExecutionDetails`, decode `DocumentContent` as base64 ZIP, validate archive integrity, reject absolute paths, traversal and excessive decompressed sizes, and retain safe members under the active task artifact directory. Do not print base64 payloads. A valid empty ZIP means no retained files were returned; record that coverage limit without inferring success or absence of errors. Inspect returned logs/XML for arguments, no-work and errors, and keep scheduler status separate from independent business-effect verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.REFERENCES | step | 4 | evaluate_result | passed->RBN.DESIGN;failure->RBN.ISSUES | RBN.DEPENDENCIES | stop | Verify task and target context; actual ESS status GET uses the core runtime branch |
