---
skill_id: "erp.project-execution-management.project-resource-management.submit-process-to-maintain-project-enterprise-labor-resources"
name: "Submit Process to Maintain Project Enterprise Labor Resources Setup Task Guidance"
description: "Prepares the four-choice maintain-labor ESS request, discloses native condition effects and delegates approved submission and tracking through the governed core ESS workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
task_code: "PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_ENTERPRISE_LABOR_RESOURCES"
task_name: "Submit Process to Maintain Project Enterprise Labor Resources"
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
version: "0.2.2"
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
  - "core.runbook"
  - "schemas/ess-delegation-contract.schema.json"
uses_core:
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/submit-process-to-maintain-project-enterprise-labor-resources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/submit-process-to-maintain-project-enterprise-labor-resources/current/"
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
  - "Delegated approved ESS processing may create or update labor resources, change staffing availability and condition-derived attributes, invoke configured provisioning and launch search-index work."
required_privileges:
  - "Applicable privilege to submit and monitor Maintain Project Enterprise Labor Resources in the selected environment"
---

# Submit Process to Maintain Project Enterprise Labor Resources

## Purpose and Usage

Prepare an ESS maintenance request for HCM-derived project enterprise labor
resources. Use this skill when planning, sequencing, exporting, importing, or
validating setup data for `Submit Process to Maintain Project Enterprise Labor Resources`
under `Project Resource Management`. Here the actual selected operation is ESS
processing; it is not a setup-file import/export.

The task code is PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_ENTERPRISE_LABOR_RESOURCES.
ESS mode is explicit. This task has no native CSV, XLSM, FSM, FBDI or HDL file
contract. Import Project Enterprise Resources is a different file-based process.

## Resource Read Order

1. [Inputs, full parameter-to-intent mapping and fixed types](ora-resource/ora_input_validation.md)
2. [Native initial defaults](ora-resource/ora_defaulting_rules.md)
3. [Reference evidence and common read contracts](ora-resource/ora_reference_lookups.md)
4. [Task-local dependency reasoning](ora-resource/ora_dependency_readiness.md)
5. [Impact, consolidation and approval rules](ora-resource/ora_design_enforcement.md)
6. [Task-specific errors and outcome semantics](ora-resource/ora_error_handling.md)
7. [Compiled task graph](ora-resource/ora_rule_registry.json)

## Exact ESS Contract

| Field | Value |
|---|---|
| Job | Maintain Project Enterprise Labor Resources |
| jobDefinitionId | JobDefinition://oracle/apps/ess/projects/resourceManagement/setup/MaintainEnterpriseLaborResource |
| application | FscmEss |
| product | PJR |
| submit.argument1 | STRING Create resources; native initial default Y |
| submit.argument2 | STRING Remove resource availability; native initial default Y |
| submit.argument3 | STRING Update resource personal information; native initial default N |
| submit.argument4 | STRING Update resource additional information; native initial default N |

All four argument values are Y or N strings. Personal updates and additional
updates are separate choices; do not collapse them into an unspecified Update
flag. The native Y/Y/N/N defaults must be materialized and disclosed in preview,
including removal availability. Explicit choices take precedence.

The process works across applicable condition/HCM scope. A supplied example
person, condition, pool or business unit is not an undocumented job selector.
All four N values mean no selected work; return NO_ACTION without a request.

## Preparation and Delegation Workflow

1. Use the active implementation project/Run Book context and exact task/target.
   Load this task's resources and compiled graph through the selected supported
   workflow. The shipped registry is generated during authoring; runtime does not
   require authoring tooling.
2. Normalize the four choices, apply only documented new-request defaults and
   show their full scope. Resolve ambiguity such as "update resources" to personal,
   additional or both; do not silently enable both.
3. Use already supplied business context to describe intended impact when present.
   The native ESS process applies enabled conditions, HCM eligibility and assigned
   resource attributes. A supplied person or condition name is not another job
   argument and does not narrow the process automatically.
4. Prepare the verified four-option contract directly. Do not require a separate
   condition export, population acquisition, worker-eligibility read or reference
   lookup merely to submit this ESS process. Existing-request status and resource
   identity reads are used only when their corresponding review/status action is
   actually requested.
5. Prepare the immutable request and impact preview. Include all four values,
   broad native condition scope, removal effects, condition-derived pool/role/
   calendar/rate changes, configured provisioning consequences and exact target.
   Do not execute the scheduler to discover or preview parameters.
6. Before a requested live run, obtain the active workflow's explicit current
   approval for that exact target and payload. Materialize the supported
   approved_submission envelope under schemas/ess-delegation-contract.schema.json,
   with contract_version 1.0, task, target context, approved request_payload,
   job_contract, execution_options and approval binding. Core ESS accepts the
   envelope through its ess_delegation_contract input; do not replace it with
   independent unapproved payload/target inputs or a private Python call.
