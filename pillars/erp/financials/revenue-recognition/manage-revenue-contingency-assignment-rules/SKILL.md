---
skill_id: "erp.financials.revenue-recognition.manage-revenue-contingency-assignment-rules"
name: "Manage Revenue Contingency Assignment Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Revenue Contingency Assignment Rules under the Revenue Recognition functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Recognition"
functional_area_code: "ORA_FIN_REV_REC"
task_code: "AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES"
task_name: "Manage Revenue Contingency Assignment Rules"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-contingency-assignment-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-contingency-assignment-rules/current/"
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

# Manage Revenue Contingency Assignment Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Revenue Contingency Assignment Rules` under `Revenue Recognition`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES`
- task_name: `Manage Revenue Contingency Assignment Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Revenue Contingency Assignment Rules` under `Revenue Recognition`.

## Define the intended assignment

Identify the target result contingency, the transaction lines in scope, and one or more criteria that distinguish those lines. Verify the selected contingency through [Manage Revenue Contingencies](../manage-revenue-contingencies/SKILL.md). Record both a matching line and a near-miss with the expected result for each. Review existing assignments triggered by a revenue policy violation or deferred scheduling rule before adding an explicit rule. [Oracle Financials 26D, When do I create revenue contingency assignment rules?](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/when-do-i-create-revenue-contingency-assignment-rules.html)

## Review the complete rule hierarchy

The FSM registration uses `ATK_QB_CONTEXTS_ALL_B.xml` and a shared `RevContingencyAssignService`. All eight setup objects use the prefix `ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_`. Use the following hierarchy when comparing a matching export and template.

| Object suffix | Parent | Registered alternate-key fields |
| --- | --- | --- |
| `RULE` | Root context | `ApplicationId`, `ContextName` |
| `ATTRIBUTE` | Rule context | `AttributeName`, `FsmApplicationId`, `FsmContextName` |
| `CONTEXT_RESULT` | Rule context | `FsmApplicationId`, `FsmContextName`, `ResultName` |
| `ENTITY_REFERENCE` | Rule context | `AliasName`, `fsmContextName` |
| `ENTITY_ATTRIBUTE_REFERENCE` | Entity reference | `AttributeReferenceName`, `fsmAliasName` |
| `QUERY_GROUP` | Rule context | `FsmApplicationId`, `FsmContextName`, `QueryGroupName` |
| `QUERY` | Query group | `FsmQueryGroupName`, `QueryName` |
| `QUERY_DEFAULT_RESULT` | Query group | `fsmQueryGroupName` |

Use the registered field casing for each object. Internal or inherited identity components describe how exported rows relate to one another. Confirm target CSV headers, row bindings and the source of internal values from the actual package.

## Plan and verify the change

1. Obtain same-task current and template packages for the target scope. Match the intended context, query group and rule to their enclosing rows. A duplicated name under multiple groups requires disambiguation.
2. Compare requested criteria, referenced values and contingency against the scoped baseline. Identify any overlapping criteria and document the expected assignments. Verify how the deployed matcher combines matching rules before drawing conclusions about precedence.
3. Document a per-object change list, including how existing sibling queries, default results and unrelated reference rows are preserved. Stop before submission when ownership, identity, null handling, or the effect of omitted children is unresolved. Maintain `readyForSubmission: false` until the target importer and applicable reference validations support the proposed operation.
4. After an authorized submission, compare the full affected context hierarchy with its baseline. Test a qualifying line and a near-miss and record which contingencies each receives. Treat an accepted import and a correct line-level assignment as separate outcomes.

## Setup Task Metadata

- Task name: `Manage Revenue Contingency Assignment Rules`
- Task code: `AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES`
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
- Setup task name: `Manage Revenue Contingency Assignment Rules`
- Setup task code: `AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES`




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

- Match a query within its application, context and group. Preserve the remaining seven setup objects and sibling queries during a query update.
- Resolve a default result against its context result by ResultName. Verify rule outcomes for both qualifying and near-miss transaction lines.
- Validate query names against letters, digits and underscores. Require an approved criteria design before changing its expression. Preserve unrelated criteria and outcomes.

The AR service exports the AR application’s AR_REVENUE_DEFERRAL_REASONS context including seed data. It delegates imports to Query Builder. The delegated importer resolves alternate keys for eight views and resolves a default result by matching ResultName against the context results. Check the parent context, query group and result before proposing a new criterion. Preserve the existing SelectStatement verbatim unless a supported criteria authoring flow produced the reviewed change.

QueryName accepts letters, digits and underscores, up to 240 characters. QueryDesc and QueryUserName accept up to 240 characters. EnabledFlag has entity default Y. For a new query obtain its display name, enabled state, and the expression from the approved criteria authoring flow. QueryEO requires QueryUserName, EnabledFlag and SelectStatement. Preserve the resulting SelectStatement (maximum 4000 characters). Confirm the target's rule behavior before submission.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY_GROUP.QueryGroupName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ApplicationId, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ContextName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SelectStatement, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SequenceNum -->
<!-- fscr-update-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName -->
