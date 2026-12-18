---
skill_id: hcm.learning-management.learning-assignment.learning-records
name: Learning Records Setup Task Guidance
description: Prepares historical completions, active enrollments, record maintenance and course renewals, and checks their HDL dependencies and saved outcomes.
layer: pillar
pillar: HCM
offering: Learning Management
functional_area: Learning Assignment
functional_area_code: ORA_LEARNING_ASSIGNMENT
task_code: CUSTOM_LEARNING_RECORDS
task_name: Learning Records
parent_skill_id: hcm.learning-management.learning-assignment
available_flag: Y
export_import_supported_flag: N
csv_export_import_supported_flag: N
dataloader_import_mode: HDL
businessObject: ''
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: import
execution_mode: hybrid
owner_team: HCM learning management pillar team
version: 0.4.1
inputs:
  - implementation_objective
  - project_context
  - setup_task_scope
  - setup_data_artifacts
  - requested_operation
  - captured_source_rows
  - current_target_metadata
  - independently_resolved_current_state
outputs:
  - setup_task_plan
  - setup_data_routing
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
  - operation_validation
  - capability_blockers
  - business_readback_result
  - ui_preparation_result
uses_core:
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
  - core.data-loader
  - core.fusion-api.rest-api-client
  - core.diagnostics.role-access-check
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
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/learning-records/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/learning-records/current/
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
  - Reads current metadata and operation-specific reference state through declared Core clients.
  - When the user explicitly selects UI preparation, navigates the Learning administrator UI and fills an unsent assignment form; stops before any save, submit, assignment creation or processing.
  - Routes approved supported loads to Core Data Loader; never uploads or submits from a task rule.
  - Persists only sanitized decisions, diagnostics, run references and token estimates; no rosters, payloads or replayable load approvals.
required_privileges:
  - Selected target metadata and reference-read privileges.
  - Operation-specific Learning management and Data Loader privileges before approved execution.
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - shared.implementation-planning.task-dependency-resolver
  - shared.validation.setup-data-validator
  - shared.validation.reference-data-validator
---

# Learning Records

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

## Manage learning records

For requests to record past learning, enroll a learner, correct a record, or
continue renewals after migration, start with the [Learning Records workflow](references/record-workflow.md).
Use the same planner for a single sentence, pasted rows, or an attached workbook.
Carry over facts already supplied in the conversation. Resolve people and items
through the selected read providers and ask only for remaining business decisions.
Present a versioned plan with row issues, target, completion route, dates, initiative
and consequences. Return the next actionable step even when some rows need input.

Run [record_workflow.py](scripts/record_workflow.py) with `plan` at intake and
`next` after independently reconciling each result. Use `lookups` to group the outstanding reads by business object. Compare an independent
[administrator XLSX or CSV result](scripts/record_bulk.py) for the group, then use the
[native workbook producer](scripts/record_native.py) for eligible rows. A configured
[BI report reader](scripts/record_evidence.py) is another supported evidence source.
The local planner can run while a target dependency
is unavailable. Apply the execution contract below before offering a live load.
Local preparation and synthetic checks do not establish target readiness. Qualify the selected object's current template and independently verify each saved result.

## Bounded read-only engagement qualification

For a Recommendations dependency that needs an existing learner/item engagement
observation, select [the bounded reader](references/bounded-engagement-reader.md)
through unchanged Core REST. This separate read-only operation qualifies visible
current records; it does not enter the HDL load graph, waive `LR-BASELINE`, or
authorize a load, processing job, enrollment, permission change or report export.
Return positive observations and unresolved absence/visibility claims separately.

## Explicit UI preparation

When the user requests an enrollment draft in a browser, select the separate
[UI preparation workflow](references/ui-engagement-preparation.md). This uses
the documented assignment-profile UI, stops before submission, and does not
stand in for native LearningRecord qualification or negative-engagement proof.
Do not select it as a fallback for a failed Core call or incomplete HDL load.

## Purpose and catalog identity

Follow the parent Learning Assignment scope and the task-specific contract below.
The catalog-backed task is `CUSTOM_LEARNING_RECORDS` under `ORA_LEARNING_ASSIGNMENT`;
Data Loader mode is `HDL` and the exact object is `LearningRecord`.
Availability Y does not prove readiness. FSM export/import and CSV support are N;
no FSM CSV route is selected. Preserve the generated manifest identity on regeneration.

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

