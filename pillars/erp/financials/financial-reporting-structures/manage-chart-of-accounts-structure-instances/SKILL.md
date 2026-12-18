---
skill_id: "erp.financials.financial-reporting-structures.manage-chart-of-accounts-structure-instances"
name: "Manage Chart of Accounts Structure Instances Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Chart of Accounts Structure Instances under the Financial Reporting Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES"
task_name: "Manage Chart of Accounts Structure Instances"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.4.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "operation"
  - "desired_shorthand_flag"
  - "expected_current_shorthand_flag"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "flag_update_preparation_audit"
  - "flag_update_saved_verification"
  - "flag_update_deployment_verification"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.apps-common.key-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-structure-instances/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-structure-instances/current/"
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
  - "Prepares local FSM packages; live changes require core.data-loader validation, preview and contextual approval."
  - "Requires saved-flag/business-preservation verification before each approved flexfield-wide KFF deployment; after deployment, verifies deployment status only."
required_privileges:
  - "Fusion access to the selected FSM task and privileges to deploy its resolved parent KFF through the owning core workflow"
---

# Manage Chart of Accounts Structure Instances Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Chart of Accounts Structure Instances` under `Financial Reporting Structures`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES`
- task_name: `Manage Chart of Accounts Structure Instances`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Chart of Accounts Structure Instances` under `Financial Reporting Structures`.

## Setup Task Metadata

- Task name: `Manage Chart of Accounts Structure Instances`
- Task code: `GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the shared skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Financial Reporting Structures`
- Setup task name: `Manage Chart of Accounts Structure Instances`
- Setup task code: `GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES`


## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `operation`
- `desired_shorthand_flag`
- `expected_current_shorthand_flag`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `flag_update_preparation_audit`
- `flag_update_saved_verification`
- `flag_update_deployment_verification`

## Implementation Notes

Use the parent functional-area skill `erp.financials.financial-reporting-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Explicit operations

- `CREATE` requires confirmed absence and follows the existing creation route. Preserve explicit string `ShorthandAliasEnabledFlag=Y` or `N`; default to `N` only when input is missing/null or a zero-length string. Reject whitespace-only input; do not trim or coerce it.
- `UPDATE_SHORTHAND_FLAG` requires one existing exact instance, an explicit desired flag, an expected-current flag and an approved fresh complete same-task export. Never create a missing target, apply creation defaults or change other business fields. Equal values produce a no-op without import.
- Follow the authored comparison/difference branch. Shared Data Loader is the only live import route; no direct SQL, guessed PATCH or browser fallback.

### Markdown-owned preparation and verification

The complete local preparation, difference-check, audit and saved-state verification procedures are authored in [Bulk Intake](ora-resource/ora_bulk_intake.md#exclusive-flag-update-procedure). Codex follows those Markdown steps using general-purpose local file, ZIP, CSV and comparison tools; no task-specific executable or test module is a runtime dependency. Temporary local code may implement the steps, but must not replace, weaken or become an undeclared source of the rules. Keep temporary validation code and project evidence outside the reusable skill folder.

Before preparation, bind exact identity through the declared lookup and obtain an approved fresh complete same-task export. Validate its metadata, ZIP/CSV shape, unique existing parent/target, current flag and expected-current value through the authored rules. A verified no-op creates no package and submits no load. A change preserves all target fields except the requested flag, retains all member files, metadata and ordered headers, and leaves unrelated CSVs header-only. Write the package and its audit to fresh project paths; local preparation is not import approval.

Start a fresh `core.data-loader` session, evaluate its captured sources against the retained baseline/audit and update branch, present its native preview and obtain later contextual approval. Do not reopen load sources to evaluate Task Hook rules. Keep all authentication, export, upload, initiation and status work in the declared shared/core services.

After the load, check data-set errors and FSM ProcessLog, then obtain a separately approved fresh export. Follow the Bulk Intake saved-state comparison: require the desired flag and unchanged business data across all exported CSVs, ignoring only CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy and LastUpdateLogin. Compare record multisets so row order is irrelevant and duplicate counts remain significant. Concurrent business-data drift blocks exclusive verification. Snapshot checks are not an atomic server-side compare-and-set.

### Deployment after each flag update

For every successful flag-changing UPDATE_SHORTHAND_FLAG, saved-state verification is followed by mandatory KFF deployment through `core.fusion-api.apps-common.key-flexfields`. Follow [Post-update KFF deployment](ora-resource/ora_rest_execution.md#post-update-kff-deployment). Use the exact parent application/KFF; GL#/101 deployment is flexfield-wide and can cover other configured instances. The documented default is `forceDeployment="false"`. Preserve the core exact-request approval and no-blind-retry gates, honoring explicit user auto-approval for the active scope.

Verify the saved desired flag and all exported business-field preservation before submitting deployment. Then require `DEPLOYED` before declaring the leg complete. After deployment, check deployment status only; no additional saved-flag/business-preservation verification export is required. Keep the prior saved and subsequent deployed evidence separate. For a Y-to-N-to-Y test, verify saved N before deployment N and complete that deployment before preparing Y. Verify saved Y and original-Y versus saved-Y preservation before deployment Y; its successful deployment completes the round trip. A no-op causes neither import nor deployment. Failed or incomplete imports never trigger deployment. The Task Hook graph stays validation-only; its READY_UPDATE terminal is not a live-update/deployment completion claim.

Use the [local acceptance scenarios](ora-resource/ora_bulk_intake.md#local-acceptance-scenarios) to validate the authored behavior without Fusion writes. Record local structural checks, saved-export replay and a newly approved live run as different evidence classes.

### Evidence and capability boundary

Oracle's [26D FSM CSV workflow](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html) documents importing modified exported setup data and retaining header-only members when records are excluded. Rechecked 16 December 2026; the corresponding 27A URL was unavailable. Previously completed sandbox creation and update evidence belongs to the implementation used for those runs. It does not establish live execution of this Markdown-only revision. Local replay may verify preparation/comparison procedures against saved evidence; a live-tested claim for this revision requires separately authorized execution and fresh saved-state verification. No new REST update contract is asserted.
