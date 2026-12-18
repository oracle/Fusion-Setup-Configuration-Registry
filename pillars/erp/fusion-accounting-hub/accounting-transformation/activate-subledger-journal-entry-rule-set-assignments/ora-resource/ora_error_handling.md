# Activate Journal Entry Rule Set Assignments Errors

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous identity or scope | Resolve the exact method, type, application and target before preparing a request |
| Parameter or envelope failure | Preserve argument 4 STRING N and the resolved argument 5 mode; report only the remaining required submission-contract gap |
| Conflicting status selection | Ask which explicit selection is intended; do not silently choose a default |
| Submission timeout or ambiguous response | Preserve target/job/scope, payload binding, consumed approval and any returned request ID. Do not automatically repeat the POST. Resume a known accepted request; without an ID, stop for the declared recovery path before considering a separately approved resubmit |
| Submission returns HTTP 401 or 403 | Preserve the attempted dispatch and sanitized authentication diagnostic. Stop that submission without automatically refreshing and repeating the POST |
| Tracking returns HTTP 401 or 403 after acceptance | Revalidate the original approved environment and OAuth profile. If the core authentication policy permits a refresh, retry only the read for the retained request ID. Preserve the request ID and report the failure if authentication still fails |
| Queued/running/blocked request | Report pending and track the same accepted request; Scheduler overlap or blocking is not a reason to submit another request |
| Tracking timeout | Preserve request ID, last Scheduler state and elapsed wait; provide a same-request next-check path |
| Scheduler terminal failure or warnings | Return the core ESS classification and available Scheduler diagnostics; do not report clean success |
| Verified Scheduler success | Report that the activation job completed successfully after verify_activation_outcome confirms the result |
| Missing or conflicting job status | Report status unverified and preserve the request ID and returned status fields for a later check |
| Missing report, context or individual JERS readback | These are outside completion verification and do not block this task |
| Authentication, access or environment failure | Follow the selected core policy and preserve sanitized diagnostics without an alternate client or blind write retry |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/ambiguous identity, scope or status selection | Resolve the exact input |
| catalog_or_metadata_mismatch | Required submission envelope or request-identity contract unresolved | Resolve the affected prerequisite |
| auth_authz | Selected route denies access | Follow core authentication/access handling |
| transport_environment | Request/status read cannot complete | Preserve the known request and report the failure |
| process_timeout | Accepted request remains nonterminal after the wait bound | Resume the same request |
| process_failed | Matched Scheduler status establishes terminal failure or warnings | Return the observed Scheduler result and diagnostics |
| status_unverified | Scheduler status is absent or conflicting | Keep the result unverified until the matched status is available |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Readiness | Applicable submission prerequisites are distinct from approval and job completion |
| Execution preview | Show the selected environment and REST base URL, job, method code/type, application scope, complete payload and its canonical SHA-256 digest so approval can be matched to dispatch |
| Accepted submit/resume | Report the accepted request ID and bound target/scope. Include the Scheduler state when available from a status read. An acceptance receipt is sufficient to record initiation |
| Terminal result | Report the request ID, the activation outcome from verify_activation_outcome and the matched Scheduler state. Include process phase, cause, completion time and diagnostics when returned. Retain the request ID for follow-up through the project workflow |
| Submission safety | Show known accepted or uncertain attempts and preserve their identity; global Scheduler history is not a prerequisite for a new submission |
| Routing | Use the shared ESS submitter; resource edits do not authorize a live activation |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Read-only preview | Do not submit a report or compiler |
| Invalid mode preparation | Do not send placeholders, null or omitted modes, or silently override explicit status intent |
| Existing/uncertain submission | Do not blindly repeat a POST or attach an unrelated request |
| Result claim | Do not report success from acceptance alone or failed/unknown Scheduler status; do not add per-JERS, compile, lock, context or report checks |
| Authoring update | Preserve generated registration metadata and payload templates |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| XLAABACR.RETURN_READY | terminal | 60 | terminal | none | XLAABACR.ENFORCE_DESIGN | stop | Return accumulated applicable validation results only; execution approval and submission belong to the enclosing workflow |
| XLAABACR.HANDLE_ISSUES | step | 70 | error_handler | reported->XLAABACR.RETURN_ISSUES | none | stop | Classify and preserve a reached input, binding, reference, dependency, design or verification failure with the owning resolver and safe next action |
| XLAABACR.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking issues without submitting, retrying or claiming an activation result |
