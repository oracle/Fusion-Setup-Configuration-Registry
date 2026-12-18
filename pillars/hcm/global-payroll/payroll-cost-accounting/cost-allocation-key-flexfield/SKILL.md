---
skill_id: "hcm.global-payroll.payroll-cost-accounting.cost-allocation-key-flexfield"
name: "Cost Allocation Key Flexfield Setup Task Guidance"
description: "Delegates Cost Allocation Key Flexfield requests to the common KFF skill with Payroll Cost Accounting context and COST/801 defaults."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Cost Accounting"
functional_area_code: "ORA_PAYROLL_COSTING"
task_code: "PAY_MANAGE_KEY_FLEXFIELD_FOR_COST_ALLOCATION"
task_name: "Cost Allocation Key Flexfield"
parent_skill_id: "hcm.global-payroll.payroll-cost-accounting"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "fusion_environment_context"
  - "kff_task_context"
  - "flexfield_deployment_context"
  - "setup_data_artifacts"
  - "execution_options"
outputs:
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.key-flexfields"
uses_core:
  - "core.fusion-api.apps-common.key-flexfields"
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
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "other"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-cost-accounting/cost-allocation-key-flexfield/current/"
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
    - "11.13.26.10.0 or later"
side_effects: []
required_privileges: []
---

# Cost Allocation Key Flexfield

## Purpose

Use this skill to export or import Cost Allocation Key Flexfield setup data,
deploy its configured metadata, or check deployment status for the
`Cost Allocation Key Flexfield` task under Global Payroll's Payroll Cost
Accounting functional area.

1. Capture the target Fusion environment, requested operation, and any setup
   data artifacts or deployment options needed for that operation.
2. Fill omitted task and deployment context with the costing defaults below,
   including application ID `801` and flexfield code `COST`, and delegate to
   the common Key Flexfields skill for validation and route selection.
3. Follow the selected workflow's approval gates for import or deployment;
   deploy after an import only when that import completes successfully.
4. Return the provider's execution result, diagnostics, and audit summary,
   including deployment job and status details when available. Persist
   sanitized results and run records when an implementation project is in scope.

Delegate to [Apps Common Key Flexfields](../../../../../core/fusion-api/apps-common/key-flexfields/SKILL.md).
This wrapper supplies Payroll Cost Accounting context and defaults; the common
skill owns the workflow, validation, export, import, deployment, approvals,
verification, and error handling.

## Costing Defaults

| Context | Default |
|---|---|
| `kff_task_context.task_code` | `PAY_MANAGE_KEY_FLEXFIELD_FOR_COST_ALLOCATION` |
| `kff_task_context.task_name` | `Cost Allocation Key Flexfield` |
| `kff_task_context.offering` | `Global Payroll` |
| `kff_task_context.functional_area` | `Payroll Cost Accounting` |
| `kff_task_context.functional_area_code` | `ORA_PAYROLL_COSTING` |
| `flexfield_deployment_context.application_id` | `801` |
| `flexfield_deployment_context.flexfield_code` | `COST` |

These defaults come from the existing Cost Allocation task identity and KFF
context. Fill omitted context only; pass explicit values to the common provider
for validation. Leave `force_deployment` and all configuration properties to the
common skill's defaults and the supplied request. Resolve the task sequence
through the common workflow rather than assigning a default sequence.

## Delegation

Pass `fusion_environment_context`, the defaulted `kff_task_context`,
`flexfield_deployment_context`, the supplied setup artifacts, and
`execution_options` to `core.fusion-api.apps-common.key-flexfields`.
Follow that skill's supported routes and return its `execution_result`,
`diagnostics`, and `audit_summary`. Catalog flags and `dataloader_import_mode`
are task metadata; the common provider selects the applicable execution route.

## Project Bookkeeping

For an implementation project, use the declared project services to persist
sanitized provider results as JSON under this wrapper's artifact location,
register those artifacts, and record the skill run and token usage. Leave
functional-area sequencing to the parent Payroll Cost Accounting skill.
