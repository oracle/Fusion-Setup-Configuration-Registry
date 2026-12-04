---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.cost-accounting.manage-cost-organization-data-access-for-users"
name: "Manage Cost Organization Data Access for Users Setup Task Guidance"
description: "Manages Cost Organization user data access for SCM Cost Accounting by delegating assignment validation, reads, and approval-gated loads to the existing Manage Data Access for Users skill."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Cost Accounting"
functional_area_code: "CST_DEFINE_COST_MANAGEMENT"
task_code: "ORA_CST_MANAGE_COST_ORG_DATA_ACCESS"
task_name: "Manage Cost Organization Data Access for Users"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.cost-accounting"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "operation"
  - "action"
  - "assignment_records_or_filters"
  - "rest_read_options"
  - "requested_effective_dates"
  - "route"
  - "rest_loader_business_object"
  - "data_loader_request_id_or_ucm_content_id"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "normalized_assignment_specification"
  - "mda_validation_result"
  - "rest_read_result"
  - "data_load_submission_receipt"
  - "data_load_status"
  - "assignment_verification_result"
depends_on:
  - "erp.financials.users-and-security.manage-data-access-for-users"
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
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/cost-accounting/manage-cost-organization-data-access-for-users/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/cost-accounting/manage-cost-organization-data-access-for-users/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/cost-accounting/manage-cost-organization-data-access-for-users/current/"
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
  - "Delegates workflow-selected Fusion reads and artifact preparation to Manage Data Access for Users."
  - "May delegate Cost Organization assignment create/reactivate/deactivate loads through that skill to core.data-loader under its immutable-artifact approval workflow."
  - "May request later load status or assignment verification through the delegated workflow."
required_privileges:
  - "The applicable read, metadata, export, and import privileges declared by Manage Data Access for Users for the selected operation."
---

# Manage Cost Organization Data Access for Users Setup Task Guidance

## Purpose

Provide the Cost Accounting entry point for Cost Organization user data access.
Reuse [Manage Data Access for Users](../../../../erp/financials/users-and-security/manage-data-access-for-users/SKILL.md)
(`erp.financials.users-and-security.manage-data-access-for-users`, MDA) for its
assignment workflow, resources, validation graph, and execution handoffs.
Do not copy its rules or implement a separate Fusion client or loader.

## Setup Task Skill Contract

- task_code: `ORA_CST_MANAGE_COST_ORG_DATA_ACCESS`
- task_name: `Manage Cost Organization Data Access for Users`
- parent_skill_id: `scm.manufacturing-and-supply-chain-materials-management.cost-accounting`
- pillar: `SCM`
- offering: `Manufacturing and Supply Chain Materials Management`
- functional_area: `Cost Accounting`
- functional_area_code: `CST_DEFINE_COST_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use for Cost Organization assignment Grant/Revoke, activation/deactivation,
List/search, Get, Count, and later load status/results/verification. Role
provisioning, other security contexts, and cost organization maintenance are
outside this entry point. Reviewers: SCM Cost Accounting SME and FSCR A-Team/core.

## Setup Task Metadata

- Task name: `Manage Cost Organization Data Access for Users`
- Task code: `ORA_CST_MANAGE_COST_ORG_DATA_ACCESS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not export or import `ORA_CST_MANAGE_COST_ORG_DATA_ACCESS` as an FSM CSV task.
Its generated REST mode and blank business object do not prove Data Loader
registration and do not select the MDA method. Assignment execution uses the
distinct MDA task and its support checks as described below. Do not relabel an
MDA package as an SCM task package or infer CSV support for this task.

## Delegated Assignment Workflow

1. Retain this manifest's SCM offering, functional area, and task code as the
   invoking business scope. Reuse the active project's environment and supplied
   values; this selection already identifies Cost Accounting. Do not ask the
   user to choose an offering again.
2. For mutations, require the requested action, username, role, and exact cost
   organization value for each row. This explicitly selected task supplies the
   context label `Cost Organization` when omitted; retain that source in the
   handoff. Resolve supplied labels through MDA's authoritative Security Context
   Mapping. Conflicting or other contexts require clarification before handoff;
   never replace an explicit context or infer a role from a username. Cost
   Accountant is an example role, not a mandatory role or default username.
3. Invoke MDA explicitly as the execution skill, using its own authoritative
   ERP / Financials / Users and Security scope and task
   `ORA_FUN_MANAGE_DATA_ACCESS_FOR_USERS`. Retain both invoking and executing
   identities in sanitized run evidence. Do not override its manifest, resource
   paths, task code, or Task Hook context with SCM metadata. This is reuse of
   the existing assignment workflow, not execution against the unsupported SCM
   CSV task.
4. Pass operation, original assignment records or filters, action, explicit
   method when supplied, date intent, read options, environment, project, and
   existing artifacts unchanged except for the context binding above. Let MDA's
   Method Selection Policy alone derive the method and original routing count.
   Carry its selection evidence through preparation, Task Hook re-entry, and
   resume. Do not force REST from this manifest's generated mode, silently
   switch methods, or discard scheduled/date-limited intent.
