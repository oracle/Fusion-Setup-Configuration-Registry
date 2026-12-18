---
skill_id: "hcm.global-payroll.payroll-process-rule-and-flow.payroll-flow-patterns"
name: "Payroll Flow Patterns Setup Task Guidance"
description: "Provides task-specific setup guidance for Payroll Flow Patterns under the Payroll Process Rule and Flow functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Process Rule and Flow"
functional_area_code: "ORA_PAYROLL_PROCESS_RULE_AND_FLOW"
task_code: "PAY_MANAGE_PAYROLL_FLOW_PATTERNS"
task_name: "Payroll Flow Patterns"
parent_skill_id: "hcm.global-payroll.payroll-process-rule-and-flow"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObjects:
  - "ProcessFlows"
  - "ProcessTasks"
  - "DeleteFlowTask"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.2.0"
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
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-process-rule-and-flow/payroll-flow-patterns/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-process-rule-and-flow/payroll-flow-patterns/current/"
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
    - "11.13.27.01.0 or later"
side_effects:
  - "Read-only release eligibility preflight; shared OAuth may refresh its local gitignored Fusion Common token cache."
required_privileges:
  - "Authenticated Fusion Common access to target-environment release information"
---

# Payroll Flow Patterns Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Payroll Flow Patterns` under `Payroll Process Rule and Flow`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_PAYROLL_FLOW_PATTERNS`
- task_name: `Payroll Flow Patterns`
- parent_skill_id: `hcm.global-payroll.payroll-process-rule-and-flow`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Process Rule and Flow`
- functional_area_code: `ORA_PAYROLL_PROCESS_RULE_AND_FLOW`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before any task-specific operation,
including pattern reads, metadata requests, sample generation, export,
validation, preparation, preview, or import, execute PFP.LOOKUP_RELEASE and
PFP.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract is
owned by ora-resource/ora_reference_lookups.md; the eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at PFP.RETURN_ISSUES; no waiver,
alternate route, or registry-readiness override can bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business objects.

1. Pass the Minimum Release Availability gate, then confirm that the selected `ProcessFlows`, `ProcessTasks`, or `DeleteFlowTask` business object is registered with Data Loader.
2. Generate the default editable XLSX samples through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "ProcessFlows" \
     "ProcessTasks" \
     "DeleteFlowTask" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep each business object's generated workbook set together:
   - editable sample workbook
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbooks as the starting point for the later Data Loader preparation and approval workflow. For `ProcessFlows`, retain the exact `processFlows` top-level discriminator and `processFlows.dat` filename. For `ProcessTasks` and `DeleteFlowTask`, obtain each selected object's discriminator, filename, keys, and supported operations from its own current registered metadata; do not infer them from `ProcessFlows` or from each other.

## Business Object Routing

- When the user asks to delete a task already added to a flow, select
  `DeleteFlowTask` through `core.data-loader`. Resolve the exact existing flow,
  its LDG context and the specific existing flow-task instance to remove.
  Use current `DeleteFlowTask` metadata for its keys, discriminator, supported
  operation and required fields; do not substitute a base-task definition for
  the existing flow-task instance or reuse the `ProcessTasks` addition contract.
  Prepare only the explicitly requested task deletions, preserving the flow and
  unrelated tasks. Keep the release gate and Data Loader validation, preview
  and approval controls. Stop on missing or ambiguous existing-task identity.
- This explicit deletion route extends the task's create/copy/update intake;
  route deletion to `DeleteFlowTask` instead of the addition-only planner or
  a `ProcessTasks` delete. Existing addition-only resource rules remain scoped
  to additions, and other applicable metadata and safety checks still apply.
- Use `ProcessTasks` to add or update a flow task on an existing flow. Resolve
  the exact existing flow and its LDG context first; for updates, also resolve
  the exact existing task using the keys supported by current `ProcessTasks`
  metadata. Prepare only the requested task operation with verified parent
  references; do not create or update the parent flow merely to attach a task.
- Continue using `ProcessFlows` for new-flow creation, including requested tasks
  and flow parameters, and for the other operations already covered by its
  contract. This addition does not introduce a `ProcessTasks` delete route.
- Treat the three configured objects as available routes; select only the
  object required by the requested operation. For a mixed request, separate artifacts by
  selected business object and preserve their dependencies through the normal
  Data Loader preview and approval workflow.
- Retrieve current metadata and generated samples for the selected object.
  Do not apply `ProcessFlows` temporary IDs, hierarchy, defaults, discriminator,
  or DAT filename to `ProcessTasks` or `DeleteFlowTask`. Omit unrequested operations and empty
  child objects. Keep the existing release, validation, and approval gates.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Payroll Flow Patterns` under `Payroll Process Rule and Flow`.

## Setup Task Metadata

- Task name: `Payroll Flow Patterns`
- Task code: `PAY_MANAGE_PAYROLL_FLOW_PATTERNS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

Pass the Minimum Release Availability gate before invoking any of the following skills.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`, selecting `ProcessFlows`, `ProcessTasks`, or `DeleteFlowTask` for each requested operation under Business Object Routing.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Process Rule and Flow`
- Setup task name: `Payroll Flow Patterns`
- Setup task code: `PAY_MANAGE_PAYROLL_FLOW_PATTERNS`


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

Use the parent functional-area skill `hcm.global-payroll.payroll-process-rule-and-flow` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
