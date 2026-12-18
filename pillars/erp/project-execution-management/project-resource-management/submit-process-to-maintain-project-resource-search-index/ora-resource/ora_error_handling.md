# Search Index ESS Errors and Completion

## Mandatory accepted-request retention

Follow [the split Core ESS handoff](../references/ess-request-retention.md).
The validated approved envelope must use the supported public Python submit-once mapping first. Persist its
positive request ID and selected target before any status read. Resume only
through request-id tracking with no submission payload; polling authentication
refresh, timeout or receipt uncertainty must never replay a submission.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.EXECUTION_GATE | step | 60 | execution_gate | prepared->SIDX.RETURN_PREPARED;invalid->SIDX.RETURN_ISSUES | SIDX.DESIGN | stop | Fixed-request preparation handoff; ESS owner retains exact approval and execution |
| SIDX.RETURN_PREPARED | terminal | 80 | terminal | none | SIDX.EXECUTION_GATE | stop | Return prepared; this is not a submitted request or process result |
| SIDX.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return actual input, identity, approval or process issues without inventing failures |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required business target or operation choice | SIDX.INPUT_MISSING: name the genuinely missing choice and ask for that choice only |
| Actual known-request lookup fails | SIDX.LOOKUP_UNAVAILABLE: retain known request identity and actual native access/service diagnostic; do not report nonexistent job |
| Actual request/hierarchy response is malformed | SIDX.LOOKUP_INCOMPLETE: preserve returned data and identify the malformed status fields; do not infer success or absence |
| Verified selected request does not exist | SIDX.REQUEST_NOT_FOUND: report not found in the verified target; reconcile identity before any new submission |
| Explicit recovery lookup returns multiple candidate requests | SIDX.REQUEST_AMBIGUOUS: resolve actual target/correlation scope; ask a business discriminator only if genuinely missing |
| Requested scope or scheduler operation is unsupported | SIDX.SCOPE_UNSUPPORTED: identify the specific requested operation; do not silently broaden scope or change a future run into an immediate one |
| Terminal ESS warning/error or actual component failure | SIDX.PROCESS_FAILED: retain actual job/component identity and native diagnostic; investigate before a separately approved new request |
| Wait budget ends | SIDX.PROCESS_TIMEOUT: retain request ID, target, job, last state, elapsed wait and next-check path; resume the same ID |
| Submit response or receipt is uncertain | SIDX.OUTCOME_UNKNOWN: preserve known facts and reconcile the attempt; never invent an ID or blindly replay |
| Exact execution approval absent or mismatched | SIDX.APPROVAL_REQUIRED: prepare the concrete request and obtain actual approval before submission |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing target, invalid requestId/polling datatype or conflicting submit/resume choice | Correct the actual input or shape |
| auth_authz | Selected status/submission route returns access denial | Owning authentication/access service diagnoses; no false absence |
| transport_environment | Actual service call fails or returns malformed data | Retain known attempt and actual diagnostic |
| fusion_api | Native scheduler rejects the selected operation | Keep the real native code/message separate from FSCR task codes |
| process_timeout | Owner wait budget expires | Stop waiting and provide same-request resume path |
| process_failed | Actual terminal unsuccessful job/child | Report returned status and available diagnostic |
| artifact_persistence | Exact approval/receipt cannot be retained | Stop affected execution continuation and preserve known facts |
| approval_blocker | Exact target/payload approval is not present | Present the complete request before asking for approval |
| execution_unsupported | Specific requested scope/representation has no supported execution contract | Explain the supported scope; do not choose another transport |

## Task Error Details

| Code | Affected Fields / Cases | Owner | User Action | Next Action |
|---|---|---|---|---|
| SIDX.INPUT_MISSING | Target, requested operation; required-input case | User/SME | Supply only the missing business choice | Re-evaluate that choice |
| SIDX.LOOKUP_UNAVAILABLE | Known requestId; actual status-read failure | Implementation owner | None | Diagnose the selected ESS route/access and retry only permitted reads |
| SIDX.LOOKUP_INCOMPLETE | Actual request/hierarchy response | Implementation owner | None | Reconcile the same request using the supported status contract |
| SIDX.REQUEST_NOT_FOUND | Known request in the verified target | Implementation owner | Only a genuinely missing business selection | Check correlation and target; no replacement submission |
| SIDX.REQUEST_AMBIGUOUS | Explicit recovery candidate set | Implementation owner | A missing business discriminator only when necessary | Resolve actual returned request identities |
| SIDX.SCOPE_UNSUPPORTED | Invented business filter or unsupported requested scheduler operation | Implementation owner | No technical API investigation requested | Explain exact supported scope and permissible next action |
| SIDX.PROCESS_FAILED | Actual job-set/child result | Process owner | None by default | Inspect native diagnostics and reconcile |
| SIDX.PROCESS_TIMEOUT | wait_seconds and known requestId | Implementation owner | Choose later tracking when needed | Resume the same request |
| SIDX.OUTCOME_UNKNOWN | Actual submission/receipt uncertainty | Implementation owner | No blind confirmation to replay | Reconcile the actual attempt |
| SIDX.APPROVAL_REQUIRED | Exact target/payload approval | User at execution boundary | Approve the concrete request if intended | Owning workflow submits once |

## Consolidated Reporting

Deduplicate an evidenced shared cause across affected fields/cases and keep
independent actual errors separate. Report only checks that this task performs.
Do not automatically produce messages about an optional business comparison,
and do not turn a failed status request into invalid customer input.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation | Exact task, selected target, fixed parameterless job request and any known existing attempt |
| Execution approval | Target, immutable payload, requested timing, potential index-dependent search impact and approval state |
| Process result | Actual job-set/child identities and outcomes, available native diagnostics, timeout or uncertain outcome |
| Optional business comparison | Only when requested and supplied, report the actual search observation separately; scheduler success alone establishes no indexed business value |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown existing outcome | No new job as polling/recovery fallback |
| Unsupported business filter | No silent wider submission |
| Optional business comparison absent | No automatic prerequisite, notice or submission hold |
| Missing exact execution approval | No submission or invented approval |
| Core workflow | No direct scheduler transport, private Core import/call or copied authentication/polling |
| Diagnostics | No credentials, tokens, private keys or sensitive payloads |
