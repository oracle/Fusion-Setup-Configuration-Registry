# Manage Benefit Carriers Error Handling

Source: repository error-handling guidelines and core.data-loader. This file
defines workflow failures; it does not invent Oracle carrier error codes.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing context or invalid operation-specific input | Identify safe row and field details; correct and revalidate before preview |
| catalog_or_metadata_mismatch | Unregistered object, unsupported section, ambiguous mapping or incomplete contract | Stop before preparation; resolve metadata or source gap without substituting routes |
| auth_expired_or_invalid | Managed cached token rejected | Delegate to core auth for at most one refresh; do not silently replace caller-supplied credentials |
| authorization_or_privilege | Missing permission or continued 403 outside the seven optional LOV validations | Stop and diagnose roles, data access and scope; never broaden them automatically; the optional-field 403 exception below takes precedence |
| transport_or_environment | Connectivity or service unavailable | Delegate bounded read retries to core; stop on uncertain mutation outcome |
| fusion_api_error | Fusion rejects a request | Report safe HTTP status, endpoint path and response summary; do not replay a write |
| process_timeout | Configured polling window expires | Stop polling; report environment, operation, task, external request ID, last status and elapsed wait; inspect status before resubmission |
| process_failed | Load completes with errors or fails | Retrieve errors through core; preserve confirmed partial outcomes and return nonzero failure status |
| artifact_persistence | Safe diagnostic output cannot be written | Report failed persistence; never save loader session material as fallback |
| approval_blocker | Missing approval, changed preview, overwrite or destructive intent | Stop and use core.data-loader's authoritative preview/approval gate |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Update/Delete existence check | No exact target or conflicting selectors yields input_validation; multiple distinct matches yields catalog_or_metadata_mismatch. A 403 yields authorization_or_privilege and blocks mutation because existence is unverified. Other failures retain their actual class; do not convert failed retrieval to not found or use the seven-field optional 403 exemption |
| Optional reference lookup returns 403 | For any of the seven resolvers in ora_reference_lookups.md, record unverified_forbidden as a non-error warning for that row and field; preserve input and continue independent checks. Do not throw, append a validation error, fail validation or a dependent gate solely for this 403, retry, refresh authentication, choose another endpoint, or claim the value verified |
| Lookup returns no exact match | After complete successful retrieval, record an input_validation issue for the supplied field; continue independent checks and return invalid at EVALUATE_REFERENCES |
| Other lookup failure | Preserve its actual failure class and safe diagnostics; distinguish it from invalid input and from the 403 exception; aggregate after independent checks |
| Retry | No automatic retry of upload, initiation, POST/PATCH/DELETE, or metadata regeneration; reconcile uncertain results before any explicitly approved retry |
| Read transport failure | Use core's bounded policy only for requests it classifies as retryable read-only operations; never add a pillar retry loop |
| Polling | Use the caller's explicit wait_seconds and polling interval through core; require finite positive settings before submission; never poll indefinitely |
| Partial batch failure | Preserve confirmed outcomes and an errors array with safe row identifier, stage, failure_class, message and recommended_action; do not replay the batch |
| Recovery | Correct source contracts or inputs, revalidate and obtain a fresh preview; there is no automatic rollback or compensating carrier mutation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Failure | Task identity, status, stage, failure_class, safe message, environment, recommended_action and checks run or skipped |
| Async failure or timeout | Available safe request/process IDs, last status, elapsed wait, verified partial results and next status-check path |
| Durable implementation record | Only sanitized summary and safe artifact references under the selected project, registered through project services with a run record and token log |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete source | Do not treat successful compilation as readiness or infer the missing carrier contract |
| Missing approval or changed preview | Do not upload, initiate or reuse approval for a different payload or environment |
| Sensitive runtime material | Never print or persist credentials, tokens, authorization URLs, source snapshots, hashes, previews, approval JSON, DAT, ZIP or encoded payload copies; retain permitted loader material in session memory only |
| Alternative execution | Do not bypass core.data-loader using direct REST, browser edits, another object or an improvised loader |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_CARRIER.HANDOFF_GATE | step | 60 | execution_gate | accepted->BEN_CARRIER.RETURN_READY;blocked->BEN_CARRIER.RETURN_ISSUES | BEN_CARRIER.ENFORCE_DESIGN | stop | Require complete rule results and the declared core.data-loader handoff; this gate authorizes no mutation |
| BEN_CARRIER.RETURN_READY | terminal | 70 | terminal | none | BEN_CARRIER.HANDOFF_GATE | stop | Return validated task-rule results to the owning workflow; do not report a load completed |
| BEN_CARRIER.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking issues with safe next action and no dependent side effect |
