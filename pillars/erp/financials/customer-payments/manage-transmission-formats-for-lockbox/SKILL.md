---
skill_id: "erp.financials.customer-payments.manage-transmission-formats-for-lockbox"
name: "Manage Transmission Formats for Lockbox Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Transmission Formats for Lockbox under the Customer Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_TRANSMISSION_FORMATS_FOR_LOCKBOX"
task_name: "Manage Transmission Formats for Lockbox"
parent_skill_id: "erp.financials.customer-payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-transmission-formats-for-lockbox/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-transmission-formats-for-lockbox/current/"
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
    - "26.10 maintenance (setup planning and package assessment)"
side_effects: []
required_privileges: []
---

# Manage Transmission Formats for Lockbox Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transmission Formats for Lockbox` under `Customer Payments`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_TRANSMISSION_FORMATS_FOR_LOCKBOX`
- task_name: `Manage Transmission Formats for Lockbox`
- parent_skill_id: `erp.financials.customer-payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customer Payments`
- functional_area_code: `ORA_FIN_CUSTOMER_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to plan Lockbox transmission-format setup, review a bank's file layout, and inspect a same-task package through the routed FSCR workflow. This task configures how Receivables interprets a bank file. Importing the bank's receipts is a separate transaction.

## Source-Backed Task Behavior

- Confirm the exact task code, Financials offering, Customer Payments area and target environment. Bind an authorized current export and header template to that environment, task and release before comparing data. The 26.10 implementation has cross-release structural evidence from a 27A export only.
- Capture the requested format name, record identifiers and record types, field types and start/end positions from the bank's layout. For changes, capture the user's exact target and requested before/after differences. Descriptions and applicable formatting details belong to their own header, record or field.
- Treat each record as a child of its transmission format and each field as a child of that specific record. The CSVs carry the format name into both child types and the record identifier into fields. Preserve untouched parents, siblings and unrelated formats when reviewing a proposed design.
- The import service uses an alternate key at each level. The exact key-member declarations and merge behavior remain unverified. Export uniqueness alone cannot establish a portable update identity. An unresolved key blocks candidate construction for create, update, lifecycle, delete, bulk and mixed requests.
- Do not substitute sample codes, database nullability, UI defaults, or the previous row's values for missing business input. Five server-managed audit columns belong to each entity. The header and record have separate descriptive-flexfield registrations. Verify actual deployed context, segment and value-set mappings for any requested flexfield.
- Local planning has no Fusion privilege prerequisite. The documented setup privilege is **Set Up Receivables Transmission Format**. Before an external read or export, verify the acting principal's grants for the selected operation through the governing project workflow. No setup write, rollback or cleanup operation is qualified for this release. For a write request, return the missing evidence to the requester and stop before constructing or submitting an import.

## Business requests and clarifications

| Request | Response |
|---|---|
| “Review our bank's new fixed-width receipt layout.” | Ask for the format name and bank specification showing record identifiers, field types and positions. Compare the layout to the exact-task baseline and report mismatches by record. |
| “Move the receipt amount field to the new positions.” | Ask which format and record identifier contain the field and what the new start and end positions are. Describe the requested change and return the execution blocker. |
| “Use the same layout except for the trailer.” | Ask for the existing format, the trailer's record identifier and the exact differences. Keep every unspecified sibling in the assessment. |

## Setup Task Metadata

- Task name: `Manage Transmission Formats for Lockbox`
- Task code: `AR_MANAGE_TRANSMISSION_FORMATS_FOR_LOCKBOX`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The catalog supports FSM CSV. Apply the following routing subject to the task's execution boundary:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Stop before candidate creation or import. A future qualified write would require `core.data-loader`, operation-specific evidence, design confirmation, approval bound to the immutable candidate, a terminal import result and fresh-export reconciliation.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customer Payments`
- Setup task name: `Manage Transmission Formats for Lockbox`
- Setup task code: `AR_MANAGE_TRANSMISSION_FORMATS_FOR_LOCKBOX`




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

Use the parent functional-area skill `erp.financials.customer-payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
