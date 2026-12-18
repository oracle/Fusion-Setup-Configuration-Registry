---
skill_id: "erp.grants-management.grants-management-foundation.manage-grants-reference-types"
name: "Manage Grants Reference Types Setup Task Guidance"
description: "Maintains Grants Management reference type definitions through native FSM CSV, with exact Name reconciliation and approved Description and To Date updates."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_REFERENCES"
task_name: "Manage Grants Reference Types"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "desired_reference_type_values_with_field_presence"
  - "authorized_native_baseline"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "reference_type_validation_result"
  - "native_reference_type_change_plan"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-grants-reference-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-grants-reference-types/current/"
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
side_effects:
  - "Delegates authorized native exports to the task-level export workflow."
  - "Delegates approved definition creation and Description and To Date changes to the native FSM CSV workflow owned by Data Loader."
required_privileges:
  - "Applicable Grants Reference Types setup view or modify privileges and the Export Import Functional Setups User role."
---
# Manage Grants Reference Types Setup Task Guidance

## Purpose

Maintain reusable reference type definitions through native FSM CSV. Inspect definitions, create with an explicit Name and From Date, or update Description and To Date on an existing exact Name. A To Date change can set a date or explicitly clear it. Use the verified native headers and parent links for a changed parent or existing language row Description. Verify unrequested values and source links after import. Preserve the existing From Date.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Grants Reference Types` under `Grants Management Foundation`.

The task is `ORA_GMS_MANAGE_REFERENCES` in Grants Management Foundation (`ORA_GMS_GRANTS_BASE_FA`). Use its native task CSV route for export and configuration. The parent functional-area skill owns cross-task sequencing. The ERP Grants Management pillar team owns the guidance. Grants Management SMEs review the setup behavior.

### Translation handling

Use the [native translation contract](ora-resource/ora_reference_lookups.md#native-translation-handling). During Create, resolve the target language catalog only when verifying generated translations or when the qualified native mapping needs a source code. Use a header-only translation member where task and target evidence supports it. An explicit source row is a separately qualified create fallback. For Update, use the exact saved language row and verified native headers and parent links for an explicitly requested supported text change. Keep identifiers and source links fixed, preserve unrequested values, and verify the results against a fresh populated FSM export.

## Setup workflow

1. Reuse the invoking workflow's authoritative project, initialized project root, Fusion environment, task and authorized read scope. Resolve any conflict before acquisition. Collect the desired Name and field values with their original row references and field presence. Infer the ordinary request from the desired values and the completed baseline.
2. Use `shared.setup-export.task-level-export` for the current task template when its schema is needed and for the populated native baseline when reading or reconciling setup data. Use its project-bound destination checks before acquisition, persistence and resume. The template establishes the package schema. A complete authorized data export establishes saved state and can establish absence within its verified scope.
3. Apply the task rules to the baseline and requested values. Compare complete Names exactly. Retain the original Name and surface an unresolved case or whitespace variant before preparation. For a Description request, compare the requested text with the saved parent Description and validate preservation of unrequested translation rows before proceeding with a change. Report inspection and already matching requests with their verified setup results. An already matching request ends before submission.
4. Hand the validated change plan to the invoking native preparation workflow. Include the original inputs and row references, task and target, resulting parent fields, native translation plan, field presence, expected preservation and exact member mapping. Use verified metadata and complete parent rows. Include only the native rows required by the native translation plan. Recheck the owning workflow's destination evidence before preparation. Submit only within the authorized project context.
5. Delegate immutable archive preparation, Task Hook validation, preview, exact-artifact approval and submission to the native FSM ZIP workflow in `core.data-loader` for `ORA_GMS_MANAGE_REFERENCES`. Invoke the applicable Run Book workflow for the bound project and preserve its verified binding. The Data Loader Task Hook evaluates this task's applicable rules before approval. An artifact or target change returns through preflight and approval.
6. Verify any submitted FSM import through the Data Loader status and process-log workflow, followed by a fresh, complete native task export. Compare the exact Name and resulting dates against the approved plan. Verify the requested parent values and compare every unrequested language row against the baseline. On create, verify the saved translation rows against the qualified plan. On an uncertain result, reconcile the original request and saved state through the owning workflow before any retry.

For project-backed work, the export owner selects a destination beneath the bound project's `exports/` directory. Hand permitted evidence and run records to the owning project artifact and state workflows. Follow the manifest token-usage policy.

## Task rules

Read the applicable task source and registry through the Task Hook execution guide. The task resources are [input validation](ora-resource/ora_input_validation.md), [native reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [resulting values](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), [issues and handoff](ora-resource/ora_error_handling.md), and the [compiled rule registry](ora-resource/ora_rule_registry.json).

Return a `reference_type_validation_result` and any `native_reference_type_change_plan` with the task and target, original input and row references, reached rule outcomes, current and resulting values, native member mapping, preservation expectations, issues and next action. Use `OBSERVED` for inspection, `ALREADY_MATCHES` for a reconciled no-change request, `READY_FOR_DATA_LOADER` for a validated change plan and `ISSUES` for a stopped request. Report independently verified business completion after the import result and saved-state comparison are both available.
