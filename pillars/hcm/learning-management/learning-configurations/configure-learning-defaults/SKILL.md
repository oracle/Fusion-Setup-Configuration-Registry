---
skill_id: hcm.learning-management.learning-configurations.configure-learning-defaults
name: Configure Learning Defaults
description: Review and update Learning catalog, learner, conversation, alert and self-service defaults.
layer: pillar
pillar: HCM
offering: Learning Management
functional_area: Learning Configurations
functional_area_code: ORA_LEARNING_CONFIGURATIONS
task_code: CUSTOM_CONFIGURE_LEARNING_DEFAULTS
task_name: Configure Learning Defaults
parent_skill_id: hcm.learning-management.learning-configurations
available_flag: Y
export_import_supported_flag: N
csv_export_import_supported_flag: N
dataloader_import_mode: REST
businessObject: learningConfigurations
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: orchestration
execution_mode: hybrid
owner_team: HCM learning management pillar team
version: 0.3.1
inputs:
  - project_context
  - target_environment
  - requested_changes
  - current_configuration
  - registered_update_metadata
  - reference_evidence
outputs:
  - configuration_delta
  - validation_result
  - load_receipt
  - post_action_verification
  - skill_run_record
  - token_usage_record
uses_core:
  - core.project-mgmt.project-state-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.artifact-version-manager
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
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-configurations/configure-learning-defaults/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-configurations/configure-learning-defaults/current/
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
    - "27.01 or newer"
side_effects:
  - Reads current configuration and reference metadata through core services.
  - Updates approved configuration fields through Data Loader; effective conversation changes can trigger server reconciliation. The skill does not submit duplicate ESS jobs.
required_privileges:
  - WLF_MANAGE_LEARNING_SETUP_PRIV; verify effective target grants and independent Data Loader access through the Learning-owned REST-backed access check.
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - core.data-loader
  - core.fusion-api.rest-api-client
---

# Configure Learning Defaults

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **27.01 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Use this task for an explicit review or update of its configuration settings.
Read [shared workflow](../references/workflow.md), then
[owned fields](references/fields.json), [configuration semantics](../references/configuration-semantics.md)
and the task rule resources below.
The field catalog is a sanitized Describe-derived contract, not a tenant snapshot.

## Purpose

Coordinate only the selected Learning configuration scope through the declared
owner workflow. Preserve existing values, request-specific readiness blockers,
current target evidence and Core's immutable approval contract.

## Preflight and failure handling

Preflight binds the active project, Run Book task, environment, principal,
selected operation and source to current metadata and privilege evidence before
any side effect. Validate exact field support, allowed values, unchanged inputs,
source paths and destination artifacts. Stop on missing or ambiguous evidence;
do not infer support from catalog presence or a previous successful request.

On failure, retain the stage, failure class, last status, accepted request IDs,
partial successes and next-check path. Never automatically retry a write or
start a replacement job after an uncertain outcome or timeout. Corrected inputs
require a fresh validation and approval preview through the owning workflow.

Redact credentials, tokens, private keys, signed URLs and sensitive person or
business payloads. Persist only sanitized diagnostics and artifact references in
the active project; never copy secrets or customer data into reusable content.

## Scope

| Settings | Availability / boundary |
|---|---|
| Manager/community course/SPL and path prior-completion rules | Retained Assignments scope; coupled field validation |
| Course, offering, path and community conversations | Retained scopes; unresolved legacy and standalone Event/SPL mappings are blocked |
| Notifications and organizer defaults | Retained; reminder switch mapping must be resolved; no message/template authoring |
| Actor/access/catalog controls, learner-management defaults and Browse | Pending target applicability; not confirmed Redwood controls |
| Configure Evaluation | Excluded from template generation and updates |
| Cover Art library and Legacy learning certificates | Retained concepts with missing execution mappings; no legacy-ID substitute |
| VILT, payments/refunds and compatibility controls | Editable API properties; validate current values and dependencies |

Learner self-enrollment and manager approval can coexist. Preserve their separate
settings. Catalog creation defaults do not retroactively edit existing items or assignments;
conversation-setting changes can initiate server reconciliation.
Legacy completion-certificate configuration requires a verified template reference and service mapping; do not infer Course/Path certificate switches. Calendar-body requests use [Calendar Templates](../references/calendar-templates.md), a separate business-object workflow. Certificate-template authoring, metric definitions and approval rules retain their owning skills.

## Execution

1. Resolve environment/project and requested settings. Accept prose, key/value
   tables, JSON or a spreadsheet; preserve provided choices and row provenance.
2. Read current configuration and current registered update metadata through the
   shared workflow. Resolve applicable lookup codes and foreign references.
3. Prepare only changed owned fields; use
   [sparse-delta validator](../scripts/prepare_configuration_patch.py) with task
   `defaults`. Its result is local validation, not submission authorization.
4. Evaluate the task-local rule plan against captured input and current evidence.
   Fix actionable mapping problems; do not ask for generic readiness waivers or
   additional workbook approval. Ask only about unresolved business ambiguity.
5. Use Core Data Loader's interactive update preview and its single approval.
   Submit the same captured artifact once; automatically poll the accepted request
   using the shared bounded monitoring/readback contract, without another status
   prompt or approval. No direct REST writes, create or delete; no additional ESS submission
   by the skill. Disclose any declared server-triggered processing.

## Rules

- [Input validation](ora-resource/ora_input_validation.md)
- [Reference evidence](ora-resource/ora_reference_lookups.md)
- [Design enforcement](ora-resource/ora_design_enforcement.md)
- [Execution and error handling](ora-resource/ora_error_handling.md)
- [Compiled task registry](ora-resource/ora_rule_registry.json)

## Sample and metadata

Use [Core Data Loader](../../../../../core/data-loader/SKILL.md) sample generation
for `learningConfigurations` with operation `update`, retaining its workbook,
attribute-details and key-fields files together. This is a read-only operation.
Sample values are not requested changes. Strip all unrequested data rows/values
from the prepared update while preserving required discriminator/key structure.
CSV export/import remains catalog-unsupported; the selected route is the
registered REST business object through Data Loader.

## Persistence and review

Use the parent project, token accounting and redaction contract. Record requested,
unchanged, applied, failed and unverified fields separately. Reviewers: HCM
Learning SME/Pillar Lead, core integration reviewer and QA. Run-as changes also
require security review. See acceptance scenarios (maintainer evidence excluded from distribution).

For combined submissions, follow [coordinated validation](../references/coordinated-validation.md). The local coordinated rule retains sibling evidence in the same loader approval.

Apply [availability and intake](../references/availability-and-intake.md) to every input route. Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Calendar Templates execution branch

The same task and ora-resource registry also own business object **Calendar
Templates** (`wlfCalendarEventTemplates`). Read [Calendar Templates](../references/calendar-templates.md)
and evaluate the calendar branch in every LCD node. The declared
`businessObject: learningConfigurations` is the singleton default; dispatch
calendar captured sections using their exact live registration. Do not apply
the singleton field catalog/delta validator to calendar bodies. No separate
calendar task is required. Profile changes remain delegated to Apps Common
Profile Options; body loads retain this task's Core Data Loader approval.
