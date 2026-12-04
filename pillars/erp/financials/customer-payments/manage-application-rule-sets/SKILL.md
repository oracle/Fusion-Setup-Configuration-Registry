---
skill_id: "erp.financials.customer-payments.manage-application-rule-sets"
name: "Manage Application Rule Sets Setup Task Guidance"
description: "Creates Receivables application rule sets from business inputs through the Customer Payments Run Book and Data Loader FSM import."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_APPLICATION_RULE_SETS"
task_name: "Manage Application Rule Sets"
parent_skill_id: "erp.financials.customer-payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-application-rule-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-application-rule-sets/current/"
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
  - "Reads setup identities and delegates FSM exports, project evidence and approved setup creation to the owning workflows."
required_privileges:
  - "Task maintenance privileges and Export Import Functional Setups User for FSM export/import"
  - "BOSS collection read access for the primary lookup and Data Loader access for the approved import"
---

# Manage Application Rule Sets

## Purpose

Create one or more named sets that allocate receipts and on-account credit memos across the components of a transaction. A transaction type can select the set. Receivables system options supply the fallback. Consumer assignments and receipt processing have their own setup tasks. [Oracle allocation rules](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/rules-of-the-application-rule-set.html)

## Intake and project binding

1. Enter through the implementation router. Reuse the selected project, its target and approved Run Book. If selection is unclear, inspect persisted project states, including Git-ignored projects, then ask once about any remaining ambiguity. Apply the owning project's readiness workflow when a new Run Book is needed.
2. Bind the Task Context to this nested Customer Payments skill and the exact task code in the manifest. Oracle's Financials setup hierarchy lists the live task under Receivables. Use the actual task code for task-level operations and this skill path for Task Hook discovery.
3. Ask for the name and the desired allocation in business terms. Which balances should be paid first? Which should share a prorated amount? For each ordinary rule collect its name, order and detail types. For Line ask whether to pay tax before, after or proportionately with the line. For a group ask which component absorbs rounding. Offer the default overapplication detail and ask about any change. Show the default unfrozen state and collect optional description and flexfields. An explicit request for a draft may include an incomplete allocation.
4. Reuse supplied answers, report missing choices together and persist the normalized request and pending questions in project state. Resume from the first unresolved decision. Preview every set separately in a batch.

## Create through Data Loader

1. Read the [Task Hook execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md), this task's [compiled registry](ora-resource/ora_rule_registry.json), then the resources selected by its transitions. [Defaults](ora-resource/ora_defaulting_rules.md) and [field validation](ora-resource/ora_input_validation.md) govern intake. [Design rules](ora-resource/ora_design_enforcement.md) distinguish draft from frozen sets.
2. Verify task identity, catalog flags, target, privileges and project destinations. Check proposed names via the [BOSS and fallback lookup contract](ora-resource/ora_reference_lookups.md). A qualified REST hit stops creation. A qualified complete miss clears that gate. An unavailable or failed REST read selects a current FSM **data** export through `shared.setup-export.task-level-export`. Preserve both receipts. A template serves only as format evidence.
3. The Run Book obtains a fresh target task template and uses the [three-file mapping](ora-resource/ora_dependency_readiness.md) to prepare an immutable CREATE ZIP from user inputs. Validate the design, package and applicable references through `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`. Use `core.data-loader` in FSM mode with its `data-load` Task Hook. Record the ordered rule results for the exact candidate.
4. Show the target, names, resulting allocations in processing order, rounding recipients, freeze state, duplicate evidence and ZIP fingerprint. Data Loader owns approval and submission of those bytes. Any change to the target or candidate invalidates the preview.
5. Monitor the returned process through the owning workflow. After terminal success, reconcile a fresh task data export to every requested header, rule and detail, including the generated overapplication row. Report differences or partial success per set. Apply the [error and recovery contract](ora-resource/ora_error_handling.md).

Register design, validation, preview and reconciliation evidence under the workspace paths in the manifest. Keep exported ZIPs under the selected project's `exports/` tree, record the run and token usage, and retain tenant values only in the project. Review ownership belongs to the ERP Financials pillar lead and FSCR QA.

## Evidence scope

The blank create form, a saved-and-reopened unfrozen rule and a rejected incomplete freeze were observed in Chrome. Entity validation and the public 26D guides supply the wider rule matrix. The reference export contained 13 sets, 29 rules and 30 details on a different release track from public 26D. Existing rows included blank flags and older configurations. Their frequency supplies no CREATE default. The saved UI test establishes UI persistence. Target-side Data Loader import and reconciliation are separate run evidence.