5. Apply the selected MDA validation graph and source resources. MDA owns user,
   role, membership, context resolution, FSM dates/mappings/package preparation,
   REST reconciliation, no-op decisions, loader registration/schema evidence,
   and final-artifact validation. Preserve its current context-value validation
   limitations; this wrapper adds no existence lookup or claim of effective
   application access. A missing dependency or unsupported route blocks work;
   it does not authorize a direct REST call, browser fallback, or another load.
6. Both mutation methods hand off only through MDA to `core.data-loader`.
   Preserve its single immutable preview and approval gate, submission report,
   and recovery rules. Return accepted initiation as processing in progress.
   Later explicit status/results/verification requests reuse the retained
   submission/environment linkage; verify assignment state only under MDA's
   terminal-success contract. Do not automatically poll or resubmit.

Read [MDA's reference lookups](../../../../erp/financials/users-and-security/manage-data-access-for-users/ora-resource/ora_reference_lookups.md)
for the sole context mapping and read contract. Read its
[input validation](../../../../erp/financials/users-and-security/manage-data-access-for-users/ora-resource/ora_input_validation.md)
for method selection and the reached graph/resources before execution.

### Read Scope

For REST collection reads, conjoin the Cost Organization predicate resolved
from MDA's mapping with the complete supplied filter expression, retaining
grouping, user/role/value predicates, windows, fields, and count semantics.
Do not return assignments for other contexts. A Get by ID must establish the
returned assignment belongs to this context before disclosing assignment data;
an ID in another context is outside this task's scope. Do not impose mutation
identity, membership, or date requirements on reads. Preserve MDA's completeness
and exact-versus-estimated count limits.

An FSM export uses the executing MDA task's contract. Do not present a broad
MDA export as a Cost Organization-only deliverable. If that workflow cannot
produce the requested scoped deliverable, report the limitation before export
and obtain revised scope rather than silently exporting unrelated assignments.

## Download Fusion Data Loader Sample

For a selected REST mutation, use MDA's REST Loader Contract to resolve and
verify the exact registered business object first. Delegate sample generation
and final source preparation through MDA to `core.data-loader` using that
verified discriminator and the executing MDA context. Keep the editable sample,
attribute-details workbook, and key-fields workbook together. Metadata retrieval
is read-only and authorizes no upload. Never invoke sample generation with the
blank generated `businessObject` or assume a resource name proves registration.

## Failure Handling and Persistence

Preflight the invoking/executing catalog identities, Cost Organization scope,
environment, privileges, required inputs, artifact paths, and selected MDA
prerequisites before external operations. Propagate MDA's input-validation,
catalog-mismatch, auth/authz, transport/environment, Fusion API, timeout,
process-failed, artifact-persistence, and approval-blocker outcomes. Apply its
bounded read/auth retry rules through the owning core service; this wrapper
adds no write retry, automatic rollback, or fallback. On timeout retain the
environment, operation, executing task, request/process ID, last status, elapsed
wait, and next-check path supplied by the executor.

Persist sanitized scope/handoff evidence, result references, failed or partial
outcomes with an errors array, and run records under the active project using
this manifest's workspace policy. Link executor artifacts in their existing
locations rather than copying sensitive payloads. Keep exports under the
project's `exports/`. Append token usage according to the manifest. Never
persist tokens, credentials, private keys, unredacted assignment payloads, or
unrelated security configuration. Return core Data Loader's authoritative
reports unchanged; explain other outcomes in business terms and distinguish
prepared, submitted, processed, and verified states.

## Golden Scenarios

- Grant `cost.user.example` the supplied `Cost Accountant` role for the supplied
  `Example Cost Organization`: bind the task context, validate membership via
  MDA, and use its method selection and loader approval. Do not provision a role.
- Revoke with requested effective dates: retain date intent for MDA selection
  and validation; do not turn the request into an unscheduled REST change.
- List one user's cost organization assignments: retain the user filter and
  context constraint without asking for a mutation role or effective dates.
- Missing REST loader registration or an unsupported direct SCM CSV request:
  report the blocker without generating a blank-object sample or live call.
- Later load status: reuse the exact submission reference and environment;
  report status without creating another load or claiming access was verified.

## Source Basis

Repository behavior comes from the effective task catalog and the referenced
MDA skill/resources. The wrapper's context restriction and delegation are FSCR
implementation choices. Oracle's latest SCM documentation landing page resolved
to **26D**, verified on **2026-11-12**:

- [Oracle SCM documentation](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/).
- [26D Set Up Cost Accounting](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faims/set-up-cost-accounting.html)
  lists this task for access by provisioned roles in Cost Accounting.
- [26D Manage Data Access for Users](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fammi/manage-data-access-for-users.html)
  illustrates user, role, Cost Organization context, and organization value.
  Its new-installation qualification concerns that guide's generic setup path;
  verify task availability in the target environment rather than treating the
  guide as proof of universal availability or automated CSV/REST support.

## Inputs

Use the manifest inputs. Assignment requests retain MDA's operation-specific
input requirements; read and loader follow-up requests do not require mutation
fields.

## Outputs

Return the applicable manifest outputs and delegated MDA results, including
blockers, partial outcomes, and evidence references. Preparation is not
submission; processing success is distinct from assignment verification.

## Implementation Notes

Use the parent functional-area skill `scm.manufacturing-and-supply-chain-materials-management.cost-accounting` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
