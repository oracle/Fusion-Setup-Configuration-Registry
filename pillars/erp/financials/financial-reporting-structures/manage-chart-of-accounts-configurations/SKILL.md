---
skill_id: "erp.financials.financial-reporting-structures.manage-chart-of-accounts-configurations"
name: "Manage Chart of Accounts Configurations Setup Task Guidance"
description: "Creates new segment value security policy definitions, assigns existing policies to users, or creates and then assigns policies in one request; validates and maps FSM CSV rows, resolves roles and value sets through REST, conditionally checks verified hierarchy metadata, and routes import through Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "ORA_MANAGE_COA_CONFIG"
task_name: "Manage Chart of Accounts Configurations"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.2.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "assignment_requests"
  - "policy_requests"
  - "operation (create_policy, assign_policy or create_and_assign_policy)"
  - "optional verified CoA or hierarchy metadata evidence"
  - "fusion_environment_context"
  - "run_date_and_business_timezone"
  - "baseline_snapshot_and_proposed_row_keys"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "normalized_assignment_rows"
  - "assignment_import_package"
  - "assignment_verification_result"
  - "combined_request_result and resume_context when both actions are requested"
  - "normalized_policy_rows"
  - "policy_import_package"
  - "policy_definition_and_grant_verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-configurations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-configurations/current/"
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
  - "Reads declared user, role, value-set, value and security-context resources through the shared REST client; conditional CoA/hierarchy nodes locally check upstream verified metadata; no database executor is shipped."
  - "Delegates task export to shared.setup-export.task-level-export and writes proposed policy or assignment artifacts under the active project."
  - "Delegates authorized policy-definition or assignment import to core.data-loader. Policy creation may subsequently create security grants through Fusion background processing; no role membership or enforcement-mode changes are performed."
required_privileges:
  - "Read the selected Fusion environment's user accounts, roles, value sets, values and applicable security-context LOV."
  - "A separately selected authorized metadata route must supply verified CoA/hierarchy evidence when needed."
  - "Export and import ORA_MANAGE_COA_CONFIG setup data through the selected shared export and Data Loader services."
oracle_supplied_guidance_files:
  - purpose: "Policy and assignment input/output contracts"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Policy, role, value-set, value, operator, hierarchy and assignment-context resolution"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Optional date and technical-field defaults"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Policy-condition and assignment design rules"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Completed dependency-evidence checks"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Results, diagnostics and recovery"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Policy creation extended and direct CSV import tested for all nine operators and multi-condition policies on a 27.04 target; conditional CoA/hierarchy validation requires upstream verified metadata; grant processing is asynchronous. Assignment role scope remains REST-only."
---

# Manage Chart of Accounts Configurations Setup Task Guidance

## Purpose

Support three user-request modes within ORA_MANAGE_COA_CONFIG:

- **create_policy:** create a new policy definition from Rules worksheet fields,
  including one or more conditions, using ORA_SEG_VAL_SECURITY_POLICIES.csv.
- **assign_policy:** assign an existing policy to a specific user using
  ORA_SEG_VAL_SECURITY_ASSIGNMENT.csv; recognize exact existing assignments.
- **create_and_assign_policy:** accept policy and assignment inputs together;
  create and verify the policy definition, then assign it and verify the
  assignment. Blank grant/status does not block the assignment pass. The user
  can request both in one message.

Policy-only requests require no user, business function, security context or
access level and do not start an assignment. Assignment-only requests require
no operator, operands, tree/version or policy-creation dates and never create a
missing policy. Combined requests require both input sets. Shared policy name
and value set identify the same policy; role/date inputs apply to both actions
only when the user clearly supplied them for both. Otherwise keep each action's
inputs separate and ask only for the missing values.

A message or structured rows are sufficient; Excel is optional. Policy creation
supports the template's nine operators. Value set, role and exact account-value
checks use REST. CoA/Segment context and hierarchy/version/parent checks require
verified same-target metadata from a separately authorized runbook step. The
tested SELECT queries are documented here; no generic DB executor is added.
Nonhierarchical creation with an explicit value set has no database dependency.

For assignments, resolve the supplied role through rolesLOV and write its
RoleCode to RoleCommonName. Do not compare it with policy CSV roles or query
user-role membership. Policy existence and effectivity remain separate checks.
This existing user-selected assignment validation scope is unchanged.

