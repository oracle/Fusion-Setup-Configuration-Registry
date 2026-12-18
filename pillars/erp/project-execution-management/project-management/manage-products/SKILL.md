---
skill_id: "erp.project-execution-management.project-management.manage-products"
name: "Manage Products Setup Task Guidance"
description: "Prepares PJT product native FSM sources, defers reference validation to Fusion business processing, and delegates account-confirmed approved imports through core.data-loader."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJT_MANAGE_PRODUCTS"
task_name: "Manage Products"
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
version: "0.3.1"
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
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/manage-products/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/manage-products/current/"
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
  - "Access required by selected owning export and verification workflows; no initial reference reads"
  - "Applicable setup import privileges only when the owning workflow reaches approved execution"
---

# Manage Products FSM Guidance

## Purpose and Usage

Maintain the PJT product definitions that can own project requirements. This is
not SCM item maintenance, a sales product master or an enterprise resource.

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Products` under `Project Execution`.

Exact task is PJT_MANAGE_PRODUCTS. Selected import mode is FSM. Keep catalog
identity unchanged despite the user-selected project-management folder alias.

The technical skill identifier follows the project-management package path.
The parent_skill_id continues to reference the existing Project Execution parent;
the setup-task code, catalog functional area, package location and FSM route are
unchanged. Historical run records retain the skill identifier used at execution.

## Read Order

1. [Input validation and field-intent mapping](ora-resource/ora_input_validation.md)
2. [Reference business-validation ownership and native representation](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults and presence policy](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and handoff](ora-resource/ora_error_handling.md)
7. [Compiled registry](ora-resource/ora_rule_registry.json)

## Task Workflow

1. Use the active project/Run Book context and bind exact target, task,
   create/update intent and source. Collect explicit product code, name and
   existing family choice. Do not ask for generated target IDs.
2. Resolve business wording to the scoped product or translated field before
   validating a value. Preserve user case, text and original/current/requested
   presence states. Required strings and known lengths are static checks;
   do not query target references or uniqueness in initial validation.
3. Preserve supplied native family/language codes. Apply the reference resource
   representation boundary to name-only selectors without inventing a mapping.
   Fusion FSM owns reference existence, eligibility, identity matching and target
   uniqueness during authorized import. Record deferred_to_native_business_layer.
4. Evaluate reached task rules through the selected workflow and compiled graph.
   Before each credential-bearing process, apply Execution identity, Controlled
   sign-in and Trusted context in the error resource. Use the documented owning
   process and its supported fresh-login controls; a separate login and reused
   cache do not establish its account. Offline preparation authenticates nobody.
   Reference deferral needs no readiness override. Missing native representation
   or safe preservation context remains an explicit preparation gap.
5. Obtain/bind the actual native task template through
   shared.setup-export.task-level-export when the active workflow selects export.
   Preserve exact current native members, metadata, headers and parent references.
   Keep exports in the active project's exports directory and untracked. Semantic
   business-field tables are not permission to fabricate CSV filenames or ZIPs.
6. Prepare only requested product and translation scope using the bound native
   contract. Do not transfer source-system product/family numeric IDs. For
   updates, use established before-state and qualify native field-presence
   behavior before serializing blank/null or changing identity; do not introduce
   initial target existence or uniqueness queries.
7. Delegate every import validation, source review, immutable artifact, Task Hook,
   preview/approval, upload, initiation and diagnostics operation to
   core.data-loader through its current supported workflow. Supply exact task,
   target, source and evaluated task outcomes. Do not invoke a native service,
   direct business REST operation, browser fallback or internal Python function.
8. Preserve the core owner's accepted-initiation/report boundary. A later
   requested status/diagnostic continuation uses actual accepted process
   identities and available logs/output. Reconcile unknown/partial outcomes;
   do not assume idempotency or whole-package rollback.
9. Independently compare persisted product code, name, description, family and
   requested translations before business completion or already_matches claims.
   Import acceptance, job completion and Run Book status alone are insufficient.

## Scope and Result Policy

Supported preparation covers create/update product definitions and requested
translations within the acquired native package. Product-family creation,
requirements creation/reassignment, source-system identity copying and other
product-master families are outside this task.

No business code/name/family defaults are invented. Initial validation checks
required inputs, supplied types/lengths, candidate consistency and native source
shape only. Missing business input, missing native mapping, unconfirmed execution
account, authorization failure and actual native rejection have distinct outcomes.
Keep unknown comparisons Not assessed; structural readiness never certifies a
reference or replaces owning-workflow approval. Test fixture values do not change
production defaults.

Return prepared or prepared_with_pending_verification for preparation; use
created, updated, already_matches, failed, partial or unknown only from actual
observations. Persist sanctioned runtime state and sanitized evidence through
the declared project services and token-usage policy, never credentials or
sensitive payloads in reusable files.

## Contract Qualification

The actual task template was acquired and inspected: PJT_PROJECT_PRODUCT.csv has
four columns and PJT_PROJECT_PRODUCT_TRANSLATION.csv has five, including its
parent product-name reference. The CSV header order differs from the metadata
attribute-list order; the input resource records both meanings precisely. The
template is header-only and reports build 11.13.27.01.0; this is package-reported
release information, not independent certification of target release or an
accepted import. Raw export metadata remains outside reusable task fixtures.

Product code is the lower-level migration matching key, whereas the native
translation CSV references its parent by ProductName. Preserve the declared
parent name prefix, keep translated names distinct, and qualify rename/readback
behavior before those operations. Automatic name-only mapping is not established;
report the specific representation gap rather than guessing a code. Target
reference validation belongs to native business processing. Independent supported
saved-state verification remains necessary before completion or no-op claims.

The public [Project Management configuration overview, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/overview-of-project-management-configuration.html)
places requirements products/families in the setup scope. The attempted 27A
overview was unavailable. Public guide scope does not establish deployed import
compatibility or saved-state verification; qualify the selected target at runtime.
