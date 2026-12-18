---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.regulations"
name: "Benefit Regulations Setup Task Guidance"
description: "Provides date-effective HDL guidance for Benefit Regulations under Benefits General Configuration."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_REGULATIONS"
task_name: "Regulations"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "benefitRegulations"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM benefits configuration pillar team"
version: "0.1.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "requested_operation"
  - "effective_date_context"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "effective_of_derivation"
  - "hdl_preflight_result"
  - "load_diagnostic"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "hcm.benefits-configuration.benefits-general-configuration"
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.diagnostics.role-access-check"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/regulations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/regulations/current/"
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
side_effects: []
required_privileges: []
---

# Benefit Regulations Setup Task Guidance

## DateEffectivity Metadata Policy

Do not use the `DateEffectivity` metadata property as a validation gate.
Ignore its value, including null or absence, when deciding whether to
prepare or load a row; do not require an override or warning acknowledgement
for this property. Continue validating current section fields, `effectiveOf`
availability, supported operations, keys, dates, and Data Loader approval.

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Plan, validate, and prepare date-effective HDL for `benefitRegulations`. This
skill does not authorize, upload, or retry a Fusion load.

## HDL Route and Source of Truth

Use `core.data-loader` and the current `benefitRegulations` HDL sample. The
sample is authoritative for the DAT filename, section hierarchy, headers,
required attributes, user keys, permitted `RestAction` values, and supported
date-effective operations. Confirm `effectiveOf` availability
for every included section separately; omit `effectiveOf` from a section that
does not expose it and stop if the section contract is missing or ambiguous.
Do not substitute CSV, REST, browser entry, a task
label, or a guessed object or field.

## Translation Child Defaults

For every included `benefitRegulations.translations` child row, always default
`RestAction` to `PATCH` and `effectiveOf` to exactly `RangeMode=CORRECTION`.
The translation child supports only this PATCH/CORRECTION pair. Replace any
caller-supplied action or effectiveOf with these defaults before validation and
artifact preparation. Do not inherit the parent operation or append
`RangeStartDate`, `RangeEndDate`, or any other directive to the child's
`effectiveOf`. Apply this pair in the prepared source and final DAT, including
a translation row submitted with a parent Create, Update, End date, or ZAP.
This section-specific rule takes precedence over the parent operation mappings
below. Retain current sample field, relationship, language, and required-key
checks; stop on a sample conflict rather than substituting another child action.
These defaults apply to included child rows and do not add a translation row.

## Deriving `effectiveOf`

Derive `effectiveOf` per HDL row only for sections whose current sample exposes
it and supports the requested operation; never accept a caller-authored range
string or infer a child contract from its parent.
Require an ISO date (`YYYY-MM-DD`) for every applicable range directive. When the user omits `EffectiveStartDate`, default it to today's date in the user's timezone at intake as `YYYY-MM-DD`, without asking for confirmation. Preserve a supplied valid date. Apply the default before validation, name lookups, and effectiveOf derivation for Create, Update, Correction, End date, and Delete (ZAP). Show and persist the resolved date and reuse it on resume rather than silently recalculating today. Do not add a start-date field to a section that does not expose it.
The start-date default also applies to End date and Delete (ZAP) input context; it does not add RangeStartDate to their effectiveOf mappings. Never default the required EffectiveEndDate for End date or the destructive intent for ZAP.
In Create mode, do not request or accept a user-supplied `EffectiveEndDate`.
If supplied, ignore it, inform the user that `EffectiveEndDate` will be defaulted
to end of time (`4712/12/31`), and proceed without blocking or asking for confirmation.
For a supported Create row whose current section exposes the field, always use
`4712-12-31` in the ISO DAT field. For Update or Correction, default an omitted
value to end of time and preserve an explicitly supplied valid end date.
An End date operation requires an
explicit end date and never uses this default.
Serialize every required date inside the derived `effectiveOf` as `YYYY-MM-DD`
with zero-padded month and day. Reject an invalid or ambiguous date instead
of guessing its format, and inspect the final DAT for that exact format.

Before these checks, normalize unambiguous user-provided effective start,
effective end, and operation dates to `YYYY-MM-DD` under the Date
Normalization Contract in `ora-resource/ora_input_validation.md`. For example,
`2026/10/5` becomes `2026-10-05` and `15 October 2026` becomes `2026-10-15`.
Ask for clarification for ambiguous numeric dates such as `05/06/2026` unless
the user has confirmed the source format. Never guess a locale, century, or
calendar date, or silently truncate timestamps. Show the original-to-normalized
mapping and use the normalized value consistently in validation, name lookups,
`effectiveOf`, and the final DAT. Existing default and approval rules still apply.

