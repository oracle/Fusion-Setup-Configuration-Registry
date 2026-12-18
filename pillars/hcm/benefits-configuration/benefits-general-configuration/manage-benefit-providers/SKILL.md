---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.manage-benefit-providers"
name: "Manage Benefit Providers Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Benefit Providers under the Benefits General Configuration functional area."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_BENEFIT_PROVIDER_ORG"
task_name: "Manage Benefit Providers"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "Organization"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM benefits configuration pillar team"
version: "0.1.6"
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
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-benefit-providers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-benefit-providers/current/"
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
oracle_supplied_guidance_files:
  - purpose: "Input validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Defaulting rules"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Design enforcement"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Reference resolution"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Failure handling"
    location: "ora-resource/ora_error_handling.md"
side_effects:
  - "Reads live Organization metadata and references through core services."
  - "Prepares local loader artifacts; uploads only approved artifacts through core.data-loader."
required_privileges:
  - "Organization metadata, reference, UCM, and HCM Data Loader privileges."
---

# Manage Benefit Providers Setup Task Guidance

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Benefit Providers` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_BENEFIT_PROVIDER_ORG`
- task_name: `Manage Benefit Providers`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `Organization`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Benefit Providers` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Manage Benefit Providers`
- Task code: `BEN_MANAGE_BENEFIT_PROVIDER_ORG`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `Organization`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.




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

## Loader Boolean Values

For an included attribute declared by current loader metadata as Boolean or Flag,
write true or Yes as `Y` and false or No as `N`; preserve `Y` or `N`; do not add an
omitted attribute or change REST read values. Apply this rule within the task's
declared Data Loader route, retaining task-specific input restrictions and
required defaults.

## Implementation Notes

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Organization HDL workflow

Use `Organization` and operation-required `OrgUnitClassification` only; exclude
`OrgInformation`. Validate through `core.data-loader` before every preview or
upload. Always apply `ClassificationName=Benefit Provider` to the `Organization` and
`OrgUnitClassification` rows before required-field validation and source
preparation. This task default is fixed: fill an omitted name and replace a
blank or conflicting supplied name with `Benefit Provider`, disclosing any replacement.
Do not ask for `ClassificationCode`, derive a code, or perform a classification
reference lookup. Use the name alone; omit `ClassificationCode` from generated
DAT metadata, or leave its column blank when the current template retains it.
Validate the name-based source through `core.data-loader`. If live metadata
does not support that source, report a catalog/metadata gap without requesting
a classification code, inventing a value, or bypassing Core.
Use the standards in this order: [input
validation](ora-resource/ora_input_validation.md), [reference
resolution](ora-resource/ora_reference_lookups.md), [dependency
readiness](ora-resource/ora_dependency_readiness.md),
[defaulting](ora-resource/ora_defaulting_rules.md), [design
enforcement](ora-resource/ora_design_enforcement.md), and [error
handling](ora-resource/ora_error_handling.md).

Use an explicit complete LocationCode/LocationSetCode pair as-is; otherwise,
resolve exactly matching LocationName and SetName through `locationsLov` at the
effective start date with `REST-Framework-Version: 9`, mapping LocationCode and
SetCode. Reject partial, ambiguous, or unmatched location inputs. Default
omitted OrgUnitClassification Status to `A`. Use `YYYY/MM/DD` dates. Bind every
load to core's immutable-artifact and fresh-approval workflow; never retry a
mutation automatically.

