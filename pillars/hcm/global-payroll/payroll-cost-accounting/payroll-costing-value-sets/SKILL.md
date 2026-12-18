---
skill_id: "hcm.global-payroll.payroll-cost-accounting.payroll-costing-value-sets"
name: "Payroll Costing Value Sets Setup Task Guidance"
description: "Delegates Payroll Costing Value Set requests to the common Value Sets skill with Payroll Cost Accounting task and module context."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Cost Accounting"
functional_area_code: "ORA_PAYROLL_COSTING"
task_code: "ORA_PAY_PAYROLL_COSTING_VALUE_SETS"
task_name: "Payroll Costing Value Sets"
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
  - "value_set_request"
  - "setup_data_artifacts"
  - "execution_options"
outputs:
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.value-sets"
uses_core:
  - "core.fusion-api.apps-common.value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-cost-accounting/payroll-costing-value-sets/current/"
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

# Payroll Costing Value Sets

## Purpose

Use this skill to read payroll costing value sets and manage supported child
values for the `Payroll Costing Value Sets` setup task under Global Payroll's
Payroll Cost Accounting functional area.

1. Capture the target Fusion environment, requested operation, value-set
   identity, and any child-value identifiers or proposed changes.
2. Apply the costing defaults below to omitted caller context and pass the
   request to the common Value Sets skill for identity resolution, validation,
   and execution. Follow its approval gate before any supported write.
3. Return the provider's execution result, diagnostics, and audit summary;
   persist sanitized results and run records when an implementation project
   is in scope.

Delegate to [Apps Common Value Sets](../../../../../core/fusion-api/apps-common/value-sets/SKILL.md).
This wrapper supplies Payroll Cost Accounting context and defaults; the common
skill owns supported operations, identity resolution, validation, approvals,
verification, and error handling.

## Costing Defaults

| Caller context | Default |
|---|---|
| Task code | `ORA_PAY_PAYROLL_COSTING_VALUE_SETS` |
| Task name | `Payroll Costing Value Sets` |
| Offering | `Global Payroll` |
| Functional area | `Payroll Cost Accounting` |
| Functional area code | `ORA_PAYROLL_COSTING` |
| Costing module scope: `moduleType` | `LBA` |
| Costing module scope: `moduleKey` | `HcmPayCostTop` |

Fill omitted context only; pass explicit values to the common provider for
validation. Module scope is caller context, not an additional REST parameter or
payload field. There is no portable costing `ModuleId` default. Leave value-set
codes, resource identifiers, validation types, and configuration properties to
the supplied request and the common provider.

## Delegation

Pass `fusion_environment_context`, `value_set_request`, `execution_options`,
and the costing caller context to `core.fusion-api.apps-common.value-sets`.
Follow that skill's supported operations and return its `execution_result`,
`diagnostics`, and `audit_summary`. Unsupported requests remain unsupported;
this wrapper supplies no separate FSM, REST, or task-local execution path.
Catalog export/import flags and `dataloader_import_mode` remain task metadata
and do not extend the common provider's operation contract.

## Project Bookkeeping

For an implementation project, use the declared project services to persist
sanitized provider results as JSON under this wrapper's artifact location,
register those artifacts, and record the skill run and token usage. Leave
functional-area sequencing to the parent Payroll Cost Accounting skill.
