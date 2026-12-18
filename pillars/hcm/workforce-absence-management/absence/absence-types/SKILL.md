---
skill_id: "hcm.workforce-absence-management.absence.absence-types"
name: "Absence Types Setup Task Guidance"
description: "Provides task-specific setup guidance for Absence Types under the Absence functional area, including explicitly requested registered-business-object repair. Routes DFF definition configuration to the common Absence DFF task."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Absence Management"
functional_area: "Absence"
functional_area_code: "ORA_ABSENCE"
task_code: "ORA_ANC_MANAGE_ABSENCE_TYPES"
task_name: "Absence Types"
parent_skill_id: "hcm.workforce-absence-management.absence"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "absenceTypes"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM workforce absence management pillar team"
version: "1.4.0"
inputs:
  - "eligibility_profile_creation_request (explicit create or create-if-missing intent)"
  - "eligibility_profile_business_inputs (population, criteria, usage, assignment scope, and owner-required workbook)"
  - "formula_creation_request (explicit create-if-missing intent, when supplied)"
  - "formula_business_inputs (supplied logic/source, outputs/message, scope and effective context)"
  - "fusion_environment_context"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "registration_maintenance_operation"
  - "current_complete_registration_source (required for stage-source-only and publish-registration; produced by capture-registration)"
  - "registration_execution_approval"
outputs:
  - "eligibility_profile_dependency_handoff"
  - "eligibility_profile_dependency_resolution"
  - "formula_dependency_resolution"
  - "formula_dependency_handoff"
  - "redwood_profile_readiness"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "registration_maintenance_preview"
  - "registration_maintenance_result"
  - "registration_maintenance_verification"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
  - "hcm.global-payroll.payroll-tools.fast-formulas"
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.rest-api-client"
  - "hcm.workforce-absence-management.absence-management-common.manage-descriptive-flexfields"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence/absence-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence/absence-types/current/"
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
  - "Reads the configured Redwood Site profile; separately approved enablement creates or updates only its Site value through the core Profile Options provider."
  - "A separately approved stage-source-only operation may save the exact reviewed absenceTypes configuration and generate its JSON in the authenticated registration application without publishing it to Fusion."
  - "A separately approved publish-registration operation may publish one complete immutable absenceTypes registration to Fusion and trigger template generation."
required_privileges:
  - "Access to read the selected profile definition and configured Site value."
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV only when separately approved Site enablement is required."
  - "Authenticated access to the Data Loader Business Object Registration application for save-only registration staging."
  - "Permission to invoke registerBusinessObject only for a separately approved registration publication."
---

# Absence Types Setup Task Guidance

## Create Status Default

For a new parent record, default an omitted Status to **Active**. Resolve Active through this task's target-environment status lookup or metadata and use the returned code; stop if it cannot be resolved uniquely. Preserve any explicitly supplied status. Disclose the resolved default in the existing immutable Data Loader preview; no separate status confirmation is required. Apply this default only to creation, never to maintenance or child association statuses.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Absence Types` under `Absence`.

Before selecting an executor, apply the
[Absence execution routing boundaries](../references/execution-routing.md). This task's business-object
Data Loader route does not govern common-feature
definition changes, profile values, or flexfield deployment; use the declared
Apps Common provider handoff for those separately selected operations.

## Product Guidance Consumption

**Use when:** analyzing, planning, creating, maintaining or validating an absence
type, its recording rules or its plan, reason and certification associations.

