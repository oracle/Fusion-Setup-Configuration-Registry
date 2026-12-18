---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.activate-subledger-journal-entry-rule-set-assignments"
name: "Activate Subledger Journal Entry Rule Set Assignments Setup Task Guidance"
description: "Provides task-specific setup guidance for Activate Subledger Journal Entry Rule Set Assignments under the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_ACTIVATE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET_ASSIGNMENTS"
task_name: "Activate Subledger Journal Entry Rule Set Assignments"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "ESS"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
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
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/activate-subledger-journal-entry-rule-set-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/activate-subledger-journal-entry-rule-set-assignments/current/"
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
  - "Reads target accounting setup and Scheduler evidence through the selected core services."
  - "Delegates approved activation to the ESS Job Submitter. Activation can update saved validation and compile states in the scoped assignments."
required_privileges:
  - "Target accounting setup read access and ESS request visibility for the selected scope."
  - "Target privilege to submit the activation job when a new submission is requested."
---

# Activate Subledger Journal Entry Rule Set Assignments Setup Task Guidance

## Purpose

Prepares and validates activation of saved subledger journal entry rule set assignments and reconciles the results of the `XLAABACR` scheduled process.

## Setup Task Skill Contract

- task_code: `XLA_ACTIVATE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET_ASSIGNMENTS`
- task_name: `Activate Subledger Journal Entry Rule Set Assignments`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `ESS`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to assess activation readiness, prepare a scoped activation, or resume and verify a known activation request under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Activate Subledger Journal Entry Rule Set Assignments`
- Task code: `XLA_ACTIVATE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET_ASSIGNMENTS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Execution route: `ESS`

## Activation Workflow

Before acquiring a token for dispatch, the caller must match the approved envelope's `fusion_environment_context` to the effective properties it will pass to the ESS submitter. Call [check_approved_profile](scripts/activation_preflight.py) with that context, those properties and the managed authentication service's `fusion_auth.token_cache_key` function. Stop on a mismatch. Use the checked properties for the ESS call and repeat the check whenever tracking or retry reloads them.

For a new submission, bind the approval to the previewed target and the canonical SHA-256 digest of the exact ESS payload. If the intended target or payload changes before dispatch, preview the revised request and obtain approval for it. If a tracking call encounters a profile mismatch, restore the original approved context and resume using the accepted request ID.

1. Load the [rule registry](ora-resource/ora_rule_registry.json) and its task resources. Use the [input contract](ora-resource/ora_input_validation.md) and [defaults](ora-resource/ora_defaulting_rules.md) to bind the target, accounting method, application and method type.
2. Apply the [dependency rules](ora-resource/ora_dependency_readiness.md), [reference lookups](ora-resource/ora_reference_lookups.md) and [design checks](ora-resource/ora_design_enforcement.md). Route business-reference GETs through `core.fusion-api.rest-api-client` within the selected workflow.
3. For a new request, require the verified target Scheduler contract and the resolved method, application and status selection. No global active-request history check is required. If any required contract is unresolved, return the readiness blocker. Once validation passes and the enclosing workflow selects the ESS route, preview the exact environment, operation, affected scope and payload. Obtain explicit approval for the exact payload and validate the approved submission envelope.
4. Acquire a token through the managed OAuth service for the checked properties and keep it in memory. Record approval consumption at dispatch and call the ESS submitter's `submit_job_request` function once with those properties and the approved payload. Extract the accepted ID using `extract_request_id` and persist it with the target, job and scope before polling. Use the single-attempt function because the submitter CLI can retry a POST on authentication failure even in submit-only mode. Follow the [error and recovery rules](ora-resource/ora_error_handling.md) for a rejected or uncertain submission.
5. For a newly accepted or resumed request, reconcile the original target, job and scope, then invoke the ESS submitter in tracking mode with `--request-id` and no submission payload. Keep any authentication retry within this tracking call and use the same request ID. Before reporting the job outcome, apply the [verify_activation_outcome rule](ora-resource/ora_reference_lookups.md#live-lookups) to the matched Scheduler status fields in the submitter's `execution_result.status_payload`. Report success only when that rule verifies explicit Scheduler success.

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

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