7. Use the [mandatory split Core ESS handoff](references/ess-request-retention.md).
   Delegate submission and tracking to core.fusion-api.ess-job-submitter through
   its documented workflow. Core owns authentication, HTTPS destinations,
   submission transport, bounded polling, status classification and its permitted
   recovery. Do not add task-level submission retries or direct REST/ESS fallback.
   A core command with a payload is live; its current CLI has no validate-only flag.
8. Retain actual request acceptance immediately through the owning workflow. Resume
   the same accepted request and target. A missing local receipt or lost response
   is not proof no submission occurred; reconcile before any new approved attempt.
9. Interpret observed parent/report/resource outcomes separately. The process can
   launch a report and search-index work. It can skip launching a new index set
   when an index set is already running; do not demand a new child ID as proof
   or automatically submit a duplicate standalone index job.
10. Record task, stage, chosen/defaulted options, result coverage, request/job/target,
    sanitized evidence, failure class/code, owner next action and existing-request
    recovery context in the selected project's declared artifacts/run records.
    Track token usage through the manifest policy. Never retain credentials,
    tokens or protected runtime material in reusable source.

Synthetic request shape only; no environment or runtime approval is supplied:

~~~json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/projects/resourceManagement/setup/MaintainEnterpriseLaborResource",
  "application": "FscmEss",
  "product": "PJR",
  "requestParameters": [
    {"name": "submit.argument1", "paramType": "STRING", "value": "Y"},
    {"name": "submit.argument2", "paramType": "STRING", "value": "N"},
    {"name": "submit.argument3", "paramType": "STRING", "value": "N"},
    {"name": "submit.argument4", "paramType": "STRING", "value": "N"}
  ]
}
~~~

## Business Effects and Verification

Create applies enabled maintenance conditions to matching employees/contingent
workers and does not imply more than one resource for a person. Personal refresh
and condition-derived additional refresh are separate. Additional information
includes pool, primary project role, calendar and rates. Removal concerns managed
staffing availability for applicable HCM resources without active primary
assignment; a failed read does not establish that condition.

The native process applies the configured maintenance conditions. Do not add an
invented unique-process-order validation or an external condition-selection
parameter to this submission task.

The process is self-incompatible, so another accepted request may wait. Parent
queue/paused/running status is not a reason to resubmit. Preserve actual native
resource-level warnings and partial outcomes. No all-or-nothing rollback is
promised. The execution report contains success/error/warning evidence and
separate creation/update results; removal-only execution may not produce the same
report branch. Retrieve only actual available output through the owning workflow.

| Outcome | Evidence and Meaning |
|---|---|
| PREPARED | Static request preparation passed; no approval/submission implied |
| NO_ACTION | Four N values, no request submitted; no resource or index change asserted |
| ACCEPTED / PENDING | Actual accepted request and current nonterminal status |
| TERMINAL_SUCCESS | Core's terminal request classification; not proof of every resource field |
| VERIFIED | Specific independent business assertions passed with disclosed coverage |
| PARTIAL / FAILED / UNVERIFIED | Native resource failures, unsuccessful request, unavailable report/readback or failed independent assertions, reported distinctly |

Report the actual scheduler/report result. If an independent identity read is
requested, compare only fields the implemented response returns. Neither an
identity-only response nor a missing report proves every requested resource
effect, a no-op, or an absent submission.

## Consolidated Findings

Combine actual option/payload errors and observed native job/read failures into
one concise report, keeping each established cause and affected request distinct.
Deduplicate an evidenced shared runtime cause rather than presenting repeated
errors. Ask only for a genuinely missing business choice; runtime transport and
request reconciliation stay with the owning implementation/core workflow.
Do not fabricate resource changes, successful reads or target population facts.

## Operational Policies

| Policy | Contract |
|---|---|
| Preflight | Exact task/target/job, four STRING Y/N arguments, full scope/default disclosure, supported owner and current immutable runtime approval |
| Retry | No task-level mutation retry; core owns its permitted auth/transport policy. Unknown acceptance requires reconciliation |
| Timeout | Use the core owner's bounded wait/poll options; return request/job/target, last state, elapsed wait and one resume action |
| Diagnostics | Preserve native status/log/report and relevant related request evidence when available; classify unavailable output separately |
| Recovery | No automatic rollback, duplicate index job or private adapter. Prepare a new exact approved corrective request only after reconciliation |
| Native scope | No person/condition selector; the process applies enabled conditions and native HCM/resource rules itself |

## Oracle Guidance

- [Manage maintenance conditions, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/manage-maintenance-conditions-for-project-enterprise-labor.html)
- [Set up conditions and import HCM person, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/set-up-conditions-and-import-hcm-person.html)
- [Project enterprise labor resources report, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/project-enterprise-labor-resources-report.html)

The exact 27A maintenance topic was unavailable; 26D was the latest accessible
topic verified during authoring. The broad public overview and the four-choice
task contract have different detail levels; retain the distinct personal and
additional update choices shown above. Offline checks do not establish a target
submission, native business effects, or independent UI acceptance.
