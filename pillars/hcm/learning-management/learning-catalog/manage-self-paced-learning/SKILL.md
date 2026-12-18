---
skill_id: "hcm.learning-management.learning-catalog.manage-self-paced-learning"
name: "Manage Self-Paced Learning Setup Task Guidance"
description: "Creates, updates, activates or immediately deactivates Self-Paced Learning through Data Loader, including reviewed file-link, filename-in-folder and multiple-file repository intake through an authorized reader, explicit web-link versus uploaded-copy intent, Open/Private visibility and audiences, business workbooks, existing Assessment and Observation Checklist questionnaire linking, optional Evaluation across supported content formats, content setup and receipt-bound recovery."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_SELF_PACED_LEARNING"
task_name: "Manage Self-Paced Learning"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObjects:
  - "learningSelfPacedItems"
  - "learningItemAudiences"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.44.4"
inputs:
  - "explicit_learner_link_or_upload_copy_intent_and_repository_scope"
  - "authorized_repository_reader_with_current_identity_list_and_download_access"
  - "reviewed_repository_file_selection_exclusions_and_per_file_business_answers"
  - "immediate_deactivation_intent_current_reason_selection_and_optional_comment"
  - "discovered_same_user_fusion_preference_and_enabled_reason_options"
  - "existing_item_evaluation_target_and_preservation_baseline"
  - "optional_evaluation_questionnaire_and_availability_choices"
  - "current_target_creation_readiness_and_optional_historical_diagnostics"
  - "catalog_visibility_override_and_private_audience_choices"
  - "reviewed_pdf_opening_choices_and_fusion_default_provider_policy"
  - "optional_reviewed_date_mapping_owner_evidence"
  - "business_workbook_sheet_header_and_row_provenance"
  - "existing_item_metadata_and_replacement_cap_intent"
  - "course_association_intent"
  - "readable_format_and_content_language_intent"
  - "declared_reader_language_observations_when_available"
  - "completed_upload_receipt_or_legacy_verified_download_receipt"
  - "accepted_business_proposal"
  - "retained_generated_capability"
  - "explicit_final_status_intent_when_requested"
  - "business_intake_sources"
  - "registration_qualification"
  - "qualified_readback_effects"
  - "effective_date_intent"
  - "description_intent"
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "target_environment"
  - "self_paced_learning_definition"
  - "content_source"
  - "multi_row_manifest"
  - "demo_generation_request"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "sanitized_complete_repository_inventory_and_frozen_selection"
  - "version_checked_private_file_copies_and_existing_intake_handoff"
  - "row_scoped_repository_preparation_diagnostics"
  - "deactivation_reason_selection_options_and_automatically_resolved_date_timezone"
  - "receipt_bound_deactivation_and_content_preservation_readback"
  - "evaluation_configuration_readback"
  - "publication_readback_and_same_item_draft_activation_handoff"
  - "current_registration_requalification_for_a_new_dependent_audience_preview"
  - "per_item_publication_blockers_and_independent_partial_completion_checks"
  - "sanitized_audience_lookup_counts_and_receipt_bound_revalidation"
  - "exact_private_audience_loader_rows_receipt_and_association_readback"
  - "current_pdf_opening_choices_and_verified_server_assigned_providers"
  - "request_bound_date_transport_observation"
  - "versioned_update_batch_and_immediate_baseline_check"
  - "receipt_bound_course_owner_handoff"
  - "grouped_intake_review_and_current_reference_options"
  - "size_selected_transfer_route_and_receipt"
  - "receipt_bound_executor_diagnostics"
  - "initialized_create_linkage"
  - "versioned_business_proposal"
  - "registration_reconciliation"
  - "self_paced_snapshot"
  - "submission_receipt_binding"
  - "row_monitoring_checkpoint"
  - "parent_write_contract_validation"
  - "source_backed_readiness"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "change_preview"
  - "row_scoped_results"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "skill_run_record"
  - "token_usage_record"
  - "customer_result_reports"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.apps-common.profile-options"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-tool.questionnaire"
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Input and row-scoped validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Operation-scoped dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Read-only lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Safe defaults and demo generation"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Mandatory design and lifecycle gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approval, retry, and reconciliation gates"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Source-aligned; bounded SPL adapters offline-tested; current target metadata and live route qualification required"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After existing-item Evaluation qualification, protected-state checks and one retained Core approval, may add one learnerFeedback configuration through Core Data Loader, using POST only for an empty collection or qualified PATCH of an unconfigured ORA_NONE row; parent and main content remain unchanged. Receipt-bound status and feedback/preservation readback do not replay writes."
  - "For explicit repository-file creation under the active project/Run Book and verified target/repository identities, may resolve the selected file or list the scoped folder through an authorized read integration, download selected files to private temporary staging, and prepare existing File requests. No repository reads for learner web-link content, no new login or permission grants, and no Fusion creation before the existing Core approval."
  - "During deactivation discovery and immediately before approval, reads FND_TIMEZONE through core.fusion-api.apps-common.profile-options; effective current-session value first, then the exact authenticated user's configured value when the session resource exposes no row. No preference UI navigation or profile mutation."
  - "After current Active-state, impact-disclosure, reason, action-hint and date-transport checks and one exact Core approval, may submit one immediate deactivation PATCH through core.data-loader. Fusion derives Inactive from the inactive date; the payload never sets ORA_INACTIVE directly."
  - "For new Private items with selected User Group/Person audiences, after verified parent creation and Core captured-input approval, may create missing learningItemAudiences associations through one standalone Core Data Loader batch with receipt-bound recovery and independent readback. Direct audience REST writes are disabled."
  - "During receipt-bound completion, a missing or expired cached login may open one Core authentication flow, then re-verify the original target and principal before continuing reads; it never replays a loader or ESS write."
  - "For supported files above 20,000,000 raw bytes, automatically selects Core deferred attachment transfer; exact transfer approval permits tracker creation, multipart chunk uploads and reassembly before the separate Data Loader preview."
  - "After Data Loader registration and contract validation, an immutable preview, and exact approval, may submit one supported parent create or update through core.data-loader."
  - "After current snapshot and contract validation and a separate exact loader approval, may submit one Draft activation load for a single item or homogeneous batch through core.data-loader. Each item retains independent readiness, immediate baseline and readback checks."
  - "Supported Active Web/AICC URL creates use current target checks and Core approval without prior successful loads or developer-machine history. Publication is independently verified after submission. Optional staged Draft creation and same-item activation retain separate Core previews; Draft phase verification is not completed publication. Uploaded files retain their existing lifecycle. Destructive lifecycle writes remain blocked pending qualification."
  - "After a completed uploaded-file load or a server-verified Warning upload, may submit one approved Process Learning Catalog Items job per represented video/non-video class and one approved fa-hcm-learningitem OSCS ingest per archive."
  - "A multi-row request may submit only its independently approved valid rows once and returns row-scoped results."
