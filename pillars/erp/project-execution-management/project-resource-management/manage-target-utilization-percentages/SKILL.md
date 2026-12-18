---
skill_id: "erp.project-execution-management.project-resource-management.manage-target-utilization-percentages"
name: "Manage Target Utilization Percentages Setup Task Guidance"
description: "Prepares and validates native FSM job target-utilization overrides, resolves HCM job references, and coordinates enterprise percentage changes with the implementation-options owner."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "PJR_MANAGE_TARGET_UTILIZATION_PERCENTAGES"
task_name: "Manage Target Utilization Percentages"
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
  - "erp.project-execution-management.project-resource-management.manage-project-resource-management-implementation-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-target-utilization-percentages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-target-utilization-percentages/current/"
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
  - "Access to the exact target-utilization setup task and current task export"
  - "Authorized read access to applicable HCM job reference data"
  - "Applicable native FSM import privileges only when runtime execution is requested"
---

# Manage Target Utilization Percentages

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose and Usage

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Target Utilization Percentages` under
`Project Resource Management`.

The enterprise target is the fallback for managed labor resources; a target
override for a resource's primary HCM job takes precedence. This task does not
create an individual-resource or resource-pool target, change HCM jobs/assignments,
or submit downstream utilization calculations.

## Native FSM Scope

| Item | Contract |
|---|---|
| Task | PJR_MANAGE_TARGET_UTILIZATION_PERCENTAGES |
| Offering / functional area | Project Execution Management / Project Resource Management |
| Task-list context | PJR_DEFINE_PROJECT_RESOURCE_MANAGEMENT_CONFIGURATION |
| Business object | PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE |
| Native data member | PJT_PROJECT_TARGET_UTILIZATION_PERCENTAGE.csv |
| Exact header order | JobName, UtilizationPercentage, EffectiveStartDate, EffectiveEndDate |
| Data types | string, decimal, date, date |
| Selected import owner | core.data-loader, FSM mode |
| Export owner | shared.setup-export.task-level-export |

The acquired native task template contains job overrides only. Its two date
columns describe the referenced HCM job slice, not the start/end of an override.
The current native template is header-only: it establishes schema, not absent
setup rows, successful import, transaction behavior or target-release parity.

EnterprisePercentage is carried by the separate native
PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION member owned by
[Manage Project Resource Management Implementation Options](../manage-project-resource-management-implementation-options/SKILL.md).
For an explicit enterprise target change, core.runbook coordinates that owner's
package and core.data-loader handoff, preserving all unrequested implementation
options. Do not invent an enterprise column, sentinel JobName or synthetic row
in the four-column job member. Independent job preparation can continue while
an enterprise-owner evidence/route gap is disclosed.

## Read Order

1. [Input validation and CSV Column Intent Resolution](ora-resource/ora_input_validation.md)
2. [Reference lookups and acquisition distinctions](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults and target precedence](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Task errors and consolidated reporting](ora-resource/ora_error_handling.md)
7. [Compiled task registry](ora-resource/ora_rule_registry.json)

## Task Workflow

1. Use the active implementation project and routed core.runbook context. Bind
   the exact task, target, enterprise/job business scope, intended change and
   source artifact. Developer authoring does not select a live Fusion operation.
2. Map the business wording to one scoped column before resolving its value.
   Resolve the intended current HCM job and retain the same job's reference-date
   pair. Do not ask the user to invent an internal ID or effective-date sentinel.
3. Validate finite numeric percentages in inclusive range 0 through 100, required
   native values and duplicate candidate intent. Preserve zero and decimal input;
   never silently round or convert a ratio to a percentage. UI integer entry and
   derived-result equivalence are separate from native decimal migration.
4. Preserve explicit requested percentages and existing values already supplied in
   the native source or current context. When the user requests enterprise-value
   inheritance and that value is actually supplied, use it without replacing an
   explicit percentage. Otherwise collect the genuinely missing required business
   percentage. Do not invent 100 or require an additional setup read.
5. Apply the concrete job lookup when name/code translation, missing reference
   dates or user-requested job suggestions need it. Complete supplied native rows
   proceed through normal task validation and import. Let native import validate
   its own reference and field semantics. Preserve real static
   failures, proven conflicts and required business choices as distinct issues.
6. For requested native export, select shared.setup-export.task-level-export
   through the active workflow and retain the acquired archive in the current
   project's exports directory. Preserve exact native task metadata and header
   order when preparing the job override source; do not rebuild an FSM archive
   from guessed metadata or treat the XML attribute-list order as CSV order.
7. Delegate every import validation, source review, immutable artifact, Task Hook,
   approval, upload, initiation and later diagnostic request to core.data-loader
   through its current supported workflow. Do not import or call internal core
   Python functions, invoke a legacy adapter, or submit a direct business API/job.
   Preserve the owner's actual reports, continuation and approval boundaries.
8. Separate accepted initiation, terminal process status and business verification.
   Return the native import/status results through the owning workflow. Compare
   saved values when actual returned/readback evidence is available; never
   invent before-state, preserved-state or already-matching results. A derived
   resource percentage alone cannot prove every setup row was preserved.
   Dashboard refresh is a separate observation from the native setup result.

## Error and Result Contract

Collect established independent issues into one concise report. Use the task
codes and owner actions in the error resource. Deduplicate a shared actual failed
acquisition while listing affected fields/cases/checks rather than inventing
several invalid-input failures.

Keep actual service/access/paging failures, verified no-match, ambiguity, proven
ineligibility, unsupported business scope and missing business choices distinct.
Ask only for a genuinely missing business decision; retain native diagnostics
separately from FSCR task codes.

Return prepared, needs_input or an established actual issue during preparation. Report created, updated,
already_matches, partial, failed or unknown only from observed evidence.
A process success alone is not independent saved-state/UI acceptance. Reconcile
uncertain or partial outcomes through the owning workflow before any resubmission.

Persist runtime source/results and token usage through the manifest's existing
project workspace services. Do not place tokens, credentials, sensitive customer
payloads or private runtime material in reusable files.

## Review and Verification

Reviewers: responsible Project Resource Management SME, FSCR core/workflow owner
for handoff compatibility, and QA for native import/readback acceptance.
Offline planning and schema checks do not claim a live import or saved-state/UI
test was performed.

## Public Guidance

The [26D implementation guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/getting-started-with-your-project-management-implementation.pdf)
documents this task under Project Resource Management Configuration, including
enterprise/job scope and inclusive range. The [26D Project Execution guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/implementing-project-execution-management.pdf)
also covers target precedence and the lack of an individual-resource target.
The procedural fixed new-entry description must not be used to reset an existing
enterprise/job value or replace a verified current-enterprise add-row default.
The [current HCM jobs LOV guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-jobslov-get.html)
documents the common job reference fields; current-target scope/eligibility
parity is verified separately.
