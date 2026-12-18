---
skill_id: "hcm.hcm-security.configure-public-workers-for-oracle-search.configure-public-worker-access"
name: "Configure Public Worker Access Setup Task Guidance"
description: "Provides task-specific setup guidance for Configure Public Worker Access under the Configure Public Workers for Oracle Search functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Security"
functional_area: "Configure Public Workers for Oracle Search"
functional_area_code: "ORA_CONFIGURE_PUBLIC_WORKERS_FOR_ORACLE_SEARCH"
task_code: "ORA_PER_CONFIGURE_PUBLIC_WORKER_ACCESS"
task_name: "Configure Public Worker Access"
parent_skill_id: "hcm.hcm-security.configure-public-workers-for-oracle-search"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm security pillar team"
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
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "hcm.hcm-security.hcm-security-common.manage-administrator-profile-values"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/configure-public-workers-for-oracle-search/configure-public-worker-access/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/configure-public-workers-for-oracle-search/configure-public-worker-access/current/"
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

# Configure Public Worker Access Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Public Worker Access` under `Configure Public Workers for Oracle Search`.

## Setup Task Skill Contract

- task_code: `ORA_PER_CONFIGURE_PUBLIC_WORKER_ACCESS`
- task_name: `Configure Public Worker Access`
- parent_skill_id: `hcm.hcm-security.configure-public-workers-for-oracle-search`
- pillar: `HCM`
- offering: `HCM Security`
- functional_area: `Configure Public Workers for Oracle Search`
- functional_area_code: `ORA_CONFIGURE_PUBLIC_WORKERS_FOR_ORACLE_SEARCH`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when the user requests creating or editing a Configure Public Worker Access configuration, or when planning, sequencing, exporting, importing, or validating setup data for `Configure Public Worker Access` under `Configure Public Workers for Oracle Search`.

## Common Applications Provider Dependencies

Use `core.fusion-api.apps-common.profile-options` through the existing Manage
Administrator Profile Values handoff for profile verification. System person
type resolution explicitly uses the read-only
`core.fusion-api.apps-common.lookups` provider through `resolve_system_person_type`
in [reference lookups](ora-resource/ora_reference_lookups.md).

The separately requested Application Lookup Foundation contract
(`core.fusion-api.apps-common.profile-options.lookup`, route `manage-lookups`)
is unresolved and is not declared as an executable dependency. Confirm its
provider ID, route exposure, and any task-specific identifiers before invocation;
do not infer that the system person type resolver resolves this separate gap.

## Profile-Option Dependency

For every create or edit request, invoke [Manage Administrator Profile Values](../../hcm-security-common/manage-administrator-profile-values/SKILL.md)
(`hcm.hcm-security.hcm-security-common.manage-administrator-profile-values`)
before continuing prerequisite checks or package preparation:

1. Resolve `ProfileOptionCode = ORA_PER_PUBLIC_WORKER_ACCESS_ENABLED`
   (pass `profileOptionCode` to the dependency).
2. Continue only when verification succeeds and the effective profile value is
   `Y` or `M`. A site value alone does not establish the effective value.
3. Require `Y` for Enterprise or `M` for Role Based. When the effective
   value matches the requested design, continue with its Enterprise or Role
   Based prerequisite and all remaining Configure Public Worker Access
   validations. Stop and report the prerequisite if the value does not match
   the requested design.
4. Stop and report the prerequisite when the effective value is `N`, missing,
   ambiguous, cannot be read, or is any value other than `Y` or `M`.
5. Do not automatically enable or update the profile option.
6. If the user requests changing the value, execute that change through Manage
   Administrator Profile Values under its approval and execution workflow.
   Reinvoke its verification to recheck the effective value before resuming;
   an update result alone does not satisfy this dependency.

Load [dependency readiness](ora-resource/ora_dependency_readiness.md) and the
applicable validation and design guidance before continuing.

## Setup Task Metadata

- Task name: `Configure Public Worker Access`
- Task code: `ORA_PER_CONFIGURE_PUBLIC_WORKER_ACCESS`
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

- Offering: `HCM Security`
- Functional area / Setup Object: `Configure Public Workers for Oracle Search`
- Setup task name: `Configure Public Worker Access`
- Setup task code: `ORA_PER_CONFIGURE_PUBLIC_WORKER_ACCESS`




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

Use the parent functional-area skill `hcm.hcm-security.configure-public-workers-for-oracle-search` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
