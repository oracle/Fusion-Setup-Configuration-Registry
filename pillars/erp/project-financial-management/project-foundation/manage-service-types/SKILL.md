---
skill_id: "erp.project-financial-management.project-foundation.manage-service-types"
name: "Manage Service Types Setup Task Guidance"
description: "Creates, explicitly updates and reviews Service Types through a template-bound native FSM workflow, using Data Loader for writes and Apps Common for read-only review."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_SERVICE_TYPES"
task_name: "Manage Service Types"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.2"
inputs:
  - "business_request"
  - "execution_route"
  - "original_native_template_and_current_export"
  - "task_validation_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "original_native_input_artifact"
  - "native_mapping_and_export_receipts"
  - "execution_results"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.runbook"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-service-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-service-types/current/"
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
  - "Prepares original native artifacts and domain findings; Data Loader owns import execution and its receipts."
  - "Read-only discovery of the fixed standard lookup and its codes through Apps Common."
  - "Creates and explicitly updates approved customer codes through the native FSM Data Loader workflow; parent values remain unchanged."
  - "Native FSM imports approved creates or explicit guarded updates through core.data-loader; preserves the fixed parent and unrelated lookup codes."
  - "Records sanitized artifacts, validation results and skill runs in the selected project workspace through core services."
required_privileges:
  - "Authenticated target access and lookup-management privileges required by the selected Apps Common capability."
---

# Manage Service Types Setup Task Guidance

## Executable Scope and Source

### Native FSM execution

For native FSM execution and contract authoring, route source
discovery through `shared.setup-export.task-level-export` for the exact
`PJF_MANAGE_SERVICE_TYPES` task in the selected environment. Acquire its original
template/spec package first, then its current setup-data export for every native
preparation, including baseline and preservation checks. Retain originals under the active
project's `exports/` directory and bind their actual process results and hashes.
The [native FSM contract](references/native-fsm-contract.md) defines the exact
observed parent/child package, business mapping, original-input producer,
freshness checks and supported Data Loader handoff. Follow it for requests
selecting native export/import, Tag, explicit updates or multi-record FSM
processing. This is a distinct declared route, never a silent fallback after a
REST failure. Prepare, validate and preview before any import. Template presence
alone does not prove that Fusion saves a field; terminal status, independent
export and reopened UI evidence establish the verified scope.

Native FSM is the supported write route for create and explicit guarded update,
including Tag. Apps Common is selected only for read-only review of the existing
fixed parent and codes. Its REST create/update route and task-local submission
adapter are retired pending repository routing-policy reconciliation. An explicit
REST mutation request is held as unsupported; never silently switch its route.
Neither route deletes records, changes lookup-type identity, configures consumers,
or represents DFF or translations.

Source: retained Manage Service Types design notes, version 2,
reviewed with the user on 2026-09-27, narrowed to the agreed create/review scope.
Reuse the FSCR Apps Common capability; do not copy burden-specific protected
codes or its uppercase-only naming restriction. The user reported testing this
skill on 2026-10-08; see [test coverage](noship/tests/README.md) for the validation record.
Registry readiness is not a live verification claim. The generated
registry must compile as ready before execution; readiness does not replace
the routed environment checks, approval or live verification.

## Read Order and Execution Route

1. Load the [task-node execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md).
2. Load [ora_rule_registry.json](ora-resource/ora_rule_registry.json) and run the
   existing FSCR rule planner for this exact task. Require ready without an override.
3. Read input validation, dependency readiness, defaulting, reference lookups,
   design enforcement, then error handling in `ora-resource/`. Follow the
   compiled node transitions and record per-code evidence.
4. Select exactly one route before reads: the native contract for FSM work, or
   `core.fusion-api.apps-common.lookups` and its standard-lookup guidance for read-only REST review;
   the shared REST client owns authentication, transport and response handling.
   The task graph is assisted LLM rule execution, not a standalone evaluator.

Before external reads, select the project/environment, require an active
runbook and exact task context, and complete owning capability preflight.
The source of local workflow identity is the project's generated task context
and core runbook guard, following the same approved FSCR workflow as the burden
task. Business current state comes only from authenticated Fusion reads.
Read-only review never requires mutation approval.

### Native write handoff

For create or explicit update, follow the native contract and prepare the exact
original task ZIP from fresh target exports. Hand that unchanged artifact,
task/project/target context, business request, mapping, baseline, validation
findings and preservation expectations to `core.data-loader`'s documented
workflow. Data Loader owns its installed validation, immutable preview, approval,
submission, status and diagnostics. Do not prescribe a provider-specific session,
command, event shape or internal approval-storage format in this task.

Evaluate every applicable native rule; missing or failed prerequisites block
the handoff. The task graph's ready terminal means preparation readiness only,
not approved or executed. Recheck current target and exact requested identities
before submission; drift invalidates the candidate and its approval. Submit the
approved artifact once and independently verify saved state and preservation.

### Retired REST submission compatibility

`scripts/submit_approved_request.py prepare` remains a local-only comparison
serializer for historical callers. Its output cannot authorize an external
operation. The `submit` command and imported `dispatch` entrypoint fail closed
before reading approval/body/properties files, creating an attempt, authenticating
or invoking any client. Never use their old approval files to execute a write,
call a generic REST client directly, or bypass native validation. Apps Common
read-only discovery does not authorize a write.

