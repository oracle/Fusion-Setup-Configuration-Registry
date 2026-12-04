---
skill_id: "erp.financials.customer-payments.manage-automatch-rule-sets"
name: "Manage AutoMatch Rule Sets Setup Task Guidance"
description: "Creates Receivables AutoMatch rule sets from business inputs through the Customer Payments Run Book and Data Loader FSM import."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_AUTOMATCH_RULE_SETS"
task_name: "Manage AutoMatch Rule Sets"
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
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-automatch-rule-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-automatch-rule-sets/current/"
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
  - "Delegates reference reads, FSM exports and approved CREATE imports to the owning workflows."
required_privileges:
  - "Access to manage AutoMatch rule sets, view reference data sets, export and import functional setup, and use the selected Data Loader route."
  - "Read access to the BOSS setup view for the primary duplicate lookup."
---

# Manage AutoMatch Rule Sets

## Purpose

Create one or more named AutoMatch rule sets for receipt application. The customer threshold qualifies customer recommendations, the minimum match threshold qualifies transaction recommendations, and the combined weighted threshold qualifies automatic application. Creating the set does not assign it to a customer profile, lockbox or Receivables system options. [Oracle recommendation scoring](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-automatch-recommendations-are-calculated.html)

## Start or resume a create request

1. Enter through the implementation router. Resolve the selected project, target, task scope and active Run Book from persisted state, including Git-ignored project workspaces. Ask once if more than one project fits. Apply the project's prevalidation decision at the stage required by its Run Book.
2. Collect the reference data set and name, effective dates and active state, three thresholds, closed-invoice days, and the customer, transaction and amount weights. If amount weight is positive, offer the four optional amount exceptions. Ask separately what to strip from transaction references and remittance references, in order. An empty list is valid for either. Use the [intake contract](ora-resource/ora_input_validation.md) and [create defaults](ora-resource/ora_defaulting_rules.md). Group missing decisions in one question and retain supplied values on resume.
3. Resolve Task Context to this nested skill and `AR_MANAGE_AUTOMATCH_RULE_SETS`. Use the [Data Loader Task Hook guide](../../../../../core/data-loader/references/task-rule-registry-execution.md) and the [compiled task graph](ora-resource/ora_rule_registry.json). The Run Book owns actions and package preparation. This skill supplies the CREATE rules.

## Prepare, import and verify

1. Check the matching design and the selected reference set. For each proposed name run the [global duplicate lookup](ora-resource/ora_reference_lookups.md), including inactive and expired sets. A qualified REST miss clears the name. A failed read delegates to a fresh FSM data export. A match blocks CREATE in any set.
2. Obtain a fresh same-target FSM task template. Build a new ZIP using the [two-object contract](ora-resource/ora_dependency_readiness.md). Compute both header expressions from the requested lines using the [save-time string rules](ora-resource/ora_design_enforcement.md). Preserve the normalized inputs and the template and candidate fingerprints.
3. Run shared reference-data and setup-data validation. After preparing the immutable ZIP, invoke Data Loader Task Hook with `data-load --task-context <task-context.json> --task-name "Manage AutoMatch Rule Sets" --sequence <sequence>`. Bind the selected lookup receipts to these exact names, target and bytes, then persist ordered ruleResults and the internal preview. Show the target, effective fields and defaults, ordered lines, expressions, duplicate decisions, row counts and SHA-256. Data Loader owns approval and submission in FSM mode.
4. Track the import process through terminal status. Obtain a fresh task DATA export, reconcile the new headers and children and apply the [recovery rules](ora-resource/ora_error_handling.md). Persist exports in the selected project's exports directory, and record validation, preview, run, reconciliation and token usage in the manifest locations.

## Evidence and ownership

The blank create form and both date defaults were checked against the application-module source. Draft UI trials covered both amount-exception states, all twelve side/location/value combinations, and interleaved insertion. The supplied full export provided 18 header rows and four detail rows, including open-ended headers. Oracle 26D documentation, the indexed UI and migration sources, and the registered BOSS view underpin the task rules. A deployment's import success requires its own target readback. The ERP Financials pillar lead and FSCR QA review this skill.
