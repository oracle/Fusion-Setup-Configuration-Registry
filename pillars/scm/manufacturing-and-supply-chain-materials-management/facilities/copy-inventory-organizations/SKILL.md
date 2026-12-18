---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.facilities.copy-inventory-organizations"
name: "Copy Inventory Organizations Setup Task Guidance"
description: "Provides task-specific setup guidance for Copy Inventory Organizations under the Facilities functional area."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Facilities"
functional_area_code: "ORA_RCS_FACILITIES"
task_code: "ORA_RCS_COPY_INVENTORY_ORGANIZATIONS"
task_name: "Copy Inventory Organizations"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.facilities"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "copyInventoryOrganizations"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/facilities/copy-inventory-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/facilities/copy-inventory-organizations/current/"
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
  - "An approved Data Loader copy can create inventory organizations and copy selected setup data and user assignments."
required_privileges:
  - "Target-environment Data Loader access and authorization to copy inventory organizations and any selected dependent setup data."
---

# Copy Inventory Organizations Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Copy Inventory Organizations` under `Facilities`.

## Setup Task Skill Contract

- task_code: `ORA_RCS_COPY_INVENTORY_ORGANIZATIONS`
- task_name: `Copy Inventory Organizations`
- parent_skill_id: `scm.manufacturing-and-supply-chain-materials-management.facilities`
- pillar: `SCM`
- offering: `Manufacturing and Supply Chain Materials Management`
- functional_area: `Facilities`
- functional_area_code: `ORA_RCS_FACILITIES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `copyInventoryOrganizations`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Copy Inventory Organizations` under `Facilities`.

## Setup Task Metadata

- Task name: `Copy Inventory Organizations`
- Task code: `ORA_RCS_COPY_INVENTORY_ORGANIZATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `copyInventoryOrganizations`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Route a copy request through the [Data Loader copy workflow](#data-loader-copy-workflow). The catalog flags describe native setup-data capability. A copy uses the registered REST business object and its live template.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Facilities`
- Setup task name: `Copy Inventory Organizations`
- Setup task code: `ORA_RCS_COPY_INVENTORY_ORGANIZATIONS`


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `copyInventoryOrganizations` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "copyInventoryOrganizations" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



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

The SCM Facilities pillar lead or designated subject matter expert reviews changes to this task.

Use the parent functional-area skill `scm.manufacturing-and-supply-chain-materials-management.facilities` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Data Loader Copy Workflow

1. Resolve the exact catalog task and target project, including the active Run
   Book and target environment. Collect the source organization, one or more
   target names, codes and locations, and the optional setup to copy. Inventory
   organization parameters accompany the base copy.
2. Use the task sample workflow to obtain current loader metadata for
   `copyInventoryOrganizations`. Confirm that the target environment exposes
   the registered custom action and its `organizationCopies` child. The APEX
   registration is authoring evidence. Publication and loader behavior must be
   confirmed for the selected environment.
3. Capture the source through the [Data Loader skill](../../../../../core/data-loader/SKILL.md)
   using REST mode. Apply the
   [task rule registry](ora-resource/ora_rule_registry.json), including
   [input validation](ora-resource/ora_input_validation.md),
   [design enforcement](ora-resource/ora_design_enforcement.md), and
   [error handling](ora-resource/ora_error_handling.md). Use the live workbook
   schema for supported attributes, array representation, and parent-child
   linkage.
4. Submit through the same Data Loader session after its preview and approval.
   The registered action is a POST to
   `/fscmRestApi/resources/11.13.18.05/inventoryOrganizations/action/copyInventoryOrganizations`
   with media type `application/vnd.oracle.adf.action+json`. Data Loader owns
   the transport, dataset status and approval. A direct product REST call is
   outside the skill's execution route.
5. Use the returned copy job ID, when exposed, to verify Scheduled Processes
   completion and reconcile each target. Persist a sanitized summary of the
   dataset, job, and confirmed outcomes in the active project. Follow the
   task's error handling rules when completion, target identity, or partial
   results are uncertain.

## References

- [Oracle Fusion Cloud SCM 26D Copy Inventory Organizations](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faicf/copy-inventory-organizations.html) documents eligibility, dependent setup, and job verification.
- The public 26D action detail page could not be retrieved. The [26C action reference](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-inventoryorganizations-action-copyinventoryorganizations-post.html) documents the action path and general request shape. The exact target keys and option codes in this skill follow the 26D `InventoryOrganizationVOImpl.copyInventoryOrganizations` implementation and the registered APEX schema. Verify the live loader contract for the selected release.
