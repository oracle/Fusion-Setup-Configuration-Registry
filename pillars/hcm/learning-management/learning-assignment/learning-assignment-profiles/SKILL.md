---
skill_id: hcm.learning-management.learning-assignment.learning-assignment-profiles
name: Learning Assignment Profiles Setup Task Guidance
description: Creates administrator learning assignment profiles, edits Active Continuous profiles, and cancels Active Once or Continuous profiles through Core Data Loader. Supports audience and renewal edits, verified cancellation reasons and learner outcomes.
layer: pillar
pillar: HCM
offering: Learning Management
functional_area: Learning Assignment
functional_area_code: ORA_LEARNING_ASSIGNMENT
task_code: CUSTOM_LEARNING_ASSIGNMENT_PROFILES
task_name: Learning Assignment Profiles
parent_skill_id: hcm.learning-management.learning-assignment
available_flag: Y
export_import_supported_flag: N
csv_export_import_supported_flag: N
dataloader_import_mode: REST
businessObject: learningAssignmentProfiles
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: import
execution_mode: hybrid
owner_team: HCM learning management pillar team
version: "0.40.29"
inputs:
  - catalog_family_and_validation_clock_zone_for_renewal_capture_planning
  - private_edit_registration_preflight_for_current_target_principal_and_selected_areas
  - explicit_version_bound_registration_deployment_confirmation_when_selected
  - requested_edit_verification_scope
  - implementation_objective
  - project_context
  - setup_task_scope
  - setup_data_artifacts
  - requested_operation
  - captured_source_rows
  - current_target_metadata
  - independently_resolved_current_state
  - captured_person_list_bytes
  - person_list_identifier_kind
  - current_file_text_staging_mapping_and_retained_nonnumeric_source_keys
  - optional_current_target_matched_file_payload_flag_evidence
  - explicit_registration_capture_and_repair_preparation_scope
  - explicit_registration_maintenance_operation
  - resolved_hierarchy_root
  - selected_catalog_family
  - independently_resolved_catalog_item
  - exact_event_title_and_optional_candidate_selection
  - current_event_describe_and_core_reference_reader
  - current_learning_item_details_describe_and_core_reader
  - initial_and_ongoing_due_rules
  - continuous_withdrawal_policy
  - extracted_roster_rows_identifier_kind_and_column
  - current_secured_population_evidence
  - selected_optional_child_requests
  - structured_renewal_validity_and_prior_completion_rules
  - extracted_business_tables_and_source_findings
  - current_business_proposal_and_selected_references
  - requested_evaluate_as_reference_or_current_user_default
  - current_secured_evaluate_as_observation
  - current_frequency_choices_and_optional_displayed_meaning
  - current_configuration_schema_choices_and_validation_time_zone
  - independently_resolved_created_profile_number
  - private_preload_profile_identity_baseline_when_number_generated
  - current_catalog_bindings_and_same_item_processing_observations
  - retained_mixed_audience_context_and_current_source_observations
  - existing_user_group_name_or_number_and_current_group_observations
  - existing_worker_filtered_list_name_or_number_and_current_selection_access
  - existing_learning_filtered_list_name_or_number_and_current_selection_access
  - exact_existing_analysis_report_name_or_catalog_path_and_current_catalog_observation
  - analysis_report_search_and_selection
  - optional_analysis_definition_sources_and_qualified_person_id_bindings
  - private_completed_audience_drafts
  - private_per_profile_answers_and_scoped_shared_confirmations
  - current_profile_index_job_qualification_and_complete_ess_lookup
  - receipt_bound_profile_index_consent_and_submission_state
  - lifecycle_request_and_independently_read_profile_criteria_records
  - lifecycle_owner_readers_current_metadata_and_product_time_zone
  - exact_lifecycle_preview_approval_and_attempt_journal
  - current_cancellation_choice_observation_and_retained_business_answers
  - private_edit_entry_answers_and_pending_question_keys
  - private_edit_menu_observations_and_retained_answers
  - current_profile_edit_loader_schema_and_core_session_arguments
  - current_profile_cancellation_loader_schema_and_root_registration
  - exact_core_edit_preview_approval_and_project_attempt_journal
  - current_owner_selected_read_only_registration_source_observations
  - live_registration_observer_for_each_edit_preparation_and_dispatch_check
  - explicitly_requested_failed_edit_lookup_diagnosis
outputs:
  - early_edit_registration_availability_or_component_specific_blocker
  - setup_task_plan
  - setup_data_routing
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
  - operation_validation
  - capability_blockers
  - business_readback_result
  - processing_and_ingestion_outcomes
  - profile_indexing_outcome
  - profile_search_visibility
  - monitoring_checkpoint
  - person_list_preparation_summary
  - private_confirmed_file_mapping_qualification_and_basis
  - direct_reports_preparation_summary
  - direct_reports_readback_result
  - organization_hierarchy_preparation_summary
  - organization_hierarchy_readback_result
  - business_intake_draft
  - versioned_business_proposal
  - private_evaluate_as_observation_and_preparation
  - saved_evaluate_as_readback_result
  - private_frequency_preparation
  - saved_frequency_readback_result
  - private_configuration_preparation
  - private_learning_item_default_observation
  - saved_configuration_readback_result
  - private_profile_create_batch_plan
  - private_event_title_lookup_result
  - private_user_group_resolution_and_participant_summary
  - private_worker_filtered_list_resolution_and_selection_access
  - private_learning_filtered_list_resolution_and_selection_access
  - private_analysis_report_resolution_and_readback
  - private_analysis_report_candidates
  - supplied_analysis_definition_assessments
  - private_audience_intake_review
  - private_per_profile_input_reviews
  - current_registration_capture_or_preparation_blocker
  - complete_registration_repair_candidate_and_diff_when_qualified
  - registration_source_staging_and_publication_result_when_explicitly_selected
  - lifecycle_preview_and_sanitized_attempt_receipt
  - lifecycle_configuration_processing_and_learner_outcomes
  - private_cancellation_selection_questions_and_resolved_intent
  - private_edit_entry_questions_and_portable_selection_fallback
  - private_edit_questions_and_resolved_lookup_intent
  - private_captured_profile_edit_loader_session
  - profile_edit_loader_receipt_and_independent_readback
  - profile_cancel_loader_receipt_and_independent_readback
  - sanitized_failed_edit_lookup_context_comparison
  - ordered_private_edit_capture_requests