Existing-policy edits, condition deletion or augmentation, assignment changes,
all-users grants, role provisioning and enforcement-mode changes remain outside
scope. Do not use the older GL_MANAGE_SEGMENT_VALUE_SECURITY_RULES CSV contract.

Review ownership: ERP Financials pillar lead, security SME, and FSCR QA.

## Setup Task Skill Contract

- task_code: `ORA_MANAGE_COA_CONFIG`
- task_name: `Manage Chart of Accounts Configurations`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Chart of Accounts Configurations` under `Financial Reporting Structures`.

For example: create a new Equal to policy for a value set, role, account value
and date interval; or assign an existing policy to a named user for General Ledger, a
named data access set, Read and write access, and a specified future start date.
Accept a message, a structured row, or rows from the Rules or Rule Assignments worksheet.
An Excel attachment is not required. Do not invent missing mandatory inputs.
For a combined request, read the combined-mode section of the policy CSV contract.

## Read Order and Task Plan

1. Read the selected action's [policy CSV contract](references/fsm-policy-contract.md)
   or [assignment CSV contract](references/fsm-assignment-contract.md). Use the
   policy contract's common delta-only package rules for both actions.
2. Read [the compiled registry](ora-resource/ora_rule_registry.json) and the
   Task Nodes tables in its declared source files; follow only the selected
   branch, applying each node once after its prerequisites and recording its
   result before taking the corresponding transition.
3. Select only `ORA_MANAGE_COA_CONFIG`. Validate the registry against its
   current Task Nodes and source tables. The start node is SVS.OPERATION; require
   ready task/node metadata, unique IDs, existing forward transitions,
   satisfied prerequisites, and consistent resolver definitions. Source line
   numbers are navigation hints, not evidence of agreement.
4. Read [error handling](ora-resource/ora_error_handling.md) before external
   work and the owning source file before each reached node. Each lookup node
   names its one resolver in the Task Nodes table. Run only that resolver.
5. The authoring planner may verify graph freshness; a runtime host may make
   the equivalent source-and-graph validation without invoking authoring tools.
   Persist the result as setup_task_plan with exact task identity, checked
   sources, readiness, and start node. Stop on stale or incomplete contracts.

Source details and release boundaries are in
[source evidence](references/source-evidence.md).

## Setup Task Metadata

- Task name: `Manage Chart of Accounts Configurations`
- Task code: `ORA_MANAGE_COA_CONFIG`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Enter through the implementation router and the selected project/runbook.
   Resolve environment, project, privileges and current authorization using
   core services. Bind the run date to the target business timezone; do not
   hardcode the authoring date or use the workstation date silently. Check the
   requested input shape and mandatory values before acquiring an export;
   classify the user mode and check all mandatory fields for that mode before
   mutation. For combined mode, validate both input shapes before creating the
   policy. The runbook supplies one pass_operation (create_policy or assign_policy)
   to SVS.OPERATION; standalone mode uses its own operation. Complete the pass's
   input gate once baseline context is available. Do not silently create a missing
   assignment policy.
2. Reuse a fresh, verified target export or obtain one through
   `shared.setup-export.task-level-export` for `ORA_MANAGE_COA_CONFIG`. Store it
   under `project/{project_id}/exports/`. A supplied export from another
   environment is schema evidence only. Complete the export service's own
   checks before it performs any external operation.
3. Follow SVS.OPERATION into the assignment or policy branch for each requested
   action. Policy conditions are validated together as one policy group.
   Use `core.fusion-api.rest-api-client` for live lookup nodes, after core
   authentication. Supply verified metadata through a separately selected upstream route before
   policy context/tree nodes. Those local dependency nodes only check evidence;
   they never invoke a database connection. Local CSV and static mappings stay local. Validate output
   shape with `shared.validation.setup-data-validator` and resolved references
   with `shared.validation.reference-data-validator`.
4. On SVSA.READY or SVSP.READY, prepare only requested new rows in the selected
   CSV. Keep other known CSVs header-only and metadata unchanged. Retain all
   existing target data separately in the immutable baseline for verification.
   On the branch NOOP terminal, omit the exact existing definition/assignment.
   Block a batch containing invalid rows; do not silently submit a subset.
5. Hand the immutable proposed FSM package, exact task identity, environment,
   sequence and project task-context binding to `core.data-loader`. Use its
   persistent load session, Task Hook, preview and authorization workflow.
   Do not bypass it with a direct import POST. During Task Hook, validate the
   captured source supplied by the loader; do not reopen changed input files.
   Carry the retained baseline snapshot/fingerprint and proposed row keys in
   runbook context. Verify unchanged baseline rows separately; apply creation
   rules only to the requested delta. If that context is unavailable, stop
   instead of interpreting every historic assignment as a new request.
   Task Hook defaults are comparison/validation only: a mismatch requires a
   newly prepared artifact and session, not an in-place edit after capture.
6. Follow the loader's accepted-initiation/status contract. Accepted initiation
   is not completed import. At the subsequent status/verification stage, require
   terminal success and re-export through the declared export route. Compare
   exact requested policy/assignment values before reporting verified completion.
   For policy creation, report grant readiness separately from imported definition;
   blank status/grant means pending background processing, not a reason to reimport. Record partial
   success and missing rows explicitly. Never resubmit an uncertain load.

The task graph validates readiness and returns to the runbook. Neither READY terminal
means that an import occurred. Effective user access also
depends on configured business-function enforcement and the user's context
data access. Report those separately when not established by the project;
object-existence lookups do not prove them and this skill does not grant them.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Financial Reporting Structures`
- Setup task name: `Manage Chart of Accounts Configurations`
- Setup task code: `ORA_MANAGE_COA_CONFIG`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `assignment_requests`: nine mandatory business values, including Role Name
  or an explicit role code, plus optional End Date, as described in the CSV contract.
