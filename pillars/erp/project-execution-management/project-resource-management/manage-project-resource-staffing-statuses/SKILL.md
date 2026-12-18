---
skill_id: "erp.project-execution-management.project-resource-management.manage-project-resource-staffing-statuses"
name: "Manage Project Resource Staffing Statuses Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Resource Staffing Statuses under the Project Resource Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "ORA_MANAGE_PROJECT_RESOURCE_STAFFING_STATUSES"
task_name: "Manage Project Resource Staffing Statuses"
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
version: "0.1.1"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-staffing-statuses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-staffing-statuses/current/"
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
  - "Prepares task-specific native FSM source and delegates authorized status-definition imports through core.data-loader."
required_privileges:
  - "Access to the selected staffing-status setup task and applicable native export/import operations only when runtime execution is requested"
---

# Manage Project Resource Staffing Statuses

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose and Usage

Define additional custom evaluation terminology used for nominated labor
resources. This is setup-definition maintenance, not a staffing transaction.

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Project Resource Staffing Statuses` under
`Project Resource Management`.

## Selected Contract

| Item | Task Contract |
|---|---|
| Task | ORA_MANAGE_PROJECT_RESOURCE_STAFFING_STATUSES |
| Import mode | FSM through core.data-loader |
| Main member | ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv; 69 columns |
| Translation member | ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv; 7 columns |
| Native metadata | ASM_SETUP_CSV_METADATA.xml retained under the owning workflow |
| Matching | ObjectType + StatusName; RESOURCE is this task's definition family |
| Custom fields | StatusName, Description, ActiveFlag and UsedBy with the documented field rules |
| Delivered controls | Preserve positively identified delivered definitions and native insert-only control fields |
| Generic attributes | Retain native slots and supplied values; use explicit columns or supplied configured business labels |

The native header-only template reports release 11.13.27.01.0. Preserve its exact
members and order. Native target import validation is authoritative for the
selected operation; a prepared template is not an executed import result.

## Read Order

1. [Input validation and all CSV-column user intents](ora-resource/ora_input_validation.md)
2. [Supported language lookup](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Custom-definition defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Findings and core handoff](ora-resource/ora_error_handling.md)
7. [Compiled task registry](ora-resource/ora_rule_registry.json)

## Workflow

1. Use the active Run Book/implementation route, exact task, selected target,
   requested operation and native source artifact.
2. Map business wording to the scoped native column. New custom definitions use
   RESOURCE, Active Y, Initial N, Seeded N, NOM_FLOW, IN_PROCESS and UsedBy PMRM
   when permitted choices are omitted. Preserve explicit permitted choices and
   values in any supplied current native source.
3. Validate source shape, name/text lengths, Y/N controls, typed optional values,
   duplicate candidate tuples and exact parent-language links.
4. Resolve Language and SourceLang through the supported common language lookup
   only when translation rows are requested. No person, pool, currency or other
   resource-management setup is implied by the word resource.
5. Use supplied known native rows as comparison/preservation context when present.
   They are optional input, not an extra service/export/receipt prerequisite.
   Do not invent another status-definition lookup.
6. For a separately requested task export, use
   shared.setup-export.task-level-export through its declared workflow and keep
   project exports in the current project exports directory.
7. Delegate native source review, immutable artifact preparation, Task Hook,
   preview/approval, upload and import initiation to core.data-loader through its
   current documented workflow. Supply exact task/target/source and actual
   evaluated task facts; do not import or call internal Python functions.
8. Preserve the core owner's reporting, integrity, approval and continuation
   boundaries. Use its actual import/status/diagnostic results to report native
   validation errors and successful or partial outcomes.
9. Consolidate actual independent findings once with affected fields and next
   actions. Ask only for genuine missing business choices/source corrections;
   technical service failures are handled by the core implementation owner.

## Presence and Results

Preserve supplied native source values and explicit requested changes. Do not
interpret absent rows or omitted translations as a removal request or invent
native clear/preserve tokens. The owning conversion/import workflow performs
its native source and business validation.

Preparation returns prepared source for the core owner's normal exact-artifact
approval workflow. Report created, updated, failed, partial, unknown or
already_matches only from actual supplied authoritative state or native workflow
observations. Reconcile an uncertain attempt before another approved submission.

Persist runtime artifacts/token usage through the manifest's project services.
Never put credentials or private product-source material in task artifacts.

## Product Guidance

[Oracle Project Resource Management setup, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/project-resource-management-set-up.html)
identifies this task as additional staffing terminology for resource evaluation.