required_privileges:
  - "For repository-file requests only, current read/list/download access on the selected source through an established repository integration or already accessible mounted share; repository credentials are separate from Fusion and stay outside the repository/workspace"
  - "Read FND_TIMEZONE definition and effective current-session or exact authenticated-user profile value through Apps Common Profile Options on the selected target"
  - "Scoped User Group/Person read access and registered learningItemAudiences loader access; absent manual audience audits use the declared Fusion-enforcement assessment, never override denials"
  - "Attachment tracker, chunk upload and reassembly access for large-file transfer; declared item and attachment readback access for completion"
  - "Authenticated Data Loader access to the registered learningSelfPacedItems business object and its supported operations"
  - "Authenticated read access to learningSelfPacedItems and its documented child resources and actions"
  - "Read-only access to applicable Worker or Public Worker, language, lookup, questionnaire, HCM list, catalog profile, and flexfield metadata resources"
  - "Learning administrator authorization for the requested mutation"
  - "ESS submission access for media processing covered by the combined preview and fa-hcm-learningitem ingest when uploaded files are imported"
---

# Manage Self-Paced Learning Setup Task Guidance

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

Apply [combined setup and ESS approval](../../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

Begin ordinary execution with [the current execution contract](references/current-execution.md).
For deactivation, apply [immediate deactivation](references/deactivation.md)
and its source-backed payload and completion rules. Future scheduling, provider-managed items,
reactivation and deletion remain outside this route.
Discover the timezone through the existing Apps Common Profile Options REST
reader and fetch enabled reasons before asking questions. Use
`self_paced_deactivation_intake.collect_options` to perform discovery automatically;
it prefers the effective session value and can read the exact authenticated user's
configured `FND_TIMEZONE` when that value is not exposed by the session endpoint.
Do not navigate Regional Preferences or substitute the site default for a missing
user value. Failed, ambiguous or blank reads remain discovery blockers. For an
immediate request resolve today automatically, present current reason names as
selection options, and omit an absent optional comment. Ask only for unresolved
business choices; do not ask the user to supply discoverable technical values.
Use `self_paced_deactivation_intake` to bind discovery and construct the request.
For cmi5 ZIP creation, apply [cmi5 content validation and Data Loader execution](references/cmi5-content.md).
Before an AICC ZIP upload, apply [AICC package validation](references/file-content-dataloader-procedure.md#aicc-package-validation).
Before a SCORM upload, enforce [manifest detection compatibility](references/file-content-dataloader-procedure.md#scorm-manifest-detection-compatibility).
Use the shared archive discovery for one root or nested manifest, including
case variants; ignore macOS metadata during discovery and retain original ZIP
bytes. Do not require repackaging a uniquely identifiable nested SCORM course or
infer AICC just because a root manifest is absent. Multiple manifests, unsafe
paths and unknown formats remain classified input blockers.
Missing or contradictory Fusion detection metadata blocks locally with
`SPL-SCORM-DETECTION`; preserve the package and require a separately corrected
copy rather than silently changing content or replaying an existing import.
For Open/Private visibility, Specialization/Community overrides and Private
User Group/Person selection, use [catalog visibility and audiences](references/catalog-visibility-and-audience.md).
That contract also owns empty-versus-ambiguous lookup diagnostics and one bounded
read-only contradiction check against retained audience identities. UI visibility
does not replace current API verification or authorize audience writes.
After verified parent creation, that owner can requalify changed standalone
loader metadata for a new audience-only Core preview while preserving original
identities, unchanged audience REST metadata and the original receipt. This does
not renew approval of an accepted or uncertain audience write.
Use [business workbook and reference intake](references/business-workbooks.md) for
multi-sheet tables, optional business fields and Course relationship intent.
Use [existing-item metadata and CAP updates](references/existing-item-updates.md)
for sparse updates, preserved PDF/AICC content and homogeneous update batches.
It owns defaults, proposal conversion, capability reuse, capture validation, the
single Core approval, recovery and batch policy. Historical archive examples
apply only to their original accepted receipts.

## Repository sources and learner access choice

For a file link, filename plus shared folder, or a request to create items from
multiple files at a repository location, use [repository content preparation](references/repository-content.md)
and `scripts/repository_content.py` before the existing file-intake handoff.
Preserve explicit **Open the original link** or **Upload a copy into Oracle
Learning** intent; an ambiguous link gets that two-choice question, with no
preselection based on its address. A request to create items using repository
files establishes upload-copy intent. Review all supported or selected files,
subfolder scope, exclusions and one item per file. Preserve per-item answers and
offer Apply to all for unresolved choices. ZIP assets remain one package/item.

The declared source-read step requires the routed project/Run Book, current
target and repository identities, and an available reader that actually lists
and downloads. `MountedRepository` supports already accessible shares;
`GraphRepository` uses an existing authorized SharePoint/OneDrive integration.
Other repositories need a provider with equivalent complete-listing/download
capabilities. Missing access is a classified blocker, never permission to
substitute browser scraping, a direct Fusion call or a web-link item.
The task-local adapter preserves the existing File source kind and parent
intake interfaces. Carry the reviewed source snapshot and private bytes into
the existing single-item or combined batch flow. This step grants no load
approval and introduces no repository synchronization or credential storage.

## Customer interaction: one defaults review

Begin intake with [formats and content languages](references/friendly-intake.md).
Use `self_paced_intake.review` to show readable names, source-derived format
suggestions, and evidence-backed language suggestions in one review. Ask only
unresolved questions together. Offer enabled content languages with multiple
selection and Apply to all items; preserve explicit item-level choices.
The declared read-only option-discovery step may run before a complete proposal.
For PDFs, discover supported opening choices under
[friendly intake](references/friendly-intake.md#pdf-setup-and-opening-choices).
Propose a separate window with automatic opening off, when supported; preserve
explicit preferences. Fusion assigns its configured providers. Do not inspect
existing PDFs, present setup choices, or request provider numbers. Verify the
assigned providers and exact uploaded content before reporting success.

As soon as a title or usable source identifies the item, show one compact review
of supplied values and proposed defaults: **Number: Generated by Fusion;
Visibility in the Learning Catalog: Open; Catalog Administration Profile: system default;
Status: Active / published (proposal default); unspecified optional fields: omitted.**
Retain Active as the requested final state unless the user requests Draft.
For new Web/AICC URL loads, follow [URL publication and recovery](references/url-publication-lifecycle.md).
Use current target registration, access, content and identity checks, then normal
Core approval. No previous successful create, developer project, source checkout
or historical publication proof is required. Disclose publication risk in the
preview and independently verify the requested result after submission.
Staged Draft/content/activation is optional and must be explicitly selected;
it preserves final Active intent and requires separate exact Core previews.
Uploaded files keep their explicit `ORA_ACTIVE` create default.
For an explicit Draft file request, select the [deferred upload workflow](references/deferred-upload.md)
even for a small file, and qualify Draft preservation before the load. Inline
`FileContents` processing moves the parent to Active; it cannot meet a final
Draft promise. Keep the user's Draft choice, block inline preparation, and never
silently substitute publication. See [source-aligned file lifecycle](references/file-lifecycle.md).
Include this intent in the exact load preview. Verify Active/N/Y and usable content
after processing before reporting publication; an Active parent alone is insufficient. Label these as
FSCR proposal defaults, not assertions about the target UI or server defaults.
Include the supplied format, source and environment. Ask all remaining essential
questions together (for example format or target); do not ask separate later
questions for number, visibility or CAP. Honor explicit values, including a
customer's business number, and retain choices across turns.

Invite the user to change any option or say **Continue**. Continuing accepts the
displayed business choices for preparation, including default CAP intent; it
does not approve a load. Use `self_paced_intake.confirm_creation_options` after
that response, and carry its accepted choices into the execution request.
Previously accepted choices need no repeat confirmation. Retain per-item Private
visibility, override selections and audiences through their declared readiness,
dependent audience Data Loader approval and readback gates.
Resolve target codes and defaults internally before the final Core preview.

## First use on another machine

Use the same ordinary workflow for developers, testers, PMs and other users.
Initialize/select the user's own project and Run Book through the routed owners,
sign in through Core and discover current target options. Missing local history,
Git metadata, developer acceptance artifacts or unrelated historical failures
cannot disable supported creation. Existing-item uncertainty still blocks another
write to that same item; current denials, invalid inputs, unsupported metadata and
approval failures remain blockers. Do not add a special evaluation bypass.

If automatic-number recovery cannot be verified because the target has fewer
than two suitable existing items, return `SPL-NUMBERING-CHOICE` and ask for an
exact business number or retention of automatic numbering with preparation paused.
Never invent a number or control items. A supplied number revises the retained
proposal and uses the existing explicit-number route with fresh checks and final
Core approval. See [generated numbering](references/generated-numbering.md).

An omitted number means Fusion generates it. Never generate a business number locally unless the user explicitly asks; preserve an exact supplied number. File uploads do not require a prior successful upload. Reuse retained evidence where available and
refresh only the current request checks through
[the generated-number reuse contract](references/generated-numbering.md#historical-acceptance-evidence).
Do not present an expired earlier request envelope as proof that Fusion-generated
numbering is unsupported, or require a customer business number as a workaround.
If technical evidence really cannot be refreshed, identify that exact internal
gap and preserve the complete proposal; do not restart business intake.

Use [Course and new-item intake](../references/course-create-intake.md) for
default-first CAP selection and capability-gated YouTube embedding proposals.
An accepted web-link choice remains a web link.

For creation, retain an explicitly supplied number; otherwise default the
business intent to **Generated by Fusion**. Do not invent a number to satisfy
the executor. See [generated numbering](references/generated-numbering.md) for
the version-7 guarded-discovery workflow and its deployed-metadata and identity checks. Prior successful file-upload acceptance is optional historical evidence. A proposal default never grants submission approval.

## Business intake and complete registration qualification

Read [requirements v14 intake and registration](references/intake-and-registration.md)
for the business workbook, data-only round trips, provenance, optional-input
choices, qualified defaults and versioned registration (v5 explicit / v7 generated for new shared-key
creates). Use this
before the current-execution and state/verification gates. A proposal
never authorizes a load or qualifies an unsupported content path.
At runtime, qualify the exact deployed Core registration/template/components/
attributes against the target REST Describe. APEX authoring is not a required
comparison for preparation or execution.

## Uploaded files and post-import processing

Automatically route files **larger than 20,000,000 raw bytes** through
[deferred REST upload](references/deferred-upload.md), followed by metadata-only
DAT creation using `AsyncTrackerId`. At or below that threshold, use inline
Base64 DAT. The executable adapter enforces the boundary for PDF, MP4,
PPTX/PPSX, SCORM, cmi5 and HACP/AICC ZIP. Route selection needs no question; retain
separate exact transfer approval and the normal combined load/ESS approval.
Never fall back to a large inline DAT after an upload failure. The helper has a
2 GB local guard; that is not a verified server capacity.

Apply [Redwood chunked-upload completion](references/redwood-chunked-upload.md).
For SPL attachment uploads, select `--completion-policy server_acknowledgement`
in the immutable transfer plan. Acknowledged tracker and file upload, or all
chunks and reassembly, complete the transfer;
do not require a full-file tracker GET or remote SHA-256 comparison before item
creation or final completion. Record downloaded-byte verification as not performed.
The active Core Data Loader contract does not require this download; use metadata
readback unless a framework contract or explicit diagnostic request requires
bytes. Preserve local source hashes, exact journals and all later loader,
processing and item checks.
An old receipt blocked only on download may use the local upload recovery
without repeating writes or rewriting its failed verification history.

For PDF, MP4, PPTX/PPSX, SCORM 1.2/2004, cmi5 and HACP ZIP creation, use the
[file-content Data Loader procedure](references/file-content-dataloader-procedure.md).
The historical numberless SCORM request 97612 loaded zero of one objects; that
receipt does not qualify uploaded-file numbering. New generated-number attempts
use the version-7 current metadata and identity checks in
[generated numbering](references/generated-numbering.md). Preserve generated
number intent while refreshing those checks; do not require a custom number as
a workaround for missing technical evidence.
`self_paced_batch_runner.py --prepare` validates every parent/content/file group
and prepares one private source for a multi-item request. Generated-number and
explicit-number items share one Core approval and submission, with independent
member verification. Follow [batch creation](references/batch-creation.md).
The registered `relatedMaterialsBinaries` child of `relatedMaterials` is retained
as a header-only section; this route does not create related-material attachments.
Open that source through Core Data Loader's retained `--interactive-session`;
evaluate its Task Hook rules, present its exact preview, and approve the same
live session once. The same `self_paced_load_session` and ordinary runner validate URL and qualified
binary captures. New creates default to Active/published. Verify the requested parent state and usable content; a Draft result does not satisfy default publication. Explicit Draft files require the verified deferred route and current lifecycle evidence; block inline loads before approval. Preserve retained requests under their originally approved lifecycle contract. SPL creation remains Core Data Loader only; the preceding attachment transfer
is the declared Core REST step for large files. No file-based load approval handoff is used.

After automatic Data Loader monitoring reaches a terminal result, apply the
[uploaded-file Warning reconciliation](references/file-content-dataloader-procedure.md#terminal-warning-and-attachment-reconciliation)
to each file row. For a source of at least 5 MB (5,000,000 raw bytes), a
terminal `Warning` can coexist with a server-created attachment even when the
loader reports zero loaded objects.
If the exact item, content and matching attachment exist, treat that row's upload
as successful for post-import processing; retain the raw `Warning`, counts and
diagnostics. An absent attachment is not upload success. For a source larger than
100 MB with no matching server attachment, tell the user file size is the most
likely cause, as an unconfirmed diagnosis unless a specific server error proves
the cause. Do not retry the load automatically.

For rows with a successful load or a server-verified Warning upload,
`self_paced_post_import.py` plans one approved Process Learning Catalog Items
ESS request for each represented class: `ORA_VIDEO_CONTENT_TYPE` for MP4 and
`ORA_OTH_CONT_TYPE` for PDF, presentations, SCORM, cmi5 and HACP. A mixed archive therefore
needs two media requests, regardless of item count. After those requests finish,
automatically submit the `fa-hcm-learningitem` OSCS ingest covered by the combined preview for the archive.
Use [the ESS contract](references/catalog-processing-ess.md) and
[OSCS contract](references/oscs-learningitem-ingest.md), then verify every item
and attachment independently. PDF and a 71 MB MP4 have passed live processing
and catalog readback in the recorded test environment; the MP4 loader result was `Warning` and is
retained as such. A SCORM item was also user-confirmed in the UI. Every new
file still needs its own target processing and readback checks.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. Return Core's accepted initiation
receipt immediately. Then follow
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md)
on the same receipt every 30 seconds for up to 30 minutes. Announce the stop
option; stop only the local checks if requested. Use Core's status route before
any declared post-load processing and never replay an uncertain load.

## Release contract reconciliation

Read [REST and registration reconciliation](../references/rest-registration-contract.md)
for the requirements version 10 review and supplied Describe/workbook discrepancies.
This task is in the current release; independently verified operations may
proceed through the existing approval route while unsupported operations remain
explicitly blocked. Static metadata is not live acceptance evidence.

## Preliminary proposal and final approval preview

Start with the local intake rules in
[Input Validation](ora-resource/ora_input_validation.md#proposal-readiness).
Detect explicit starter/demo intent before applying ordinary-create minimums.
For an ordinary create, a supplied title or usable source authorized for title
generation permits a preliminary proposal. Without either, ask for the missing
information and do not invent an item proposal.

Label a preliminary proposal **Incomplete proposal** while required information
is unresolved. Show retained supplied values, clearly marked generated
suggestions, missing fields and targeted questions. It creates no Fusion Draft,
executable payload or load artifact, and accepting it never authorizes execution.
Missing target information does not prevent this local conversation; it prevents
live checks and execution until the target and the declared route's prerequisites
are resolved.

The **final approval preview** belongs to the existing execution workflow. It
requires validated business inputs, resolved target values, current dependency
evidence and the immutable artifact. References to pre-preview execution gates
apply to this final preview. A preliminary proposal does not satisfy those gates
or the task-node execution guide's pre-execution requirements.
See [historical requirements v10 SPL-AT-01 interpretation and examples](references/spl-at-01-proposal-readiness.md)
for the approved requirements clarification.

## Early readiness gate

Before detailed proposal refinement, read [the preflight contract](../references/preflight-contract.md),
[task access mappings](references/access-contract.json), and
[task foundation routes](references/foundation-contract.json).
Once task, operation, target and the declared read route's required context are
known, normalize retained intent and run
`../scripts/catalog_preflight.py` through the declared read-only route.
Use `resolve_self_paced_preflight` at SPL.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
Initial proposals may contain unresolved findings. Only a final result with
`execution_approval_ready=true`, plus all existing task-specific gates, may
reach the existing executor's exact approval. Never accept bare verified flags.

Sequence: local intake and preliminary proposal -> normalize execution intent ->
early identity/access and applicable foundations -> refine proposal ->
final artifact/dependency validation and approval preview -> exact approval ->
existing executor -> automatic status and declared verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one exact-artifact approval; do
not add a second approval or refresh unchanged loads after approval. Direct REST
exceptions keep immediate pre-write checks. Unobserved post-approval concurrent
changes remain a limitation, not full stale-state protection.


### Loader access compatibility

For Data Loader operations, use the catalog-local assessed-access policy in
`../references/preflight-contract.md`. Absent independent loader audit evidence
may produce `assessed` only from current verified identity and successful
request-bound loader metadata reads, with no known denial or failed reads.
Disclose `grantsVerified: false` and Fusion enforcement of the exact approved
operation. Invalid supplied evidence remains blocking. All other task checks
and the single exact-artifact approval remain required; CAP is unchanged.


Read [search and read-back qualification](references/search-and-readback-repair.md)
for specialist title discovery, published key checks, and operation-specific completion.

See [source-qualified processing and monitoring](references/source-qualified-processing.md)
for operation-specific applicability, deployment qualification and due-poll priority.

## Purpose

Use this canonical task skill to create, read, update, publish, reprocess, or
delete Self-Paced Learning items and to manage their documented content child.
The earlier task label Manage Self-Paced Learning is accepted as a routing
synonym only; persisted artifacts and new routing use the canonical task ID,
code, name, and folder in this manifest.

## Source Contract

Use the task behavior contract below for business behavior. Establish the wire contract
from current public Oracle Self-Paced Learning and Learning Content REST
documentation plus fresh target Describe metadata. Do not persist the source
environment hostname or treat enabled values as portable between pods.

The reviewed REST contract includes collection GET and POST; item GET and
PATCH; collection publish; item reprocess; exact number and ID finders; and
content collection and item operations. Parent DELETE is disabled in the
reviewed backend binding. Parent creation requires an explicit number or qualified Fusion-generated numbering,
title, resolved parent learningItemType, visibility, and explicit
learningItemStatus=ORA_ACTIVE by default (ORA_DRAFT when requested), plus
target create-required fields. Send explicit status and verify the requested
final state; never depend on a server default. The Describe createability of content `status` and `autoCommit`
applies to the standalone child resource and does not make them mandatory in a
parent deep insert. For a parent deep insert, omit child `status` and
`autoCommit`; the Web URL trace did so and Fusion derived
`status=ORA_ACTIVE` and `autoCommit=Y`. Imported SCORM 1.2/2004 and cmi5 use
Active/P, and AICC URL uses Active/P with the external player. PDF, MP4 and
presentations use Active/Y after processing. Pending ZIP is an upload state,
not final readiness; use the [format-specific file contract](references/file-content-dataloader-procedure.md#final-scorm-commit-mode).
Upsert metadata is not
exposed as a user-facing operation in this release.

Always follow the item or child link returned by Fusion. Never construct an
opaque item hash. The supplied HAR contains ETags, but does not demonstrate
If-Match writes or loader concurrency protection. Retain available version
markers with current-state fingerprints and use independent post-write readback;
this does not guarantee detection of changes between approval and execution.

## Route Summary

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and requested
status verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical mutation route: `core.data-loader` with the exact registered
  business object `learningSelfPacedItems`.
- Before create or update, resolve one exact registration, the current template
  and component attributes, and the operation supported by the live target.
- The bounded executable path uses Data Loader for Active-by-default Web URL or
  source-qualified uploaded-file
  creation, separate Draft activation, and Draft/Active public non-provider
  scalar maintenance. Read [state and verification](references/state-and-verification.md)
  before preparation. Use the Catalog SPL handoff, snapshot and completion helpers.
- Activation sets `learningItemStatus` to `ORA_ACTIVE`; the loader adapter has
  no automatic fallback.
- Immediate deactivation uses the [deactivation contract](references/deactivation.md):
  inactive date/reason and optional comment; omit `learningItemStatus` because
  Fusion derives Inactive. Preserve existing content, including AICC ZIPs.
- The HAR proves a returned-item activation PATCH with
  Effective-Of: RangeMode=UPDATE. This is evidence of REST behavior, not an alternate executor.
  The new path does not use Direct REST mutation fallback.
- Publish, reprocess, content replacement, destructive
  lifecycle and optional child writes remain proposed until their exact loader,
  processing and acceptance contracts are qualified. Parent DELETE is not a
  supported exception. Preserve the requested intent and report its blocker.

## Supported Operations

| Operation | Route Contract | Required Safeguard |
|---|---|---|
| Read or collision check | Collection finder, returned item link, and documented child links | Exact match and complete paged evidence |
| Create (Active by default; Draft on a qualified route) | Data Loader BC REST for learningSelfPacedItems | Exact live registration, template validation, number collision check, required values, exact captured inputs, and one Core approval; Draft files require a separately verified deferred transfer and lifecycle evidence |
| Update | Data Loader BC REST for learningSelfPacedItems | Supported live update operation, fresh current-state fingerprint, and narrow delta |
| Activate | Separate Data Loader PATCH with current registered effectiveOf mapping | Exact Draft snapshot, mandatory content/impact checks; verify Active/N/Y, preserved content/fields and independent processing |
| Deactivate immediately | Separate Data Loader PATCH using inactive date and reason, optional comment, and qualified effectiveOf control | [Deactivation contract](references/deactivation.md): exact Active non-provider item, current CAN_DEACTIVATE, disclosed usage/dependencies, enabled reason, discovered Fusion timezone, one Core approval, Inactive and preserved-content readback; no direct status field |
| Publish content | Proposed; execution qualification required | Distinct from activation; establish action mapping and independent processing before execution |
| Reprocess | Proposed; execution qualification required | Applicable rich-media state, exact parameters and independently verified processing |
| Delete item | Blocked pending status-transition loader and asynchronous acceptance | Parent DELETE is disabled; preserve required reasons, usage/history impact and completion-choice intent |
| Content CRUD | One new Web URL, AICC URL or one qualified uploaded file in parent create; replacement remains blocked | Current root/content/binary registration, enabled type and exact source; one combined load may contain generated-number and explicit-number items, with unique parent/content import keys and independent verification per item. |

## Read Order

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_dependency_readiness.md
3. ora-resource/ora_reference_lookups.md
4. ora-resource/ora_defaulting_rules.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md
7. ora-resource/ora_rule_registry.json

For uploaded files or packages, also read the
[binary content readiness contract](references/binary-content-readiness.md).
Keep binary readiness separate from URL readiness and require current template,
artifact, processing and readback evidence before calling the binary path
execution-ready. Registration and template work may continue when the target's
digital-learning runtime gate causes content requests to fail.

For learner URL content, follow [local URL format validation](references/url-reachability.md)
at SPL.VALIDATE_INPUT. Do not access the destination. Licensed or authenticated
URLs remain eligible when their format and target content mapping are valid;
learner entitlement and playback are not inferred from format validation.

Before consuming the registry, load the repository Ora-Resource Task Node
Execution Guide and require a current successful planner result. Registry
readiness does not authorize a Fusion write.

## Input Modes

For a new parent with one Web URL or AICC URL content record, use the
[URL creation contract](references/web-url-create-contract.md). The
task-local eligibility validator resolves live parent/content create support
and the enabled content-type lookup. Retain `new_children=true`; do not bypass
the check by clearing scope flags. This does not validate content usability,
CAP readiness, permissions, duplicates or the complete load. Binary content,
replacement and additional children retain their existing contracts.

- A guided request can supply one or multiple item intents, each with zero or
  one supported content source.
- A multi-row file or table represents one Self-Paced Learning item per row.
  Validate and resolve every row before one combined preview, one approval and
  one Data Loader submission. Reconcile each item independently. An invalid row
  blocks preparation until corrected or explicitly removed from the scope.
- A demo request can omit item metadata. Generate ten candidates when count is
  omitted and honor any explicit positive integral count, including above ten.
  Reject boolean, fractional, zero or negative counts; disclose verified target
  limits and proposed batches without silently reducing the requested count.
  A supplied industry, domain, or topic guides generation.

For demo candidates, generate reviewable title, long description and
expected effort. Apply the same content-based format suggestions and grouped
questions as ordinary intake; an ordinary URL does not determine the format.
Preserve an explicitly requested supported format and validate its own content
requirements. Resolve an actual
compatible content type and its source (a syntactically valid absolute URL for URL content,
or validated binary and processing evidence for binary content), visibility,
and the target's one verified default seeded Catalog Administration Profile
before execution. Generated
Objective and Ideal Learner text is mapped to learningItemObjective and
learningItemIdealLearner only when current root REST and Data Loader metadata
agree that each optional string is writable. Use the strictest declared length
limit (currently 500); never truncate. Confirmed unsupported fields remain
preview-only and require explicit acceptance of omission. Unverified or
contradictory metadata blocks final preparation. Never place either value in
another field. See [text-field capability](references/text-field-capability.md).

## Parent Create, Description and Date-Effective Write Gate

Before preparing parent POST/PATCH, read the [write contract](references/write-contract.md).
For POST, resolve and serialize the parent learningItemType independently of
content.type. Require title, parent type, visibility and all root loader fields
marked required for new records. Require the supplied number for the v5 path;
the v7 generated-number path omits it only after source-backed omission qualification.
Follow the parent field's target lookup;
do not copy the child code or infer a parent format from a URL. Retain root loader
attribute details and row-bound subtype evidence for the checker. REST Describe
mandatory=false does not override the loader's create-required contract.
Map ordinary description input to learningItemLongDescription; plain
learningItemDescription is derived readback, not a generated write column.
Preserve explicit short description independently. Explain explicit plain-field
input and obtain exact-text remapping agreement; conflicts and clearing block.

Default parent PATCH to loader effectiveOf=RangeMode=UPDATE and preview
"Effective on Fusion's current date when processed". Preserve explicit calendar
dates with RangeStartDate; do not derive dates from the laptop or publication
dates. POST receives no effectiveOf instruction.

For current sessions, run `self_paced_load_session.validate_captured` against
Core’s exact captured inputs, normalized intent and attributed current metadata.
Use scripts/validate_write_contract.py only for historical archive-bound validation.
This is a mandatory assisted task check, not an automatic core loader hook.
Record input/artifact findings under SPL.VALIDATE_INPUT, metadata findings under
SPL.CHECK_DEPENDENCIES, and the final result under SPL.ENFORCE_DESIGN. A blocked
result prevents approval/upload. Catalog readiness alone cannot replace this
passing captured-input check (or historical final-artifact check). Finish all existing catalog preflight,
Objective/Ideal Learner, content, lifecycle, identity and access checks; an
eligible checker result is neither full readiness nor authorization. Changes
invalidate the affected evidence/artifact; unchanged later approvals do not
rerun live checks. No automatic retry or Direct REST fallback.

## Workflow

1. Classify the requested operation and input mode, checking explicit starter/demo
   intent first. Retain supplied item values, source, target, row identity and
   lifecycle intent without inventing missing execution context.
   For repository files, resolve access intent and run the declared
   [repository preparation](references/repository-content.md) before normalized
   File rows enter ordinary execution; learner URLs keep their syntax-only route.
2. Apply the proposal-readiness rules for ordinary create. Ask for a title or
   authorized usable source when neither is available; otherwise show a
   preliminary proposal with unresolved subtype/content or other required facts.
   Retain supplied/generated values on follow-up and revalidate affected findings.
   Before final approval require title, parent subtype and compatible content;
   resolve number, visibility, parent learningItemType and target create-required
   values. Parent type and child content type are separate. Owner, language and
   effective dates remain conditional, not universal create blockers.
3. Run the declared read-only [option discovery](references/friendly-intake.md)
   before complete proposal preparation. Resolve format and language names
   against current self-paced formats and enabled content languages; retain
   readable intent and suggestion provenance. Read owner identity through the
   documented Worker or Public Worker read route, and resolve exact current
   item, content, status, questionnaire, HCM list, catalog profile, or DFF
   evidence only when the operation uses it.
4. For an existing item, use findByLearningItemNumber or
   findByLearningItemId, follow the returned item link, and fingerprint identity,
   last-modified time, lifecycle, content, metrics, where-used relationships,
   action hints, and change-request processing state.
5. After all required checks pass, build the final immutable sanitized approval
   preview. For multi-row input include every row,
   its validation state, exclusions, resolved references, intended operation,
   before/after values, and one aggregate manifest fingerprint made from the
   row fingerprints. For demo input also show generated provenance and the
   Objective and Ideal Learner persistence decisions and any proposed omissions.
6. Obtain fresh explicit approval for the exact environment, operation, item or
   row manifest, dependencies, content reference, business effects, omission
   choices, and preview fingerprint. Any changed row or target state invalidates
   that approval.
7. Submit each approved create or update once through `core.data-loader` using
   the exact captured request and approved loader contract. The bounded SPL
   adapter has no Direct REST mutation fallback. Do not automatically retry POST, PATCH, DELETE, import, upload,
   publish, or reprocess. Stop the batch on an uncertain write and reconcile
   before any new attempt.
8. Return Core's accepted-initiation result immediately. Start automatic
   monitoring through Core's separate status route every 30 seconds for up to
   30 minutes, unless the user requested submit-only. Announce the stop option
   and retain actual dispatch/observation times.
   Follow [state and verification](references/state-and-verification.md).
   At terminal load status, collect independent SPL parent and child readback
   and processing findings. On timeout/interruption retain the same receipt,
   last status and safe resume action; never replay writes.
9. Read the parent and applicable child again and compare persisted fields and
   unchanged protected state with the approved preview. Return verified,
   partial, failed, or indeterminate results per row.

## Preflight, Failure, and Redaction

Preflight every selected row before exact artifact approval (or immediately before a Direct REST exception). Reconfirm the
environment, operation, exact item or create key, returned links, applicable
dependencies, privileges, payload shape, current fingerprint, preview scope,
and readiness for exact approval. A validation or reference failure stops the affected row before
side effects. Apply the row-scoped error handling in ora_error_handling.md to
execution, timeout, partial, and readback failures; an uncertain write stops
later submissions and is reconciled by safe reads without automatic replay.
Never persist credentials, tokens, binary bodies, raw sensitive responses or
unnecessary person data. Local request/evidence records may retain exact host,
environment, verified principal and Run Book identity needed for binding and
resume. Redact these identities from routine diagnostics and exports. Display
the exact target in final approval. See current-execution.md for persistence scope.

## Execution and Refusal Rules

- Data Loader BC REST through `core.data-loader` is the canonical mutation
  route. The catalog's CSV flags remain N; user-supplied CSV is intake, while
  the loader prepares and validates its own immutable artifact.
- Do not use a Direct REST mutation as a fallback. The bounded SPL adapter
  prepares only the Data Loader operations in Route Summary.
- Do not require content `status` or `autoCommit` for a parent deep insert.
  Omit both and verify Fusion derived `ORA_ACTIVE` and `Y`. Standalone
  child-resource execution remains blocked pending its separate qualification.
- The collection publish action is distinct from UI Activate. Activate through
  a separately approved supported Data Loader update, then independently verify
  Active, DraftExists=N, PublishedExists=Y, unchanged approved content and
  protected fields, and catalog processing completion.
- Resolve Objective and Ideal Learner through the target-aware text-field
  assessor; supported text belongs only in the root learningSelfPacedItems
  section. Preserve existing provider-item edit restrictions.
- Do not send learningItemSourceId, learningItemSourceType, or
  learningItemSourceInformation through these REST routes; this text-field
  change does not establish support for source-identification fields.
- Do not infer owner identity from a display-name first match, language codes
  from English labels, status codes from meanings, or target-specific DFF
  segments from another environment.
- Do not publish incomplete or still-processing required content.
- Outside the bounded immediate deactivation contract, keep destructive lifecycle and content deletion blocked until loader mapping,
  state/reason validation, completion-preservation choice and asynchronous
  acceptance are qualified. Parent DELETE is disabled; a source-backed
  learningItemKeepCompletionsOnDelete field does not qualify its execution.
- Do not treat an HTTP success, an action acceptance, or a change-request ID as
  proof of final success. Report success only after the required readback agrees.
- Exclude credentials, tokens, binary bodies and sensitive URLs from project
  artifacts. Retain minimum binding identities only in local request/evidence
  records; redact them from routine exports and diagnostics.

## Coverage and Approval Ownership

Use the task-local validation, dependency, defaulting, design and error-handling
rules for coverage and unresolved operations. Development traceability and
offline test results are not runtime guidance or live certification.

During execution preparation and before the final approval preview, evaluate the
task's applicable profile dependencies and CAP readiness through their declared
owners. Preliminary proposals may retain these as unresolved. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the exact-artifact approval collected by
core.data-loader is authoritative. The task prepares the preview and consumes
that approval once; it must not add a second approval for the same load. A
different profile-value change, Direct REST exception, or learner-assignment
reconciliation still needs its own exact operation approval at its owner.
Changed rows, artifacts, targets, or evidence invalidate the affected approval.

## Profile Dependency Execution

Use the profile-option Design Rules and named read resolver during execution
preparation and before the final approval preview; do not require a live profile
read to show a local incomplete proposal.
Already-correct values are satisfied and omitted from the dialog, but do not
skip a separate migration, assignment-management, CAP or intended-role check.
Each change preview identifies option, level, old/new value, trigger and
prerequisites. Use the profile-options owner's exact approval and readback
before dependent catalog execution. Support-directed player settings are not
proactive tuning; bounded diagnostics restore the prior value afterward.

## Existing-Item Title Intake

Accept an item title and apply the reference file's Title Search Policy. A title
is never serialized as the mutation key; unsupported search returns a precise
contract blocker and the ID/number alternative.

## Fixed execution and current Core compatibility

Ordinary post-load work uses [durable completion](references/durable-completion.md).
Use [customer execution and results](references/customer-execution-and-results.md)
for required business inputs, approval expiry, login recovery, reports and the
separate learner validation checks. Video playback is optional, runs only on
explicit user request and does not gate creation completion.
The shipped task owner collects and evaluates current evidence for supported
Web URL, AICC URL and uploaded-file creates, invokes Core ESS for the exact
approved media/index jobs, and verifies specialist search. Batch `--monitor`
continues automatically; accepted terminal receipts resume through `--complete`.
Do not substitute temporary orchestration, caller-authored pass flags, another
load or a manual generic processing-review prerequisite for this executable path.
Completion records each item's publication/content checks even when another row
is blocked. Active content with an expected Active parent still in Pending
Processing/N/N is `AWAITING_PUBLICATION`; it cannot be reported as an audience-only
delay or repaired by indexing. See the bounded recovery instructions in
[durable completion](references/durable-completion.md#pending-publication-and-partial-results).

Use [current-execution.md](references/current-execution.md) for ordinary requests.
Use [fixed-execution.md](references/fixed-execution.md) for retained grouped execution contracts,
with the same per-request Core approval, relevant dependency checks and monitoring. New live
submissions use the SPL contract-4 adapter with Core's retained memory-only
session, exact captured-input validation, same-session approval and accepted
receipt verification. Offline qualification does not establish live acceptance.
Do not invoke retired file-based approvals or weaken verification.
Use the same contract for qualified failure settlement, reconsideration of
provably unsubmitted requests, and compact independent evidence. Stored metadata
references must be reconstructed before validation; they do not replace fresh reads.

## Executable snapshot and completion contract

Use [state-and-verification.md](references/state-and-verification.md) for the
normalized request, owner findings, preparation/preview, submission binding,
independent verification and batch checkpoints. Catalog preflight requires
self_paced_snapshot on every mutation. New sessions validate exact captured
rows before Core's bound serialization; historical contracts inspect final bytes. These
helpers supplement the assisted rules and unchanged core exact-load approval.
Current target checks and the selected operation contract determine execution readiness.
See [current execution](references/current-execution.md) for supported routes and blockers.

For any request to create multiple items, collect required values for every item, then use [the multi-item creation workflow](references/batch-creation.md). Prepare one source, present one complete batch preview, obtain one Core approval, and submit one Data Loader request. Do not split Fusion-generated items into separate approvals. Parent/content/file association and verification remain per item.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business objects.

1. Confirm that `learningSelfPacedItems`, `learningItemAudiences` are the exact registered Data Loader business objects.
2. Generate the default editable XLSX samples through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "learningSelfPacedItems" \
     "learningItemAudiences" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep each business object's generated workbook set together:
   - editable sample workbook
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbooks as the starting point for the later Data Loader preparation and approval workflow.

## Questionnaire selection before preparation

For Assessment, Observation Checklist, or enabled Evaluation requests, present
available questionnaires by default after the active project/Run Book and
identity/access checks. Do not first ask the user to supply a questionnaire name
or code. Use the purpose-specific discovery routes below and display the complete
Name, Code, Version and Scored table. For Assessment or Observation Checklist plus Evaluation, show two
separately labeled tables and collect one selection for each; an Observation
Checklist selection is main content for its own format, not another Assessment.

Retain the title and accepted creation options while waiting. Ask the user to
select a row or an exact code/version. Resolve a row selection against the
currently displayed list; never select the first/highest version automatically.
When an exact selection was already supplied, retain it and freshly resolve it
without asking the user to choose again. Incomplete lists cannot be selected;
a complete empty list means no eligible choice was returned. Refresh stale lists
without discarding unchanged business answers.

After selection, continue automatically with current reference/metadata checks
and preparation of the Core preview. Selection and “proceed” with business choices
do not replace Core's later approval of the exact validated load. Evaluation
also requires its required/optional and target availability choices.

## Assessment questionnaires

For an existing questionnaire as Assessment content on a new SPL, follow
[Assessment questionnaire content](references/assessment-questionnaires.md).
The task-owned adapter resolves exact active name/code/version through Core GET,
qualifies current loader fields, and includes the content child in the parent
Data Loader upload. Keep normal Core approval and independent readback checks.
For “show all available questionnaires,” use the same reference's read-only
listing step before requesting an exact name/code. Display Name, Code, Version
and Scored, require complete pagination, and retain the user's explicit version
selection for fresh resolution before preparation.

## Observation Checklist questionnaires

For an existing questionnaire with Observation Checklist format, follow
[Observation Checklist questionnaire content](references/observation-checklist-questionnaires.md).
Use its separate active subscriber discovery, exact selection, loader
qualification and readback route. Preserve the explicit format in chat/workbook
intake. Observer configuration and questionnaire authoring remain separate.
When a user supplies a title and asks to list available questionnaires, retain
the exact title and Observation Checklist format, run the declared read-only
checklist discovery, and display all returned Name, Code, Version and Scored
choices before asking for a selection. Do not ask the user to supply a code
before listing, choose a version automatically, or treat selection as load approval.
Keep tenant-specific titles and questionnaire inventories out of reusable skills.

## Evaluation on new Self-Paced Learning

For any supported self-paced content format with an enabled Evaluation, use
[Evaluation questionnaires](references/evaluation-questionnaires.md). Retain separate
questionnaire selections and collect required/optional and availability choices.
Qualify the learnerFeedback child, capture the parent, content, optional file attachment, and feedback rows in one Core load, and
verify persisted feedback before completion/indexing. Existing-item additions use [Add Evaluation to an existing item](references/existing-item-evaluation.md) and its dedicated retained Core session. Questionnaire authoring and feedback replacement/editing remain separate operations.

## Self-Paced Learning BO source maintenance

For an explicit APEX BO registration correction request, use
[the source-maintenance route](references/registration-maintenance.md). This
assisted route captures a complete rollback export and exact candidate, obtains
immediate source-save approval and verifies the saved source; it does not publish
to Fusion or submit learning-item changes.
