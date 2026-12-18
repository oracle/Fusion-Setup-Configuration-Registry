---
skill_id: "erp.project-execution-management.project-management.manage-product-families"
name: "Manage Product Families Setup Task Guidance"
description: "Prepares the two PJT product-family text fields, checks duplicate codes and names in input and a fresh task export, and delegates FSM imports to core.data-loader."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJT_MANAGE_PRODUCT_FAMILIES"
task_name: "Manage Product Families"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/manage-product-families/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/manage-product-families/current/"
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
  - "Delegates task-scoped exports and separately approved FSM imports through the owning workflows."
required_privileges:
  - "Manage Product Families task export access; import access only for separately approved execution"
---

# Manage Product Families

## Purpose

Maintain PJT requirement-owning product families using two text fields: family
code and family name. The task is PJT_MANAGE_PRODUCT_FAMILIES, with FSM import
through core.data-loader. The project-management folder is the existing
organizational alias; keep the catalog task and functional-area identities above.

## Read Order

1. [Inputs and column intent](ora-resource/ora_input_validation.md)
2. [Existing-row comparison](ora-resource/ora_reference_lookups.md)
3. [Fresh export dependency](ora-resource/ora_dependency_readiness.md)
4. [No business defaults](ora-resource/ora_defaulting_rules.md)
5. [Duplicate decisions](ora-resource/ora_design_enforcement.md)
6. [Core handoff and results](ora-resource/ora_error_handling.md)
7. [Compiled task rules](ora-resource/ora_rule_registry.json)

## Workflow

1. Bind the requested target, exact task and create or explicit update intent.
   Accept CSV, XLSX or ordinary prompts; map all rows to ProductFamilyCode and
   ProductFamilyName. Code and name are the only business inputs.
2. Compare the complete proposed input for duplicate codes and duplicate names,
   including rows supplied across files or prompt turns. For comparison, trim
   surrounding code whitespace and uppercase the code, matching native behavior.
   Preserve name text; do not invent case folding or a naming convention.
3. Before an import candidate is finalized, obtain a fresh populated export for
   this exact target and task through shared.setup-export.task-level-export.
   This is an explicit setup-data export for the duplicate check, not the
   header-only template. Keep the completed package/receipt in the active
   project's exports directory. Reuse its actual native schema and metadata;
   do not fabricate CSV order or package contents from a prompt or spreadsheet.
4. Evaluate the task graph against the complete input and exported families.
   Check code and name independently. An exact existing code/name pair is
   already configured for a create request; a matching code with another name,
   or matching name with another code, is a conflict. Report the affected input
   rows and existing code/name rather than silently overwriting or selecting
   the first row. For an explicit update, retain the original code identity and
   exclude only that target row from comparisons against other existing names.
5. Prepare only the requested new or explicit same-code update rows in the
   acquired FSM source. Keep the baseline export intact; build the candidate
   from the native template with unchanged metadata and unrequested headers.
   Do not copy all baseline rows into the candidate. Show exact existing/no-change rows separately from changes;
   do not replay them as creates. If every requested pair already exists, return
   already_matches without import.
6. Delegate source validation, immutable artifact, Task Hook, approval, upload,
   initiation and diagnostics to core.data-loader and its current workflow.
   Supply the completed duplicate-check outcomes and export receipt. Do not
   call framework Python functions or a native service directly.
7. Preserve the core owner's accepted-initiation boundary. On later requested
   status/readback, use actual process outcomes and a fresh same-task export to
   compare requested code/name pairs and preservation. Acceptance alone is not
   proof that families were saved.

## Scope

There are no LOVs, foreign-key selections or reference-data lookups for these
two text fields. No currency, language, person, pool, product or calendar lookup
belongs in this task. Existing-family comparison uses this task's own export.
Do not add optional verification gates, readiness waivers or notices.

Code and name are required text; retain native required/length behavior without
inventing additional business rules. ProductFamilyId is target-generated and
is not user input. This task does not create products or offer code-renaming or
other operations beyond the requested two-field create/same-code update scope.

The downloaded main CSV is PJT_PROJECT_PRODUCT_FAMILY.csv with
ProductFamilyName,ProductFamilyCode in that order. It has an auxiliary
translation member and ASM metadata, documented in the input resource; their
presence does not introduce a LOV or additional requested business fields.

## Export and Import Ownership

Use shared.setup-export.task-level-export with task code
PJT_MANAGE_PRODUCT_FAMILIES and data mode for the existing-row comparison.
Template mode alone cannot prove duplicate absence. The selected target's
downloaded metadata and actual CSV headers determine member order and any
unrequested package content. Keep all raw exports untracked under project.

Import mode remains FSM. Existing records are compared before the core owner's
normal immutable-artifact approval. Neither the export nor this skill grants
approval to import. No task-owned adapter or transport is required.

## Product Context

[Project Management configuration, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/overview-of-project-management-configuration.html)
places products and product families in project requirement configuration.
The corresponding 27A overview was unavailable during documentation verification.
This task does not maintain SCM or Sales product-family masters.