- `policy_requests`: Rules worksheet fields and all conditions for each policy,
  described in the policy CSV contract.
- `operation`: create_policy, assign_policy or create_and_assign_policy; infer
  it from unambiguous user intent when no structured operation is supplied.
- `pass_operation`: internal runbook selection, not additional user input.
  Combined mode runs create_policy first, then assign_policy after policy-definition
  readback, without waiting for blank grant/status fields to be populated. Each
  pass starts at SVS.OPERATION and retains its own load/verification record.
  Resume a completed policy pass at assignment validation, not at creation.
- `optional verified metadata evidence`: needed only for supplied CoA/Segment
  context or hierarchy operators. A separately selected upstream route supplies
  it under the metadata contract; no credentials in project artifacts.
- `fusion_environment_context`: selected environment and active runbook binding.
- `run_date_and_business_timezone`: current execution date and its timezone.
- `baseline_snapshot_and_proposed_row_keys`: retained baseline evidence and
  exact row identities for validating the proposed delta during Task Hook.

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `normalized_assignment_rows`, `assignment_import_package`, and
  `assignment_verification_result` under this task's project artifact directory.
- `normalized_policy_rows`, `policy_import_package`, and
  `policy_definition_and_grant_verification_result`, with definition and grant states separate.
- For combined mode, `combined_request_result` and `resume_context` containing
  separate policy/assignment outcomes, current stage, request fingerprint and
  permitted evidence references. Complete only after both requested actions
  have verified outcomes. Assignment failure leaves the combined request
  incomplete; pending grant processing alone does not. Report grant processing
  and effective user access separately from record-creation completion.

## Execution and Recovery

Preflight task/catalog identity, export environment and release, required CSV
members, exact selected-action CSV header, safe ZIP paths, inputs, reference access,
project output paths and loader binding before any change. The rule graph has
no Fusion write action. All mutations follow the selected core/shared service's
current authorization contract; do not introduce a second approval for the same
Data Loader operation or treat a repository rule as authorization.

Use [task error handling](ora-resource/ora_error_handling.md) for failure classes,
bounded read recovery, timeout reporting and redaction. Use a 300-second export
polling window with 5-second intervals where the export service supports those
options. On timeout retain the process reference and stop; do not create another
export or import. Loader status is requested through its existing status path.
Rollback is not automatic: policy/assignment removal or end-dating is outside scope.

Persist plans, normalized rows, proposed packages, rule results and verification
artifacts only in the active project workspace. Before reading or writing, validate
canonical paths against the approved input roots or active project destination;
reject traversal, symlinks, archive links and unintended overwrites. Inspect
supplied workbooks as data only; never execute macros, embedded objects, formulas
or external links. Keep credentials and OAuth caches outside the repository. Diagnostics contain redacted evidence references,
stage, failure class, task/environment, last status, errors and a safe next action.
Keep protected lookup identifiers in memory unless the owning core service's
approved audit contract explicitly requires them. Register artifacts and record
skill runs and token usage through the declared project services.

## Implementation Notes

Use the parent functional-area skill `erp.financials.financial-reporting-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
