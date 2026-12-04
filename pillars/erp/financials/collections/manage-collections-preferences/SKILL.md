---
skill_id: "erp.financials.collections.manage-collections-preferences"
name: "Manage Collections Preferences Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Preferences under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_COLLECTIONS_PREFERENCES"
task_name: "Manage Collections Preferences"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "IEX / Collections"
version: "0.1.2"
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
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-preferences/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-preferences/current/"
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
  - "Writes fresh task artifacts under the explicitly selected project when the offline adapter is invoked."
  - "Reads the exact token actor through public Core before workflow-selected business requests."
  - "Delegates authorized FSM exports, validation, import and status to existing Shared/Core workflows and native approvals."
required_privileges:
  - "The workflow-selected Fusion actor must be permitted to read Self Details and perform the selected FSM operation; verify effective target privileges."
---

# Manage Collections Preferences Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Preferences` under `Collections`.

## Setup Task Skill Contract

- task_code: `IEX_MANAGE_COLLECTIONS_PREFERENCES`
- task_name: `Manage Collections Preferences`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Preferences` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Preferences`
- Task code: `IEX_MANAGE_COLLECTIONS_PREFERENCES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export` through the task-owned guarded export entry point below.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` through the task-owned guarded loader entry point below.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Collections Preferences`
- Setup task code: `IEX_MANAGE_COLLECTIONS_PREFERENCES`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task-specific contract

Configure the Collections business level and operational defaults through the
active Run Book and Data Loader FSM route. This task owns Preferences rules;
Methods values share the carrier and must be preserved.

Read the task resources in this order: [input validation](ora-resource/ora_input_validation.md),
[dependencies](ora-resource/ora_dependency_readiness.md),
[reference resolution](ora-resource/ora_reference_lookups.md),
[defaults](ora-resource/ora_defaulting_rules.md),
[design enforcement](ora-resource/ora_design_enforcement.md), and
[outcomes and recovery](ora-resource/ora_error_handling.md).
Consume the compiled registry through the selected core planner, never by
bypassing its readiness blockers.

Source evidence describes product create/update mechanisms separately from each
field and question's mutability, type, scope and reference contract. Require
exact QuestionnaireCode and SetCode identity, source-backed question ownership
and one typed value. Resolve aging references through their portable composite
keys. Keep audit fields service-owned and preserve omitted preferences and
unrelated Methods/set records. Do not infer policy defaults from examples or
exported observations.

Evaluate question ownership and reference evidence only for requested changes.
Unknown questions stop before candidate generation. Missing choice, aging,
template or currency evidence blocks the affected row; it does not block an
unrelated qualified scalar change. Qualify current core/host/tester readiness
and every requested reference before execution. No live pass, supported CSV deletion,
null clearing, retirement, transaction rollback or maximum volume is claimed.

Before mutation, show the complete normalized design for business confirmation,
then follow the active core's one-candidate preview and execution approval.
After a terminal successful result, verify every changed preference with a fresh
exact-task read-back and the corresponding business behavior. Restore the
captured baseline only through a fresh supported separately approved action.
Task resources perform no direct writes and do not replace any core skill.

## Delivered operation scope

This delivery supports updates to existing Preferences and restoration through a separately approved reverse update. Require an existing exact QuestionnaireCode/SetCode target in the fresh current export. Reject create and every mixed request containing create before candidate generation. Source evidence for Oracle create mechanisms remains product analysis; create is outside this contribution. Deletion, null clearing and retirement remain unqualified.

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: IEX_APP_PREFERENCE::BucketName, IEX_APP_PREFERENCE::BucketSetCode, IEX_APP_PREFERENCE::QuestionnaireDateValue, IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue -->

## Required consumer safeguards

After the implementation router selects the project and existing Run Book route,
use [guarded execution](references/guarded-execution.md) for every Preferences
offline output, Shared task export and Core FSM validation/preflight/import/status
invocation. Supply the selected project explicitly. The active workflow supplies
the selected acting account; verify the exact in-memory token through the public
Core self-details read before business requests and recheck replacement tokens.
Bind the resolved actor and exact task to the native fingerprinted preflight;
preserve the existing Task Hook and Core approval protocol. Missing actor evidence
stops the operation. No extra user approval, cache inspection or token retention
is introduced. This task guard does not change global Core cache behavior.

Output paths stay within the selected project's artifacts/exports in new private
directories pinned by filesystem identity. Reject linked paths, traversal,
input/output aliases and existing outputs before authentication or dispatch.
The raw offline runtime remains usable in isolated developer tests; routed work
must use scripts/guarded_fsm_adapter.py. Do not bypass these guards with the
underlying Shared exporter or native loader CLI. Core/shared/router files and
their native validation, transport, authentication and approval remain unchanged.
