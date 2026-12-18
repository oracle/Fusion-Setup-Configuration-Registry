---
skill_id: "erp.project-execution-management.project-resource-management.submit-process-to-maintain-project-resource-search-index"
name: "Submit Process to Maintain Project Resource Search Index Setup Task Guidance"
description: "Prepares the fixed parameterless search-index ESS job set and delegates exact approved submission or same-request tracking to the ESS workflow; reports process and search-verification outcomes separately."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX"
task_name: "Submit Process to Maintain Project Resource Search Index"
parent_skill_id: "erp.project-execution-management.project-resource-management"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "ESS"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_environment"
  - "requested_operation"
  - "known_request_id"
  - "expected_search_change"
  - "exact_submission_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.ess-job-submitter"
  - "core.runbook"
  - "schemas/ess-delegation-contract.schema.json"
uses_core:
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/submit-process-to-maintain-project-resource-search-index/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/submit-process-to-maintain-project-resource-search-index/current/"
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
  - "Delegates one authorized resource-search index refresh to the ESS owner; refresh can affect index-dependent search availability."
  - "Retains task plans, exact approval/receipt references, status and verification coverage through project services."
required_privileges:
  - "Permission to schedule and monitor Maintain Project Resource Search Index in the selected Fusion environment"
  - "Applicable read permission for independently requested resource-search verification"
---

# Submit Process to Maintain Project Resource Search Index

## Purpose and Usage

Prepare a standalone Project Resource Management search-index refresh or inspect
a known index request already launched by labor-resource maintenance. Use this
skill when planning, sequencing, exporting, importing, or validating setup data
for `Submit Process to Maintain Project Resource Search Index` under
`Project Resource Management`.

This task's route is ESS, not a record import. No FSM CSV, FBDI workbook, ZIP or
Data Loader business object is required. The source contract defines no caller
business parameters. Do not invent a resource, pool, BU, qualification, date or
full/incremental filter because it appears in the business reason for refreshing.

## Fixed Immediate-Refresh Request

~~~json
{
  "jobDefinitionId": "JobSet://oracle/apps/ess/projects/resourceManagement/setup/MaintainMatchEngineJobSet",
  "application": "FscmEss",
  "product": "PJR"
}
~~~

Omit requestParameters. The deployed job metadata owns infrastructure defaults;
they are not user choices or task-level retry controls. Explicit notes may map
to description only through the selected core workflow. Optional future or
recurring scheduling and notification intent remain with the owning scheduler's
supported contract; do not fabricate an operation or silently submit immediately.

## Read Order

1. [Input and parameter-to-intent mapping](ora-resource/ora_input_validation.md)
2. [Known-request and business-verification lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Fixed defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors, consolidation and completion](ora-resource/ora_error_handling.md)
7. [Compiled task registry](ora-resource/ora_rule_registry.json)

## Workflow and ESS Delegation

1. Use the active project/Run Book and configured target. Confirm the exact
   task code PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX and
   fixed job-set identity, then evaluate the shipped graph and owning rules.
2. Determine whether this is new submission preparation or tracking a known
   request. A supplied requestId selects resume; explicit submit plus that ID
   is conflicting intent. Do not submit a replacement to check status.
3. Reuse the known covering index request when the labor-resource maintenance
   workflow already launched it. That process can skip another index submission
   when a refresh is already active. A parent acceptance or a skipped child is
   not a newly created index request; retain actual receipt identities.
4. Prepare the fixed request locally and collect only actual input, identity,
   approval or execution errors once. Optional business comparisons are not part
   of this task's executable lookups, preparation readiness or submission gate.
5. Before new submission, present the selected target, entire immutable request,
   timing and anticipated index-dependent search impact. Obtain exact execution
   approval through the active workflow immediately before its execution
   boundary. Authoring/design approval is not submission approval.
6. Delegate only the validated version-1.0 approved_submission envelope from
   schemas/ess-delegation-contract.schema.json to core.fusion-api.ess-job-submitter.
   It includes exact task, target, fixed job contract, immutable request payload,
   positive polling options and the actual approved payload hash. Do not call
   private Core functions, implement scheduler transport, or use another
   task's wrapper. Preserve core's authentication, submission and tracking rules.
7. Use the [mandatory split Core ESS handoff](references/ess-request-retention.md).
   Retain the returned positive request ID and accepted receipt before further
   status work. Track the same ID within the selected wait/poll budget. Resume
   a known request through the same ESS owner; read-only resume does not grant or
   require approval to submit another request.
8. Inspect actual job-set and returned child outcomes and available diagnostics.
   The selected job contract uses a qualification-index scheduled child whose
   work proceeds through resource-text, qualification-filter and single-
   attribute-filter phases. Do not manufacture three separate current child IDs
   merely to reproduce an older guide's process list.
9. Report actual process acceptance, nonterminal, terminal success, warning/failure,
   timeout or unknown outcome. Inspect returned child outcomes and available
   native diagnostics without inventing observations. If the user separately
   requests a business comparison and supplies an authorized search observation,
   report that observation separately; it is not a submission prerequisite.
10. Persist redacted preparation, approval/receipt references, actual request
    outcomes and any requested supplied comparison through the declared project services and
    token-usage policy. Never retain credentials or sensitive runtime material
    in reusable task files.

## Scope, Dependencies and Completion

Only active managed Labor resources are eligible to fulfill staffing requests.
Refreshing an index does not create resources or repair profiles, calendars,
pool memberships or eligibility. Those remain with their owning tasks. There is
no mandatory currency/person/pool setup lookup solely to prepare this
parameterless request.

The job set is globally self-incompatible; the native scheduler controls
concurrent execution. A known covering automatic refresh should be inspected
before requesting another. Do not infer replay safety from a repeated refresh
purpose or use a fresh request to recover from an uncertain earlier response.

The index supports qualification scores, filters and resource details. Public
guidance permits availability-only searches without qualifications/keywords
even when the index is unavailable or stale. Do not claim every resource search
is unavailable or that index success proves capacity, membership or eligibility.

Return prepared for authoring outcomes. An actual ESS attempt completes when
the selected core workflow reports its terminal process result and actual
returned child outcomes. Request acceptance alone is not terminal completion.
Scheduler success does not establish a resource's search content, qualifications
or eligibility. Only report a separate business comparison when the user
requests it and supplies an authorized observation; do not make it a process
submission prerequisite or generate a notice when no comparison was requested.

## Error Reporting

Use the task-specific codes and owner/actions in the error resource. Consolidate
an evidenced shared root cause across affected fields/cases and keep independent
actual errors distinct. A failed, malformed, not-found or ambiguous status request
is not invalid customer data. Ask the SME only for genuinely missing business
choices, not APIs, internal IDs or implementation investigation.

## Public Guidance and Release Boundary

- [Search suitability prerequisites, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapem/prerequisites-for-searching-for-suitable-resources.html)
- [Index submission guide, accessible 26B](https://docs.oracle.com/en/cloud/saas/project-management/26b/fapfm/submit-the-maintain-project-resource-search-index-job-set.html)

The exact submission guide was unavailable in 26D and 27A during verification.
The 26B guide's separate process checklist is historical; compare the selected
target's actual job-set/child outcomes and phase diagnostics. Its scheduler UI
instructions do not establish an automated scheduling/notification contract.
