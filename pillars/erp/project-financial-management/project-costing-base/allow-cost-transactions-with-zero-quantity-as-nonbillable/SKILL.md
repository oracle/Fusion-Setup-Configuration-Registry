---
skill_id: "erp.project-financial-management.project-costing-base.allow-cost-transactions-with-zero-quantity-as-nonbillable"
name: "Allow Cost Transactions with Zero Quantity as Nonbillable Setup Task Guidance"
description: "Manages the fixed Site-level PJC_ZERO_QTY_NONBILL profile value through the Apps Common Profile Options capability."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK"
task_name: "Allow Cost Transactions with Zero Quantity as Nonbillable"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.1.2"
inputs:
  - "fusion_environment_context"
  - "desired_zero_quantity_nonbillable_setting"
  - "execution_options"
  - "project_context"
outputs:
  - "profile_option_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/allow-cost-transactions-with-zero-quantity-as-nonbillable/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/allow-cost-transactions-with-zero-quantity-as-nonbillable/current/"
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
  - "Reads the fixed PJC_ZERO_QTY_NONBILL profile definition, SITE capability, and configured SITE value."
  - "After exact approval, delegates one Site-level configured-value create or update to core.fusion-api.apps-common.profile-options."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV to create or update the Site profile value"
---

# Allow Cost Transactions with Zero Quantity as Nonbillable Setup Task Guidance

## Purpose

Manages whether eligible zero-quantity cost transactions with no supplied
billable status are derived as nonbillable. This task changes only the
configured Site-level value of `PJC_ZERO_QTY_NONBILL`; it does not modify
existing transactions, billable status supplied by a transaction, profile
definitions, or other profile levels.

## Setup Task Skill Contract

- task_code: `ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK`
- task_name: `Allow Cost Transactions with Zero Quantity as Nonbillable`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to view, enable, or disable the fixed Site-level setting for
`Allow Cost Transactions with Zero Quantity as Nonbillable`. Customer input is
a target environment and selected operation; a desired setting is required
only for `enable` or `disable`.

## Hybrid Profile-Option Contract

- Fixed profile option: `PJC_ZERO_QTY_NONBILL`
- Fixed configured-value scope: `SITE` / `SITE`
- `enable` maps to `Y`; `disable` maps to `N`.
- Delegate all Fusion profile-value access to
  `core.fusion-api.apps-common.profile-options`; do not build a task-local REST
  client, URL, or authentication route.
- Read the exact definition, complete level metadata, and Site value before a
  change preview. For a write, require Site to be enabled and updatable. An exact current/desired
  match is a no-op.
- A normal change updates the existing Site value. If the Site row is missing,
  it is a distinct repair operation: display that create effect and require a
  separate approval bound to it. Do not create a profile definition or enable
  a level.
- Before any changed operation, show target environment, profile code, Site
  scope, current state or explicit absence, proposed value, normalized
  operation, and exact effect. Re-read immediately before delegation and
  independently re-read after success. Never retry a mutation automatically.

Read task-local resources in this order before acting:

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_reference_lookups.md`
3. `ora-resource/ora_dependency_readiness.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Setup Task Metadata

- Task name: `Allow Cost Transactions with Zero Quantity as Nonbillable`
- Task code: `ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. Use the FSM CSV workflow only when a
user explicitly requests export, validation, or import. It is not the default
route for one Site-level enable or disable operation.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import an explicitly requested, validated, and approved FSM CSV package
   with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Allow Cost Transactions with Zero Quantity as Nonbillable`
- Setup task code: `ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK`




## Supported Operations

1. `view`: Read the fixed definition, Site capability, and configured Site
   value through Apps Common.
2. `enable` or `disable`: Map to `Y` or `N`, complete the task gates, and
   delegate one approved existing-ROW update or missing-ROW repair create.
3. `export`, `validate`, or `import`: Follow the explicit FSM CSV workflow
   above; do not use it to bypass direct-update controls.

## Preflight and Failure Handling

Preview and execution are separate phases. The task-rule graph validates inputs,
reads, dependencies and design to return preview-ready facts; it never executes a
mutation. Preparing this read-only preview requires no mutation approval. Missing
approval leaves execution pending, not preview blocked. Immediately before the
Apps Common Profile Options execution workflow, require explicit approval bound
to that exact preview and refresh the approved baseline. A changed target, value,
identity, capability or operation invalidates approval. View and exact no-op never
consume mutation approval. Delegate privilege handling to the selected provider;
a known authorization denial remains a blocker, and a successful GET does not
prove write authorization.

Begin through the implementation router and the selected project workflow.
Before any external read or write, verify the registered target environment,
exact task identity, selected Apps Common capability, phase-appropriate authorization and
the requested operation. For direct profile access, bind the request to
PJC_ZERO_QTY_NONBILL at SITE/SITE and read the exact definition and Site
capability. Reject other levels, definition changes, clears and deletes.

For `view`, report the exact observed state, absence or capability limitations;
do not request a desired value, write privilege or mutation approval. A failed,
partial, ambiguous or wrong-target read is unknown state, never verified absence.
For `enable` or `disable` only, require explicit intent normalized to Y/N and
an enabled/updatable Site capability. An exact current/desired match is a
verified no-op. Distinguish an existing-value change from a missing-Site repair
create; show and approve that create explicitly. An actual change requires a preview
bound to the selected environment, profile, level, resolved identity, method
and exact payload, with explicit approval immediately before delegation.
Explicit `export`, `validate` and `import` requests follow their FSM workflow
and its own inputs/privileges/approval gates, not the direct change requirements.
Refresh material baseline facts before dispatch; drift invalidates approval.
The owning capability retains authentication and transport. Never substitute
a guessed REST endpoint, browser action or migration import after a failure.

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout, process failed, artifact persistence and approval
blockers separately. A 401/403 does not establish which privilege is missing.
Only the selected Core service may perform its documented bounded recovery for
a read. Never automatically replay a create, update or delete, including after
authentication rejection, timeout or a lost response. Retain the original
operation and any returned identifiers; reconcile independently before a
separately approved correction. An accepted write followed by failed readback
or output persistence remains a possible side effect, not a safe retry.

For a profile change, complete only after the owning capability's independent
readback matches the exact approved scope/value and preserved state. For an
explicit FSM import, Data Loader owns the source capture, Task Hook findings,
single approval and submission; accepted initiation is in progress. Select its
status workflow only on a later results request, retaining the original process
identity, finite wait limits and available process logs. Never infer transaction
behavior from configuration readback or report a failed/partial import as
successful setup.

Persist a sanitized diagnostic through the declared project services with
status, stage, failure class, recommended action, task, environment, operation,
safe artifact references and available external identifiers. Preserve verified
partial successes with an errors array. Redact credentials, tokens, private
keys, authorization headers and protected response bodies; keep raw sensitive
responses outside reusable/tracked skill files. Artifact persistence failure
blocks a completion claim and never authorizes another mutation.

## Runtime Boundary

With `Y`, the rule applies only to eligible cost transactions whose quantity is
exactly zero and whose billable status is unset; it derives nonbillable. A
supplied billable status is preserved. With `N`, ordinary billability rules
continue and are not forced to billable. A successful profile update does not
prove any transaction outcome and does not recalculate historical costs.
