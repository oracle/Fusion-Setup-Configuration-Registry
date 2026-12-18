---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-description-rules"
name: "Manage Description Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Description Rules under the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_DESCRIPTION_RULE"
task_name: "Manage Description Rules"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingDescriptionRules"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-description-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-description-rules/current/"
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

# Manage Description Rules Setup Task Guidance

## Purpose

Use this skill for `XLA_MANAGE_DESCRIPTION_RULE` under Fusion Accounting Hub / Accounting Transformation. It covers browse, create, update, delete, and verification of rules, priorities, and details. The catalog CSV flag describes capability, not the selected REST route.

`accountingDescriptionRules` is the REST resource and a registered ADF_REST Data Loader business object on cptcwxaqy as verified from live metadata on 10 November 2026. Its registered sections are the rule, priorities, and details. Recheck registration, requested operation, and privilege on the active target through `resolve_task_contract` before a Data Loader artifact or live action.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `accountingDescriptionRules` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "accountingDescriptionRules" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## REST Preparation and Execution

**Preflight.** Verify target registration, operation, and privileges. For a nested create, confirm that each priority resolves to its rule and each detail to its intended priority.

**Failure handling.** Record the request ID when available and any row errors. After a timeout or partial load, reconcile the saved rule, priorities, and details before retrying.

**Redaction.** Redact credentials, tokens, and sensitive payload values from logs and reports.

1. Read `ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_defaulting_rules.md`, `ora_design_enforcement.md`, `ora_error_handling.md`, and the compiled registry in this task's `ora-resource/` folder. Require a ready task plan before execution.
2. Resolve the business application through `subledgerApplicationsLOV`, the exact rule and child identities, and every changed source/formula/segment or condition operand. Preserve ordered priorities and details. Use the parent and child REST links only through the active workflow's declared read client.
   New rules in this task have server-derived `DescriptionRuleTypeCode=C`. Use C for create identity and source-finder binds, omit it from the create payload, and confirm C on readback. Existing rules use their returned type.
   On create, derive an omitted Name or DescriptionRuleCode from clear business intent or the supplied counterpart. Preserve explicit values, cap generated codes at 30 characters including suffixes, and prove the final pair unused before source finder binds and preview.
3. Treat `Conditions` as one priority string: omitted PATCH preserves it, nonempty PATCH replaces the whole set, and explicit null/blank clears it. Resolve known operands in Description Rules context and verify changed conditions by meaning on readback.
   Detail `ValueTypeCode` supports `L` for literal text and `S` for a source or formula. Confirm the target field metadata; a secure generic lookup may hide its code rows.
4. Prepare and preview mutations through `core.data-loader` only after target registration and operation checks. Submit through its Run Book and approval workflow; reconcile the rule and affected children before claiming success or retrying an uncertain result.
   For a complete new rule, put the root, all requested priorities, and their details in one Data Loader source and one load request; require verified intra-file parent mapping before preview. Do not split the request because child resolution fails. Omit each new row's own surrogate ID. Only an explicitly requested parent-only or child-only change may carry a verified existing parent ID where the template supports it. A failed parent-ID resolver blocks a new combined load until the registration is repaired.

The collection path is `/fscmRestApi/resources/11.13.18.05/accountingDescriptionRules`; its child hierarchy is `priorities` then `details`. Conditions has no separate REST child. If registration or the requested operation is unavailable on the active target, stop; use no direct REST write. For an explicitly requested FSM export, route separately through `shared.setup-export.task-level-export`.

Use the parent Accounting Transformation skill for task sequencing. Record project artifacts and token usage under the active project workspace.
