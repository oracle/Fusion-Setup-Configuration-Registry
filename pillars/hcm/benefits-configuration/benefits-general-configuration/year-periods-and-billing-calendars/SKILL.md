---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.year-periods-and-billing-calendars"
name: "Year Periods and Billing Calendars Setup Task Guidance"
description: "Provides task-specific setup guidance for Year Periods and Billing Calendars under the Benefits General Configuration functional area."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_PROGRAMS_PLAN_YEARS"
task_name: "Year Periods and Billing Calendars"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "benefitYearPeriods"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM benefits configuration pillar team"
version: "0.2.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
  - "shared.validation.setup-data-validator"
uses_core:
  - "core.data-loader"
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
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/year-periods-and-billing-calendars/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/year-periods-and-billing-calendars/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/year-periods-and-billing-calendars/current/"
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
  - "Creates local validation, preview, and diagnostic artifacts."
  - "Reads selected-environment commonLookupsLOV when the active workflow authorizes PeriodTypeMeaning validation."
  - "An approved HDL import is uploaded and initiated only through core.data-loader."
required_privileges:
  - "Access to the target Fusion environment and privileges for the registered benefitYearPeriods Data Loader business object."
  - "Read access to selected-environment commonLookupsLOV for supplied PeriodTypeMeaning values."
---

# Year Periods and Billing Calendars Setup Task Guidance

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Year Periods and Billing Calendars` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_PROGRAMS_PLAN_YEARS`
- task_name: `Year Periods and Billing Calendars`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `benefitYearPeriods`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when the user asks to manage benefit year periods. Although the catalog task title is `Year Periods and Billing Calendars`, this skill's implemented scope is `benefitYearPeriods`. For billing calendar requests, use the separate [Benefits Billing task guidance](../../benefits-billing/year-periods-and-billing-calendars.md) for `benefitBillCalendars`.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Year Periods and Billing Calendars` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Year Periods and Billing Calendars`
- Task code: `BEN_MANAGE_PROGRAMS_PLAN_YEARS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `benefitYearPeriods`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export`. For an HDL source whose registered top-level business object is `benefitYearPeriods`, route local validation, immutable preview, approval, upload, initiation, and diagnostics through `core.data-loader`. Do not replace this route with direct REST calls, browser entry, or another loader.

## Delete Intent Gate

Before preparing a delete artifact or previewing a supplied one, require explicit
destructive intent for the target identified by its validated user key, selected environment, and deletion
scope. A clear user request covering those facts satisfies this intent gate;
otherwise stop and ask the user to confirm the missing target or destructive
scope. Do not infer intent from a supplied DAT, action code, or a validated user key.

Retain the intent evidence with the task validation record and recheck it when
the target, environment, or deletion scope changes. This gate adds no deletion
capability beyond current metadata and does not authorize execution. Preserve
`core.data-loader`'s approval for the exact immutable artifact immediately before
submission; do not add a duplicate execution-approval prompt.

## HDL Workflow

