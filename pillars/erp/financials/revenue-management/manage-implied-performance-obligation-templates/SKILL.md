---
skill_id: "erp.financials.revenue-management.manage-implied-performance-obligation-templates"
name: "Manage Implied Performance Obligation Templates Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Implied Performance Obligation Templates under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_IMPLIED_PERFORMANCE_OBLIGATION_TEMPLATES"
task_name: "Manage Implied Performance Obligation Templates"
parent_skill_id: "erp.financials.revenue-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-implied-performance-obligation-templates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-implied-performance-obligation-templates/current/"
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

# Manage Implied Performance Obligation Templates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Implied Performance Obligation Templates` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_IMPLIED_PERFORMANCE_OBLIGATION_TEMPLATES`
- task_name: `Manage Implied Performance Obligation Templates`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Implied Performance Obligation Templates` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Implied Performance Obligation Templates`
- Task code: `ORA_VRM_MANAGE_IMPLIED_PERFORMANCE_OBLIGATION_TEMPLATES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Implied Performance Obligation Templates`
- Setup task code: `ORA_VRM_MANAGE_IMPLIED_PERFORMANCE_OBLIGATION_TEMPLATES`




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

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For project runs, pass the selected project directory to every task adapter command with `--project-root`. Use that directory for the run inputs and outputs. The bundled adapter contract is read from the skill package. Validate each source ZIP with the manifest command using the environment and HTTPS base URL from the enrolled profile. For an aliased host, supply the registered source pod code with `--source-environment`. Obtain this value from trusted environment configuration independently of the ZIP. Stop if the source pod or the selected profile cannot be established.

## Source-Backed Task Behavior

- Release evidence: the 26.10 branch carries this workflow. Retained live update and reversal evidence applies to the tested pod and its exported release. The incomplete 27B FPH publication candidate cannot establish a 26.10 production contract. Require release-matched evidence before claiming that qualification. Creation and deletion through FSM have no qualified live lifecycle here.
- Identify the template by Name. For a new header collect Name, Satisfaction Method, Enabled and Currency. Resolve choice values for the target environment. The create form also captures promised details and Included Conditions. Header creation is qualified for offline preparation. For release 26.10, exercise header creation with a synthetic baseline and a local candidate ZIP. Stop after offline validation for any design containing a create. Live qualification covers existing-header updates and their reversal.
- Resolve an item detail by organization and item number, or a memo line by set and name. The importer matches the detail under its parent by item type and resolved ID. Preserve sibling details. Use the parent template key to identify translation rows, since their display names can be localized.
- Keep Included Conditions separate from promised details. When a request requires a trigger condition or an independently written detail, explain the missing package capability and stop before building a partial candidate.
- Prepare header Description updates against a fresh exact-task baseline using the translation check below. Route rename, delete, omission, end-date and unqualified field changes for review before execution.
- Preserve the current-data metadata, use the same-task template for CSV layout, and hand the validated package to the governed Run Book and Data Loader flow. A successful submission requires terminal status and a fresh export to establish the persisted outcome.

## Changing a template description

Fusion can copy a header Description to its US translation during a header-only import. Before confirming the design, locate the template by its exact header Name. In the translation CSV, join on `ORA_VRM_IMPLIED_PERFORMANCE_OBLIGATION_TEMPLATE.Name` and identify the language using `Language`. A localized translation Name may differ from its parent.

The observed import propagated the header to US. Before using that behavior in another execution context, establish which language the import updates. If it is unknown or differs, stop at design review. Require exactly one translation for the parent with `Language=US`, `SourceLang=US`, and a Description equal to the headerâ€™s current Description. Show its current and proposed values alongside the header change. Ask whether the implementor intends both values to change. If the request requires every translation to stay as exported, stop before building the ZIP. Also stop if the target's language, source language, or current Description does not support the proposed effect. Keep every other translated field, language, detail and unrelated template within the preservation check.

Record an agreed effect in the individual update operation under `sourceTranslationEffect` with `language`, `beforeDescription` and `afterDescription`. Submit the header row only. The expected persisted changes are the header Description and the agreed source translation Description. After import, obtain a fresh exact-task current-data export and check the header and translation independently. A successful import job alone does not establish either value.

If an earlier design required all translations to stay unchanged, keep its reconciliation result and record any observed difference. Use the baseline and post-import export to identify the exact values that recovery must restore. Continue through the governed recovery route only when it accepts that outcome and the recovery design. For a qualified reverse update, verify the restored descriptions and all preserved setup against the original export.
