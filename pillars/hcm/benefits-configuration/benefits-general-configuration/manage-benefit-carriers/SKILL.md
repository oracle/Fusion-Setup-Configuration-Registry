---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.manage-benefit-carriers"
name: "Manage Benefit Carriers Setup Task Guidance"
description: "Plans and validates Manage Benefit Carriers loads through core.data-loader using HDL object benefitPlanCarriers; blocks preparation when task contracts are incomplete."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_BENEFIT_CARRIER"
task_name: "Manage Benefit Carriers"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "benefitPlanCarriers"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM benefits configuration pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-benefit-carriers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-benefit-carriers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
oracle_supplied_guidance_files:
  - purpose: "Task input checks and Data Loader schema delegation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Seven optional field reference validations"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Defaulting policy"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Design enforcement"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "FSCR failure and recovery standards"
    location: "ora-resource/ora_error_handling.md"
side_effects: []
required_privileges: []
---

# Manage Benefit Carriers Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Benefit Carriers` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_BENEFIT_CARRIER`
- task_name: `Manage Benefit Carriers`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `benefitPlanCarriers`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Benefit Carriers` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Manage Benefit Carriers`
- Task code: `BEN_MANAGE_BENEFIT_CARRIER`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `benefitPlanCarriers`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Authoring status and sources

The developer selected `HDL` and exact business object `benefitPlanCarriers`.
The effective catalog establishes task identity and support flags. This skill's
workflow controls follow repository governance and `core.data-loader`; they
are FSCR standards, not verified Oracle carrier-field behavior.

The developer supplied optional validation contracts for LocationName,
ExtractCustomFormulaName, StatusMeaning, ProcessingTypeMeaning, FrequencyMeaning,
ExtractTypeMeaning and TransferTypeMeaning. Use their exact resources and finder
parameters in the lookup file only when each field is provided. A 403 on these
lookups records non-error unverified_forbidden evidence and does not fail
validation or trigger an authentication retry. Preserve the supplied input.

Generic required fields, keys, child sections, types, lengths, enums, date formats
and supported operations are validated by core.data-loader against current
selected-environment metadata. Do not require a separately authored carrier schema.
The seven reference fields retain their task-specific optional override.

Never ask the user for TransferUserName, TransferHostName or TransferType during
intake, validation or missing-input handling. For every Create row, always apply
TransferUserName=DEFAULT, TransferHostName=DEFAULT and TransferType=SFTP before
input validation, replacing supplied values without prompting. For other
operations, preserve supplied values without applying these Create defaults.
TransferTypeMeaning remains a separate optional lookup field.

For Update or Delete, verify record existence through the task's declared
benefitPlanCarriers resolver before optional LOV checks. Match supplied Name
exactly against Name, or supplied carrier ID exactly against CarrierId. Accept
CarrierdId as an input alias for CarrierId; reject conflicting alias values.
When both name and ID are supplied, require the same record to match both.
Missing selectors, no match, ambiguous matches or failed verification block
mutation. The seven optional LOV fields' non-error 403 rule does not waive this
existence check. Create skips the check. Keep the shared Data Loader route.

The task rules delegate loading to core.data-loader. Registry readiness means
the authored task contract is complete; it does not prove metadata availability,
privileges or a successful load. No live metadata or Oracle documentation was
consulted during generation.

## Standards and read order

Read the relevant owning file before evaluating a task rule:

1. [Input validation](ora-resource/ora_input_validation.md): request and field contracts.
2. [Reference lookups](ora-resource/ora_reference_lookups.md): authority and resolver mechanics.
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md): prerequisite evidence.
4. [Defaulting](ora-resource/ora_defaulting_rules.md): safe omissions and unresolved defaults.
5. [Design enforcement](ora-resource/ora_design_enforcement.md): preview blockers.
6. [Error handling](ora-resource/ora_error_handling.md): failures, retries, timeouts, and disclosure.

The [compiled registry](ora-resource/ora_rule_registry.json) owns no independent
rules; regenerate it from these Markdown sources. Follow
[Task Rule Registry Execution](../../../../../core/data-loader/references/task-rule-registry-execution.md)
through the selected Data Loader workflow. Require `resolve-task-rules`
to accept the exact task with readiness `ready` before evaluation.
Do not select a readiness override on the user's behalf.

## HDL handoff and execution boundary

Route future sample, metadata, validation, and load requests to
[core.data-loader](../../../../../core/data-loader/SKILL.md) with the exact
registered business object `benefitPlanCarriers`. Keep `dataloader_import_mode`
as `HDL`; the supplied spelling is not proof of registration, a REST endpoint,
a DAT discriminator, a filename, or a section schema. Stop on missing or
ambiguous registration instead of substituting `Organization` or REST mode.
Metadata retrieval may regenerate attributes through core's advertised finder;
do not call it as an exploratory read or automatically retry it.

Before preparation, the owning workflow must confirm target
environment, privileges, current per-section metadata, operation, inputs,
dependencies, default decisions, and design gates before preview. Determine
effectiveOf availability and supported operations per included section; serialize
embedded dates as YYYY-MM-DD only under a documented operation mapping. Omit
effectiveOf where unavailable; stop if the mapping is unknown. Do not copy rules
from Regulations, Benefit Reporting Groups, or organization-classification tasks.

Any future load uses core's persistent session, generated task context, active
project Run Book binding, source validation, Task Hook evaluation, exact preview,
and its authoritative approval gate. The registry's final gate only returns
control to that workflow; it neither submits a load nor grants approval. Keep
loader sources, hashes, previews, approval state, DAT, and ZIP in session memory
as required by core. Send REST-Framework-Version: 9 through core request helpers.
Do not create a separate pillar loader, REST mutation, or authentication path.

## Outputs and persistence

Return a machine-readable task result with task_code, task_name, status, stage,
failure_class, completed_checks, blocking_items, recommended_action,
verified_side_effects, and safe artifact_refs. Preserve per-row errors for bulk
requests; never report a job accepted for processing as completed.

Future implementation runs use the manifest's project services, artifact registry,
run records, state updates, and token log. Persist only sanitized decisions and
diagnostic summaries. Never persist loader session material or customer payloads
in these outputs. This developer generation changes reusable skill files only;
it creates no implementation project and performs no Fusion operation.

## Review and verification

Pillar Lead/Benefits SME and FSCR A-Team/core review are required before release;
QA must review completed field and operation contracts. Exercise the
[synthetic scenarios](tests/golden-scenarios.md) after each contract change.
