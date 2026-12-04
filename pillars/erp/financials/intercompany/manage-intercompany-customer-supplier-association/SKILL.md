---
skill_id: "erp.financials.intercompany.manage-intercompany-customer-supplier-association"
name: "Manage Intercompany Customer Supplier Association Setup Task Guidance"
description: "Plans Intercompany customer/supplier assignments, validates identities and native-package safeguards, and delegates approved FSM migration through shared/Core services."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION"
task_name: "Manage Intercompany Customer Supplier Association"
parent_skill_id: "erp.financials.intercompany"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.6.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "fusion_environment_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-customer-supplier-association/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-customer-supplier-association/current/"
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
  - "Writes project plans, validation results, sanitized run records and token usage through declared Core project services."
  - "Delegates authorized setup export and import to shared/Core workflows after their prerequisites and approval gates."
required_privileges:
  - "Project workspace access; actual Fusion task export/import and lookup privileges must be verified by the selected shared/Core workflow. No specific role membership is presumed sufficient."
---

# Manage Intercompany Customer Supplier Association Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Intercompany Customer Supplier Association` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION`
- task_name: `Manage Intercompany Customer Supplier Association`
- parent_skill_id: `erp.financials.intercompany`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Intercompany`
- functional_area_code: `FIN_INTERCOMPANY_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Branch Execution Contract

Use [the Intercompany Data Loader handoff](../references/data-loader-handoff.md)
for preflight, rule evaluation, preview, approval-envelope persistence and
immutable-artifact submission on this branch. Task resources own domain rules;
Core owns execution and approval. These tasks use native FSM packages and GET
reference reads, with no ApplCore write operation.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Intercompany Customer Supplier Association` under `Intercompany`.

## Setup Task Metadata

- Task name: `Manage Intercompany Customer Supplier Association`
- Task code: `FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION`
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

- Offering: `Financials`
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Intercompany Customer Supplier Association`
- Setup task code: `FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION`




## Task-Specific Execution Contract

Review owners: ERP Financials Intercompany pillar lead/SME, FSCR A-Team/core
reviewer and FSCR QA under the repository contribution rules.

“Manage Intercompany Customer Supplier Assignments” is the business label for
this catalog task, whose canonical name is **Manage Intercompany Customer
Supplier Association**. Keep the exact task code above in all routing.
The native FSM object FUN_IC_CUST_SUPP_MAP is evidence, not a Data Loader REST
businessObject: leave the manifest businessObject empty for FSM routing.

Maintain associations only. Customer accounts, suppliers, legal entities and
intercompany organizations must resolve through their owning workflows. This
skill maintains assignments only; master/site maintenance and invoice
certification require separately selected owning workflows.

Begin implementation execution at router/implementation-router/SKILL.md. Select
the existing project, environment and Run Book task before any external call.
Authoring this skill does not authorize a Fusion call. Preserve selected
environment/authentication decisions; unsupported routes block rather than
switching to a browser, direct SOAP, direct REST mutation or a local loader.

### Read Order

1. [Operation and evidence guide](references/operation-and-evidence-guide.md).
2. [Source evidence and release limits](references/association-source-evidence.md).
3. [Input validation](ora-resource/ora_input_validation.md).
4. [Reference lookups](ora-resource/ora_reference_lookups.md).
5. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
6. [Default handling](ora-resource/ora_defaulting_rules.md).
7. [Design enforcement](ora-resource/ora_design_enforcement.md).
8. [Failure handling](ora-resource/ora_error_handling.md).

Use the compiled ora-resource/ora_rule_registry.json through
[Task Hook](../../../../../core/data-loader/task-hook/SKILL.md) and the
[task-rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md).
Read the execution guide selected by the Core plan. A planned graph permits
rule evaluation; it does not prove that runtime evidence or native import passed.

### Identity and Business Direction

This skill validates assignment definitions and native migration only.
Evaluate all six ordered Core rule resources; every applicable identity, scope,
package, baseline, native-compatibility, DFF and approval check remains mandatory.
A known native rejection or unresolved assignment check remains blocking.

Resolve one legal entity plus an explicit organization scope: all organizations
(native null organization) or one exact intercompany organization. Omission is
not consent to all-organizations scope. The generated map ID is not a new-input
requirement. Customer and supplier references are values, not components to add
to the legal-entity/organization identity.

