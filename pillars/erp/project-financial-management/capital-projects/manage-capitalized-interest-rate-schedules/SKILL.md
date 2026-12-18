---
skill_id: "erp.project-financial-management.capital-projects.manage-capitalized-interest-rate-schedules"
name: "Manage Capitalized Interest Rate Schedules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Capitalized Interest Rate Schedules under the Capital Projects functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Capital Projects"
functional_area_code: "PJC_CAPITAL_PROJECTS"
task_code: "PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES"
task_name: "Manage Capitalized Interest Rate Schedules"
parent_skill_id: "erp.project-financial-management.capital-projects"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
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
  - "shared.common.manual-tasks"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/manage-capitalized-interest-rate-schedules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/manage-capitalized-interest-rate-schedules/current/"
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
  - "Records a task proposal or validation findings in the active implementation project."
required_privileges:
  - "Authorized access to any separately routed target setup-data evidence."
---

# Manage Capitalized Interest Rate Schedules Setup Task Guidance

## Purpose

Plan the setup of capitalized interest schedules and review effective-date and multiplier changes before any build.

## Setup Task Skill Contract

- task_code: `PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES`
- task_name: `Manage Capitalized Interest Rate Schedules`
- parent_skill_id: `erp.project-financial-management.capital-projects`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Capital Projects`
- functional_area_code: `PJC_CAPITAL_PROJECTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Capitalized Interest Rate Schedules` under `Capital Projects`.

## Setup Task Metadata

- Task name: `Manage Capitalized Interest Rate Schedules`
- Task code: `PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `catalog eligible; see workflow for execution scope`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The catalog identifies FSM as the native import family. This skill provides local proposal and validation guidance for schedule, versions and organization-by-rate multipliers. Use `shared.setup-export.task-level-export` only when the routed workflow explicitly selects and authorizes an exact target and task export. Use the owning setup-data and reference validators where the active workflow provides the corresponding read or evidence contract.

For a non-production create preview, use the native preparation checks below, then route the exact artifact through `core.data-loader` for Task Hook validation and its immutable preview. Hold this handoff if any prerequisite cannot be verified. Updates, direct REST writes, and other operations lack this create-preview contract. Submission requires the owning workflow's approval of the exact preview. For Build, provide human guidance through `shared.common.manual-tasks` after the saved schedule and affected versions are confirmed.

Verify the target's Project Financial Management organization hierarchy type before preparing an FSM create. Oracle documents FSM imports for capitalized interest rate schedules only when the target uses a department or organization hierarchy. For a verified `None` hierarchy type, hold the FSM preview and keep the request at the local proposal stage. Refer any change to the enterprise hierarchy type to its owning task. [Oracle Fusion Project Financial Management guidance](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/implementing-without-an-organization-hierarchy-points-to.html)

Use the current target template and ASM. A create preview can carry one absent schedule, one version and one multiplier linked by the native parent names. Require the selected hierarchy configuration and independently verified eligible organization and rate references. For a reused start and multiplier organization, a fresh current-task export of the exact existing tree/version/start/multiplier combination, together with active tree-version and organization reads, may supply positive evidence for that exact combination. This does not extend to a different organization, tree or version. Keep Build separate. Use a fresh task-level export to verify saved configuration after any later approved load.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Capital Projects`
- Setup task name: `Manage Capitalized Interest Rate Schedules`
- Setup task code: `PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES`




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

Use the parent functional-area skill `erp.project-financial-management.capital-projects` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Runtime Rule Execution

Begin in the active implementation workflow. Read `ora-resource/ora_rule_registry.json` and the task-local Markdown anchors for the selected task and operation. Verify exact task identity, reachable source anchors and registry readiness before evaluating the local proposal graph. Follow the declared transitions and prerequisites. Stop on stale anchors, unresolved prerequisites or unknown outcomes. The graph uses supplied target evidence and declares no external mutation action. Return the exact target, action, verified starting state, proposed values, preserved rows, unresolved checks and next step. Persist sanitized results through the active project workflow.

A first-use plan can start with an independently verified empty schedule set and an eligible named interest rate. Support an explicit hierarchy of None when that is the target's configured organization hierarchy type. Use the target's no-hierarchy version and All Organizations start value for the schedule and version, and resolve the multiplier organization independently. For a named hierarchy, verify the version and branch membership. In partial setup, plan only missing identities and show affected dates and retained children. Copy, deletion and clear remain held.

## Example

Plan schedule DEMO_CAPITAL for 2027-01-01 and version BASE with one multiplier of 5.25 for DEMO_ROOT and DEMO_INTEREST. Provide verified hierarchy, organization, rate and schedule evidence. Expect a proposal, with Build recorded separately.
