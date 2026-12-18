# Capability and local evidence lookups

> For FSM imports, [existing-record policy](../../profile-types-and-content-section-configuration/references/fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Required payload/provider checks and non-FSM contracts still apply.

The [execution contract](../references/execution-contract.md) defines the exact
REST request, response/failure rules, scope partition, provider identity, and
readback contract. Other notification REST reads/writes are not an execution
route. The offline helper operates only on validated local evidence.

## Live Lookups

| Task Code | Task Name | Resolver | Runs When | Request Path or URL | Match Rule | Values to Fill |
|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | verify_talent_notifications_rest_capability | Only explicitly requested auxiliary diagnostics during inspect_current_settings or implementation; skip on normal FSM paths | Through core.fusion-api.rest-api-client: GET /hcmRestApi/resources/11.13.18.05/talentNotifications?onlyData=true&limit=1; timeout 60 seconds; active authenticated restBaseUrl only | HTTP 200 with items array of zero or one item; core owns one cached-auth refresh. Never use the item as notification evidence. Record distinct rest_capability_* failures as advisory and continue FSM with its required access checks | capability_status; distinct failure reason; environment; restBaseUrl; API version; method/path/parameters; checked_at; HTTP status; item count |

## Local Lookups

| Task Code | Task Name | Resolver | Source and behavior |
|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | review_talent_notification_inventory | Fresh validated FSM export: partition exact ProductCode HRT dynamically; create complete relevant inventory and seven-column selection CSV. Account for every eligible row with included/excluded scope evidence. No fixed names/counts or ranking cutoff. Use exported context for recipients/events. |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | resolve_talent_notification_targets | Use only eligible rows. Unique exact NotifId/NotifName/NotifLabel resolves automatically; case/whitespace correction needs confirmation; semantic matches remain unselected until explicit chat/CSV selection. No repeated confirmation of selected rows. Validate unique nonblank NotifId, else unique NotifName with provisional_notifname. Inspect unfiltered rows only to diagnose an exact out-of-scope identity. |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | resolve_talent_notification_readback | After successful completion and fresh export, resolve the same provider key to exactly one HRT row and compare approved NotifEnabled. Do not fall back to another identity field after approval. |

## Resolution outcomes

- Exported non-HRT exact identity: out_of_scope_notification; absent identity:
  unsupported_by_current_fsm_provider; invalid/ambiguous scope: validation_failed.
- No meaningful eligible candidates: request event/recipient clarification.
- Ambiguous Yes after choices: retain candidate_selection_required and ask which
  rows. Yes after one recorded concrete selection proposal confirms that proposal
  only; it never approves import.
- Chat/CSV conflicts or changed provenance: stop before packaging. A material
  evidence change invalidates previous selection; resume the same run.
- Inspection: inventory_ready, without selection processing or import preparation.

## Source basis

Use current Oracle FSM documentation for export/import behavior. The existing
capability basis is Oracle Talent Management REST GET support; API version
11.13.18.05 never identifies the target quarterly release. Source links and
validation details remain in the execution contract and durable receipts.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.CHECK_REST_CAPABILITY | step | 3 | reference_lookup | available->TPN.CHECK_DEPENDENCIES;advisory->TPN.CHECK_DEPENDENCIES | TPN.VALIDATE_INPUT | continue | Only for separately requested diagnostics after validated inspection or implementation input, issue the one bounded GET through the shared client; retain a sanitized receipt; every diagnostic failure is advisory and continues FSM |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.REVIEW_INVENTORY | decision | 5 | evaluate_result | inspection_complete->TPN.RETURN_INVENTORY;implementation->TPN.RESOLVE_TARGETS;blocked->TPN.RETURN_VALIDATION_FAILED | TPN.CHECK_DEPENDENCIES | stop | Display every relevant eligible notification with current state and generate review CSV; inspect_current_settings must end at inventory_ready regardless of selections |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RESOLVE_TARGETS | decision | 6 | evaluate_result | resolved->TPN.APPLY_TRACE_DEFAULTS;empty->TPN.RETURN_NO_SELECTION;mapping_confirmation_required->TPN.RETURN_MAPPING_CONFIRMATION_REQUIRED;candidate_selection_required->TPN.RETURN_CANDIDATE_SELECTION_REQUIRED;blocked->TPN.RETURN_VALIDATION_FAILED | TPN.REVIEW_INVENTORY | stop | Implementation only: resolve exact or user-selected rows, normalize chat/CSV once, validate explicit desired states and unique provider keys; clarify material ambiguity |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RESOLVE_READBACK | decision | 11 | evaluate_result | match->TPN.RETURN_VERIFIED;mismatch->TPN.RETURN_READBACK_FAILED;blocked->TPN.RETURN_READBACK_FAILED | TPN.EXECUTION_GATE | stop | On continuation after completed load, verify same eligible identities and approved enabled states from fresh FSM export; no replay |
