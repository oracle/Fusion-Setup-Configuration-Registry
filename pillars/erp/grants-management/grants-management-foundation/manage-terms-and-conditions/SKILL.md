---
skill_id: "erp.grants-management.grants-management-foundation.manage-terms-and-conditions"
name: "Manage Terms and Conditions Setup Task Guidance"
description: "Qualifies and verifies Grants Management category and term setup through full-header native FSM CSV."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_TERMS_AND_CONDITIONS"
task_name: "Manage Terms and Conditions"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.2.13"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "desired_values_with_field_presence"
  - "authorized_native_baseline"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "terms_native_change_plan"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "core.data-loader"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-terms-and-conditions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-terms-and-conditions/current/"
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
  - "Delegates authorized native exports to the task-level export workflow."
  - "Delegates exact-artifact approved setup changes to Data Loader native FSM CSV."
required_privileges:
  - "Applicable Grants Management setup permissions and native FSM setup export/import access for the bound target."
---

# Manage Terms and Conditions Setup Task Guidance

## Purpose

Maintain reusable term setup for Grants Management awards using the native FSM CSV package. Verify category and term identity, the intended changes, and preservation of the remaining setup.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Terms and Conditions` under `Grants Management Foundation`. The setup task is `ORA_GMS_MANAGE_TERMS_AND_CONDITIONS`.

The supported full-header native CSV cases include creation of a category with term setup, exact category and term matching, identical replay, setting a matched term's From Date, and setting or clearing a matched term's To Date. Require an explicit valid From Date for each new term. Category Name and Term Name each allow up to 80 characters, Category Description up to 240, and Term Description up to 200. Reject an overlength value before matching or preparation. Carry forward omitted values on existing rows.

Accept Description for the parent or an exact saved language row. Preserve omitted text and resolve ambiguous blank intent before preparing an explicit clear. Check the verified native headers, parent links and saved values for a matched Description change. First-use target initialization, unqualified matched field changes and standalone category creation require separate qualification.

### Translation handling

Use the [native translation contract](ora-resource/ora_reference_lookups.md#native-translation-handling). During Create, resolve the target language catalog only when verifying generated translations or when the qualified native mapping needs a source code. Use a header-only translation member where task and target evidence supports it. An explicit source row is a separately qualified create fallback. For Update, use the exact saved language row and verified native headers and parent links for an explicitly requested supported text change. Keep identifiers and source links fixed, preserve unrequested values, and verify the results against a fresh populated FSM export.

## Workflow

1. Reuse the authoritative task, initialized project, environment, and setup scope supplied by the owner. Resolve missing or conflicting context before acquisition. Capture original input row references and distinguish omitted, supplied, and explicitly cleared fields. Validate text lengths before resolving identities and match valid names exactly as supplied.
2. Use `shared.setup-export.task-level-export` for the authorized native template and separately authorized complete populated baseline. Require the export owner's destination evidence for the selected project's `exports/` directory before acquisition, writing, and resume. Verify task identity, native members, headers, parent keys and language linkages. A template establishes structure. A complete baseline establishes the observed setup within its scope.
3. Resolve exact Category Name and Term Name. Hold repeated keys and changes outside the qualified scope. Apply explicit create-only or update-only restrictions before requesting any fields required only for creation. Require From Date for a new term and validate the resulting date range. During authorized preparation, apply the native translation contract to new category and term rows. For a matched Description request, check the native mapping before preparation and verify stored values after import. Carry forward omitted fields. An identical value needs no Description change.
4. Hand the resulting values, preservation expectations, member mapping and original row references to the owning preparation workflow. Keep the template's native metadata, all four CSV members and full headers. Carry matched values forward unless explicitly changed. Include only the rows required by the native translation plan for each matched or new parent.
5. Use `core.data-loader`'s task-routed native FSM ZIP workflow. Verify the bound Run Book through its owner. Complete preflight and Task Hook validation on the immutable archive. Preview every changed field and the original and expected Description for the parent and affected language rows. Identify all unrequested translation rows that must remain unchanged. Submit the exact approved bytes through the owner. A new archive or changed context returns through preflight and approval.
6. Verify terminal status through the owning Data Loader workflow and independently compare a fresh, complete native task export against the approved plan and baseline. Confirm the exact row values, key sets and parent bindings, including preservation of unrequested values and source links. Compare same-name terms under other categories. Reconcile uncertain execution using the original request and saved state before any retry.

Use the [input rules](ora-resource/ora_input_validation.md), [native lookups and package contract](ora-resource/ora_reference_lookups.md), [dependencies](ora-resource/ora_dependency_readiness.md), [design rules](ora-resource/ora_design_enforcement.md), [resulting values](ora-resource/ora_defaulting_rules.md), [issue handling](ora-resource/ora_error_handling.md) and [compiled registry](ora-resource/ora_rule_registry.json). Keep evidence and state with the owning project workflows and apply the manifest token-usage policy.

Return the context, input rows, disposition and issues, native plan and preservation expectations. Treat a ready plan as an approval handoff. Report completion after independent saved-state verification.
