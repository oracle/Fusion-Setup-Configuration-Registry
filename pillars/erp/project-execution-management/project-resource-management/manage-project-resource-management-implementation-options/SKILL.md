---
skill_id: "erp.project-execution-management.project-resource-management.manage-project-resource-management-implementation-options"
name: "Manage Project Resource Management Implementation Options Setup Task Guidance"
description: "Plans and validates the enterprise resource-management options FSM package, maps business choices to native option codes and delegates imports to the governed Data Loader workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS"
task_name: "Manage Project Resource Management Implementation Options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-implementation-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-implementation-options/current/"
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
  - "Prepares enterprise-wide option changes and delegates approved FSM imports; security, staffing, capacity and notification behavior may change."
required_privileges:
  - "Access to the named implementation-options task and its setup exports"
  - "Applicable Data Loader privileges only when an exact runtime import is approved"
---

# Manage Project Resource Management Implementation Options Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Resource Management Implementation Options` under `Project Resource Management`.

## Setup Task Skill Contract

- task_code: `PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS`
- task_name: `Manage Project Resource Management Implementation Options`
- parent_skill_id: `erp.project-execution-management.project-resource-management`
- pillar: `ERP`
- offering: `Project Execution Management`
- functional_area: `Project Resource Management`
- functional_area_code: `PJT_PJR_DEPOLYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Resource Management Implementation Options` under `Project Resource Management`.

## Setup Task Metadata

- Task name: `Manage Project Resource Management Implementation Options`
- Task code: `PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Execution Management`
- Functional area / Setup Object: `Project Resource Management`
- Setup task name: `Manage Project Resource Management Implementation Options`
- Setup task code: `PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS`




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

Use the parent functional-area skill `erp.project-execution-management.project-resource-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Native Contract and Scope

The selected mode is FSM. The inspected native task template contains one
header-only business-data member,
PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv, and
ASM_SETUP_CSV_METADATA.xml. Its 14 ordered fields are defined in the
input-validation resource. Preserve the actual target-bound native metadata; do
not manufacture metadata or copy another environment's enterprise identity.

This is an enterprise options row, not resource-calendar or currency default
maintenance. Those defaults belong to Project Management Implementation Options,
a different task. The native CSV has no profile-content-section or travel-section
child member. Such UI requests are not representable by adding invented columns.

Read in order:

1. [Input validation and complete column-to-intent mapping](ora-resource/ora_input_validation.md)
2. [Reference resolution](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults and preservation](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and handoff](ora-resource/ora_error_handling.md)
7. [Compiled task graph](ora-resource/ora_rule_registry.json)

## Assisted Workflow

1. Bind the active project/Run Book, exact task code, selected target and requested
   business choices. Resolve business wording to one native column before its
   value. A generic notification request does not select all settings.
2. Use the existing native artifact and source/context to construct the exact
   14-column carrier. Preserve existing unrequested fields and supplied verified
   current values when available; do not require a separate optional state reader.
   Enterprise identity and required native fields must come from real source/context,
   never an assumed seed or invented ID. Any separately requested export remains
   with its owning task export workflow.
3. Keep EnterprisePercentage unchanged for unrelated option changes. Coordinate an
   explicit enterprise target change with Manage Target Utilization Percentages;
   do not reset other options as a side effect.
4. Apply the known native datatype and enum rules. Use the supported standard
   lookup for business-code resolution where needed. Retain explicit native codes
   from the source when an optional local membership/eligibility check is not
   performed; native import remains authoritative. A business label still needs
   one unambiguous native representation. Do not fabricate a lookup result or
   claim that an unperformed check passed.
5. Prepare the native ZIP with its exact header and original metadata. Preserve
   source values and explicit requested changes. Do not treat blank as No or
   introduce a clearing sentinel not present in the source.
6. Delegate import to core.data-loader through its current documented workflow.
   Pass exact task, target, source and evaluated supported rules. Let that owner
   prepare the immutable artifact, invoke Task Hook and apply its normal approval,
   upload and initiation controls.
   Do not invoke internal framework Python functions, direct business mutations
   or a substitute importer.
7. Preserve the core owner's reporting and accepted-initiation boundaries.
   Report actual native status, row errors, partial successes or uncertain
   outcomes when obtained. Use supplied verification results when available
   without making absent optional verification definitions a prerequisite.

## Operational Effects

Pool security limits access to managed pools; Resources with No Pool Memberships
remains an unsecured exception. A stored flag does not itself prove user-access
behavior. Report actual operational observations only; do not submit security,
actual-hours or search-index jobs as implicit follow-ups.

Suppressing requester FYI notification does not remove requester approve/reject
authority. Automatic ineligibility notifications are separate from selectable
flags. Changing actual-hours source does not run the actual-hours import.

Report concrete missing/conflicting input once, with its field and correction.
Preserve actual native errors and process results. Normal outcomes are prepared,
needs_input and the core owner's actual accepted/completed/partial/failed/unknown
result. Already matches requires actual supplied verified equality; it is never
inferred from an absent read.

## Public Guidance and Release

- [Project Resource Management Implementation Options, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/project-resource-management-implementation-options.html)
- [Workflow notifications, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapem/workflow-notifications-in-project-resource-management.html)
- [Resource pools and security, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/resource-pools.html)

The native template reports 11.13.27.01.0; this is package metadata rather than
proof of tenant release. The 26D public topics were accessible; the corresponding
27A options topic was unavailable. Use the selected core workflow's normal
deployed-metadata and artifact checks; no task-specific feature-reader step is added.
