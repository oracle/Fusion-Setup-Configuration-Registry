# Error Handling and Execution Gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, reference or catalog mismatch | Return the exact invalid/missing fact and stop before preview or business effects. |
| Organization lookup failure | Return structured status BLOCKED, stage, failure_class, fixed safe message and submission_attempted=false. Distinguish lookup_preflight, lookup_storage, lookup_request, lookup_response and lookup_persistence. Persist the diagnostic only after output containment and freshness checks; never overwrite an existing artifact. |
| Core organization lookup rejects a request | Retain core_exit_code and only the numeric HTTP status from Core's documented CLI error prefix when available. Classify HTTP 401 as auth_expired_or_invalid, 403 as authorization_or_privilege and other HTTP failures as fusion_api_error; without a status retain transport_or_environment with cause unconfirmed. Never retain raw stderr, request URLs, response bodies, headers or credentials. Do not infer a missing role. |
| Organization lookup timeout | Return process_timeout at lookup_request with the 420-second command bound. Do not include captured command/output text or retry. |
| Organization lookup response invalid | Return catalog_or_metadata_mismatch at lookup_response, identifying invalid JSON, missing page metadata, invalid identity or incomplete pagination. Do not treat a failed lookup as a missing organization. |
| Lookup diagnostic cannot be persisted | Preserve the safe structured diagnostic on stderr and set diagnostic_persistence_failed=true; stop without retry or submission. |
| 401 or 403 | Core owns authentication and its documented retry policy. If the command fails, stop the task adapter, preserve consumed approval and any accepted request ID, and add no task retry. Resume only through the same bound request. |
| Transport failure or lost submit response | If acceptance is possible, mark indeterminate and reconcile read-only. Never resubmit automatically. |
| Terminal error or report error | Persist the request/status/output evidence, disclose partial effects and return FAILED or PARTIAL. |
| No work or unchanged stale fixture | Return NO_EFFECT or FAILED_VERIFICATION as applicable; no successful business-effect claim. |
| Output or verification unavailable | Retain TERMINAL_SUCCESS separately from business verification; do not claim VERIFIED. |
| Receipt persistence failure | Stop the next step. Preserve safe diagnostics and reconcile the possibly accepted request without replay. |
| Timeout | Return PENDING with last state, elapsed wait and resume command for the same ID. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Concise process, selected organization and environment confirmation. Present the exact payload and checksum directly or through a linked immutable artifact for review. Keep receipt paths in audit evidence. Do not append generic warnings or tracking intervals. |
| Before live submission | Current approval bound to the exact preview; the preparation graph alone grants none. |
| Completion | Request/job identity, terminal state, available output and exact verification coverage; distinguish no effect, partial and unverified. |

Retain only allowlisted job diagnostic text with credential-pattern redaction in private project artifacts; do not retain the complete raw response.

## Preparation Gate

For submit, construct the resolved request and use the task's local preview
validator, then evaluate verify_request_preview from ora_reference_lookups.md.
Return PREVIEW_READY without implying approval. The approved submit step calls
the supported Core ESS command with --submit-only and the configured --properties file. The task checks target
identity before and after dispatch and validates the returned environment/host. It does not call internal framework Python functions.
Persist acceptance before the separate output receipt. On a lost command result,
keep the consumed approval and reconcile without replay. For resume, pass the
accepted ledger or receipt to the task's resume --receipt command, which invokes
Core with --request-id and no payload. Require exact returned request ID and
status_payload.jobDefinitionId. A supplied job name alone is not an identity
check. Preserve Core classification, exit-code discrepancies and known IDs.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.GATE | step | 6 | execution_gate | passed->BNM.READY;failure->BNM.ISSUES | BNM.DESIGN | stop | Submit: require the exact local task preview and prepared evidence, then return PREVIEW_READY without a write. Resume: require captured request identity and return TRACK_READY; runtime tracking uses core. |

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.READY | terminal | 7 | terminal | none | BNM.GATE | stop | Return PREVIEW_READY or TRACK_READY; not business completion |
| BNM.ISSUES | terminal | 99 | terminal | none | none | stop | Return MISSING, UNSUPPORTED or FAILED with the current blocker; no mutation |
