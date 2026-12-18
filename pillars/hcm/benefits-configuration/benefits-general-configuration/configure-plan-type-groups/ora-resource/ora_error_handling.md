# Configure Plan Type Groups Error Handling

Source: repository error-handling standards and core.data-loader session contract.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid task input, unsupported Boolean value or completed lookup proves invalid language | Report safe row/section/field and correction; revalidate before preview |
| catalog_or_metadata_mismatch | Unregistered object, missing or ambiguous child metadata, unsupported operation or incompatible default | Stop; resolve the metadata contract without guessing sections or substituting another route |
| auth_expired_or_invalid | Authentication rejected | Delegate at most one managed-cache refresh to core auth; never silently replace explicit credentials |
| authorization_or_privilege | Read access denied or refreshed credential still rejected | Stop the affected checks; diagnose privileges without broadening access or calling the field valid |
| transport_or_environment | Connectivity or service unavailable | Use core's bounded read retry policy only; preserve unverified state |
| fusion_api_error | Failed response or malformed lookup payload | Report safe HTTP/path/status evidence; do not label it a no-match |
| process_timeout | A separately requested status wait exhausts its finite window | Stop; report environment, task, operation, safe request ID, last status, elapsed wait and next status-check path |
| process_failed | Loader fails or partially succeeds | Retrieve safe error details through core; preserve confirmed outcomes and an errors array with nonzero failure status |
| artifact_persistence | Sanitized project diagnostics cannot be saved | Disclose the failed write; never fall back to persisting loader session material |
| approval_blocker | No approval, stale preview, overwrite conflict or destructive scope unresolved | Use core.data-loader's authoritative gate and a fresh preview when required |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Prohibited translations operation or conflicting action | Return input_validation with safe child row and field references; preserve the original requested intent in safe diagnostic terms and stop before preview. Never conceal a rejected operation by applying PATCH or dropping the row; use the owning input-validation contract |
| Language retrieval failure | Preserve invalid versus unverified distinction; a 403 blocks rather than waiving either declared language check |
| Partial child or batch failure | Retain safe parent/child row associations and independent issues; do not discard failing records or claim the whole load completed |
| Retry | No automatic retry of upload, initiation, metadata regeneration or mutating requests; no task-local retry loop. Core alone controls bounded read retries and the single permitted managed-token refresh |
| Submission accepted | Return core's accepted-initiation result immediately; do not automatically poll or report completion. A later status request uses core helpers; an explicitly requested wait must have finite positive wait_seconds and interval |
| Recovery | Correct inputs or metadata, revalidate and obtain a fresh preview/approval when required; never automatically rollback or replay a possibly accepted mutation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule result | Exact task identity, status, stage/node, completed checks, safe blocking items, recommended action and verified side effects |
| Failure or timeout | Failure class, environment, safe row/field references, available permitted request IDs, last known status and safe next step |
| Durable project record | Sanitized summary and allowed artifact references under the selected project using registry/state/run/token services; no payload copies |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete contract | Do not infer schema, children, keys, operation dates or undocumented controls |
| Missing approval or changed source | Do not upload, initiate or reuse an old approval for a new session or capture |
| Protected material | Never print or persist credentials, tokens, authorization URLs, captured source, hashes, previews, approval JSON, DAT, ZIP or encoded payloads; retain loader session material in memory only |
| Alternate route | Do not replace core.data-loader with direct REST mutations, browser edits or a pillar loader |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.GATE | step | 70 | execution_gate | ready->BEN_PTG.RETURN_READY;blocked->BEN_PTG.HANDLE_ERROR | BEN_PTG.DESIGN | stop | Confirm all applicable task results and successful Data Loader metadata/source validation for the full included hierarchy; return control to its authoritative preview and approval workflow; this gate grants no mutation permission |
| BEN_PTG.HANDLE_ERROR | step | 80 | error_handler | handled->BEN_PTG.RETURN_ISSUES | none | stop | Classify failures and disclose safe row-level diagnostics using this file; preserve confirmed partial results and stop before an unapproved retry |
| BEN_PTG.RETURN_READY | terminal | 90 | terminal | none | BEN_PTG.GATE | stop | Return task-rule results to core.data-loader; readiness is not approval or load completion |
| BEN_PTG.RETURN_ISSUES | terminal | 100 | terminal | none | BEN_PTG.HANDLE_ERROR | stop | Return blocking issues and a safe next action |
