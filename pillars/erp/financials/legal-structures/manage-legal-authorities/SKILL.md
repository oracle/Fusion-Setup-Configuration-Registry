---
skill_id: "erp.financials.legal-structures.manage-legal-authorities"
name: "Manage Legal Authorities Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Legal Authorities under the Legal Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Legal Structures"
functional_area_code: "ORA_ASK_LEGAL_STRUCTURES"
task_code: "XLE_MANAGE_LEGAL_AUTHORITIES"
task_name: "Manage Legal Authorities"
parent_skill_id: "erp.financials.legal-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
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
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-legal-authorities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-legal-authorities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Supported inputs and verification contract"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Exact native export and read-only REST lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Task and conditional reference readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "CSV defaulting, derivation and omission preservation"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Intended-row-only package and business constraints"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Execution gates, readback and native failure recovery"
    location: "ora-resource/ora_error_handling.md"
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

# Manage Legal Authorities Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Legal Authorities` under `Legal Structures`.

## Task Resource Contract

Load [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), [error handling](ora-resource/ora_error_handling.md), and the [compiled task graph](ora-resource/ora_rule_registry.json) before preparation or verification. The graph validates task-local rules; the routed runbook owns native package processing and Data Loader import. Preparation terminals are not setup success: invoke the verification phase after import or before declaring a no-op.

During a Data Loader operation, follow its [task-rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md) against the immutable reviewed native sources and return ordered rule results through Task Hook's preview lifecycle. Task Hook owns Ora Resource validation; the shared setup-data validator owns only its separate generic artifact checks. Preserve helper-produced previews, approval objects, archive digests and taskValidationEnvelope outputs unchanged; follow the active Data Loader contract for persistence and cleanup. Never reconstruct or hand-edit approval evidence.

Supported scope is core authority create/update/verify, additive legislative categories, first-address creation and selected-address updates. Contact/communications, address time zone and unproven lifecycle operations are explicitly unsupported. Resource compilation and research import evidence do not replace new-skill runtime qualification. Reviewers: ERP Financials pillar SME, FSCR A-Team/core and QA.

## Setup Task Skill Contract

- task_code: `XLE_MANAGE_LEGAL_AUTHORITIES`
- task_name: `Manage Legal Authorities`
- parent_skill_id: `erp.financials.legal-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Legal Structures`
- functional_area_code: `ORA_ASK_LEGAL_STRUCTURES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Legal Authorities` under `Legal Structures`.

## Setup Task Metadata

- Task name: `Manage Legal Authorities`
- Task code: `XLE_MANAGE_LEGAL_AUTHORITIES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Legal Structures`
- Setup task name: `Manage Legal Authorities`
- Setup task code: `XLE_MANAGE_LEGAL_AUTHORITIES`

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

Use the parent functional-area skill `erp.financials.legal-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
