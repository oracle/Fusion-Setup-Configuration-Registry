---
skill_id: "erp.financials.receivables.manage-receivables-distribution-sets"
name: "Manage Receivables Distribution Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Receivables Distribution Sets under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS"
task_name: "Manage Receivables Distribution Sets"
parent_skill_id: "erp.financials.receivables"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-distribution-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-distribution-sets/current/"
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

# Manage Receivables Distribution Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Receivables Distribution Sets` under `Receivables`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS`
- task_name: `Manage Receivables Distribution Sets`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Receivables Distribution Sets` under `Receivables`.

## Design the distribution set

Identify the Receivables business unit and distribution set name. A distribution set allocates a miscellaneous receipt among existing general ledger accounts. Positive receipts credit those accounts and negative receipts debit them. Confirm the intended accounting treatment before changing allocations. [Oracle Receivables distribution sets](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/what-are-distribution-sets.html)

Read the matching empty template and full current export from the selected environment and release. Match a header using `BuName` and `DistributionSetName`. Match a line inside that parent using its ledger, business unit and original `DistCcidSegments`. Preserve native segment order, blank positions and line breaks. Reconstructing the field from a display account string can select a different combination.

An existing set's header description can be changed within 240 characters. A line allocation design may describe changes to existing line descriptions or percentages. The initial executable adapter is restricted to existing header descriptions. It preserves every line as an independent reconciliation target and checks the affected set's existing allocations total 100 before building. Line changes require further qualification of parent/child inclusion, an existing enabled account in the ledger chart, and full post-import preservation. The service's account resolver can dynamically create combinations; the skill does not pass unverified account segments to an import.

The service supports creating and updating distribution sets and lines. A full create needs the exact BU, absent set name, verified status and complete allocation design. Header totals derive from the line percentages and must equal 100. Resolve any incomplete account or status evidence before candidate generation. A set or account rename, deletion, deactivation, cross-BU move and recreation have no qualified recovery path here.

## Offline package review

Require the existing header total and its allocation sum to equal 100. Keep the ledger as part of the account identity when comparing exported segment strings. A new description must contain text. A set whose original description is blank does not qualify for a reversible trial because FSM clearing semantics have not been established.

Use [the task adapter](scripts/fsm_task_adapter.py) with [the customer contract](e2e-adapter.json) for exact-task inspection, validated design normalization, deterministic build, rollback and post-export reconciliation. Only the template supplies CSV headers and archive structure. Preserve baseline XML metadata in the candidate. On an authorized import, route through the implementation Run Book and Data Loader. Obtain a fresh export and compare all untouched headers and allocations. Distinguish missing values, missing target rows, stale packages and application failures. An unverified restoration remains open.

## Setup Task Metadata

- Task name: `Manage Receivables Distribution Sets`
- Task code: `AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS`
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
- Functional area / Setup Object: `Receivables`
- Setup task name: `Manage Receivables Distribution Sets`
- Setup task code: `AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS`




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

Use the parent functional-area skill `erp.financials.receivables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.



## Source-Backed Task Behavior

- Match an existing set by business unit and set name. Clear service audit fields from the candidate and preserve all baseline business fields except the requested description.
- Calculate the existing allocation sum for each affected set. Require exactly 100 before preparing a header edit and preserve unrelated sets independently.
- Preserve every line, including native newline-delimited GL account segments. Verify a combination exists and is enabled in its ledger chart before proposing any future allocation change.
- Maintain separate evidence for the product’s create, allocation update and status capabilities. The current executable update supports only the header description.
<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_DISTRIBUTION_SET::Description -->
