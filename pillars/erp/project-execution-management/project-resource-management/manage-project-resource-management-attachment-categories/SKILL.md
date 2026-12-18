---
skill_id: erp.project-execution-management.project-resource-management.manage-project-resource-management-attachment-categories
name: Manage Project Resource Management Attachment Categories Setup Task Guidance
description: Provides task-specific setup guidance for Manage Project Resource Management Attachment Categories under the Project Resource Management functional area.
layer: pillar
pillar: ERP
offering: Project Execution Management
functional_area: Project Resource Management
functional_area_code: PJT_PJR_DEPOLYED
task_code: ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES
task_name: Manage Project Resource Management Attachment Categories
parent_skill_id: erp.project-execution-management.project-resource-management
available_flag: Y
export_import_supported_flag: Y
csv_export_import_supported_flag: Y
dataloader_import_mode: FSM
businessObject: ''
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: import
execution_mode: hybrid
owner_team: ERP project execution management pillar team
version: 0.1.1
inputs:
  - implementation_objective
  - project_context
  - setup_task_scope
  - setup_data_artifacts
outputs:
  - setup_task_plan
  - setup_data_routing
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
depends_on:
  - shared.setup-export.task-level-export
  - shared.validation.setup-data-validator
  - shared.validation.reference-data-validator
  - core.data-loader
  - core.runbook
  - core.fusion-api.rest-api-client
uses_core:
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: per_skill_run
  artifact_type: token_usage_record
  default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
  estimation_method: chars/4 estimate unless exact tokenizer or API accounting is available
  required_fields:
    - activity_start_time
    - skill_id
    - task
    - trigger
    - artifacts_written
    - files_read
    - estimated_input_tokens
    - estimated_output_tokens
    - estimated_total_tokens
    - estimation_method
    - notes
state_updates:
  - setup_task_sequence
  - configuration_blueprints
  - validation_results
  - token_usage_records
workspace_outputs:
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-attachment-categories/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-attachment-categories/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - Current Oracle Fusion Cloud release
side_effects:
  - Delegates approved custom category creation, mutable-field updates and explicit entity associations to native FSM through core.data-loader.
  - Delegates task exports and durable project artifacts to their declared owners.
required_privileges:
  - Authorized access to the exact target setup task, native export/import and reference readers.
  - Active Run Book and Data Loader execution privileges for an approved import.
---

# Manage Project Resource Management Attachment Categories Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Resource Management Attachment Categories` under `Project Resource Management`.

## Setup Task Skill Contract

