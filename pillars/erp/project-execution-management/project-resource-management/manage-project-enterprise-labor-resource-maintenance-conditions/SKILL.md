---
skill_id: "erp.project-execution-management.project-resource-management.manage-project-enterprise-labor-resource-maintenance-conditions"
name: "Manage Project Enterprise Labor Resource Maintenance Conditions Setup Task Guidance"
description: "Prepares and validates native FSM maintenance-condition definitions, job criteria and translations, then delegates authorized imports through the governed Data Loader workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "PJR_MANAGE_PROJECT_ENTERPRISE_LABOR_RESOURCE_MAINTENANCE_CONDITIONS"
task_name: "Manage Project Enterprise Labor Resource Maintenance Conditions"
parent_skill_id: "erp.project-execution-management.project-resource-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.2.1"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-enterprise-labor-resource-maintenance-conditions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-enterprise-labor-resource-maintenance-conditions/current/"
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
  - "Prepares native task artifacts and delegates approved definition imports; saved changes affect later maintenance-process selection but do not submit that process."
required_privileges:
  - "Access to the named setup task and applicable target reference data"
  - "Applicable native task import/export privileges only when runtime execution is selected"
---

# Manage Project Enterprise Labor Resource Maintenance Conditions

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose and Usage

Define, enable/disable, and change resource-maintenance conditions and their
supported job criteria/resource assignments through the task-native FSM route.
Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Project Enterprise Labor Resource Maintenance Conditions`
under `Project Resource Management`.

Task code is PJR_MANAGE_PROJECT_ENTERPRISE_LABOR_RESOURCE_MAINTENANCE_CONDITIONS.
Catalog CSV export/import support is Y; selected import mode is FSM. Condition
definition is separate from applying conditions to HCM people. This skill neither
creates labor resources immediately nor submits either maintenance/search job.

## Native Source Scope

| Member | Columns | Business Scope |
|---|---|---|
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv | 22 | Condition name, priority, enabled/person/job/staffing flags, resource assignments, department/BU/hierarchy scope |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv | 4 | Parent condition and selected HCM job reference slice |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv | 5 | Parent linkage, target/source language and translated name/description |

Keep ASM_SETUP_CSV_METADATA.xml and exact native headers with the package.
The acquired template is header-only and its metadata reports 11.13.27.01.0;
that identifies the acquired schema, not actual condition data or proven target
compatibility. Do not publish or copy raw target export metadata into this skill.

The parent aliases are Name = resource pool, Name1 = HCM department/organization,
and Name2 = business unit. Parent effective dates describe department reference
slices; criteria effective dates describe job slices. None is a condition
start/end-date control. Location and Position are not CSV columns in this package; do not add them to
its native schema.

## Read Order

1. [Input rules and all 31 column-intent mappings](ora-resource/ora_input_validation.md)
2. [Applicable common and task-specific lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Create defaults](ora-resource/ora_defaulting_rules.md)
5. [Design and scope checks](ora-resource/ora_design_enforcement.md)
6. [Task errors and consolidated reporting](ora-resource/ora_error_handling.md)
7. [Compiled task registry](ora-resource/ora_rule_registry.json)

## Workflow

1. Use the active routed project/Run Book context. Bind exact task, environment,
   condition, requested action, selected native members and user intent.
   Authoring/preparation is not a Fusion execution request.
2. Resolve business wording to one scoped native column using CSV Column Intent
   Resolution before resolving its value. Preserve supplied names and flag intent.
3. Validate static required fields, positive integral order, lengths, Y/N flags,
   person types, decimal shape, currency/amount pairing and parent/child links.
   Known invalidity or genuinely missing input is distinct from unavailable
   reference validation.
4. At the active workflow's selected read-only reference step, use the applicable
   named resolver through core.fusion-api.rest-api-client. Reuse common currency,
   project role, pool, job/department, BU and language contracts, while evaluating
   this task's own eligibility and native reference-slice semantics.
5. Apply the implemented common lookups only where their field is selected.
   Preserve supplied calendar, hierarchy and other native values; Fusion applies
   its native configuration and eligibility validation. Do not invent a lookup,
   target identity, configured default or a passed result for an unperformed check.
6. Apply only the explicit create literals in the defaulting resource. Accept
   a positive ProcessOrder or explicit relative intent such as "last". Resolve
   relative order from an available complete current-data export as described
   in the defaulting resource; a header-only template cannot establish order.
   Preserve supplied
   update values without imposing create defaults on existing conditions.
7. For an explicitly selected template/current-state export, use
   shared.setup-export.task-level-export through the active workflow. Store raw
   exports in the current project's exports directory. A current-data export,
   when selected and authoritative, may supply a full update/readback carrier;
   the presence of a REST path is not an alternate execution route.
8. Compare requested create/update intent with native condition identity.
   Parent matching is by DisplayName; job child identity is parent plus the
   target job. Keep translation parent keys separate from translated DisplayName.
   Use existing authorized state when supplied, but do not require an additional
   current-state acquisition for optional checks. Preserve source presence and
   requested changes; native import owns its field-presence semantics.
9. Delegate all import validation, immutable source preparation, Task Hook,
   approval, upload/initiation, status and diagnostics to core.data-loader using
   its documented current workflow. Pass exact task/target, native source and
   evaluated rules. Do not import internal Python helpers, call import endpoints
   directly, copy a legacy adapter or submit ESS as a fallback.
10. Follow the core owner's prescribed approval/report/continuation boundary.
    An accepted request or completed import job is not business verification.
    Compare independently saved parent attributes, job criteria, translations,
    enabled state, assignments and preserved values. Use actual outcomes only.
11. Route a later explicitly selected application request to Submit Process to
    Maintain Project Enterprise Labor Resources. Its workflow owns applying
    conditions and any search-index stage; do not submit duplicate standalone
    index work merely because a condition was saved.

## Consolidated Findings and Results

Collect actual independent runtime/input failures in one concise report with task
code, affected fields, owner and next action. Deduplicate a shared actual service
failure. Do not create pre-submit notices, waiver requests or diagnostics for
optional checks outside the implemented task contract. Ask only for an actual
missing business value or discriminator.

Preparation returns prepared or actual needs_input/invalid findings. Configuration outcomes created, updated,
already_matches, partial, failed or unknown require actual operation evidence and
independent state comparison. Preserve known successful rows and reconcile
uncertain outcomes before any separately approved retry.

Keep durable runtime artifacts and token usage under the active project using
the manifest policy and owning project services. Never store credentials,
tokens, private keys, opaque protected runtime material or customer setup in
the reusable skill.

## Product Guidance

Verified available task guidance is 26D; the corresponding 27A task page was
unavailable. Reconcile the deployed target's contract before live execution.

- [Manage maintenance conditions, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/manage-maintenance-conditions-for-project-enterprise-labor.html)
- [Condition application and index handoff, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/set-up-conditions-and-import-hcm-person.html)
