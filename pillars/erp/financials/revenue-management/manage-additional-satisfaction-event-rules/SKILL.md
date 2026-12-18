---
skill_id: "erp.financials.revenue-management.manage-additional-satisfaction-event-rules"
name: "Manage Additional Satisfaction Event Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Additional Satisfaction Event Rules under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES"
task_name: "Manage Additional Satisfaction Event Rules"
parent_skill_id: "erp.financials.revenue-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: "ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-additional-satisfaction-event-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-additional-satisfaction-event-rules/current/"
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
required_privileges:
  - "VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV (native taskflow view)"
---

# Manage Additional Satisfaction Event Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Additional Satisfaction Event Rules` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES`
- task_name: `Manage Additional Satisfaction Event Rules`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Additional Satisfaction Event Rules` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Additional Satisfaction Event Rules`
- Task code: `ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Additional Satisfaction Event Rules`
- Setup task code: `ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES`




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

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Task-specific scope and evidence

Create and update additional satisfaction event rules and their task-owned condition queries through the active Run Book and core.data-loader FSM route. Match rules by ContingencyName and validate Priority uniqueness independently. Preserve the existing additional-event, fulfillment, query, and configured flexfield values unless a supported change was explicitly requested. An enabled-status change is distinct from end-dating or deletion; this task's FSM package exposes no StartDate or EndDate.

Pass the active project directory as `--workspace-root` on every adapter command. Relative artifact paths resolve inside this directory. Use the packaged descriptor or a contract inside the same project. Linked paths are rejected.


The exact package contains one root rule and eight query/context entities. Keep seeded context metadata as package dependencies, not separate customer setup tasks. System usage/identity fields are not business-editable inputs. The task-specific offline extension implements numeric source-ID mapping and a bounded Query Builder detailed-expression compiler from reviewed source. Controlled target import and persisted linkage verification remain separate qualification gates.

Read the six ora-resource files in validation, dependency, lookup, default, enforcement and error-handling order. Compile their registry and require a current planned rule graph before evaluation. Evaluate nodes in their declared order and follow success and failure edges; return exact task, Rule ID, result, missing facts, verified side effects and safe next action. The registry and offline adapter do not authorize a live mutation.

Current reference mappings establish event and basis package codes; automated live membership verification remains evidence_unresolved. DFF changes require configured segment/value-set evidence. Do not substitute an endpoint inferred from a field name, accept arbitrary SQL, silently relax a known validation, or retry an uncertain import.

## Workbook contract for 27A and 27B

Apply the same [workbook rules, workflows, search contracts and qualification limits](references/workbook-contract.md) in both releases. The nine FSM registrations, seven native projections, and UI entry privilege have different scopes. Verify actual grants for the selected route.

## Sources

- [Additional Satisfaction Event Rules, Oracle Financials26D](https://docs.oracle.com/en/cloud/saas/financials/26d/fafrm/additional-satisfaction-event-rules.html): business behavior and event/basis labels.
- [Revenue Recognition for Additional Satisfaction Events, Oracle Financials26D](https://docs.oracle.com/en/cloud/saas/financials/26d/fafrm/revenue-recognition-for-additional-satisfaction-events.html): recognition context; transactional fulfillment is a separate flow.
- Reviewed task AM/VO/EO, task UI save validation, QueryBuilder import/validation, and setup business-object seed mappings on FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 are linked by Source ID in references/source-evidence.json. The source register captures bounded claims; live qualification is separate.

## Source-Backed Task Behavior

- Match existing rules by ContingencyName; require positive integer Priority up to 999999 and independently enforce uniqueness.
- Require positive ExpirationDays when a fulfillment basis is selected. Preserve unspecified existing values.
- Protect system-managed identity and usage fields. Preserve in-use event, fulfillment and condition values until their change path is qualified.
- Normalize the documented event and basis codes; require current choice membership evidence before execution.
- Reject arbitrary SQL. Compile only one case-sensitive EQUALS predicate over a uniquely verified current STRING context attribute without a value set and a plain ASCII alphanumeric/underscore/hyphen literal of1-80 characters. Derive a unique negative numeric source ID and matching source QueryName; the task import replaces both identities. Static generation does not establish live create qualification.
- Route supported changes through the active Run Book and core.data-loader with candidate-bound approval; no direct writes, deletion or end-date operation is established.

### Verification and rollback evidence

For reconciliation supply the governed Data Loader success receipt via `--load-receipt` (status, environment, requestId, candidateSha256). Supply the campaign's post-load export receipt via `--verification-receipt` (taskCode, loadRequestId, exportRequestId, baselineSha256, candidateSha256, exportSha256). Record the linked request IDs from the successful load and its subsequent verification export, and the hashes from their approved or downloaded artifacts. Use the export ESS request ID in package metadata. These inputs must come from the execution records independently of the ZIP being checked. Missing or mismatched evidence blocks verification.

Rollback requires the exact approved ZIP (`--forward-candidate`) and the load and verification receipts above. The current export must belong to the post-load request in the receipt. The original and current rules must have the same unique persisted ContingencyId. These checks apply before producing either an inverse or NO_OP. Rollback compares the original, approved and current values of each requested field. An already restored request produces NO_OP. An intervening edit to a requested field requires review before any inverse package can be built.