uses_core:
  - core.project-mgmt.project-workspace-initializer
  - core.runbook
  - core.auth.fusion-oauth-authentication
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
  - core.data-loader
  - core.fusion-api.rest-api-client
  - core.fusion-api.ess-job-submitter
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: per_skill_run
  artifact_type: token_usage_record
  default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
  estimation_method: chars/4 estimate unless exact tokenizer or API accounting is available
  required_fields:
    - activity_start_time
    - skill_id
    - task
    - trigger
    - artifacts_written
    - files_read
    - estimated_input_tokens
    - estimated_output_tokens
    - estimated_total_tokens
    - estimation_method
    - notes
state_updates:
  - setup_task_sequence
  - configuration_blueprints
  - validation_results
  - token_usage_records
workspace_outputs:
  - artifact_type: other
    default_location: project/{project_id}/exports/learning-assignment-registration/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: other
    default_location: project/{project_id}/baselines/learning-assignment-registration/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/learning-assignment-profiles/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/learning-assignment-profiles/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - Only for explicitly selected registration diagnosis, may inspect the authenticated registration application's visible hierarchy and linking settings through its declared read-only source workflow. Ordinary FILE creation needs no source observation or deployment statement and never saves, generates or publishes registration.
  - For edits and cancellation, reads the exact profile, criteria, records, metadata and roles, then stages private XLSX input for Core Data Loader capture, preview and approval. Cancellation uses one root PATCH with independently verified reason and outcome, preserves history by default, journals the attempt and reconciles without replay. Explicitly selected direct REST lifecycle requests retain their separate approval.
  - Queries the configured analysis catalog through the declared read-only Core REST POST when report criteria are selected; does not execute or author reports.
  - Reads current metadata and operation-specific reference state through declared Core clients.
  - For an explicitly requested failed-edit investigation, compares returned profile and criteria links through bounded Core GET requests and GET-only ADF batches; records sanitized statuses and hashes without authorizing another load.
  - For explicitly requested registration maintenance only, may save and generate the exact reviewed registration source in the existing registration application and publish a complete approved registration through Core REST; ordinary assignment creation never selects these operations.
  - For Worker or Learning filtered-list requests, reads the authenticated user's complete SCIM roles through Core REST or consumes a current attributable security-owner audit to assess the exact selection privilege; no Learning UI access is required.
  - Routes approved supported loads to Core Data Loader; never uploads or submits from a task rule.
  - Tracks attributable processing requests and submits a qualified, approved incremental ingestion follow-up once through Core ESS; monitors each stage in the active turn.
  - After verified profile creation, submits one disclosed entire fa-hcm-learningassignmentprofile index ingest per complete creation request through Core ESS, or tracks an applicable existing request.
  - Persists sanitized decisions, diagnostics, run references and token estimates, plus complete non-secret registration baselines and candidates only for explicitly selected maintenance; no rosters, learner payloads or replayable load approvals.
required_privileges:
  - Read access to the configured registration application when the owner-confirmed current-source FILE qualification route is selected.
  - Read the exact cancellation-reason Common Lookup and its lookupCodes through the current principal; denied setup reads block cancellation and never authorize lookup changes.
  - Analysis catalog access and report execution rights for selected report audiences; catalog visibility alone does not prove execution rights.
  - Selected target metadata and reference-read privileges.
  - Worker or Learning filtered-list audience-selection permission when that method is selected; assess the reviewed role chain or verify a current owner audit through its declared backend preflight, independently of list access.
  - Operation-specific Learning management and Data Loader privileges before approved execution.
  - Registration application edit privileges for selected source saves and target registerBusinessObject privileges for selected publication; read access does not establish either write grant.
  - ESS status, job-definition and submission privileges for declared processing and ingestion.
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - router.implementation-router
  - shared.validation.prevalidation
  - core.fusion-api.apps-common.lookups
  - hcm.learning-management.learning-catalog.manage-courses
  - hcm.learning-management.learning-catalog.manage-learning-paths
  - hcm.learning-management.learning-catalog.manage-self-paced-learning
  - hcm.learning-management.learning-catalog.manage-events
  - shared.implementation-planning.task-dependency-resolver
  - shared.validation.setup-data-validator
  - shared.validation.reference-data-validator
---

# Learning Assignment Profiles

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

