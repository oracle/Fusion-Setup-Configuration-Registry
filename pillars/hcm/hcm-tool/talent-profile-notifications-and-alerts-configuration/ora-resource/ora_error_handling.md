# Failures, approval, and continuation

> For FSM imports, [existing-record policy](../../profile-types-and-content-section-configuration/references/fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Required payload/provider checks and non-FSM contracts still apply.

Use the existing failure classes: input_validation, catalog_or_metadata_mismatch,
auth_expired_or_invalid, authorization_or_privilege, transport_or_environment,
fusion_api_error, process_timeout, process_failed, artifact_persistence, and
approval_blocker. The execution contract defines capability reason codes and
retry/timeout receipts. Redact secrets; keep detailed JSON internal.

| Situation | User-facing behavior and action |
|---|---|
| Ambiguous business scope | Ask one relevant clarification with concrete choices; no invented default. |
| Multiple choices followed by Yes | Ask which rows or event group; keep unconfirmed targets pending. |
| Scope/identity/CSV problem | Explain which selection cannot be resolved and how to correct it; do not partially submit. |
| Missing export approval | Present exact target/operation/request values inline with purpose; never make export-intent.json the only review. |
| Missing import approval | Return unchanged mandatory Data Loader preview and its one submission question; do not add another approval. |
| Conflicting chat and CSV | Ask which choices should replace the other; no silent merge. |
| Failed optional capability diagnostic | Preserve the distinct advisory reason and continue normal FSM; no REST/browser fallback. Cached-auth refresh belongs to core. |
| Failed required authentication/export | Stop at the owning failure; actual authentication and authorization failures on required FSM operations remain blocking. |
| Proxy/TLS or initial Run Book failure | Follow the [pillar recovery route](../../profile-types-and-content-section-configuration/references/proxy-and-runbook-recovery.md); preserve TLS verification, reconcile known IDs, and use audited recovery without blind creation retries. |
| Export timeout | Report environment, operation/task, process reference, last status, elapsed time, and the existing next-check command. No new POST. |
| Accepted initiation | Persist pending_readback and return the authoritative Data Loader report unchanged. Separately announce and start pillar monitoring every 30 seconds for up to 1800 seconds through existing Core status calls, honoring submission-only and stop instructions. |
| Monitoring deadline or user stop | Retain pending_readback and the last status; use the linked status-continuation next-check choices. Do not infer failure or restart the window automatically. |
| Continuation | Resume saved execution status/readback. Never rebuild or re-initiate an accepted or uncertain load. |
| Failed/uncertain load/readback | Return readback_failed with discrepancy and next action; preserve evidence and never auto-correct. |
| Explicit Alerts Composer scope | Keep structured handoff as ready_for_handoff or deferred; never execute it here. Absence is not_requested. |

Durable internal records retain source/confirmation evidence, provider key status,
export references, package/preview hashes, approval, execution reference, optional
alert handoff, and token usage. Business output shows current state, requested
change, result, and next action. Mandatory downstream reports remain unchanged.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.EXECUTION_GATE | decision | 10 | execution_gate | preview_ready->TPN.RETURN_APPROVAL_REQUIRED;approved_and_submitted->TPN.RETURN_PENDING_READBACK;execution_failed->TPN.RETURN_EXECUTION_FAILED;status_active->TPN.RETURN_PENDING_READBACK;status_complete->TPN.RESOLVE_READBACK;status_failed->TPN.RETURN_READBACK_FAILED | TPN.CLASSIFY_REQUEST | stop | Fresh implementation requires completed design enforcement; continuation requires validated saved execution. Delegate validation, immutable preview, approval, submission, and continuation status to core.data-loader; never reconstruct Task Hook envelopes |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_VALIDATION_FAILED | terminal | 12 | terminal | none | none | stop | validation_failed with whole-set errors; no mutation |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_MAPPING_CONFIRMATION_REQUIRED | terminal | 13 | terminal | none | TPN.RESOLVE_TARGETS | stop | mapping_confirmation_required; show exact corrected target |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_CANDIDATE_SELECTION_REQUIRED | terminal | 14 | terminal | none | TPN.RESOLVE_TARGETS | stop | candidate_selection_required; complete review and one focused selection question |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_EXACT_MATCH | terminal | 15 | terminal | none | TPN.ENFORCE_DESIGN | stop | exact_match_no_change; no archive or import approval |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_APPROVAL_REQUIRED | terminal | 16 | terminal | none | TPN.EXECUTION_GATE | stop | approval_required; return mandatory Data Loader preview unchanged |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_PENDING_READBACK | terminal | 17 | terminal | none | TPN.EXECUTION_GATE | stop | pending_readback; end the Core invocation without claiming verification; the pillar automatically monitors the same request every 30 seconds for up to 1800 seconds under status-continuation, honoring submission-only and stop; retain pending until separately authorized readback matches |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_VERIFIED | terminal | 18 | terminal | none | TPN.RESOLVE_READBACK | stop | verified only after every requested row matches fresh readback |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_READBACK_FAILED | terminal | 19 | terminal | none | none | stop | readback_failed with discrepancy; no replay |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_EXECUTION_FAILED | terminal | 20 | terminal | none | TPN.EXECUTION_GATE | stop | Sanitized execution failure; no automatic retry |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_GUIDANCE | terminal | 21 | terminal | none | TPN.CLASSIFY_REQUEST | stop | guidance_provided; local only |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_BLANK_TEMPLATE | terminal | 22 | terminal | none | TPN.CLASSIFY_REQUEST | stop | blank_template_provided; existing workbook unchanged |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_DRAFT_QUESTIONNAIRE | terminal | 23 | terminal | none | TPN.CLASSIFY_REQUEST | stop | draft_questionnaire_provided; unvalidated supplied values only |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_INVENTORY | terminal | 24 | terminal | none | TPN.REVIEW_INVENTORY | stop | inventory_ready; complete table and selection CSV, no desired state required, no package or import |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_NO_SELECTION | terminal | 25 | terminal | none | TPN.RESOLVE_TARGETS | stop | no_selection; no package or completion claim |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_INPUT_CLARIFICATION | terminal | 26 | terminal | none | TPN.VALIDATE_INPUT | stop | Clarify missing intent or material business ambiguity without dependent live actions |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RETURN_RUNBOOK_HANDOFF | terminal | 27 | terminal | none | TPN.CLASSIFY_REQUEST | stop | Return runbook-only objective to router/core.runbook; do not configure notifications |