- task_code: `ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES`
- task_name: `Manage Project Resource Management Attachment Categories`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Resource Management Attachment Categories` under `Project Resource Management`.

## Setup Task Metadata

- Task name: `Manage Project Resource Management Attachment Categories`
- Task code: `ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES`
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
- Setup task name: `Manage Project Resource Management Attachment Categories`
- Setup task code: `ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES`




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

## Review ownership

ERP Project Resource Management and attachment administration owners review business scope;
the responsible Pillar Development Lead/SME and FSCR A-Team/core reviewer own
merge review under repository governance.

## Reviewed business scope

Create custom attachment categories; update nonblank UserName and Description
under an unchanged CategoryName; add explicit associations to existing entities and reuse
matching pairs. Do not delete, rename a code, move module/application, change
seeded or protection-unknown rows, create entities, or edit existing mapping
fields. Association omission never requests deletion. This task configures
categories; it does not upload attachments or grant attachment access.

Production creation and UserName updates remain held until an isolated native
display-name conflict test qualifies the target behavior. Description clearing
is excluded from this version: reject explicit blank/null Description before
native preparation. Any future clearing support requires separate design review
and isolated target acceptance. These holds do not block the
controlled non-production happy path. Preserve exact requested text: a native
suffixed or truncated UserName is a business mismatch, even after job success.

## Read order and rule execution

Read [Data Loader's task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md),
this manifest, ora-resource/ora_rule_registry.json and the owner's returned ready
task plan, then every reachable source anchor. Load these task-owned sources:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults and preservation](ora-resource/ora_defaulting_rules.md)
5. [Design gates](ora-resource/ora_design_enforcement.md)
6. [Error handling and execution boundary](ora-resource/ora_error_handling.md)

The graph validates task rules and returns them to the invoking owner. Its
success terminal means rules satisfied, not configuration loaded. Runbooks own
inputs and payload preparation; Data Loader owns validation, captured native
source, final preview, approval and submission. Never call core Python functions,
use a task-local importer, or substitute a browser for a missing runtime route.

## Native FSM handoff

Resolve the exact active project, target, Run Book task and sequence through
core.runbook. Do not fabricate a task context or reuse another task's context.
Use shared.setup-export.task-level-export for the current task template and
baseline exports; retain native metadata. Required native members, in order:

- FND_APP_ATTACHMENT_CATEGORY.csv: CategoryName key; creation requires explicit
  registered PJR ApplicationId (`10040`), verified ModuleId and UserName;
  Description is optional. Verify the registered application ID and eligible
  module using `ora-resource/ora_reference_lookups.md` before every create.
- ORA_FND_APP_ATTACHMENT_CATEGORY.csv: CategoryName, EntityName and resolved
  ModuleId for a new explicit pair. Reuse matching pairs without mutation.
- ASM_SETUP_CSV_METADATA.xml: preserve the target task template metadata.

Omit whole audit/identity columns, including CategoryId and source target IDs.
Preserve metadata aliases and category-before-mapping sequence. Never add an
entity file. For a narrow update omit whole ApplicationId/ModuleId columns;
include only CategoryName and requested mutable columns. Do not mix omitted and
clear intentions under a shared header: split column sets or use verified
explicit preserved values. Included blank cells request null in the native
format, but this skill rejects Description clearing before native preparation.
Whitespace-only
text is not a preservation marker.

Use Core Data Loader's retained preflight for the native source and genuine
task context. Evaluate the planned graph against the exact Core-prepared
immutable ZIP before preview. Supply the evaluated ordered ruleResults and
finalData.archiveSha256 to public Task Hook build-data-load-preview. Display
the owning preview verbatim and await its required contextual approval.
Use approve-data-load-preview, then verify-approved-data-load-archive on the
same final ZIP. Pass its unchanged taskValidationEnvelope to the approved
retained-preflight submission. Do not rebuild or reevaluate original sources
after approval. Return initiation immediately; status is a separate later
request using the accepted native request identifiers. No automatic polling
or second approval layer is added by this task.

## Channel boundary

FSM is the selected import/export channel; CSV is its native package format.
REST supplies only the declared references and FSM transport. The qualified
category API is GET-only for this contract. ESS may support native processing,
but no separate ESS import is selected. FBDI and HDL have no corresponding
registered category-definition/mapping object in this qualified task contract;
do not substitute transaction attachment interfaces.

## Verification and completion

After a terminal process result, independently export current task definitions
and mappings and apply the exact-key/category-entity and module readers. Verify
CategoryName, target CategoryId where exposed, exact UserName, Description,
ApplicationId, ModuleId and every requested pair. Compare unaffected fields and
unrelated pairs with the baseline. A valid existing code omitted from definition
exports is protection-unknown and blocks update; empty task-scoped exports are
not proof of global absence. The mapping API is not a complete definition reader
and does not return Description, ApplicationId or creator protection.

When using the offline noship readback comparator, include the independently
resolved expected ModuleId on every requested association, including new pairs.
Pair existence alone does not verify association ownership. Reject malformed
quoted CSV rather than accepting a partially parsed record. This comparator
qualifies exported evidence only; it is not an importer or a live reference reader.

Classify each requested record as created, updated, reused, failed or unknown.
Report ALREADY_MATCHES only after matching full requested state; do not submit
an unnecessary import. Distinguish failed job, partial commits and uncertain
outcome. Reconcile using the original process identity before a corrective
operation; no package-wide rollback or safe replay is assumed. Attachment page
visibility/security needs the intended business page and role verification.

## Diagnostics, recovery and persistence

Redact credentials, tokens, private keys, authorization headers and sensitive
payload values from every diagnostic. Never print secrets or raw token caches.

Preflight input shape, exact catalog/task/environment, reader eligibility,
privileges, current template/member/header shape, reference/protection evidence,
workspace destination and the owning execution approval. Classify failures as
input validation, catalog mismatch, auth/authz, transport/environment, Fusion API,
process timeout, process failed, artifact persistence or approval blocker.
Delegate authentication and status to their owners. No live POST/import retry
without reconciled state and new approval; only owner-supported read/auth retries
are permitted. On timeout report environment, task, original process/request,
last status and elapsed wait, with the supported next check of the same native request.
No compensating deletion is supported. Retain partial successes and errors.

Persist durable task outcomes through declared project services under the
manifest workspace outputs and state/runs; exports belong in the project's
exports folder and remain untracked. Retain only Core-prescribed preflight,
validation and outcome artifacts in the project. Persist and pass the returned
taskValidationEnvelope unchanged as prescribed by Core; never reconstruct
preview or approval fields. Never persist credentials, tokens, private
keys, authorization headers or sensitive raw diagnostics. Track token usage.

## Synthetic happy-path request

Create one unique custom category XX_PJR_DOC_REVIEW in the selected non-production
target, with UserName Project Resource Management Review, an explicitly verified application
and eligible Project Resource Management module, and one explicit existing page entity.
Omit Description. Expect exact saved values and pair, with unrelated state
preserved. Resolve current references before preview. A planned example, compiled
graph or accepted initiation is not a passed business test.