1. Read Core's [task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md).
2. Read this task's generated identity and import mode, then ora-resource/ora_rule_registry.json and the selected Core task-rule execution plan. An incomplete plan blocks live execution; do not bypass it with a direct call or an implicit readiness override.
3. Read each reached source: ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md. Verify task scope, sources, target/principal, complete catalog match, source/ZIP shape, exact component mapping, privileges and approval requirements.
4. Use only Core-captured rows/native sources during preapproval. Evaluate [assignment_policy.py](../scripts/assignment_policy.py) business checks and the full Markdown rules together. The helper does not attest metadata, authorization, a source's trust, or execution readiness. Do not reread a pending source from disk or treat caller-supplied flags as proof.
5. Keep the full request. A blocked row/operation receives its named pending item and recovery action; do not silently discard it or convert it to another audience or loading method.

### Load workflow and approval

Resolve existing identities and prerequisites with the scoped batch lookup. Use a qualified administrator result, including the Redwood Learning Assignments Excel export when its columns and visibility cover the operation. BI is optional. Check duplicate source keys locally. Reconcile existing business matches in batches, then let HDL enforce its native load rules. A missing fact or native template holds the affected stage. Learning Assignment does not select readiness or task-rule waivers. After route, readiness, source selection and mapping preflight pass, use the persistent Core Data Loader session with the exact task code/name, project task context, sequence and source. At awaiting_task_rules, evaluate each selected rule and pass its actual outcome, the session scope and captured event to [review_capture](scripts/record_capture.py). Return the checked, ordered ruleResults to the same Core session. Only after Core accepts those results, request and show its immutable preview verbatim and obtain its one contextual approval; do not create another load approval flow. Source corrections require a new captured session. No Task Node writes to Fusion.

Use `record_capture.preview_session` when embedding the Core session. It retains the association between the reviewed source rows and their stages. After Core accepts the approved submission, call `accepted_batch(session)` and return Core's initiation report. Follow that request every 30 seconds under [Learning's automatic monitoring policy](../../learning-management-common/references/data-loader-monitoring.md). Honor a submit-only or stop instruction. Interpret each Core status response with `batch_status`. Once a row has a confirmed load result, compare its saved fields with a fresh administrator result covering the original job. Use one capture for multiple learners. Report the load, processing and saved result separately. Keep approval state and source bytes in the protected session. [Receipt and status adapter](scripts/record_receipts.py)

### Errors and recovery

Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failed, artifact persistence and approval blocker. Preserve unaffected successes with an errors array and nonzero failure result. Read errors before considering a retry. A cached-token read failure may use Core's one refresh; writes, imports, load initiation and processing are attempted once and are not automatically replayed. On uncertain acceptance, reconcile the original receipt/request instead of resubmitting. On polling timeout retain target, operation, TaskCode, request ID, last status, elapsed wait and the exact resume path. Persist sanitized workflow diagnostics only; omit learner values, credentials, tokens, private keys, payloads and authorization material.

### LearningRecord operations

Read [HDL lifecycle](../references/record-contract.md). Use Oracle LearningRecord (ADF_VO) metadata and the current native template, not learningAssignmentProfiles or a fabricated REST object. Blank generated businessObject metadata is not a missing REST registration for HDL. No FSM CSV export/import route is selected.

Use validate_record for create/update/withdraw/logical-delete business checks, preserving all supplied native sections and header order under Core validation. Logical withdrawal and deletion are MERGE status changes; native DELETE with LearningRecordPurgeFlag=Y permanently purges history and is outside this selected logical-deletion workflow. A future explicit purge request needs its own qualified scope and approval and must not be inferred from “delete”.

Before update/withdraw/delete, obtain the current LearningRecord identity and invariant values through an authoritative administrator export/reader. The learner/manager learnerLearningRecords API has a narrower visibility contract; an absent result is not proof of nonexistence or deletion. For a local operator export, follow [report qualification](references/coverage-qualification.md) and verify an existing Deleted control for logical deletion. Automated BI retrieval still needs a qualified provider. Do not fabricate the mapping from learner REST display fields to HDL keys.

Generate samples through Core Data Loader LearningRecord only after live exact-object resolution. On later approved loading, inspect Core status and errors and independently verify record status and retained identity; matching fields after a failed load cannot yield success. A logically Deleted record must be verifiable by its administrator audit/readback route rather than inferred from a learner transcript omission.

## Diagnostic redaction

Redact credentials, access tokens, private keys, signed URLs and sensitive person
or business payloads from diagnostics, previews and durable project records.
Record only sanitized stage, failure class, environment identity, artifact
references, external request IDs and recommended next action. Preserve partial
successes without copying learner data into repository artifacts.