For location location LOV HTTP 403, record non-error
`unverified_forbidden` and continue independent checks under
[reference resolution](ora-resource/ora_reference_lookups.md#reference-lov-http-403).
Do not fail a dependent gate solely for that denial or invent derived values;
missing required HDL values remain a separate source-readiness gap. Metadata, supplied HDL key validation, and Core approval remain mandatory.

For update/inactivate operations, use the supplied HDL keys and effective-date intent. Do not perform an existing-record lookup or require application row-existence evidence before preview or handoff. Validate required keys against current loader metadata; Fusion HDL resolves the target during load.

## Preflight Checks

Follow [Error Handling Guidelines](../../../../../governance/error-handling-guidelines.md)
and load all six task-local standards listed above, including
[error handling](ora-resource/ora_error_handling.md), before preview or execution.
Before any side effect, and before workflow-authorized live reference reads:

1. Confirm the implementation objective, project context, supported operation,
   selected environment identity, and intended target. For mutation, require an
   active Run Book and metadata-valid supplied HDL keys for updates or inactivation.
2. Verify session state and required metadata, reference, UCM, and HDL privileges
   through the declared core services. Use only the active workflow's authorized
   adapter and external-operation step; missing prerequisites block that step.
   The location LOV 403 exception above continue independent validation
   and do not fail a dependent gate solely for that denial.
3. Confirm task `BEN_MANAGE_BENEFIT_PROVIDER_ORG`, available flag `Y`, both
   export/import support flags `N`, and the `Organization` HDL route against the
   effective catalog. Unsupported CSV operations remain blocked; do not probe
   alternative integrations to bypass missing support or guidance.
4. Validate source existence, allowed file type, shape, and applicable ZIP
   signature through core.data-loader. Check metadata-valid names, required
   values, keys, `YYYY/MM/DD` dates, supported attributes, Organization and
   operation-required OrgUnitClassification rows, and exclusion of OrgInformation.
   Apply ClassificationName=Benefit Provider before metadata validation; do not request
   ClassificationCode. Require
   a complete location code pair or one exact effective-dated location lookup.
5. Resolve mandatory dependencies and revalidate any selected changes. Preserve
   advisory input-name duplication decisions and final warning acknowledgement;
   an acknowledged advisory duplicate is not a mandatory validation failure.
6. Validate diagnostic destinations within the selected project workspace and
   check overwrite conflicts before writing. Never use project storage for
   loader artifacts that core requires to remain in memory.
7. Identify plan, validation, preview, or live mode explicitly. Require core's
   validation before preview or upload and retain its immutable-artifact and
   fresh-approval gates. This pillar gate authorizes neither upload nor initiation
   and adds no duplicate approval. Missing approval, unsafe paths, ambiguous
   references, missing guidance, or mandatory validation failures stop handoff.

## Error Handling and Failure Behavior

Classify failures using the governance taxonomy:

| Failure class | Required behavior |
| --- | --- |
| `input_validation` | Stop before side effects; identify the invalid field or source shape and required correction. |
| `catalog_or_metadata_mismatch` | Fail closed on unsupported flags, incompatible metadata, or ambiguous matches; report the gap and supported next action. |
| `auth_expired_or_invalid` | Delegate recovery to core auth; a cached-token rejection on a read-only call permits at most one refresh retry. Never silently replace an explicit token. |
| `authorization_or_privilege` | Stop on missing privileges or a 403 after refresh outside the location LOV exception; recommend role or environment-access diagnostics. Reference LOV 403 uses non-error unverified_forbidden without refresh or retry. |
| `transport_or_environment` | Stop and record environment identity. Use only the core client's bounded read-only retry policy with declared attempt limit and backoff; if absent, do not retry. |
| `fusion_api_error` | Capture HTTP status, endpoint path without sensitive query values, redacted response summary, and ECID when available; recommend a correction. |
| `process_timeout` | Stop waiting and preserve the last known status and identifiers; do not resubmit or continue indefinitely. |
| `process_failed` | Retrieve ProcessLog or status diagnostics through the authorized core status workflow when available; report failure or completed-with-errors explicitly. |
| `artifact_persistence` | Stop the dependent step; retain redacted diagnostics in memory and report the failed destination. Use an allowed safe temporary location only for permitted diagnostic metadata. |
| `approval_blocker` | Stop before the affected operation until its authoritative workflow approval is satisfied. |

Never automatically retry a mutation, including partial or uncertain upload or
initiation and authentication rejection during a write. Preserve confirmed
accepted loads and known uploaded-content identifiers; reconciliation requires
a user request and the declared core workflow. Corrections or a requested retry
must re-enter core validation, preview, and fresh approval as applicable. Do not
attempt automatic rollback or replay a saved approval.

Follow core.data-loader's return-after-initiation contract; do not add polling.
A later user-requested status check uses its existing status helpers. Where that
authorized step supports polling, require its declared wait limit and interval
before starting. On timeout report environment, operation, task code,
ProcessId/requestId when available, last status, elapsed wait, and the supported
next-check path. Ask before retrying the process or submitting another load.

Persist safe diagnostic metadata in the existing project validation output and
append a skill-run record under `project/{project_id}/state/runs/` using declared
project services. Include `status`, `stage`, `failure_class`, `message`,
`recommended_action`, `environment`, `skill_id`, safe `artifact_refs`, available
external IDs, and checks run or skipped. Preserve permitted partial results with
an `errors` array containing stage, safe entity identifier, message, failure
class, and recommended action. Record failed, partial, or timed-out status;
never present acceptance of initiation as successful job completion. Propagate
core's nonzero failure status for automated callers. Preserve pending advisory
decisions, warning acknowledgement, and safe resume stage without persisting
loader session material.

## Redaction and Disclosure

Redact before displaying or persisting diagnostics, logs, project artifacts, or
user-facing summaries. Never print or persist credentials, access or refresh
tokens, token-cache contents, authorization URLs, private keys, tenant secrets,
wallet files, full base64 payloads, or sensitive customer details. Keep OAuth
caches solely under core auth's local gitignored policy, outside `project/`.

Follow core.data-loader's stricter memory-only contract: never persist source
snapshots, hashes or integrity values, previews, approval JSON, DAT, ZIP, encoded
payload copies, or validation-report files. Durable validation summaries contain
only safe diagnostic metadata, not those prohibited loader materials. Sanitize
Fusion response bodies and ProcessLog content before disclosure or persistence;
retain safe status codes, endpoint paths, external IDs, and actionable summaries.
If safe redaction cannot be assured, omit the unsafe content, report the affected
stage and diagnostic limitation, and stop the dependent disclosure or write.
