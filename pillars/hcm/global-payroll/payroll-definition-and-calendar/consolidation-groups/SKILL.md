---
skill_id: "hcm.global-payroll.payroll-definition-and-calendar.consolidation-groups"
name: "Consolidation Groups Setup Task Guidance"
description: "Prepare and validate Consolidation Group creates, updates and deletes through HDL, preserving supplied keys and supporting description changes, under Payroll Definition and Calendar."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Definition and Calendar"
functional_area_code: "ORA_PAYROLL_DEFINITION_AND_CALENDAR"
task_code: "PAY_MANAGE_CONSOLIDATION_SETS"
task_name: "Consolidation Groups"
parent_skill_id: "hcm.global-payroll.payroll-definition-and-calendar"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "PayrollConsolidationGroup"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "update_key_and_requested_changes_if_updating"
  - "delete_identity_and_target_support_if_deleting"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/consolidation-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/consolidation-groups/current/"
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

# Consolidation Groups Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Consolidation Groups` under `Payroll Definition and Calendar`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_CONSOLIDATION_SETS`
- task_name: `Consolidation Groups`
- parent_skill_id: `hcm.global-payroll.payroll-definition-and-calendar`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Definition and Calendar`
- functional_area_code: `ORA_PAYROLL_DEFINITION_AND_CALENDAR`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Consolidation Groups` under `Payroll Definition and Calendar`.

## Setup Task Metadata

- Task name: `Consolidation Groups`
- Task code: `PAY_MANAGE_CONSOLIDATION_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Definition and Calendar`
- Setup task name: `Consolidation Groups`
- Setup task code: `PAY_MANAGE_CONSOLIDATION_SETS`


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

For Create requests, apply the internal code intake default in `ora-resource/ora_defaulting_rules.md` before required-field validation or reference resolution. An omitted code does not require a user question or a user-facing notice. Continue through normal validation and the Data Loader approval workflow.

Use the parent functional-area skill `hcm.global-payroll.payroll-definition-and-calendar` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Update by supplied key

For an Update request, follow [update preparation](references/update-preparation.md).
Accept the supplied record key; obtain the live HDL template and key attributes
through `core.data-loader`, rather than requiring a manual View Business Objects
export. Resolve a supplied name within the exact LDG to one existing group and
its immutable Code/ID. Stop on missing, ambiguous, or conflicting identity.
Prepare `MERGE` from the confirmed key and requested changes, preserving existing
Code and LDG. Description maps to `Comments`, a filename referencing UTF-8 content
packaged under `ClobFiles`. Validation and submission use the normal retained
Data Loader session and its later approval; preparation does not authorize a load.

## Delete an existing group

For Delete, remove, or equivalent requests, follow
[delete preparation](references/delete-preparation.md). Resolve exactly one
existing group in the exact LDG; preserve its supplied supported key or resolve
name-based identity to a verified key. Acquire live component and key metadata
through `core.data-loader`; do not treat every Delete request as unsupported or
require a manual export before checking live evidence. Confirm target deletion
support before approval. Prepare identifying fields only with a `DELETE`
directive, never `MERGE`, and retain the normal Data Loader preview and approval.
Unknown/disabled delete support blocks submission with the specific missing
evidence; never substitute a UI or internal REST mutation.