1. Confirm the task code, target environment, requested operation, and `benefitYearPeriods` object.
2. Normalize every populated `StartDate`, `EndDate`, `LimitationYearStartDate`, and `LimitationYearEndDate` to `YYYY-MM-DD` before validation, user-key checks, lookups, or DAT preparation, following [Date Normalization](ora-resource/ora_input_validation.md#date-normalization). Convert unambiguous alternative formats while preserving the calendar date; require clarification for unresolved ambiguous formats and reject invalid dates. Reuse normalized values in the final validated artifact and preview.
3. Treat `PeriodType` as a current-metadata foreign key. The live
   `benefitYearPeriods` contract exposes `PeriodTypeMeaning` as its user-key
   alternative. For each supplied `PeriodTypeMeaning`, use the read-only
   [reference lookup](ora-resource/ora_reference_lookups.md) to require an exact
   `Meaning` match from `commonLookupsLOV` with
   `LookupTypeFinder;LookupType=BEN_PERD_TYP`. Use
   `core.fusion-api.rest-api-client` only when the active project workflow
   selects that lookup step. Preserve the supplied meaning and populate
   PeriodType from the uniquely matched row's nonempty LookupCode under
   the reference lookup's Period Type Output Mapping contract. Validate the
   resulting source against current metadata; block a conflicting supplied
   PeriodType or missing code, and never infer a code from an unresolved lookup. A 403 records `unverified_forbidden` without
   failing field validation or stopping independent checks; it does not
   verify the value. Resolve access or use another workflow-approved
   authoritative check before live load. Do not load a display label such as
   `Calendar` into `PeriodType` unless current metadata or lookup evidence
   identifies it as the accepted key.
4. Validate the exact source against current Data Loader metadata through `core.data-loader`; the current contract requires `RestAction` and exposes `EndDate`, `StartDate`, and `PeriodType` as the primary user-key components. Do not infer HDL attributes, user keys, or supported operations.
   For Update and Delete, validate whether the current record satisfies the supplied user key defined by current Data Loader metadata using workflow-approved current-record evidence. Do not require separate exact record identity or YearPeriodId when the user key is sufficient. Block missing, mismatched, ambiguous, or unverified user keys; do not infer key values. For an update changing user-key dates, validate and retain the original user key before applying proposed values.

5. Save the validated immutable preview and task diagnostics in the project workspace when `project_id` is supplied.
6. Obtain the Data Loader workflow's approval for the exact artifact and target before any upload or initiation.
7. After submission, use the Data Loader status and diagnostics workflow. Do not automatically retry an uncertain, failed, or timed-out live load.

Read the task-local `ora-resource/` guidance before preview or live execution.

## Preflight Checks

Follow [Error Handling Guidelines](../../../../../governance/error-handling-guidelines.md)
and read [task-local error handling](ora-resource/ora_error_handling.md) before
preview or live execution. Before any side effect:

1. Confirm the project context, intended target environment, requested operation,
   task `BEN_MANAGE_PROGRAMS_PLAN_YEARS`, and object `benefitYearPeriods`.
   Validate catalog availability and support flags; CSV and setup-task
   export/import remain unsupported. Do not substitute another object or route.
2. Validate source existence, file type, payload shape and any ZIP signature
   through the selected loader workflow. Check required inputs, date formats,
   current metadata, supported operations and user keys. Reject ambiguous
   values or missing source guidance rather than guessing.
3. Confirm environment access, required roles, privileges, OAuth scopes and
   session state through the active workflow. Perform live reference lookups
   only at their selected workflow step. A lookup 403 remains
   `unverified_forbidden`: continue independent checks, but require an
   authoritative verification before live load.
4. Resolve destination paths within the allowed project workspace and check
   overwrite conflicts before writing artifacts. Establish a project workspace
   through the project workflow when durable output is required and none exists.
5. Distinguish local validation, immutable preview and live execution. Complete
   mandatory readiness checks, recommendation decisions and final warning
   acceptance before loader handoff. Use `core.data-loader` for preview and
   approval bound to the exact artifact and target before upload or initiation;
   do not add a duplicate approval gate. Stop on missing, stale or mismatched
   approval and on unresolved overwrite or destructive-action approval blockers.

## Error Handling and Recovery

- Classify durable failures using `input_validation`,
  `catalog_or_metadata_mismatch`, `auth_expired_or_invalid`,
  `authorization_or_privilege`, `transport_or_environment`, `fusion_api_error`,
  `process_timeout`, `process_failed`, `artifact_persistence`, or
  `approval_blocker`. Report the failed stage, exact missing requirement and
  safe corrective action. Fail closed on unsupported or ambiguous inputs,
  unsafe paths and mandatory readiness failures. Retain `unverified_forbidden`
  as a field verification status, not proof of an invalid meaning.
- Delegate authentication and retry handling to the selected core workflow.
  Where that workflow permits it, cached-token 401/403 handling is limited to
  one refresh; never silently replace an explicitly supplied token. Stop on
  persistent access denial. Retry read-only transport failures only within the
  core workflow's declared attempt limit and backoff; do not invent a retry
  loop. Do not automatically retry live upload or initiation, including an
  uncertain result or authentication rejection. The loader's stricter
  single-attempt mutation policy remains authoritative.
- Use the Data Loader submission and status contract; this pillar does not add
  automatic polling after submission. If a selected core operation has a
  bounded wait, retain its `wait_seconds` and polling interval. On timeout,
  stop and report environment, operation, task code, process/request identifier
  when available, last status, elapsed wait and the approved next-check path.
  Obtain approval through the owning workflow before a live retry.
- For terminal process failure, retrieve available ProcessLog or status evidence
  through the selected core diagnostics step. Persist sanitized diagnostics in
  the declared project artifact location and a run record under
  `project/{project_id}/state/runs/`. Include `status`, `stage`, `failure_class`,
  `message`, `recommended_action`, `environment`, `skill_id`, `artifact_refs`,
  available external IDs and checks run or skipped with reasons.
- Preserve safe partial progress and confirmed accepted load identifiers;
  include an `errors` array for failed units and record a failed or partial
  result with the delegated tool's nonzero status. Do not present partial
  success as completion. On persistence failure, retain sanitized diagnostics
  in an allowed safe temporary location and disclose the intended destination
  and recovery action.
- Resume only from a verified safe stage after correcting the cause and
  revalidating changed evidence. Preserve pending recommendation decisions and
  acknowledged warnings as specified in task-local guidance. Reconcile uncertain
  submissions only through the loader workflow when requested; do not assume
  rollback or submit a replacement load automatically.

## Redaction

Never print or persist credentials, tokens, token-cache contents, private keys,
tenant secrets, wallet files, full base64 payloads or sensitive customer details
in chat, previews, logs, diagnostics, run records or other project artifacts.
Redact sensitive values from Fusion error bodies, ProcessLog/status evidence and
artifact references before disclosure or persistence. Retain only safe field or
row references, sanitized endpoint paths, environment identity and external
identifiers needed for diagnosis; do not copy source payloads into diagnostics.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `diagnostics`
- `skill_run_record`
- `token_usage_record`

## Loader Boolean Values

For an included attribute declared by current loader metadata as Boolean or Flag,
write true or Yes as `Y` and false or No as `N`; preserve `Y` or `N`; do not add an
omitted attribute or change REST read values. Apply this rule within the task's
declared Data Loader route, retaining task-specific input restrictions and
required defaults.

## Implementation Notes

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
