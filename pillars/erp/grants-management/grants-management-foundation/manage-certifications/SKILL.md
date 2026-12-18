---
skill_id: "erp.grants-management.grants-management-foundation.manage-certifications"
name: "Manage Certifications Setup Task Guidance"
description: "Configure and verify Grants Management certification definitions through native FSM CSV, with Name matching, field/date validation, explicit optional clearing and language-text preservation."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_CERTIFICATIONS"
task_name: "Manage Certifications"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.1.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "desired_certification_values_with_field_presence"
  - "authorized_native_baseline_and_language_context"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "certification_validation_result"
  - "native_certification_change_plan"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-certifications/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-certifications/current/"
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
  - "Delegates authorized task-level native exports and approved imports to their owning FSCR workflows."
  - "Changes the approved certification definition fields under the native translation contract."
required_privileges:
  - "Export Import Functional Setups User role and applicable task-specific view/modify privileges."
---

# Manage Certifications Setup Task Guidance

## Purpose

Configure reusable Grants Management certification definitions through native FSM CSV. This skill validates requested fields, reconciles the literal Name against a completed native baseline, preserves unrequested parent and language values, and delegates approved imports and independent verification to the owning workflows. Native-key matching is defined in the reference-lookup contract.

## Setup Task Skill Contract

- task_code: `ORA_GMS_MANAGE_CERTIFICATIONS`
- task_name: `Manage Certifications`
- parent_skill_id: `erp.grants-management.grants-management-foundation`
- pillar: `ERP`
- offering: `Grants Management`
- functional_area: `Grants Management Foundation`
- functional_area_code: `ORA_GMS_GRANTS_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Certifications` under `Grants Management Foundation`.

## Setup Task Metadata

- Task name: `Manage Certifications`
- Task code: `ORA_GMS_MANAGE_CERTIFICATIONS`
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

- Offering: `Grants Management`
- Functional area / Setup Object: `Grants Management Foundation`
- Setup task name: `Manage Certifications`
- Setup task code: `ORA_GMS_MANAGE_CERTIFICATIONS`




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