Read **Absence Management Setup Document** in the
[reference catalog](../../../../../knowledge/product-guidance/pillars/hcm/absence-management/reference.md#absence-management-setup-document)
and apply the offering's [consumption contract](../../SKILL.md#product-guidance-consumption).
Use [How Absence Components Work Together](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/Chunk2054323628.html)
to relate the selected pattern to the requested recording behavior and explain
applicable associations. Preserve the supplied pattern; a name alone does not
select it. Check requested plans, units and any applicable conversion through
the existing task rules. Report unresolved plans, reasons or certifications
before preparing their associations and delegate prerequisite creation to the
owning task through the existing orchestration and approval workflow.

## Redwood Profile Prerequisite

A complete configured Site read with exactly one `SITE` value of `Y` is
sufficient for readiness; do not require `SiteLevelEnabled` or
`SiteLevelUpdatable` for this read-only check. Profile writes retain the
separate capability, privilege and approval gates.

Before any live operation, invoke `core.fusion-api.apps-common` →
`core.fusion-api.apps-common.profile-options` to read
`ProfileOptionCode=ORA_ANC_TYPES_VBCS_UI_ENABLED` at **Site** level.
Follow the [Absence Redwood profile prerequisite](../../absence/references/redwood-profile-prerequisite.md)
first, including for View/Search/History, sample metadata, export/import and
any DFF handoff through this skill. Continue only after the configured
`SITE` value is verified as `Y`; an effective or User/Product value is not
Site evidence. A dependency declaration alone does not perform this check.

If the supported Site value is not `Y` or is not configured, notify the user
and obtain exact confirmation through the core provider before enabling it.
Re-read Site `Y` before resuming. Failed or ambiguous reads stop the live
workflow; profile approval does not approve later Absence data changes.
Offline work retains an unverified prerequisite until live execution begins.

## DFF Definition Configuration

Complete the Redwood profile prerequisite above before this handoff.

For a request to create or change a segment definition, context, value-set
assignment, or deployment for `ANC_ABSENCE_TYPES_DFF` or
`ANC_ABS_TYPE_REASONS_DFF`, hand off to
[Manage Descriptive Flexfields](../../absence-management-common/manage-descriptive-flexfields/SKILL.md).

For a reason association on a type, select
`ANC_ABS_TYPE_REASONS_DFF`; a reason setup definition uses
`ANC_ABSENCE_REASONS_DFF`.

The handoff changes the setup-task context to `Workforce Absence Management`
→ `Absence Management Common` → `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS` and then
uses `core.fusion-api.apps-common` →
`core.fusion-api.apps-common.descriptive-flexfields`. Follow that skill's
per-DFF identity checks, provider workflow, active Run Book and approval gates
before execution. Do not submit definition changes using this object's REST
Data Loader sample or select another offering's DFF skill.

Reading or populating an already deployed DFF/DDF segment on a business record
continues through this object's declared value workflow and current metadata.
Clarify an ambiguous DFF request before selecting either operation.

## Setup Task Skill Contract

- task_code: `ORA_ANC_MANAGE_ABSENCE_TYPES`
- task_name: `Absence Types`
- parent_skill_id: `hcm.workforce-absence-management.absence`
- pillar: `HCM`
- offering: `Workforce Absence Management`
- functional_area: `Absence`
- functional_area_code: `ORA_ABSENCE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `absenceTypes`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Absence Types` under `Absence`.

For create requests without an explicit Absence Pattern, first analyze the
supplied absence type name and optional description using
`resolve_absence_pattern` in `ora-resource/ora_reference_lookups.md`. Suggest
one supported business pattern only when the purpose is clear, explain the
name/description clue, and ask the requester to confirm or choose another
pattern. Wait for that answer before applying the pattern or its dependent
defaults. If no pattern can be distinguished, keep the existing flow of asking
the requester to select Generic pattern, Illness or injury, or Childbirth or
placement (maternity). An explicit pattern takes precedence over an inferred
suggestion, subject to the existing lookup and design validation. This intake
step never reclassifies an existing type during update or correction and does
not replace the final immutable Data Loader approval.

When creating, updating, correcting, reviewing, or troubleshooting Absence Type Display Features or Rules, read `references/display-features-and-rules.md`.

For a US `GENERIC`, `II`, or `MAP` Display Features create, call the live
single-persona action through the authoritative standard resource route first.
If that action remains unavailable after its one permitted authentication
refresh, use the guarded US locked 3/5/4 catalog fallback defined in that
reference. Require the fresh exact live pattern template to prove placement
and fresh live lookups to validate the catalog's `DO_NOT_DISPLAY` defaults and
exact lookup types; never derive fallback shared defaults or lookup types from
the pattern template. When every fallback guard passes, this is the required
resolver path and does not require a separate readiness waiver or
production-only confirmation. The normal exact immutable Data Loader preview
and explicit approval immediately before upload remain mandatory.

## Setup Task Metadata

- Task name: `Absence Types`
- Task code: `ORA_ANC_MANAGE_ABSENCE_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `absenceTypes`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using absenceTypes as the BusinessObject.

Use this task metadata when invoking those skills:

- Offering: `Workforce Absence Management`
- Functional area / Setup Object: `Absence`
- Setup task name: `Absence Types`
- Setup task code: `ORA_ANC_MANAGE_ABSENCE_TYPES`

## Acceptance-Criteria Workflow

Use the same lifecycle pattern as the Workforce Scheduling and Time and Labor
task skills: read and resolve the exact target, validate the current live
contract, produce an immutable preview, obtain a fresh explicit confirmation,
then monitor the submitted Data Loader request and read the target back before
reporting success.

| Consultant request | Required behavior |
|---|---|
| View or filter absence types | Default the read context to active records as of the system date. Support Name, Pattern, Legislation, and Legislative Data Group filters. Render every returned record in one table, with these business-labelled columns in this order: Absence Type Name, Effective Start Date, Effective End Date, Status, Pattern, Entry Display Priority, Legislation, and Legislative Data Group. Show an unset display priority as `—`; do not return a names-only list. |
| Create | Require Name, Legislation, Legislative Data Group, Pattern, and Effective Start Date; default an omitted start date to the system date. Plans/reasons are optional. For a new type, set resolved-intent `hierarchyKeyStrategy` to `native-user-keys`. Omit root and child surrogate IDs. Bind direct children with `LegislationCode` plus `Name`; use unique `AbsenceRegionCode` for regions and unique `AbsenceUsageCode` for usages, with each usage carrying its owning `AbsenceRegionCode`. Verify these LOCAL/PARENT user-key alternatives against fresh registered metadata. Fusion allocates the IDs, so no client-generated-ID collision check or global collision endpoint is required. Include exactly one new type per archive. Retain all region and usage persona lookup/display/default fields from the fresh pattern. Omit standard rule rows and verify Fusion-generated rules after load; explicit rule creation is not supported by this key strategy. Existing-record operations continue to use exact returned IDs. Never automatically replay a create. |
| Configure a pattern | Guide Generic pattern, Illness or injury, and Childbirth or placement separately. Review Type Details, Plans and Reasons, Display Features, Rules, Action Items, and Event Processing before the immutable preview. |
| Update or correction | Resolve exactly one current type and the intended effective-dated record. State whether the request creates a future-dated change or corrects the selected record. Do not change Legislation or Pattern in an update. |
| End date or delete | Require the exact record and explicit operation. Preserve and disclose an application-reported constraint; never infer whether a record deletion or ZAP is intended. |
| History | Retrieve the available effective-dated records for the exact resolved type and present the change dates, status, pattern, and available change information. |

Every business-data mutation requires the current immutable Data Loader preview
and explicit consultant approval. The normal Absence Type setup workflow never
performs a direct REST mutation; the separately selected registered-business-
object publication route below is the only exception and has its own immutable
payload and approval gates.

For a test-owned CRUD regression, create the complete pattern hierarchy in one
ZIP, read back the exact expanded hierarchy, update the parent and at least one
Display Features usage using only returned Fusion IDs, and verify history plus
only the requested deltas. Parent and Display Features mutations use separate
immutable ZIPs on the current registered contract: a combined parent MERGE and
child-update graph is a proven real failure with child `Not Found` and no
committed state. If either scope created a new effective slice, run and verify
Delete Changes on that exact section; parent Delete Changes does not cascade to
independently dated usage slices. Then ZAP only that disposable type after
explicit immutable Data Loader approval and require an exact zero-result final
readback. Fusion enforces dependency restrictions during the approved load;
do not require a separate dependency-validation API or treat empty child
collections as no-impact proof.
Reconcile every terminal result against live state before the next archive or
any replay. Use `reconcile_absence_type_create_result` for creates and
`reconcile_absence_type_non_create_result` for every update, correction, end
date, Delete Changes, ZAP, and child mutation. Both exact-ID and canonical
semicolon-delimited business-key reads must use the operation's effective date,
and every region, usage, and rule collection must be independently paged to its
own completion by following exact returned child links from a parent read that
omits `onlyData=true`; never treat a bare expanded array as complete. Preserve
the official loader result; a changed attempt is a new immutable archive with
new approval and, for a create, revalidated native business-key bindings.

## Date-Effective Data Loader Contract

The registered UCM DAT template—not REST `/describe` metadata and not a
reduced sample—is authoritative for date-effective controls. Refresh it before
preparing each create, update, correction, end-date, record-delete, or ZAP
source. Treat `EffectiveStartDate` as a normalized business input and emit it
only when the refreshed section header supports it. Emit `effectiveOf` only
when that exact section header supports it, deriving its value from the
operation; never accept a caller-authored range-control string.

- For a create, retain the requested business effective start date as an
  intent/audit value and disclose it in the final summary. On the current
  Absence Types loader contract, send it through the parent
  `effectiveOf=RangeStartDate=<YYYY-MM-DD>` create control. Do not substitute
  the physical parent `EffectiveStartDate` column: live CRUD evidence shows
  that Fusion accepts the archive but still assigns its server date. Stop when
  the refreshed parent header no longer supports the create `effectiveOf`
  control rather than silently accepting a different date.
  For a non-create operation, require the explicit operation date and derive
  the operation-specific mapping.
- Use the documented `RestAction` and `effectiveOf` mapping in
  `ora-resource/ora_defaulting_rules.md`. Stop before preview if the refreshed
  contract cannot represent the selected parent or included child operation.
- For **Delete Changes**, prepare the exact `absenceTypes` parent `DELETE`
  row with `RangeMode=DELETE_CHANGES;RangeStartDate=<EffectiveStartDate>`.
  Do not reinterpret it as ZAP or add a child merely to carry date context.
  This removes only the parent slice. If independently dated Display Features
  slices must also be reverted, reconcile the parent first and submit a
  separate metadata-root child Delete Changes archive for those exact usages.
- Do not include a child merely to carry date context. Include children only
  when they are requested and the current child contract supports the selected
  operation.
- Require one exact current absence-type identity for every non-create
  operation. Resolve the selected effective-dated record before preparation.

The operation validation and completion requirements are defined in
`ora-resource/ora_defaulting_rules.md`,
`ora-resource/ora_input_validation.md`, and
`ora-resource/ora_reference_lookups.md`.

## Childbirth or Placement Event Binding

For a new MAP type, retain the confirmed Event Type's resolved
`ANC_MAP_EVENT_TYPE.LookupCode` in `MapEventTypeCode` through normalized
intake and the exact final DAT. Never rename it to `ChildEventTypeCode`, copy
the code into that field, or emit both as alternative representations. The
retained task mapping uses `MapEventTypeCode` for Event Type, while the
refreshed REST field contract defines `ChildEventTypeCode` with a distinct LOV
binding. Their names do not establish an alias.

Require the refreshed registered parent loader header to expose
`MapEventTypeCode`. If it does not, stop before preview as a catalog/contract
mismatch and retain that diagnostic. Do not substitute `ChildEventTypeCode`,
remove the requested Event Type, or use a direct REST create to continue.
Current lookup resolution still establishes the selected code; a captured
example such as Childbirth `CHB` is not a default or live LOV evidence.

Metadata validation and exact DAT verification establish source readiness,
not creation. Report the type as created only after the approved Data Loader
operation succeeds and the exact saved type and required configuration are
verified at the requested effective date. A failed load remains failed even
when its source passed validation; retain its request/process identifiers and
failure diagnostics without automatically replaying creation.

## Reason Association Child

For a new reason association on an existing type, resolve the reason through
Absence Reasons and verify the exact dated type. Use a key-only type CORRECTION
carrier at the association date and bind the `reasons` POST with that same
verified `AbsenceTypeId`. The carrier contains only `AbsenceTypeId`, `RestAction`
and the derived `effectiveOf`; omit business changes. Preserve the explicit
default-reason choice. Do not use a metadata-only root or parent business-key
lookup for this existing-type create: the latter encountered a server-side
parent-ID resolver SQL failure. New-type reason children retain native parent
business keys. This preparation change needs normal Data Loader validation,
fresh approval, and exact dated readback. A live reason association was verified
with its requested default and start date and unchanged parent business fields,
although Data Loader reported a failed run with the parent response as an object
error. Preserve that failure and reconcile the child before any retry; an
existing association must not be posted again.

## Certification Association Child

Keep the certification definition separate from its association to a type.
Resolve the certification through Absence Certifications and retain its verified
ID, legislation and effective dates. For an association create on an existing
type, use one identity-only type CORRECTION carrier at the association date and
bind the `certifications` POST with that same verified `AbsenceTypeId`. Omit
parent business changes, child association IDs and parent name/legislation keys
from the child row. New-type children retain native parent business keys.

The observed metadata-only parent/name-key source failed with
`ORA-00942` in the loader's parent-ID resolver. The exact-ID carrier avoids
selecting that resolver. An approved live test verified that the exact-ID
carrier created the association while preserving the parent hierarchy and
certification definition, although the loader reported Failed with a serialized
parent-response diagnostic. Preserve that official result and reconcile live
state; do not replay a committed association or bypass Data
Loader. Reconcile the parent, association and referenced certification before
any further action.

Removing a link targets only the returned `AbsenceTypeCertificationId` under
the exact type's `certifications` child. Require current child operation/date
support, exact association identity and the normal immutable Data Loader
preview. Never route unlink intent to `absenceCertifications` parent DELETE or
whole-certification ZAP. Verify the link is absent and the certification
definition remains after the load.

An approved single-association live test of the metadata-only type context and
exact child-ID DELETE with `RangeMode=ZAP` completed successfully. Readback
verified an empty association collection, unchanged certification configuration,
and unchanged type parent, regions, usages and generated rules. This deletes
the association's history only; it is not a certification-definition ZAP.

## Plan Association Child

For a request that changes type details and also attaches a plan, retain the
complete request across loads. Follow the compound-request completion gate in
`ora-resource/ora_design_enforcement.md`; a parent-only successful load does
not complete the requested association. A status-check invocation must resume
that same request rather than close it from the current job's counts.

When a request associates an absence plan with an absence type, use the
registered `absenceTypes` Data Loader `plans` child. The child is optional: do
not require it for a standalone absence-type create, and do not require an
absence type for a standalone absence-plan create.

Require a verified Absence Plans workflow handoff for each requested
association. It must identify one exact current plan, its legislation and LDG,
effective dates, active status, and the plan values that the refreshed child
template marks as required. A name-only request must go through Absence Plans
`find_absence_plan_by_exact_name` followed by primary-key validation; do not
perform a type-local plan lookup or invent an ID. The plan must be active,
effective on the association date, and compatible with the type legislation
and LDG. Use a requester-supplied association date when present; otherwise use
the resolved absence type's `EffectiveStartDate`. Never substitute the system
date for this association-date default. The absence type's status does not
block a plan association; validate its exact effective-dated identity,
legislation, and LDG instead.

The live registered template is authoritative. Validate only the current
`plans` child attributes, parent key, and `RestAction` contract before
preparing the source. For every supported plans-child create or update flow, resolve the requested
association status through `resolve_type_plan_association_status`: read the lookup without a server-side q filter, page it completely and exclude C and P locally. Require one exact code/meaning match and map its
returned `LookupCode` to `PlanStatusCode` and its `Meaning` to
`PlanStatusMeaning` when that column is present. This is the status of the
type-plan association; do not derive it from the absence plan or absence type.
Map plan identity and compatibility values only from the verified handoff. Do
not send `AbsenceTypePlanId`, synthesize a plan/status/statutory display value,
reuse stale template columns, or invent a date-effective control. If the
refreshed template requires a value that the verified plan handoff or the
association-status LOV does not provide, stop as a template-contract gap rather
than guessing it. Do not query current type-plan associations solely to reject
a duplicate plan or priority: the Fusion REST/Data Loader layer owns those
business-rule validations and returns any resulting conflict.


## Registered Business Object Maintenance

Use [Absence Types registration maintenance](references/registration-maintenance.md)
only when the requester explicitly asks to diagnose, restore, stage, or publish
the `absenceTypes` Data Loader registration. It is separate from normal Absence
Type business-data loads and does not invoke the Redwood business-page profile
prerequisite.

Select exactly one operation:

- `capture-registration`: read the complete current source and live contract
  without saving or publishing.
- `stage-source-only`: prepare an immutable diff, obtain exact approval, save
  the approved APEX configuration, generate and verify its JSON, and stop
  without publishing to Fusion.
- `publish-registration`: publish one complete immutable registration only
  after a separate exact-payload approval, then verify all parent relationships
  and generated sections.

Approval to stage or save never authorizes publication. A successful APEX save
never means that the Fusion registration has been restored.

For every registration-maintenance operation, complete the reference's
preflight before any side effect and apply its fail-closed error handling. Redact
tokens, credentials, environment secrets, and sensitive payload values; never
print or persist token-cache contents. A save or publication is attempted once
only and an ambiguous result is reconciled read-only.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `absenceTypes` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "absenceTypes" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Required Portable Source Preparation and Verification

For an explicit request to nullify a non-required field, follow **Explicit
Optional-Field Nullification** in the linked Portable Source Preparation:
list only the user-requested fields in `clearFields`; the helper emits `#NULL`
only for those fields. Never infer a clear from omission, a blank, JSON
`null`, or optional-field metadata. Preserve required-field and UI restrictions.

The shared template-backed parent-only create exception does not apply to Absence Types. Every supported new Type retains its full pattern hierarchy and native-user-keys strategy with current LOCAL/PARENT metadata. Do not omit the strategy, regions or usages to get past a metadata blocker; a legacy root-only representation does not prove a complete supported Type create.

For REST Data Loader source preparation, read
[Portable Source Preparation](../references/portable-source-preparation.md)
and use `pillars/hcm/workforce-absence-management/absence/scripts/prepare_absence_source.py`.
Supply current registered metadata and resolved business decisions; do not
create ad hoc project or temporary generators. Verify the exact final DAT or
ZIP with `--verify` and `--model` before the existing Data Loader preview.
This local check does not replace task rules, live lookups, native business-key linkage
checks, immutable approval, submission, or post-load verification.

Complete the applicable Task Hook rules before calling an archive ready for
submission or requesting upload approval. An offline pass or a successful live
schema validation is not completed task validation. Follow the **Task Hook
Continuation** section of Portable Source Preparation: a returned `ready`
rule plan requires assisted execution by Codex, not a new executor or a pause
for the requester to execute the rules. If a required dependency,
identity or effective-date check has no supported route, report that
specific blocker before approval. Do not invent a global child-resource URL,
treat HTTP 404 as an empty result, or treat a current-date hierarchy scan as a
complete global/history collision check. The native-user-keys create route
does not generate numeric child IDs and requires no such collision check or
test-only waiver. It still requires exact metadata and business-key validation.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `redwood_profile_readiness`
- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-absence-management.absence` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

When interacting with a requester, identify inputs, missing values, and validation errors by their business-facing labels rather than raw Data Loader or REST attribute names. For example, say `Effective Start Date`, `Absence Pattern`, and `Legislative Data Group`, not `EffectiveStartDate`, `AbsencePatternCode`, and `LegislativeDataGroupId`. Keep raw attribute names only in technical artifacts, loader-source previews, or when the requester explicitly asks for them.

## Conditional Fast Formula Dependency

When a formula attachment is selected, changed or explicitly revalidated, follow
[Fast Formula dependency and resume](../references/fast-formula-dependency.md).
Delegate formula verification and confirmed prerequisite work to the Payroll
owner; retain this task's attachment bindings and core.data-loader workflow.
If an exact compatible formula is missing and the user requested creation,
collect only missing formula business inputs and continue through the existing
Payroll owner workflow to prepare, save, compile and verify it. Preserve all
parent/child attachment requests. Creation, compilation and the consumer load
retain separate previews and approvals. After verified owner completion,
automatically start a fresh invocation of this same skill at its registry
start_node and attach the verified ID after current consumer revalidation; the
original create-and-attach request supplies continuation intent. Do not require
a second handoff request or replay completed owner work. Verify the saved
consumer attachment before reporting the compound request complete. Unrelated
work does not invoke the dependency.

## Eligibility Profile Creation and Association

For an explicit profile creation or create-if-missing request, follow the
[shared Benefits eligibility handoff](../references/eligibility-profile-handoff.md). Delegate creation to
[Benefits Eligibility Profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md)
(`hcm.benefits-configuration.benefits-eligibility.eligibility-profiles`); this task owns the subsequent Absence association.
A profile-only request enters that provider before consumer-specific input or
Redwood readiness checks; it requires no Absence record or loader archive.

For create-and-attach requests, retain the complete requested association and
resume this task at its registry start node after verified provider completion.
Use `resolve_eligibility_profile` to resolve the created or existing profile
again in the selected target before preparing the association. Retain the
declared pagination, exact-match, identifier, and applicable rule checks.
Missing, ambiguous, incompatible, or failed lookups stop the attachment.
Unrelated operations do not invoke profile creation.
