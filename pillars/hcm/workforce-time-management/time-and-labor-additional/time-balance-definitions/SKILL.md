---
skill_id: "hcm.workforce-time-management.time-and-labor-additional.time-balance-definitions"
name: "Time Balance Definitions Setup Task Guidance"
description: "Provides task-specific setup guidance for Time Balance Definitions under the Time and Labor Additional functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "Time and Labor Additional"
functional_area_code: "ORA_TIME_AND_LABOR_ADDITIONAL"
task_code: "ORA_HWM_MANAGE_TIME_BALANCE_DEFINITIONS"
task_name: "Time Balance Definitions"
parent_skill_id: "hcm.workforce-time-management.time-and-labor-additional"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "environment_version_details"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-additional/time-balance-definitions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-additional/time-balance-definitions/current/"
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

# Time Balance Definitions Setup Task Guidance

## Mandatory Restriction Gate

Before task processing, read [Mandatory Restrictions](ora-resource/ora_design_enforcement.md) and its Restriction Sources. Apply that pre-execution gate to every requested update, field clear and deletion, including direct invocation, prepared-artifact handoff and resumed work. Recheck before preparation and execution when intent, target or evidence changes. Keep the existing graph, release-first order, declared evidence reads and provider approval ownership; passing this gate grants no additional operation or route. Follow its blocked-request disclosure without silently omitting any requested change.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Time Balance Definitions` under `Time and Labor Additional`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_TIME_BALANCE_DEFINITIONS`
- task_name: `Time Balance Definitions`
- parent_skill_id: `hcm.workforce-time-management.time-and-labor-additional`
- pillar: `HCM`
- offering: `Time and Labor`
- functional_area: `Time and Labor Additional`
- functional_area_code: `ORA_TIME_AND_LABOR_ADDITIONAL`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Time Balance Definitions` under `Time and Labor Additional`.

Retrieve `environment_version_details` through `shared.baseline-assessment.topology-manager.environment-info` before any task validation, lookup, sample generation, approval, export, import, or configuration. Follow the task graph in `ora-resource/ora_rule_registry.json` and its owning source tables:

- Before **27B**, display the exact Unsupported release message from `ora-resource/ora_error_handling.md` Disclosure Rules and stop.
- At **27B or later**, the release gate passes, but configuration remains blocked until the supported execution route, business object, current metadata, privileges, payload contract, and approval workflow are authored and verified. Return the Execution route unavailable blocker; do not invoke the historical FSM route or invent a REST alternative.
- For missing, conflicting, or uncomparable current-release details, report that release eligibility could not be verified and stop. Do not display the unsupported-release message or infer support.

The phrase "current Release" in the user-facing message is display wording only. Keep the release-support threshold fixed at 27B; do not compare against a moving latest release. The application UI instruction is manual guidance for the user, not an FSCR execution route.

## Resource Read Order

1. This task's `SKILL.md`.
2. `ora-resource/ora_rule_registry.json` and its validated execution plan.
3. `ora-resource/ora_reference_lookups.md`.
4. `ora-resource/ora_error_handling.md`.

## Resource Execution Discipline

Confirm that the registry and plan match this task's exact code and name and
that every reached node agrees with its owning source table. Stop if required
resources, a valid plan, source anchors or declared outcomes are missing or
inconsistent; do not repair or infer an execution route at runtime.

Start at the registry's release-support node and use only the environment
lookup declared in the reference resources after its prerequisites pass.
Follow only the declared outcome transitions and stop at the selected terminal.
Before 27B, return the exact Unsupported release message. When release evidence
is unavailable, conflicting or uncomparable, return the release-unavailable
blocker. At 27B or later, return the Execution route unavailable blocker;
release eligibility does not authorize configuration, historical FSM execution,
direct REST calls, browser configuration or a substitute route.

Return the task identity, release-check outcome, terminal status, sanitized
evidence and safe next action. Do not claim configuration success or resume
dependent configuration while this task has no supported execution route.

## Setup Task Metadata

- Task name: `Time Balance Definitions`
- Task code: `ORA_HWM_MANAGE_TIME_BALANCE_DEFINITIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The effective catalog declares `ExportImportSupportedFlag` and `CSVExportImportSupportedFlag` as `Y`; the manifest is aligned with that source. These flags describe catalog capability and do not override the 27B release gate or establish a live execution contract.

1. Run the release-support lookup and follow its declared outcome before further task processing.
2. For a release before 27B or unverified release eligibility, disclose the appropriate message and stop.
3. For 27B or later, return the Execution route unavailable blocker. The retained `FSM` import-mode metadata and blank Business Object are historical routing metadata only; this authored workflow does not authorize export, validation, sample generation, approval, or import through that route.
4. Before configuration can be enabled, author and verify the supported 27B execution route and its prerequisites, then compile and validate the updated task graph. No configuration operation is currently declared by this task graph.

Use this task metadata when invoking those skills:

- Offering: `Time and Labor`
- Functional area / Setup Object: `Time and Labor Additional`
- Setup task name: `Time Balance Definitions`
- Setup task code: `ORA_HWM_MANAGE_TIME_BALANCE_DEFINITIONS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `environment_version_details`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-time-management.time-and-labor-additional` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