Use the parent functional-area skill `erp.grants-management.grants-management-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Certification Definition Contract

Maintain the reusable certification definition: Name, Description, From Date
and To Date. Institution, award, project and template assignments and an
existing definition's Name change are separate business requests.

Accept desired values from natural language, a document, a table or a
spreadsheet. Keep the original row references and distinguish omitted fields
from explicit values and explicit clears. Users need not supply an operation
selector. Native FSM creates absent keyed definitions, updates changed matches
and leaves identical matches unchanged. Enforce create-only or update-only only
when the user explicitly requests that restriction, including different
restrictions for different rows. Ordinary “create/configure” wording does not
imply create-only.

Reject duplicate requested definition or language identities by default and hold
the affected package. Consolidate identical business-input rows only when the
user explicitly requests consolidation for that scope, preserving a visible
mapping to every original row. Conflicting values, field presence, restrictions
or language/source-linkage intent require clarification even when consolidation
is requested; never select the first or last value. This permission does not
authorize silently rewriting duplicate rows in a prepared native CSV or changing
an already approved artifact. The input-validation contract owns these checks.

Name is required and limited to 80 characters; Description is optional and
limited to 240. A new definition needs an explicit From Date when creation is
permitted. An explicit update-only request for a confirmed absent Name must
reach the missing-definition restriction result before asking for creation-only
values; it must never request a From Date to create a prohibited definition. An existing
definition retains an omitted field's verified value. Explicit optional
Description/To Date clearing is supported; From Date must retain a value.
The resulting To Date may be empty or on/after From Date, including equality.
Interpret valid unambiguous business dates before native YYYY/MM/DD serialization.

Use the verified native headers and parent links for a parent or existing language row Description change or clear. Preserve every unrequested value and source link.

### Translation handling

Use the [native translation contract](ora-resource/ora_reference_lookups.md#native-translation-handling). During Create, resolve the target language catalog only when verifying generated translations or when the qualified native mapping needs a source code. Use a header-only translation member where task and target evidence supports it. An explicit source row is a separately qualified create fallback. For Update, use the exact saved language row and verified native headers and parent links for an explicitly requested supported text change. Keep identifiers and source links fixed, preserve unrequested values, and verify the results against a fresh populated FSM export.

## Task Rule Read Order

Use the task-rule execution guide supplied by the invoking Data Loader Task
Hook, followed by the compiled task registry and its reachable source anchors.
The rule sources are:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Native reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Resulting values](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Results and issues](ora-resource/ora_error_handling.md).
7. [Compiled task registry](ora-resource/ora_rule_registry.json).

## Definition Workflow

1. Resolve the user's business goal and the invoking workflow's task,
   environment, language and authorized read scope. Reuse its authoritative
   project_id and initialized selected project root; missing, conflicting or
   uninitialized project context stops the affected work with CRT.MISSING_CONTEXT.
   Return the issue to the invoking workflow without guessing a project,
   creating one or asking the user to repeat known project or operation intent.
   For inspection, obtain
   only the requested observations; no configuration package is submitted.
2. Request the current native task schema and a complete authorized populated
   baseline through `shared.setup-export.task-level-export`, explicitly
   selecting setup data when a baseline is needed. A header-only template is
   schema evidence. Confirm actual acquisition scope/completion; a Name filter
   may not limit the returned task package. Apply the project destination
   contract in the reference-lookup rules before acquisition and on resume.
   Export ZIPs and export logs belong only beneath the bound project's
   project/{project_id}/exports/ directory. Require the owning workflow's
   canonical destination checks; no output override may widen its selected scope.
   Preserve the native package contract.
3. Evaluate the local native-artifact resolver results and task rules. Match
   full Names without normalization; hold unresolved key variants rather than
   guessing whether they create or update. Complete zero is an ordinary create
   category; failed or partial lookup is not absence. Derive the resulting
   parent and affected language values, retaining unrequested values and
   explicit clear/source-linkage intent.
4. Return a structured change plan to the invoking runbook: original row
   references, task/environment, requested restrictions, current/resulting
   fields, expected language effects and exact native member/field mapping.
   The runbook owns native source preparation. Use full headers, unchanged ASM metadata and both CSV members. Include the
   rows required by the native translation plan. An empty included
   optional cell means clear, not unchanged.
5. Delegate source validation and immutable archive preparation to
   `core.data-loader`. Its Task Hook evaluates this task's rules for the exact
   final source before rendering the owning workflow's approval feedback.
   Recheck the selected project and owning-workflow destination evidence at
   preparation/handoff; missing or refused checks stop the affected operation.
   Evidence uses only that project's owner-declared locations. Preserve Data
   Loader's in-memory/session-material restrictions: do not create extra payload,
   preview or approval copies to satisfy this destination policy.
   `CRT.READY` means task validation is ready for that handoff, not that a
   configuration was executed or an approval granted.
6. Continue through Data Loader's current documented preview, approval,
   exact-artifact submission and response contract. A changed artifact or
   approved scope returns through its owning validation/approval workflow.
   For project-backed work retain its active Run Book; use its declared
   standalone mode only for an explicitly standalone request. Keep the
   selected task identity throughout either route.
7. When execution and verification are requested, use the owning Data Loader
   status/error/process-log workflow and a fresh completed native export to
   compare all intended parent and language values and preserved records.
   Record whether an import actually ran. Accepted initiation, terminal job
   status and independently verified business completion are separate results.
8. Return the actual outcome and hand durable evidence to the invoking project
   workflow's artifact/state services. On uncertainty, stop dependent changes
   and follow the owning status/reconciliation workflow before any retry.

## Validation and Result Contract

Return machine-readable `certification_validation_result` with task code/name,
phase, current/terminal rule, completed outcomes, original row references,
validated resulting fields, native contract, language effects, consolidated
issues, verified side effects, next action and resume context. Configuration
validation returns `READY_FOR_DATA_LOADER`; complete inspection returns
`OBSERVED`; blocked validation returns `ISSUES`. A saved-state completion is
reported only after the owning import and independent readback both verify it.

Each issue includes its stable CRT code, original fields/rows, observed cause,
owner, next action and user action. Consolidate independent blockers once and
deduplicate a common root cause. Mark dependent checks **Not assessed**. Ask
the user only for genuinely missing business values or an explicit restriction
decision; implementation-owned lookup, contract or verification failures keep
the supplied data intact.

## Workflow-Owned Execution Controls

The reference-lookup destination rules own the task's acquisition and evidence
location contract. Use supported export and artifact/state workflows or their
documented public entry points for writes. Do not call internal framework Python
functions, add a task-local writer/export adapter, fabricate a validation result
or repeat an import to repair evidence. Instructions and offline checks establish
the task contract; they do not prove operating-system-level enforcement or repair
a shared writer. Record any provider implementation issue separately with its
owner; an actual owner-workflow refusal still stops affected execution.

Use the selected workflows' environment, access, immutable-artifact approval,
timeouts, diagnostic retention, redaction and reconciliation contracts. Retain
their accepted identifiers and safe resume step. An uncertain import is not
replayed merely because no response was observed; no task-local atomic rollback
or custom recovery is promised. Report verified language effects and optional
clearing as explicit business effects, rather than a generic translation or
no-change guarantee.