### Multiple requested values

Resolve and validate every requested identity before native preparation. Reject
duplicate/conflicting identities and hold the whole package on any conflict.
Show creates, explicit updates and unchanged no-ops separately; never silently
omit a row or field. Retain the exact selected changes and preservation baseline
for the owning Data Loader preview and approval. Import effects may be non-atomic.
Stop on the first failure or uncertain result; reconcile all selected rows,
verified successes and unattempted rows through supported independent reads.
Never automatically retry or replay a submission, compensate, or infer rollback.

## Customer Preview and Approval

Show the selected environment and production/non-production designation,
the proposed codes, meanings, optional values, enabled state and effective dates,
and which values already exist unchanged. For an explicit update, show the
guarded before/after values and preserve all unspecified fields. Use the owning
Data Loader preview and approval workflow; do not ask for a second task-level
approval or substitute a local approval file.

Do not show REST paths, HTTP methods, raw JSON, checksums or internal node names
in the default customer preview. Retain those in the internal execution record;
show technical detail only when explicitly requested. Do not ask customers to
supply hashes or know field/API names. Accept unambiguous contextual approval,
not a magic keyword. A refusal or ambiguous answer authorizes no write.

Missing required meanings must be requested, not guessed from codes. If the
user explicitly confirms using codes as meanings, preserve that choice.
Resolve “today” using the user's timezone and display the exact calendar date
before approval. Leave omitted optional values unset; do not invent dates.

## Exclusions and Authoring Decisions

The user resolved the conflicting date-order wording in source sections 3 and
11 on 2026-09-27: when both dates are supplied, EndDateActive must be on or after
StartDateActive, including equality. The input-validation table applies this
confirmed policy to normalized request dates during input validation, before
dependency or target reads; omitted dates remain omitted.

DisplaySequence follows the user-approved optional-integer pattern used by CX
Channel Types and Burden Cost Base Types. Its validation is owned by
ora_input_validation.md; there is no separate range-discovery gate. This is not
a claim that Fusion accepts every integer. Target rejections follow
ora_error_handling.md without silently changing the requested value.

The SME clarified fractional input handling on 2026-11-06: suggest
non-overlapping whole numbers and obtain the user's confirmation. A fraction
therefore starts business clarification; it is not silently rounded or treated
as a terminal business rejection. Keep the native serializer integer-only.
Use the selected route's complete fresh code state, reserve all existing
sequences (including disabled rows) and whole numbers already requested in the
batch, and offer unused alternatives. Alternatives for different records must
not overlap. This is an availability check, not a new positive-only range rule.

For native requests use `suggest-sequences` and the documented selection step
in [the native contract](references/native-fsm-contract.md). An explicitly selected REST mutation remains unsupported; read-only REST
review may report current values but cannot authorize native preparation or
submission. Never switch routes to complete a retired REST mutation.
Display each original value and its alternatives, ask which whole number the
user wants, then wait. A generic “continue”, load approval or earlier
auto-approval does not choose a replacement business value. After an explicit
choice, recheck current occupancy and preserve the original request, proposal
and confirmation reference separately from the revised business request.
Revalidate every normal gate and present the resulting execution preview.
No ZIP, submission or success claim precedes the required value confirmation.

Tag is excluded from REST and represented by the actual native child CSV's Tag
column in the FSM route. Explicit empty-cell clearing is a separately verified
behavior; never infer it from the column's existence. Native updates require an
exact existing target, expected-current guards and preservation of unspecified
fields. Delete remains unsupported. DFF and translations are absent from the
observed native CSV contract and must be rejected without partial execution.

## Failure, Recovery and Persistence

Follow ora_error_handling.md and the owning client for input, catalog, auth/authz,
transport, API, approval and artifact failures. Use its bounded timeouts.
Auth recovery on a read may refresh once; no task-level mutation retry.
On uncertain submission perform read-only reconciliation, report verified,
unknown and unattempted rows, and require fresh approval for any further write.
Never compensate automatically.

Persist sanitized node paths, classifications, preview fingerprints, approval,
verification status and diagnostics in the selected project workspace using
the declared artifact/state services. Redact credentials, bearer tokens,
authorization headers, client secrets, private keys, token-cache contents,
full base64 payloads and sensitive customer details from all diagnostics and
durable logs. Retain only the sanitized fields needed for reconciliation and
verification. Track token usage under the manifest policy.
Reviewers: PJF Pillar Lead/SME, FSCR A-Team/core, and QA.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Service Types` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_SERVICE_TYPES`
- task_name: `Manage Service Types`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Service Types` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Service Types`
- Task code: `PJF_MANAGE_SERVICE_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The native route is defined in [native-fsm-contract.md](references/native-fsm-contract.md).
`dataloader_import_mode: FSM` selects Data Loader for native writes; Apps Common
is read-only. Never invent a Data Loader business object or substitute
another importer. Respect each route's independent approval and no-retry rules.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Service Types`
- Setup task code: `PJF_MANAGE_SERVICE_TYPES`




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

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
