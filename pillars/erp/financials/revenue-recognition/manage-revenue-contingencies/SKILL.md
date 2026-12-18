---
skill_id: "erp.financials.revenue-recognition.manage-revenue-contingencies"
name: "Manage Revenue Contingencies Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Revenue Contingencies under the Revenue Recognition functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Recognition"
functional_area_code: "ORA_FIN_REV_REC"
task_code: "AR_MANAGE_REVENUE_CONTINGENCIES"
task_name: "Manage Revenue Contingencies"
parent_skill_id: "erp.financials.revenue-recognition"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-contingencies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-contingencies/current/"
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

# Manage Revenue Contingencies Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Revenue Contingencies` under `Revenue Recognition`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_REVENUE_CONTINGENCIES`
- task_name: `Manage Revenue Contingencies`
- parent_skill_id: `erp.financials.revenue-recognition`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Recognition`
- functional_area_code: `ORA_FIN_REV_REC`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Revenue Contingencies` under `Revenue Recognition`.

## Define the contingency

Record the target reference data set, contingency name, reason for deferral, and event that will release the deferred revenue. Establish whether the request creates a definition or changes an existing one. A request to assign a contingency automatically to lines belongs to [Manage Revenue Contingency Assignment Rules](../manage-revenue-contingency-assignment-rules/SKILL.md).

Choose a removal event consistent with the business agreement. For example, Delivery uses proof of delivery, Explicit Acceptance uses customer acceptance, and Extended Payment Terms uses receipt application. For time-based conditions, identify the applicable expiration date or period. Verify the available event choices against the target setup. [Oracle Financials 26D, Revenue Contingency Removal Events](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/revenue-contingency-removal-events.html)

## Compare the proposed definition with the baseline

1. Request current data and a blank template for the exact task through the task-level export workflow. Record their scope and preserve both artifacts. Check that the task and set match the change request.
2. The FSM seed registers `AR_REVENUE_CONTINGENCY` with row path `/DeferralReasonVO/DeferralReasonVORow` in `AR_DEFERRAL_REASON.xml`. Use the actual task template to determine CSV filenames and columns.
3. Compare definitions by the registered alternate-key components `SetCode` and `ContingencyName`. Multiple rows sharing a name across sets require set-specific selection. On update, require exactly one current match. For a proposed create that already exists, report the matching definition and request disposition.
4. The seed marks the two key attributes as ineligible for update and marks `FsmOrganizationId` internal. Treat a proposed rename or set change as a separate identity decision. Preserve omitted attributes in the change plan and resolve their import behavior before constructing a package. Field defaults, requiredness and accepted values must come from the matching target template and qualified importer.
5. Record the before and proposed values for each requested change. After an authorized submission, compare a same-scope re-export on the composite key. Inspect adjacent same-name definitions in other sets for unintended changes. Verify recognition behavior separately through the selected transaction-validation workflow.

The seed provides registration evidence. The deployed export, importer behavior and post-import state are separate checkpoints. Keep `readyForSubmission` false while any applicable checkpoint for preparation or submission is unresolved. Use the offline package workflow below for supported operations.

## Setup Task Metadata

- Task name: `Manage Revenue Contingencies`
- Task code: `AR_MANAGE_REVENUE_CONTINGENCIES`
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
- Functional area / Setup Object: `Revenue Recognition`
- Setup task name: `Manage Revenue Contingencies`
- Setup task code: `AR_MANAGE_REVENUE_CONTINGENCIES`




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

Use the parent functional-area skill `erp.financials.revenue-recognition` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Offline package review

Use the task-local [FSM adapter](scripts/fsm_task_adapter.py) with its [customer contract](e2e-adapter.json) to inspect the exact-task template and current export. Run its help to select normalization, validation, deterministic package construction and post-export reconciliation as applicable. Read each capability's status before use. Build from the reviewed design and preserve unrelated rows and package metadata. Use the Run Book and Data Loader approval gates for any submission.

## Source-Backed Task Behavior

- Match the definition by SetCode and ContingencyName. Preserve same-name definitions in other sets and immutable audit fields.
- Resolve the removal event and any expiration basis in the target. Verify the effect on revenue using a qualifying transaction after an authorized setup change.
- Validate the 80-character name, 240-character description, and 4000-character notes limits. Reserve the ORA_ prefix for seeded definitions.

The importer resolves SetCode through SetIdSetCodeKey before applying the alternate key to AR_DEFERRAL_REASON.xml. The service definition joins a reference-only set entity. DeferralReasonEO enforces a unique contingency name within a set. It specifies maximum lengths of 80 for ContingencyName, 240 for Description and 4000 for Notes. Its reserved ORA_ prefix restriction applies to nonseed creation. The entity default for PolicyAttached is NONE. Confirm the import behavior for an omitted field before using that default.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_REVENUE_CONTINGENCY::ContingencyName, AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes, AR_REVENUE_CONTINGENCY::PolicyAttached, AR_REVENUE_CONTINGENCY::RevrecEventCode, AR_REVENUE_CONTINGENCY::SetCode -->
<!-- fscr-update-fields: AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes -->