The following operation mappings apply to the parent regulation row; translations
use the Translation Child Defaults above.

| Requested operation | Derived `effectiveOf` | Required date or intent |
| --- | --- | --- |
| Create | `RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date or today by default |
| Update | `RangeMode=UPDATE;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date or today by default |
| Correction | `RangeMode=CORRECTION;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date or today by default |
| End date (`END_DATE`) | `RangeMode=END_DATE;RangeEndDate=<EffectiveEndDate as YYYY-MM-DD>` | Supplied start date or today by default; explicit end date; `RestAction=PATCH` |
| ZAP | `RangeMode=ZAP` | Supplied start date or today by default; explicit destructive intent |

Reject `DELETE_CHANGES` as unsupported before artifact preparation, even if the current sample exposes it.

For End date (`END_DATE`), populate `RestAction` with the exact value `PATCH`
alongside the derived `effectiveOf` above. This is the loader field value, not
an HTTP method. Do not substitute `DELETE` or `UPDATE`, or infer the action from
the generic delete sample. Validate this pair in the prepared source and final
DAT; retain current-sample checks and the Data Loader approval workflow.

Apply a mapping only if the current HDL sample supports that operation. The
range directive belongs inside `effectiveOf`, not in a separate DAT column.
For Update (update), Correction (correct), Delete (delete/ZAP), and End date
(end_date/END_DATE), resolve the existing parent regulation row's identity through the read-only
`/hcmRestApi/resources/latest/benefitRegulations` resource as of the normalized
supplied or defaulted `EffectiveStartDate`. If `RegulationId` is supplied, match it exactly
against `RegulationId` and use only it to validate identity, even when `Name`
is also supplied. Otherwise, match the supplied `Name` exactly against `Name`.
Apply the mandatory Identity Resolution Contract in
`ora-resource/ora_reference_lookups.md` before artifact preparation, then validate
the resolved record against the current section's HDL user key under
`ora-resource/ora_input_validation.md`. REST is used only for these reads;
mutations remain routed through `core.data-loader`.

## Child Row Identity Exemption

For `benefitRegulations.regulatoryBodies` and `benefitRegulations.translations`
child rows, skip row identity lookup and current-record user-key evidence checks
for Update (update), Correction (correct), Delete (delete/ZAP), and End date
(end_date/END_DATE). Pass the user-supplied child values to `core.data-loader`
without resolving, replacing, or requiring verification of the existing child
row's identity. A child-only request does not trigger parent identity resolution;
retain supplied parent references required by the current HDL sample. If a parent
regulation row is also changed, resolve that parent's identity separately.
Retain current sample required-field, key-shape, relationship, date, language,
preflight, and approval checks. Translation Child Defaults still apply:
`RestAction=PATCH` and `effectiveOf=RangeMode=CORRECTION`.

## Gates

1. Confirm task `BEN_MANAGE_REGULATIONS`, object `benefitRegulations`, target
   environment, requested operation, and active Run Book.
2. Retrieve the current HDL sample and validate the source against it.
3. Confirm each included section's field and operation contract, then derive and
   inspect `effectiveOf` in every row whose section exposes it in the final
   immutable DAT or ZIP. Verify it is absent from all other sections.
4. Preflight through `core.data-loader`; any source, target, object, effective
   date, or artifact change invalidates that result and any prior approval.
5. Use the Data Loader approval workflow immediately before a live upload or
   initiation. Never retry a mutation automatically.

## Failure Handling

Load `ora-resource/ora_input_validation.md` and
`ora-resource/ora_error_handling.md` before preflight or live activity. Persist
only sanitized diagnostics: task code, environment, artifact reference,
request/process identifiers, status, and recommended next action. Never persist
or disclose credentials, tokens, private keys, full base64 payloads, or
customer-sensitive values.

## Loader Boolean Values

For an included attribute declared by current loader metadata as Boolean or Flag,
write true or Yes as `Y` and false or No as `N`; preserve `Y` or `N`; do not add an
omitted attribute or change REST read values. Apply this rule within the task's
declared Data Loader route, retaining task-specific input restrictions and
required defaults.

## Implementation Notes

Use the parent functional-area skill for sequencing and scope decisions. Track
token usage for any generated project artifact or skill-run record using the
manifest policy.
