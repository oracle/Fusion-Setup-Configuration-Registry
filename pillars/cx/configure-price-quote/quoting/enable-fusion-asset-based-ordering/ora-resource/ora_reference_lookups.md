# Reference Lookups

Initialization uses the companion's `prepare_initialization_load` and
`initialization_status`, not direct API shortcuts. Require exact private load
and pinned Full job correlation, then a fresh catalog proving ABO pair presence.
See [ora_initial_full_publish.md](ora_initial_full_publish.md). Presence only
permits proposing Partial Publish; ESS requires its later enabled-entity proof.

## Lookup Operations

| Resolver | When | Evidence | Rule |
|---|---|---|---|
| read_cpq_commerce_settings | CPQ preflight and verification | Commerce Settings state and selected process | Require one readable settings object. |
| read_abo_delta_action_library_function | CPQ preflight and verification | Exact fixed function value | Require `_s_getAttributesForABODeltaActionCalculation` after CPQ write. |
| verify_fusion_abo_standard_process | CPQ preflight | Exact process and `processType = 0` | Stop on missing or non-Standard process. |
| validate_cpq_preparation_proposal | Before workbook/Core startup and immediately before Core load approval | Exact approved business proposal and fresh semantic preflight | Preserve original explicit/default process choice; reject changed scope. Preparation digest never replaces Core's persisted preview digest or approval. |
| read_cpq_abo_optin_states | First Fusion preflight stage | Exactly two `COMBO` feature-state records: Asset-Based Ordering and Unified Oracle CPQ in Fusion | If either is false, return its one-feature shared-workflow approval handoff; do not read Subscription/Coverage states yet. |
| read_subscription_coverage_optin_states | Second Fusion preflight stage | Exactly two `COMBO` feature-state records: Subscription integration and Coverage integration | Run only after CPQ/ABO stage passes. If either is false, return its one-feature shared-workflow approval handoff. |
| resolve_fusion_abo_subscription_optin_codes | Metadata reconciliation only | `ORA_FOM_OSS_INTEGRATION_SUBSCRIPTIONS` and `ORA_FOM_OSS_INTEGRATION_COVERAGES` resolved from their exact Feature Names | Use `/features` exact-name GET evidence; do not infer codes from UI labels. |
| read_adaptive_search_publish_status | After an explicit user check verifies exact loader success | Child status for the same opaque operation and pinned job | One check unless the user currently chooses bounded 15-second job-only monitoring; check-later saves/stops; no repeated Data Loader checks. |
| verify_adaptive_search_entities_enabled | After child status is `SUCCEEDED` | Final child-skill entity evidence | Require both fixed entities enabled before ESS. |
| resolve_ess_sync_submission_route | Before ESS | Core submitter, fixed contract, successful child evidence, and separate exact-payload ESS approval | Submit only once after successful child evidence. |

The Adaptive Search skill remains under Sales Foundation. Fusion ABO calls only
the companion's declared persisted-preflight and status operations;
this cross-skill handoff does not change the companion's ownership.