Resolve these scope references with legalEntitiesLOV and, for an explicitly
selected organization, intercompanyOrganizationsLOV through the governed Core
REST client. Follow the [Organizations task lookup pattern](../manage-intercompany-organizations/ora-resource/ora_reference_lookups.md)
and this task's Scope LOV Contract. A unique exact legal-entity name resolves
without prompting for an identifier; identifier-only CSV input is also valid.
Verify the organization's legal-entity identifier/name linkage, and retain
internal IDs as evidence rather than inventing CSV ID columns. All-organizations
scope skips the organization lookup only. This reference reuse does not run or
authorize organization maintenance.

Resolve assigned customers with the 26D customerAccountSitesLOV contract and
suppliers with suppliersLOV, as declared in the reference rules. Deduplicate
customer site rows by CustomerAccountId before deciding account uniqueness.
CustomerName from this site LOV maps to native PartyName; AccountDescription
maps to AccountName. SupplierId maps to native VendorId evidence, not
SupplierPartyId. Retain returned supplier status as an observation; account
and supplier matching establishes identity only.

The development entity includes organization-scoped mappings and bypasses older
supplier-scope restrictions. Do not extrapolate this to a deployed target.
Require target-version/package evidence for organization-scoped suppliers; no
blanket rejection based on the older message name, and no silent acceptance
based on development source. See the source evidence for this discrepancy.

### Export and Preparation

Route export through shared.setup-export.task-level-export with this exact task.
Use template mode for format requests and populated data mode only when existing
values are requested. Complete that workflow's identity, privilege, catalog,
authentication and approval checks. Keep original ZIPs under
project/{project_id}/exports/financials/intercompany/manage-intercompany-customer-supplier-association/.
Resolve canonical paths beneath the selected project; never use a source-code
sample's temporary filename as a destination.

A current populated target export is required for collision checks, updates,
cross-entity reuse checks and complete-definition comparison. A blank template
cannot prove absence or supply omitted update values. Preserve the original;
prepare a separate, scoped copy only after the physical contract is verified.
Do not import unrelated baseline rows or claim an LOV covers DFFs/audit data.

The developer-supplied same-task package reviewed on 2026-11-18 verifies one
33-column CSV and its metadata; see the Verified Package Contract in the
reference rules. The CSV and metadata XML orders differ: bind fields by exact
name and metadata type, never by shared position. This establishes the physical
contract, not target compatibility or native operation success. Create/update
still require applicable assignment identity, target and package evidence.
`resolve_iccs_native_readiness` retains organization-supplier compatibility and
applicable DFF guards. Preserve omitted
update values by preparing complete supported rows from the current baseline;
do not depend on undocumented sparse-row or blank/null adapter behavior.
Explicit clearing remains unsupported. Never borrow Receivables columns.

### Validation, Approval and Verification

For an explicit unchanged native roundtrip using the user-selected assignment
LOV, follow the reference rules' assignment-resource validation contract and
evaluate the pure task-local comparison against CSV inspected from the immutable artifact and current
read receipts. Keep identity comparison and complete native-baseline evidence
distinct in the Core findings. An identity-only comparison does not satisfy the
remaining assignment gates or authorize submission.

Use shared validators for general artifact checks; task resources own domain
rules. Evaluate the immutable Core-preflight artifact and current authorized
receipts. Resolve every applicable identity, package, collision, DFF and native
readiness check. Missing evidence and known native failures block; a sibling
task's delegation does not waive assignment checks.

Follow the [Intercompany Data Loader handoff](../references/data-loader-handoff.md)
with the generated task context, exact task name and positive sequence. After
preflight, evaluate Task Hook's six ordered resources and build its preview.
Keep task notices outside Core's approval report. Obtain the one contextual
approval, then call Task Hook's approval and archive-verification commands.
Persist and pass its returned envelope unchanged. Changes to payload,
environment or scope restart validation and approval.

Return accepted initiation immediately; do not automatically poll or replay an
uncertain submission. A later user-requested status/verification uses Core's
declared route. Retrieve available logs, preserve partial failures and reconcile
an authorized post-import export against exact requested keys and business
fields. Neither HTTP acceptance nor a job's top-level status alone proves every
row succeeded. Report comparison coverage and exclusions explicitly.

Delete, identity rename, explicit clearing, native XML execution and standalone
REST writes have no execution contract here. Stop these requests with the
owning workflow/contract gap. Omission of a row never means deletion.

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

Use the parent functional-area skill `erp.financials.intercompany` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