For project preparation and Run Book creation, read the
[project and Run Book handoff](references/data-loader-edit.md#project-and-run-book-handoff).
It delegates orchestration to the router and shared/core owners for create,
edit and cancellation requests. For edits, complete the local entry below
before project initialization; retain those answers through the handoff.

## Conversational edit entry (before the first question)

For an edit request, call `scripts/profile_edit_dialogue.py:entry_questions`
with the retained private answers **before composing the first user prompt**.
This local step performs no Fusion calls and precedes project initialization.
Normalize known profile name/number to `profile_reference`, an explicit project
choice to `project_choice`, and explicit requested changes to `areas`. An
unspecified change must produce the complete five-area multi-selection menu;
never replace it with “What would you like to change?” as an empty text input.
Profile identity is free text only when there are no qualified candidates.
Carry new/existing project and readiness decisions forward without asking again.

Render `options` with native selection controls. Honor `multiple: true`: when
multi-selection is unavailable (including a question tool with single-choice
options only), use `render_questions` for the complete numbered Markdown
checklist in the user reply. Do not send a parallel free-text question or imply
that Markdown checkboxes are clickable. Bind explicit selected numbers/labels
with `select_edit_areas`; retain **every** selected area. Never reduce the menu
to three choices because the host limits the number of questions in a batch.
A preselection or silence is not an answer. Keep pending keys until answered.

After the workflow's current-profile checks, use `next_questions` and the
current owner menus for dependent decisions. Dates, quantities, new titles and
descriptions can require authored values; available lookup values, current
criteria, report candidates and project choices should be offered as selections.
See [edit interaction](references/data-loader-edit.md#user-interaction) for
current-menu discovery and conditional questions. No intake choice approves an
update or changes the project, authentication or Core approval gates.

Before those detailed questions, run
`profile_edit_registration.preflight(config, schema, areas, context=context)`
through the current strict Core schema/metadata readers after the active project,
Run Book, identity, access and exact-profile checks. Pass its private observation
as `registration_preflight` to `next_questions`. The helper rejects missing,
expired, wrong-user, wrong-target and changed-scope observations. A current
schema, successful creation or prevalidation result cannot replace this
edit-specific check. An Audience selection checks the root mapping and current
Core criteria schema before collecting names, dates or renewal details. The
child API's missing `MetadataOverride` attachment is not an audience-edit
blocker: use its qualified registered LOCAL/PARENT hierarchy through Core Data
Loader, disclose the unexposed internal routing/payload flags in the change summary,
and verify the live result. Never manufacture an override document. If an
enclosure is advertised, inspect and validate it normally. See
[current child schema routing](references/published-registration-defaults.md#current-child-schema-routing).
Root-only selections do not require an unused child enclosure. A blocker keeps
the complete selected scope and any earlier answers; never silently reduce the
request or perform its first partial load. See
[early registration preflight](references/data-loader-edit.md#early-registration-preflight).

Select the operation before intake and capture:

- `create`: retain the existing administrator creation/Data Loader rule graph.
- `update`: use [Data Loader profile edits](references/data-loader-edit.md) and
  `scripts/profile_edit_loader.py`. Reuse the lifecycle business rules for sparse
  metadata, audience additions/removals and all three renewal rules. The task
  evaluates each actual Core capture and Core owns its preview and approval.
  For renewal transitions, omit server-managed expiry/calendar resets, retain
  required explicit clears, and use the currently qualified neutral timing value
  for fixed-start rules under [renewal live acceptance](references/data-loader-edit.md#renewal-transitions-and-live-acceptance).
  Apply [published URL defaults](references/published-registration-defaults.md)
  only to complete target override enclosures; retain number-key and exact
  returned-address checks for every selected root and child operation.
  Qualify emitted business fields against the current REST update contract.
  As in Course updates, independently verify the unchanged LOCAL identity's
  schema role, value and resolved item address; do not treat that addressing
  value as an attempted identifier change or demand a shared payload exclusion.
  Unknown or non-updateable business fields still block before Core capture.
  This check does not repair registration or establish a server-error cause.
  After the exact current-profile read, call
  `capture_requests(request, profile, family=family, now=now, time_zone=time_zone)`
  with the catalog-owner family and lifecycle validation clock/zone. Renewal
  comparisons require this context; do not guess it from a display label.
  Preserve both the independently resolved reference ID and business number for
  Person, Direct reports, Org and User Group additions. Never confuse the
  referenced person/group ID with the generated criterion ID, which must remain
  omitted on POST. See [audience reference identity](references/audience-reference-identity.md).
  Any actual root-profile delta combined with audience actions uses ordered
  separate captures: save and verify the root changes, then prepare the audience
  capture from fresh state. This includes title/description, dates, processing
  settings and structured renewal changes. Unchanged inputs do not create an
  empty first capture. Keep the supplied business answers; do not repeat intake
  or replay a successful first capture. Disclose that the saves are not atomic
  and can each trigger processing; preserve a verified first save if the audience
  step fails. Offline sequencing coverage does not establish live acceptance of
  every field/audience combination.
- `cancel`: use [Data Loader profile cancellation](references/data-loader-cancel.md)
  and `scripts/profile_edit_loader.py` with `operation="cancel"`. Preserve the
  existing cancellation intake and current-choice readers, then capture one
  root PATCH through Core. Do not mix ordinary edits, audience or renewal
  changes. Core owns the single preview and approval; full learner readback
  is required in addition to the import result.

An explicitly requested direct REST edit or cancellation can still select the existing lifecycle
route before preparation. A failed or unsupported load never selects that route
automatically. A route change invalidates the earlier preview and approval.
The sibling create-only `validate_execution_scope` remains authoritative for
creation; update uses the task-local evaluator, not a waiver of that guard.

For lifecycle requests, follow the [guided interaction](ora-resource/ora_lifecycle_execution.md#guided-interaction)
before constructing a complete execution request. Reuse the selected project,
environment, profile identity and earlier answers. Read current eligible lookup
meanings before asking for a choice; present selections rather than free-text
reason/code questions. Cancellation uses `LifecycleClient.cancellation_options`
and `scripts/lifecycle_intake.py` for missing-choice questions and native intent.
Keep pending asynchronous questions in memory and do not ask them again in a
final reply. Choice selection is not execution approval. Ordinary cancellation
continues to the Data Loader adapter; do not approve or submit its internal
`LifecycleSession`, which supplies read-only semantics for that route.

For edits, retain one private answer map and use `profile_edit_dialogue.next_questions`
for batches of at most three missing choices. `due_answer` accepts a complete
date or duration without asking again for its mode or unit; `due_changes` binds
those answers to `LifecycleClient.edit_options` and clears obsolete values.
Use the existing `lifecycle_intake` menus for other current lookup choices. Reuse
explicit audience actions, report references and confirmed dates. Use the
existing report catalog browser with `report_menu` / `select_report`, or
`removal_menu` / `select_removals` for actual current criteria. Follow the
[edit dialogue contract](ora-resource/ora_lifecycle_execution.md#guided-edit-dialogue)
for conditional questions, private bindings, paging and exact approval.

Pin the current product-calendar `effective_date` when constructing the lifecycle
client. Its profile/item/criteria/record GETs all use the same documented
`effectiveDate` query; unscoped history is not a current edit baseline. Retain
strict identity, state, version, pagination and immediate approval checks.

For an explicit request to inspect registration and prepare a repair, select
[registration capture and repair preparation](../references/registration-capture-and-repair-preparation.md).
It permits current read-only source inspection and local preparation only;
registration saves/publication and assignment retries retain their own gates.

For an explicit request to make registration changes, select the separate
[registration maintenance procedure](../references/registration-maintenance.md).
This includes a disclosed save-and-generate baseline operation when no complete
read-only export is available, exact source staging and target publication.
Select each operation explicitly; preserve its approval, full-source and
verification gates. Normal create intake and diagnostic inspection do not select
maintenance implicitly.

For **Analysis report criteria**, follow the [report contract](../references/analysis-report-qualification.md): exact existing report name or full catalog path, current configured-folder catalog reads, and complete processing/readback. Creation uses native name-only preparation through CapturedMixedAudience even for one report; edits use the task-local loader adapter and the same secured report owner. A supplied path's parent must exactly match the service-returned configured folder; no recursive subfolder search, arbitrary report-ID resolution or URL navigation. Preserve the original input in the audience draft and resolve it before binding. Ordinary native expansion discloses unverified advance population; explicit strict preview still requires its secured provider.

Start audience intake with the complete supported selection list in
[guided intake](../references/friendly-intake.md#build-the-audience-with-selections).
Retain multiple entries/types in one editable audience list. Offer report browsing
through the declared Core catalog reader, then independently resolve selected names.
Use the [connected audience intake guard](../references/friendly-intake.md#retain-and-check-the-complete-audience)
from the first selection: `AudienceDraft`, explicit Done or already-complete user
intent, complete native bindings, and the same live draft in business review and
Core selection. A single selected audience never implicitly closes the list.
Route supplied analysis definitions through connected preparation; known invalid
PersonID projections block. Local definition checks do not verify the current live
report, and no live BI definition/execution adapter is selected by this skill.

For an existing Worker or Learning assignment filtered-list audience, follow the
[Worker list contract](../references/worker-filtered-list-contract.md) or
[Learning list contract](../references/learning-filtered-list-contract.md), including
its declared backend role/audit selection-permission preflight, Core name/number lookup,
native dynamic preparation, single/mixed capture and complete result checks.

For an existing User Group audience, follow the [user-group contract](../references/user-group-contract.md).
Accept its name or number, show title/number/current participant count, enforce a nonempty overall audience and preserve the native group reference for Once/Continuous. Use its
connected single/mixed preparation and complete learner readback. Do not create a
missing group; route the dependency to Learning Audience / Manage User Groups.

For Event creation, apply the [Event assignment contract](../references/event-create-contract.md):
resolve the existing Event through its catalog owner, use Once processing, and
collect a specific due date for Required assignments. Keep the selected Event
family through preparation, Core-captured validation and complete readback.
When the Event is supplied by title, use [Event title discovery](../references/event-title-lookup.md)
at the normal reference step: resolve a unique match automatically, offer
number/schedule choices for duplicates, then independently reread the selected
owner identity. Do not require an Event number before trying this declared route.

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.

For renewal/validity, effective defaults or DFFs, read the
[actual source findings](../references/profile-source-contract.md) with the
relevant preparation contract. Preserve their deployment/version limits.

For multiple selected profiles, follow [recipient and item batch planning](../references/profile-batch-contract.md).
Retain all requested rows while isolating repeated criterion keys and resolved
learning items in separate normal Core load sessions. Supply each catalog-owner
binding. In local preparation and Test, use local_preparation_requirements to
retain deferred execution prerequisites and validate every group's actual Core
capture and task rules; local readiness does not assert processing or approval.
For execution, enforce processing_dependencies with validate_processing_barrier
before later same-item live previews and dispatch. Missing qualified current processing/readback or
complete active-item coverage blocks those groups. Compare each actual captured
group with its private plan; current rules and contextual approval remain mandatory.

## Purpose and catalog identity

Follow the parent Learning Assignment scope and the task-specific contract below.
The catalog-backed task is `CUSTOM_LEARNING_ASSIGNMENT_PROFILES` under `ORA_LEARNING_ASSIGNMENT`;
Data Loader mode is `REST` and the exact object is `learningAssignmentProfiles`.
Availability Y does not prove readiness. FSM export/import and CSV support are N;
no FSM CSV route is selected. Preserve the generated manifest identity on regeneration.

See the [component delivery status](../references/delivery-status.md) for
implemented requirements improvements, partial coverage, remaining blockers and evidence
limits.

## Released route policy

Apply [released creation and requirements compliance](../references/released-create-compatibility.md)
before choosing population preparation. Single or mixed native Directs/Org creates use
the established Fusion-expanded route with fresh scoped manager evidence and
mandatory after-processing readback. Mark advance population/count unverified
and requirements audience compliance partial. Strict requirements or explicitly requested advance
counts still require a qualified secured preview. Failed/empty/stale evidence
and unrelated operation-specific blockers cannot use this route.

## Access handling for released administrator creation

Released administrator creates do not require a separate Role Access Check
provider or a preflight privilege-reader implementation. Verify the configured
target and active project Run Book, resolve the actual unwaived Core task plan,
and use the declared Core clients with the authenticated principal for the
selected metadata, LOV, catalog and person reads. Their current secured responses
establish access to those reads only. Stop on denied, failed or incomplete reads;
do not broaden scope or change principals. Core retains load validation and its
normal immutable-preview approval. Successful reads do not prove write or ESS
privileges. Explicit processing/recovery and declared ESS follow-ups keep their
own operation-specific checks; their provider gaps do not block ordinary create
intake. Do not require a separate access-check artifact for this create route.
Worker or Learning filtered-list requests additionally run their declared backend preflight
at `LAP.RESOLVE_REFERENCES`, retaining private fresh role/audit evidence and the
independent list read. They do not require Learning UI access or the generic Core
Role Access Check stub. A source-mapped role assessment must retain its unverified
effective-grant/deployment warning through Core preview; an exact owner audit is
the alternative for unmapped/custom roles. Other audience methods are unchanged.

## Historical incidents and post-fix verification

Treat a new user-requested edit as a fresh operation, including in a new chat
for the same profile, environment or audience. A terminal failure from another
interaction is diagnostic context, not an automatic submission hold or a
requirement for the user to confirm a technical fix. Run the normal current
checks, prepare Core's immutable preview and obtain its normal load approval.
If this attempt fails, report its observed failure and preserve diagnostics;
do not automatically repeat it. Keep an uncertain or still-running submission
in reconciliation rather than duplicating it, and honor concrete current
preflight blockers and explicit active operational holds.

For profile edits, apply the task-local
[fresh request and recovery distinction](references/data-loader-edit.md#fresh-requests-and-recovery).
For incident recovery and post-fix verification, use the canonical
[target incident and requalification policy](../references/target-incident-requalification.md).
Match current incident evidence to the selected target and demonstrated affected
scope; historical errors alone do not block a fresh request. For explicitly
selected incident recovery, with verified matching deployment and normal current
prerequisites, the user's single assignment can be the one isolated post-fix
verification, disclosed alongside Core's unchanged preview and approved through
its existing flow. Keep affected incident-recovery submissions held when
applicability/recovery remains unresolved; continue independent preparation.
Only complete successful learner reconciliation releases
the tested scope. Record incident decisions in project artifacts; never replay a
prior load, waive a task rule or treat ESS success as learner success.

## Guided intake and choice discovery

For create requests, follow [guided assignment intake](../references/friendly-intake.md)
before asking for missing business values. Reuse supplied answers, present current
Assign As and other declared lookup meanings as selections, and distinguish
Required/Voluntary and Once/Continuous with short explanations. After the guide's
local readiness and identity/read-access checks, its bounded Describe/LOV discovery
may collect the choices needed for scope validation; it does not pass captured
task rules or authorize operation-specific reference reads or a load. Ask only
applicable date and Continuous-policy follow-ups. Clarify manager inclusion before
the first preview and preserve Core's unchanged approval flow.

When a learner or manager is supplied by name only and identity remains unresolved,
follow the guide's [person clarification](../references/friendly-intake.md#clarify-person-identity-with-a-simple-follow-up).
Ask for that person's work email address or person number in plain language;
reuse a current verified match or offer existing permitted candidates instead of
asking again. Keep missing information, failed lookups and unavailable audience
checks distinct. Explain the next useful action without exposing internal blocker
codes, and never imply that an identifier fixes a missing audience-check capability.

Follow [bulk template preparation](../references/bulk-template.md) when offering or
refreshing the version 4 workbook. Preserve legacy short-header inputs; reference
sheets and dropdown labels never replace current lookup validation. Retain new
manager-inclusion, deadline and optional configuration inputs through the declared
connected preparation owners before capture.
Validity includes Earlier Completion Expires for the existing completion policy.
When a target is known and this workflow's current reference reads are available,
prepare a private target-specific copy with its current lookup meanings, including
Assign As, through the bulk-template guide. Otherwise offer the generic workbook
and collect unresolved lookup selections during preparation; never ask users to
guess raw codes or imply that the generic list was fetched from their environment.

Offer the [business workbook](../assets/learning-assignment-profiles-intake.xlsx)
or accept conversational/readable-source tables through
[profile_intake.py](../scripts/profile_intake.py). Preserve every row's temporary
Profile Reference and file/sheet/page/row source. Follow the
[requirements preparation contract](../references/profile-requirements-preparation.md) to refine
multi-profile drafts and use [profile_proposal.py](../scripts/profile_proposal.py)
for current versioned proposals and exact independent subsets before Core capture.
These helpers retain private business data in memory and do not authorize writes.
Use one private `assignment_intake.ProfileIntake` for the complete request and
ask each named profile's applicable questions independently. Follow
[per-profile answers and explicit shared values](../references/friendly-intake.md#per-profile-answers-and-explicitly-shared-values):
no audience, rule, default or other business answer applies to another profile
without explicit confirmation of its exact values and named scope. Retain a
separate AudienceDraft for every profile. Pass the same live `profile_intake`
to proposal building and selection, including split item-context proposals.
Input confirmation does not approve a load.
Use [connected audience/business preparation](../references/profile-audience-preparation.md)
for the current secured population, multiple Person source/readback and integrated
proposal row checks. Missing providers retain their exact blockers.

## Evaluate As

For Continuous creates, follow [secured Evaluate As selection and readback](../references/profile-evaluate-as.md).
At resolve_assignment_evaluate_as, use the source-qualified V2 Core search with
EvaluateAsSearch security. Resolve a supplied person reference or the verified
current-user default, independently recheck the selected PersonId, and use its
returned effective evaluate_as context before reading audiences/references or
building native roots. Do not substitute ordinary person discovery for eligibility.
Supply evaluate_as_observation to proposal review. Retain evaluate_as_preparation,
verify its exact Core capture alongside frequency/configuration preparations and
check saved runAsPersonId/processingRule after loading. Changing evaluator
invalidates audience evidence and requires a revised proposal and capture.
Once/Events reject explicit Evaluate As. This selects the requested evaluation
identity without changing OAuth principal or claiming recipient-security parity.

## Processing Frequency

For Continuous creates, follow [frequency preparation, capture and readback](../references/profile-processing-frequency.md).
Read current frequency choices through the declared Profiles Describe/LOV Core
route before preparing native sources. Resolve explicit input or the validated
source-backed Default with its origin. Supply current choices/Describe and an
optional `processing_frequency_meaning` to connected proposal review. Retain its
`frequency_preparation`, bind to the exact native root and verify actual Core
capture before preview; verify the saved frequency and processing mode after
successful loading. Frequency and Evaluate As use separate qualified preparations; follow the
[Evaluate As contract](../references/profile-evaluate-as.md) for its secured selection. Once and Events do not support frequency. A saved
frequency is not proof of an exact next-run time or future reevaluation.

## Effective defaults and requirements contract

For creation, read [requirements business preparation](../references/profile-requirements-preparation.md).
After authorized selection of Learning and Assignment Type, select
`resolve_assignment_learning_defaults` and use
[review_with_item_defaults](../scripts/profile_preparation.py) under the
[selected-item inheritance contract](../references/profile-item-defaults.md).
It reads current item validity/renewal settings through Core, applies
[profile_defaults.py](../scripts/profile_defaults.py), and prepares the proposal.
Retain original user inputs separately; repeat the read and preparation after
learning/type changes. Re-read before proposal selection and pass the fresh
observations to `select_for_core`; changed settings require a revised proposal.
Tenant metadata-rule evaluation remains separate and is not implemented here.
The result is business preparation, not a payload or an approval. Current
native metadata, scope validation and every task rule still apply. Preserve
user values and origins; present defaulted settings together for each profile's
acceptance under the per-profile intake contract. Sharing any accepted values
across profiles requires explicit confirmation of the named scope.
Require a user Assignment Name and the selected route's audience checks under
[the released policy](../references/released-create-compatibility.md). Root-only
creation is not released by this task. Unmapped or unqualified requirements configurations
remain blocked with their exact missing adapter rather than being dropped.

For renewal, expiry or prior-completion configuration, follow
[current configuration preparation and Core capture](../references/profile-renewal-business-rules.md).
Use the connected adapter with current writable schema, complete fresh choice
observations and structured business models. Bind its preparation to the existing
native source builder's exact root key; compare all selected configurations with
the actual Core session records at awaiting_task_rules before returning rule
results. Missing/changed evidence stays blocking. After a successful load,
compare the complete saved settings independently; matching settings alone do
not prove assignment generation, future scheduling or renewed fulfillment.

## Metadata-only preflight

Use the declared Core Data Loader schema workflow for the exact object and target.
For metadata-only validation, call its sample helper with
`--attribute-details-only` and the exact object, holding technical metadata outside
project learner-data artifacts. This requests metadata without populated learner
samples. Verify full component ancestry, native keys, attributes and operations.
For a later editable template, follow Core's separately selected source-capture
workflow and persistence rules; do not obtain a populated sample as an exploratory
shortcut. A failed metadata call blocks qualification rather than selecting another route.

## Execution contract

Catalog availability does not release an incomplete operation. Load the parent [coverage and pending items](../references/capability-matrix.md) before selecting this task. No target host or credentials belong in this reusable skill.

### Read order and preflight

The checks below govern profile creation, separately qualified explicit Process
and creation loads. For update use the
[Data Loader edit contract](references/data-loader-edit.md), including its exact
Core capture evaluator and single Core approval. For cancellation use the
[Data Loader cancellation contract](references/data-loader-cancel.md), retaining
current lifecycle reads and cancellation business rules with Core's approval.

For creation: Run `validate_execution_scope` before selected reference reads and
again against Core-captured fields before preview. Preserve every returned operation-specific
blocker. Do not infer an exception or request a blanket readiness waiver.

1. Read Core's [task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md).
2. Read this task's generated identity and import mode, then ora-resource/ora_rule_registry.json and the selected Core task-rule execution plan. Run `validate_load_readiness` on that actual Core plan. An incomplete plan blocks live execution; Learning Assignment does not select readiness or task-rule waivers. Resolve original findings instead of requesting an override.
3. Read each reached source: ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md. Verify task scope, sources, target/principal, complete catalog match, source/ZIP shape, exact component mapping, privileges and approval requirements.
4. Use only Core-captured rows/native sources during preapproval. Evaluate [assignment_policy.py](../scripts/assignment_policy.py) business checks and the full Markdown rules together. The helper does not attest metadata, authorization, a source's trust, or execution readiness. Do not reread a pending source from disk or treat caller-supplied flags as proof.
5. After bounded intake choice discovery, run `validate_execution_scope` on the requested operation, profile and complete criteria before operation-specific external reference reads, and repeat it on Core-captured fields. Follow the [administrator create matrix](../references/administrator-create-contract.md): required or voluntary; Once or Continuous; courses, learning paths or self-paced items, plus Events with Once processing and a specific due date when Required; one or more Person, person-file, Direct reports or Org criteria, including combinations in one profile under the [mixed-audience contract](../references/mixed-audience-contract.md), with audience verification selected under the released policy (strict secured evidence or disclosed native hierarchy expansion). Resolve the exact catalog owner identity and run `validate_catalog_item` before capture and on captured fields before preview. Required initial/subsequent due rules and effective Continuous withdrawal policy must pass. Preserve administrator subtype and effective user/default Assign As with its origin. For hierarchy creates omit the generated criterion ID and preserve the explicit ORA_DEST_DIRECT or ORA_DEST_ORG and native parent import key. Existing Worker and Learning lists additionally use worker-filtered-list-contract.md and learning-filtered-list-contract.md with their distinct current access/identity checks. Other actors, unsupported audience methods and lifecycle operations retain named blockers. Registry readiness does not authorize execution.
6. Keep the full request. A blocked row/operation receives its named pending item and recovery action; do not silently discard it or convert it to another audience or loading method.

### Load workflow and approval

After route, readiness, source selection and mapping preflight, start the persistent Core Data Loader session with the exact task code/name, project task context, sequence and source, without `--allow-readiness-override`. At awaiting_task_rules, evaluate the selected rules on the session's captured records/native sources. Run `validate_load_readiness` again with the actual Core plan and complete ordered ruleResults, then return those results to that same session. Any local finding stops the request before preview; preserve the original findings and corrective action without asking for a waiver. Only after Core accepts the unwaived results, request and show its immutable preview verbatim and obtain its one contextual approval. Core owns the preview, capture integrity and approval; do not replace its output or create another load approval flow. Source corrections require a new captured session. No Task Node writes to Fusion.

Treat prepare/validate, accepted initiation, load completion, processing, ingestion and business readback as separate outcomes. Return Core's initiation report immediately, then automatically continue in the same active turn using Learning Common's [Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md). Do not end at accepted initiation or ask the user to request each poll. Honor submit-only and stop. Retain no replayable Core load approval, source bytes, learner payloads, DAT or ZIP snapshots in the project. Exact receipt-bound ESS consent and its sanitized submission journal follow the existing Learning approval policy.

For creates, include the exact [profile search index job](../references/profile-search-indexing.md)
in the normal final load preview by default. Show the whole-index scope for
`fa-hcm-learningassignmentprofile`; the one approval covers creation and this
conditional ESS follow-up. After successful load and complete profile/criteria/
attachment readback for every group, use `profile_indexing.bind_creation` for
each load and `bind_batch` for the complete frozen proposal. Use the executable
`profile_index_preflight.continue_indexing` collector with Common `CoreEss`, then
`submit_once` to submit and monitor one job for the entire creation request,
or track an applicable existing request. Never index inside the split-load loop. Honor setup-only,
submit-only and stop. Reuse unchanged retained approval without another prompt.
This branch requires no processing-job ID or learner-record batch name.
The default profile-index follow-up ends after submission and bounded ESS
monitoring. Return the actual job ID and observed outcome, with
`profile_search_visibility=not_checked` and "Search visibility was not checked."
Do not automatically query profile search or navigate the UI. A search check is
a separate explicitly requested workflow, with its existing qualification gates.
An unperformed search check does not block a successful index-job outcome.
Submission validation, including the existing `jsonschema` dependency, remains
mandatory; this completion boundary is not a validator bypass.

Separately follow [processing and incremental ingestion](../references/processing-and-ingestion.md)
for learner records. Track the actual Process Learning Records request; after
verified processing and successful assignment readback, reuse an applicable
bulk-ingestion request or submit the exact qualified batch once through Core ESS.
Do not put an index name into the batch-name parameter or replace this learner
batch job with the profile-index job. Missing batch correlation leaves learner
ingestion unverified and does not suppress the qualified profile-index branch.
Report profile indexing and profile UI search visibility separately. These
follow-ups do not release unrelated task-readiness blockers.

### Errors and recovery

Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failed, artifact persistence and approval blocker. Preserve unaffected successes with an errors array and nonzero failure result. Read errors before considering a retry. A cached-token read failure may use Core's one refresh; writes, imports, load initiation and processing are attempted once and are not automatically replayed. On uncertain acceptance, reconcile the original receipt/request instead of resubmitting. On polling timeout retain target, operation, TaskCode, request ID, last status, elapsed wait and the exact resume path. Persist sanitized workflow diagnostics only; omit learner values, credentials, tokens, private keys, payloads and authorization material.

### Profile operations

Read [profile lifecycle and audiences](../references/profile-contract.md). Creation, sparse continuous-profile edits, Active-to-Inactive cancellation and explicit processing are distinct operations. Validate business fields with validate_profile; validate each selected audience with validate_audience. Resolve the current profile independently before edits/cancellation/processing. The original RecommendationProfileImportKey query was always empty. Current metadata instead exposes AssignmentProfileImportKey; do not carry the old query behavior or an idempotency assumption forward. Use the exact-number field query and returned item link specified in the profile contract. The number finder also resolves the profile with its public `assignmentProfileNumber` parameter and without an internal `SysEffectiveDate` binding; this supersedes the earlier false-negative generalization. The REST item key is the profile number even when lookup returns a numeric ID. Qualify current surrogate/child mapping and loader URL construction separately.

Profile creation uses the registered learningAssignmentProfiles Core Data Loader
route. Profile edits use the [task-owned Data Loader adapter](references/data-loader-edit.md)
with current registered root/child mappings. Cancellation uses the
[root-only Data Loader route](references/data-loader-cancel.md). Explicit direct
REST lifecycle requests retain their declared route. Profile DELETE is
disabled. Neither a successful load nor an accepted batch proves audience
expansion, learner-rule propagation or generated assignments.

For generated profile numbers, use the
[post-create identity readback](../references/profile-contract.md#generated-numbers-after-a-successful-create).
A Core load receipt need not return a profile ID or profile link. Resolve the
known number exactly and use its canonical item response; when the number is
unknown, retain the declared item-scoped identity baseline before loading and
correlate the new profile before exact-number resolution. Supply
`resolved_profile_number` to configuration, frequency and Evaluate As readback
without editing the captured preparation. Retain the successful load receipt
separately, validate any supplied ID, and never replay a successful load to
obtain a missing ID.

For a published number-key registration, compile edit root and direct-child
parent values through the current schema using `profile_loader_keys`; retain
numeric saved IDs for identity and readback. Native create builders use the same
parent-key check and retain import-key correlation, including when Fusion
generates the profile number. Batch LOCAL profile numbers are literal strings.
Require the current root, child mappings and template to agree; an editor-only
change or a stale numeric child parent mapping does not qualify a load. Review
FILE payload-key evidence after any registration change under its existing
requalification contract. Cancellation, Process and indexing keep
their existing REST/ESS owners and approval boundaries.

For create/readback, apply the [verified single-individual acceptance checks](../references/profile-contract.md#single-individual-create-acceptance) or the selected [direct-report](../references/direct-reports-contract.md#business-readback-and-evidence-limits) or [organization-hierarchy](../references/organization-hierarchy-contract.md) acceptance checks, or the [mixed-audience checks](../references/mixed-audience-contract.md) when combining criteria. Report the profile, criterion and learner-assignment outcomes separately. An ID-only match or the helper's field-comparison result is not proof of audience expansion.

Creation uses validate_profile_describe for identity and processing-rule mapping; it does not require the separate Process action signature. Fusion queues initial processing after create commit. Correlate that original processing occurrence under the existing continuation; do not invoke Process merely to obtain a job ID.

Explicit processing additionally requires validate_process_action_describe and uses the source-backed item action process through Core REST only after the deployed Describe/action contract, exact target/item, request shape and affected scope are verified and shown for immediate approval. This is a custom REST action, not permission to invent a processing ESS payload. Parse the Core response with assignment_policy.process_request_id, preserving JSON integer tokens exactly; an unusable post-dispatch result is indeterminate and requires reconciliation without replay. Capture the returned job ID; use Core ESS to track that existing ID, never submit a second processing job as a substitute. Apply the same [processing and incremental ingestion](../references/processing-and-ingestion.md) continuation as after a load. Poll each stage at 30 seconds up to 30 minutes, with interruptible waits and updates at least every 60 seconds, including during slow reads; stop on timeout or user stop. Reconcile resulting criteria/assignment records and final profile state, then verify search visibility separately. Honor the parent Learning AGENTS.md single-preview policy for the exact qualified ingestion job; if its batch name is only known after processing, obtain one concrete ingestion approval then.

### Create for direct reports

Follow the [direct-report contract](../references/direct-reports-contract.md) for an
administrator required or voluntary assignment, Once or Continuous, with one
`ORA_DEST_DIRECT` criterion and any supported catalog family. Follow the
[administrator create contract](../references/administrator-create-contract.md).
Use [direct_reports.py](../scripts/direct_reports.py) `build_create_population`
with the current schema and independently resolved manager. It preserves
the root import-key linkage and omits the generated criterion ID supplied in the
failed trial. Evaluate captured rows through the ordinary unwaived task
rules and normal Core preview; direct reports no longer require a scope override.
After load success, use the adapter's `reconcile` on the returned profile and
complete child reads. Keep its server-audience-count basis and independent-roster
limitation explicit. The accepted run verified five Active/Created assignments;
broader matrix support is source-backed and regression-tested, while that live run
did not test required/Continuous/path/self-paced combinations, groups, lifecycle
changes, ESS results or search visibility. Do not infer that a saved group with a similar name is a
manager hierarchy.

### Create for the full organization hierarchy

An administrator required or voluntary create, Once or Continuous, for a course,
learning path or self-paced item with one `ORA_DEST_ORG` criterion
is supported without a scope override. Follow the
[organization-hierarchy contract](../references/organization-hierarchy-contract.md).
Use `direct_reports.py` `build_create_population` and `reconcile` with the explicit
`criteria_type="ORA_DEST_ORG"` argument; the existing default remains direct reports.
Keep the exact scoped root identity and native parent key, omit the generated
criterion ID, and use the ordinary Core checks, immutable preview and approval.
A controlled run verified 27 unique Active/Created records against the server
audience count; this is neither a fixed expected count nor an independent roster.
The broader matrix follows the [administrator create contract](../references/administrator-create-contract.md);
mixed criteria use the [one-profile mixed contract](../references/mixed-audience-contract.md); other actors remain unqualified. Continuous verification is
limited to the observed initial processing snapshot.

### Create with mixed audiences

Follow the [mixed-audience contract](../references/mixed-audience-contract.md) for one profile containing multiple native Person/FILE/Directs/Org criteria. Use `CapturedMixedAudience` to retain every selection and attachment, bind fresh owner observations, compare exact Core capture and reconcile the complete combined native learner view after attributable terminal processing. Preserve overlap; never add criterion counts to invent a unique expected roster or split the profile. Report partial requirements audience compliance for hierarchy expansion and keep strict advance-count requirements gated. Core retains its ordinary preview and single approval.
For a FILE selection, `bind_capture` also requires the current Core schema and
revalidates text LOCAL/PARENT mappings, the nonnumeric staging key, and exact
attachment bytes. Any supplied optional `file_key_mappings` must still match the
current target; absent API-hidden flags or local history do not block this check.

### Create with a person-list attachment

For a readable business roster, first follow the [source normalization route](../references/profile-requirements-preparation.md#roster-normalization-through-the-existing-owner), including explicit column/kind, exact scoped resolution and all extraction findings. For an already native CSV/text list, read [person-file preparation and mapping](../references/person-file-source-contract.md).
The helper [person_list_attachment.py](../scripts/person_list_attachment.py) accepts
captured source bytes with explicit `person_id` or `person_number` meaning.
Resolve every entry through the existing Learning Audience person reader and
prepare one base64 FILE attachment containing person numbers. Preserve
`ORA_DEST_PERSON_FILE`; never substitute individual criteria.

Create through Core Data Loader only. Use Python 3.11+ for the host and owner
subprocesses, Common's declared dependencies and the existing
[Mac/Windows runtime setup](../../learning-management-common/references/local-runtime-support.md).
A fresh machine needs runtime setup and current environment access, not past
execution evidence. Native Windows behavior retains its documented qualification
limits; do not call mocked platform tests a Windows execution.
Call `build_create_population(profile_row,
prepared, schema=current_schema, username=current_principal)` before the session.
It generates one nonnumeric staging token, retains it in the criterion LOCAL
field and repeats it in the attachment PARENT field. An explicitly supplied
`criteria_source_key` must have the same supported text-token shape. Retain the
returned source through capture; do not regenerate keys while validating.

`validate_file_staging_key` requires current ORA_VARCHAR links with sufficient
length and exact ancestry. Numeric staging keys are rejected even with exclusion
evidence. Fusion must generate permanent criterion and attachment IDs. Omit
AttachedDocumentId and new profile IDs; leave a service-generated profile number
blank, while preserving an explicitly requested unique business number. Keep
existing catalog references and the separate root import alias. Do not change registration
or add a direct creation POST as a fallback.

The registration should exclude both linking fields from the nested Learning
payload. Check flags if the declared metadata reader exposes them; exposed
contradictions block. When the public API omits flags, a text-only token provides
collision protection: if included, it cannot be accepted as the numeric saved ID,
so report the loader failure instead of retrying or allocating a numeric ID.
This does not prove that a mismatched registration will load successfully.
Historical success, source-browser observations and deployment confirmations are
not prerequisites for ordinary FILE creation, including on a new machine.
Optional supplied mapping evidence is checked against current IDs and cannot
weaken this invariant. No technical confirmation question is added to intake.

Show identifier conversion, normalization and duplicate counts before Core
capture. Keep originals unchanged and preserve current tenant file-policy,
reference, business/configuration, duplicate and authorization checks.
Before starting the Core session, retain a private `CapturedPersonFile(prepared)` in the attached host. Keep it alive through load completion and business readback; an accepted initiation is not its release point.

During task validation, call `validate_audience(..., attachments=<the selected
criterion's Core-captured attachment rows>, prepared_person_file=<the retained
in-memory preparation>, file_schema=current_schema)`. It checks the exact bytes,
text staging keys and current LOCAL/PARENT relationship. Bind the same captured
rows with `CapturedPersonFile.bind_capture(..., schema=current_schema)`.
Optional payload-flag rows may be supplied to both checks; they are not required.
A failed rebind invalidates an earlier successful capture. Corrections require
fresh preparation, capture and Core preview. Core's unchanged preview and single
approval remain authoritative; no Task Node writes to Fusion.

After a successful load, verify the saved profile, file criterion and attachment
parent linkage; then fully page `assignmentProfileRecords` and use
`CapturedPersonFile.reconcile` against the retained initial audience to compare every resolved learner, catalog item, profile, requested type and status; verify required calculated due dates. Continuous future reevaluation remains unverified. Request `reasonCodeMeaning` in the complete record readback. Do not reconstruct expectations from the source file after submission; close the private context only after readback or explicit stop/expiry. A saved attachment or successful job is insufficient. Reuse the
existing bounded processing/ingestion continuation and never replay a load to
repair missing learners. Report missing, unexpected, duplicate and failed records separately, with sanitized counts in the project. A complete known duplicate/error result is a verified partial business outcome (`PARTIAL_SUCCESS` with a nonzero result code), not an unknown verification state. Never remove a learner or retry the whole source automatically.

The administrator voluntary once/file create path now has live acceptance evidence:
profile/criterion/attachment linkage passed, and complete four-learner expansion
returned three Active/Created records plus one explicit Duplicate assignment error.
This qualifies the create mapping and partial-error reporting, not every learner's
success, arbitrary file limits, other actors/audiences/lifecycle operations or
search visibility. Keep target-specific receipts and identifiers only in the project.

The Profiles registry plans without a readiness override. Inline audience
serialization remains blocked; existing report criteria follow their connected
contract, with live definition and strict population checks explicitly unverified.
Current identity, metadata, policy, capture and approval
checks remain mandatory. Learning Records checks its own native template, administrator baseline and captured rows.

For captured-roster scenarios, when the profile returns no processing request ID, use
`assignment_followup.bind_readback_completion` with the successful Core load,
current last-processed timestamp and complete captured-baseline outcomes. It records
business completion/partial success without asserting synchronous execution or an
ESS job result. It cannot authorize learner-record incremental ingestion: actual
job/batch correlation and any required follow-up approval remain separate
prerequisites. The independent [profile-index continuation](../references/profile-search-indexing.md)
uses successful creation and exact profile readback with its own receipt-bound
consent, rather than requiring this missing processing ID.

For either manager hierarchy without an independent pre-load roster, record the
adapter's business result with the explicitly selected `criteria_type`. Its server-count verification is not a captured
file baseline and must not be relabeled as an ESS receipt or learner-record ingestion
authorization. Profile-index eligibility uses the independent create/readback contract.

## Diagnostic redaction

Redact credentials, access tokens, private keys, signed URLs and sensitive person
or business payloads from diagnostics, previews and durable project records.
Record only sanitized stage, failure class, environment identity, artifact
references, external request IDs and recommended next action. Preserve partial
successes without copying learner data into repository artifacts.