Data Loader status inspection is permitted only on an explicit user request,
for the exact submitted CPQ or companion request. Pending returns a next-check
prompt and stops; final Adaptive Search readiness still gates separate ESS approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ABO.RECOVER | decision | 15 | evaluate_result | cpq_preparation_pending->ABO.RESUME_PREPARATION;adaptive_preparation_pending->ABO.RESUME_PREPARATION;initialization_preparation_pending->ABO.RESUME_PREPARATION;cpq_load_pending->ABO.WAIT_CPQ_STATUS;adaptive_load_pending->ABO.WAIT_ADAPTIVE_STATUS;initialization_submitted->ABO.WAIT_INITIALIZATION_STATUS;adaptive_pending->ABO.PUBLISH_MONITORING_CHOICE;ess_pending->ABO.MONITOR_ESS;completed->ABO.COMPLETED_RESUME;unproven->ABO.INDETERMINATE | ABO.VALIDATE_INPUT | stop | Evaluate only the existing coordinator-validated checkpoint for this project/workflow/target. Return pending preparation without starting work. Revalidate unsubmitted frozen loads; preserve submitted or uncertain operations for exact status/reconciliation. Loader checks require an explicit request. Publish resume requires a new current monitoring choice; keep existing ESS request-only monitoring and recovery. Never replay mutations or restart approval from lost artifacts. |
| ABO.READ_PREFLIGHT | step | 25 | reference_lookup | read->ABO.PREFLIGHT;failed->ABO.RETURN_ISSUES | ABO.DESIGN_SCOPE | stop | Use the existing read-only preflight coordinator and declared CPQ/Fusion adapters in SKILL.md. First read CPQ commerce settings, the fixed Delta function and the selected Standard Process. A CPQ blocker stops before Fusion lookups. Then read the two CPQ/ABO feature states, followed by Subscription/Coverage only if that stage passes. Preserve this call ordering and reuse its evidence; this node never mutates configuration. |
| ABO.CPQ_LOAD_STATUS | decision | 65 | reference_lookup | succeeded->ABO.CPQ_READBACKS;pending->ABO.WAIT_CPQ_STATUS;failed->ABO.RETURN_ISSUES;unknown->ABO.INDETERMINATE | ABO.CPQ_EXECUTION | stop | Only on an explicit user CPQ load-status request, inspect the exact submitted request using Core's status helper. Pending reports a next-check prompt and ends this invocation; no automatic transition/poll. |
| ABO.CPQ_READBACKS | step | 80 | reference_lookup | read->ABO.CPQ_VERIFICATION;failed->ABO.RETURN_ISSUES | ABO.CPQ_LOAD_STATUS | stop | Only after exact imported CPQ load success, obtain the existing fresh commerce/process/Delta-function readbacks through the declared CPQ adapter. Preserve normal versus function-only import scope. Use the current coordinator verification result when these same reads have already completed; never infer load success from commerce values or add a duplicate read sequence. |
| ABO.CPQ_VERIFICATION | decision | 90 | evaluate_result | verified->ABO.ADAPTIVE_PREPARATION_APPROVAL;not_verified->ABO.RETURN_ISSUES | ABO.PREFLIGHT | stop | Require either exact successful imported CPQ load plus fresh commerce/process/function readbacks, or complete current preexisting_settings proof from the shared readiness validator. Normal and function-only imports still require exact successful load status and all final values. Reject mixed import/proof checkpoints; never infer loader success from readbacks. |
| ABO.ADAPTIVE_LOAD_STATUS | decision | 135 | reference_lookup | succeeded->ABO.MONITOR_ADAPTIVE_SEARCH;pending->ABO.WAIT_ADAPTIVE_STATUS;failed->ABO.RETURN_ISSUES;unknown->ABO.INDETERMINATE | ABO.SUBMIT_ADAPTIVE_SEARCH | stop | Only on an explicit user Adaptive Search load-status request, inspect the exact submitted request using Core's status helper. Pending reports a next-check prompt and ends this invocation; no automatic transition/poll. |
| ABO.MONITOR_ADAPTIVE_SEARCH | step | 150 | reference_lookup | pending->ABO.PUBLISH_MONITORING_CHOICE;succeeded->ABO.ESS_APPROVAL;failed->ABO.RETURN_ISSUES;timed_out->ABO.TIMED_OUT;interrupted->ABO.RECOVERY_REQUIRED | ABO.ADAPTIVE_LOAD_STATUS | stop | Only after exact verified Data Loader success, discover/pin and check the job once. Repeated bounded 15-second job-only checks require the current explicit keep-checking choice. Pending returns the monitoring choice; no loader reads on ticks. |
| ABO.MONITOR_ADAPTIVE_BOUNDED | step | 170 | reference_lookup | succeeded->ABO.ESS_APPROVAL;pending->ABO.WAIT_PUBLISH_STATUS;failed->ABO.RETURN_ISSUES;timed_out->ABO.TIMED_OUT;interrupted->ABO.RECOVERY_REQUIRED | ABO.PUBLISH_MONITORING_CHOICE | stop | Only the current keep-checking choice permits the existing bounded 15-second exact-job GET loop. Use the same verified loader receipt and pinned companion operation; do not query Data Loader again. Return the coordinator result: final successful enabled-pair evidence permits ESS approval; pending, timeout or interruption stops. No automatic republish, ESS or restart after this terminal boundary. |
| ABO.MONITOR_ESS | step | 210 | reference_lookup | pending->ABO.WAIT_ESS_STATUS;succeeded->ABO.COMPLETED;failed->ABO.RETURN_ISSUES;timed_out->ABO.TIMED_OUT;interrupted->ABO.RECOVERY_REQUIRED | ABO.ESS_SUBMISSION | stop | Use the existing 26.10 coordinator and ESS adapter for bounded GET-only monitoring of the exact persisted ESS request. Retain current timeout/failure/completion presentation and interrupted-dispatch reconciliation. Never issue another POST while resuming. |
| ABO.INITIALIZATION_STATUS | decision | 270 | reference_lookup | pending->ABO.WAIT_INITIALIZATION_STATUS;verified->ABO.INITIALIZATION_READY;failed_or_uncertain->ABO.RETURN_ISSUES | ABO.INITIALIZATION_SESSION | stop | Explicit user-requested exact initialization status only; pending stops. Exact loader success, newly pinned job success and fresh ABO catalog presence permit a new Partial preparation proposal, never automatic submission or ESS. No resubmission on failure/uncertainty. |
