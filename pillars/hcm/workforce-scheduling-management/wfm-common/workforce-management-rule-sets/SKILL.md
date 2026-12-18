---
skill_id: "hcm.workforce-scheduling-management.wfm-common.workforce-management-rule-sets"
name: "Workforce Management Rule Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Workforce Management Rule Sets under the WFM Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Scheduling Management"
functional_area: "WFM Common"
functional_area_code: "ORA_WFM_COMMON"
task_code: "ORA_HWM_MANAGE_WFM_RULE_SETS"
task_name: "Workforce Management Rule Sets"
parent_skill_id: "hcm.workforce-scheduling-management.wfm-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObjects:
  - "workforceRuleSets"
  - "workforceRulesV2"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce scheduling management pillar team"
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
depends_on:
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-scheduling-management/wfm-common/workforce-management-rule-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-scheduling-management/wfm-common/workforce-management-rule-sets/current/"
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
side_effects: []
required_privileges: []
---

# Workforce Management Rule Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Workforce Management Rule Sets` under `WFM Common`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_WFM_RULE_SETS`
- task_name: `Workforce Management Rule Sets`
- parent_skill_id: `hcm.workforce-scheduling-management.wfm-common`
- pillar: `HCM`
- offering: `Workforce Scheduling Management`
- functional_area: `WFM Common`
- functional_area_code: `ORA_WFM_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObjects: `workforceRuleSets`, `workforceRulesV2`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Workforce Management Rule Sets` under `WFM Common`.

## Setup Task Metadata

- Task name: `Workforce Management Rule Sets`
- Task code: `ORA_HWM_MANAGE_WFM_RULE_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Objects: `workforceRuleSets, workforceRulesV2`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using workforceRuleSets, workforceRulesV2 as the Business Objects.

Use this task metadata when invoking those skills:

- Offering: `Workforce Scheduling Management`
- Functional area / Setup Object: `WFM Common`
- Setup task name: `Workforce Management Rule Sets`
- Setup task code: `ORA_HWM_MANAGE_WFM_RULE_SETS`


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business objects.

1. Confirm that `workforceRuleSets`, `workforceRulesV2` are the exact registered Data Loader business objects.
2. Generate the default editable XLSX samples through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "workforceRuleSets" \
     "workforceRulesV2" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep each business object's generated workbook set together:
   - editable sample workbook
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbooks as the starting point for the later Data Loader preparation and approval workflow.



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

For an explicit request to clear or remove a supported field value, follow [field-clearing validation](ora-resource/ora_input_validation.md#field-validation). Preserve explicit null through the existing provider handoff, show business-field removals in Complete Summary, and verify saved clears on a requested status check. Omitted update fields remain unchanged; protected fields and Conditions retain their existing restrictions.

When a user requests Conditions, provide the professional message in [Conditions UI Guidance](ora-resource/ora_error_handling.md#conditions-ui-guidance), directing them to configure Conditions in the Oracle Fusion application UI. Do not author Conditions through this workflow or claim that they have been configured.

Scheduling rule Violation Type is fixed at creation: Validation and Manager Edit use Warning; Self-Scheduling and Worker Shift Requests use Error. Do not offer overrides or updates. Follow [Fixed Scheduling Violation Types](ora-resource/ora_defaulting_rules.md#fixed-scheduling-violation-types) for creation, duplication, copying, updates, and saved-value verification.

For a requested Data Loader status check, follow [Post-Status Rule Set Summary](ora-resource/ora_error_handling.md#post-status-rule-set-summary). Preserve the provider report, verify saved header and rule settings before showing success, and retrieve applicable failure details and log links without requiring a separate request for logs. Do not add automatic polling or retry mutations.

For creation, duplication, or copying of Rule Sets or rules, ignore `RuleProcessingOrder` even when the source GET response contains a value. Follow the [creation input exclusions](ora-resource/ora_input_validation.md#field-validation); do not copy or compare processing order or request it from the user.

For every Rules V2 Data Loader root, explicitly author Content-Type=application/json, REST-Framework-Version=9, and upsert-mode=true. Validate these fields in the final immutable archive using ora-resource/ora_input_validation.md; the loader's upload/initiation headers do not substitute for downstream rule-request headers.

Encode Rules V2 Boolean usage fields as lowercase true or false in Data Loader text/workbook cells; never infer Y/N from a one-character String metadata declaration. Direct REST JSON uses native Booleans. Rule Set IsDraftFlag retains its separate Y/N contract.

For every rule template, apply and verify all applicable defaults using [Default Completeness for Every Rule](ora-resource/ora_defaulting_rules.md). Check the final source before approval and verify saved rule inputs on a requested status check; distinguish prepared defaults from values confirmed in Fusion.

Use the parent functional-area skill `hcm.workforce-scheduling-management.wfm-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
