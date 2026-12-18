---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.configure-default-benefits-relationships"
name: "Configure Default Benefits Relationships Setup Task Guidance"
description: "Provides task-specific setup guidance for Configure Default Benefits Relationships under the Benefits General Configuration functional area."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_LEGAL_ENTITY_INFORMATION"
task_name: "Configure Default Benefits Relationships"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM benefits configuration pillar team"
version: "0.1.6"
inputs:
  - "country"
  - "usage"
  - "from_date"
  - "to_date"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "resolved_fsm_csv_row"
  - "prepared_fsm_package_ref"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/configure-default-benefits-relationships/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/configure-default-benefits-relationships/current/"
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
  - "Exports current setup data through shared.setup-export.task-level-export to classify submitted rows as create or update."
  - "Locally populates a native FSM template package after validation; Core Data Loader owns upload and import approval."
required_privileges: []
---

# Configure Default Benefits Relationships Setup Task Guidance

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Default Benefits Relationships` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_LEGAL_ENTITY_INFORMATION`
- task_name: `Configure Default Benefits Relationships`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure Default Benefits Relationships` under `Benefits General Configuration`.

## Restricted User Input Contract

Accept only the following user-supplied values for each default-benefits
relationship row:

| User input | Required | Format and rule |
|---|---|---|
| Country | Yes | Full country name; resolve it through the Territory LOV before preparing the FSM CSV. |
| Usage | Yes | Benefits system usage meaning; resolve it through the common lookup LOV before preparing the FSM CSV. |
| From Date | Yes | User-provided date; normalize to `YYYY-MM-DD` using ora_input_validation.md before validation and CSV mapping. |
| To Date | No | Default to `4712-12-31` on create when omitted or blank. Preserve a supplied date and normalize to `YYYY-MM-DD` using ora_input_validation.md before validation and CSV mapping. Strict date ordering remains advisory in ora_design_enforcement.md. |

Do not accept user input for any other `ORA_BENEFIT_PROGRAM_LEGAL_ENTITY_DEFAULTS.csv`
column. Preserve the template header and apply the required system defaults and
derived benefit relation name below.

On create, when To Date (`to_date`) is omitted, null, empty, or whitespace-only,
set it to `4712-12-31` before date validation, recommendation review, and CSV
mapping to `DateTo`. Show the applied default in validation results and the
loader preview. Preserve and validate any supplied nonblank date; never replace
an invalid or ambiguous date with the default. On edit, an omitted To Date
retains the exact current row's value; do not expand the update fields.

Automatically convert unambiguous year-first dates, including `YYYY/MM/DD`,
to `YYYY-MM-DD` without asking the user to reformat or approve a separator-only
change. Preserve the calendar date; trim surrounding whitespace and zero-pad
one-digit months and days. For example, `1951/01/01` becomes `1951-01-01` and
`4712/12/31` becomes `4712-12-31`. The owning normalization contract is
[ora_input_validation.md](ora-resource/ora_input_validation.md). Ask for
clarification only when the calendar date cannot be determined unambiguously;
invalid calendar dates remain input errors. Normalize before date-order review,
recommendation display, and loader-source capture. A later business-date change
still requires the exact displayed Apply proposal and revalidation.

Reject a request that supplies any value for `AddPriAsgnTreatCd`,
`MultiAssignmentFlag`, `AddAsgnTreatCd`, or `BenefitRelationName`. These are
system-controlled columns: the first three use the required defaults and
`BenefitRelationName` is derived only from the resolved product code.

## Reference Lookups and FSM CSV Mapping

Perform the following read-only lookups through
`core.fusion-api.rest-api-client`, with `REST-Framework-Version: 9`, before
building the FSM CSV row. These lookups validate and translate user-facing
values; they do not authorize an import.

| User input | Read-only Fusion lookup | Exact-match rule | Resolved value | FSM CSV column |
|---|---|---|---|---|
| Country | `GET /fscmRestApi/resources/11.13.18.05/territoriesLOV` | Retrieve `TerritoryShortName` and `TerritoryCode`; require exactly one row whose `TerritoryShortName` exactly equals the supplied Country. | `TerritoryCode` | `LegislationCode` |
| Usage | `GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV?finder=LookupTypeFinder;LookupType=BEN_SYS_CODE` | Retrieve `Meaning` and `LookupCode`; require exactly one row whose `Meaning` exactly equals the supplied Usage. | `LookupCode` | `ProductCd` |
| From Date | No lookup | Normalize the supplied date to YYYY-MM-DD and validate the calendar date. | Normalized From Date | `DateFrom` |
| To Date | No lookup | Apply the create default when absent; otherwise normalize the supplied date to YYYY-MM-DD and validate the calendar date; evaluate strict date ordering through the advisory recommendation workflow. | Normalized To Date | `DateTo` |

Follow all returned pages before deciding that a lookup has zero, one, or more
than one exact match. A zero or multiple match, an invalid or unresolved ambiguous date,
an authentication or authorization failure, or an unexpected
response shape blocks CSV preparation. Never select the first LOV result or
substitute a country or usage code supplied by the user.

Equal or reversed dates and duplicate country/usage pairs within the user input are advisory
warnings. An explicit decision and acceptance of the displayed final warning
allow loader preview with those values; these failures are not hard validation
errors. Oracle may still reject an import under its own validation rules.

The resulting `ORA_BENEFIT_PROGRAM_LEGAL_ENTITY_DEFAULTS.csv` row is limited
to this mapping:

| FSM CSV column | Source |
|---|---|
| `LegislationCode` | `TerritoryCode` returned for Country |
| `ProductCd` | `LookupCode` returned for Usage from lookup type `BEN_SYS_CODE` |
| `DateFrom` | Validated, normalized From Date in YYYY-MM-DD |
| `DateTo` | Validated, normalized To Date in YYYY-MM-DD |

## Required FSM Defaults and Benefit Relation Name

Always populate these FSM CSV attributes with the stated values. They are
system defaults, not user inputs, and may not be overridden.

| FSM CSV column | Required value |
|---|---|
| `AddPriAsgnTreatCd` | `Y` |
| `MultiAssignmentFlag` | `N` |
| `AddAsgnTreatCd` | `DEFAULT` |

Derive `BenefitRelationName` from the resolved `ProductCd` only:

| Resolved `ProductCd` | `BenefitRelationName` |
|---|---|
| `BEN_OAB` | `DFLT` |
| `BEN_UNRST` | `UNRST` |

If the resolved product code is not listed, stop before CSV preparation; do
not invent a benefit relation name or accept one from the user.

## Setup Task Metadata

- Task name: `Configure Default Benefits Relationships`
- Task code: `BEN_MANAGE_LEGAL_ENTITY_INFORMATION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export the template/spec and current setup data with
   `shared.setup-export.task-level-export`, following its environment, privilege,
   catalog, storage, and approval checks. Explicitly select `--data` for the
   current-data export; a template-only ZIP cannot establish row existence.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Classify every submitted row using the data-export matching contract below,
   then run the task-local recommendation workflow before loader preview.
5. Prepare the native FSM source using the instruction-based contract below.
6. Import setup task data with `core.data-loader`, retaining its separate preview
   and approval workflow.

### Data export and create/update matching

For a create-or-update request, request a fresh, unfiltered `--data` export for
`BEN_MANAGE_LEGAL_ENTITY_INFORMATION` from the selected target environment.
Keep it separate from the empty template/spec ZIP used for package assembly.
Verify successful completion, task/environment identity, metadata, CSV header,
and complete readable rows before matching. Apply the package path and ZIP
safety checks below to both archives; the data CSV may contain zero or more
rows. Preserve both source archives. Follow the repository data policy before
downloading; if the export client cannot write to an allowed destination, stop
with a storage blocker rather than persisting protected data under `project/`.

After resolving Country and Usage, compare each submitted row with exported
`ORA_BENEFIT_PROGRAM_LEGAL_ENTITY_DEFAULTS.csv` rows using exact equality of
`LegislationCode` and `ProductCd`. This is the task's matching policy; dates
are values to update, not matching criteria. Do not use approximate names,
date overlap, or the first result to select a row.

| Matching exported rows | Operation and resulting values |
|---|---|
| Zero | Create. Use supplied dates; default absent To Date to `4712-12-31`. A successfully verified complete export with zero data rows is valid evidence of no match. |
| Exactly one | Update (edit). Retain the exact exported row as current-state evidence. Use supplied normalized From Date and any supplied nonblank To Date; omitted, null, empty, or whitespace-only To Date retains the exported `DateTo`. Do not apply the create default on update. |
| More than one | Stop with an input/identity blocker. Report the ambiguous match with sanitized references and request clarification; do not select a row or fall back to create. |

Missing, failed, incomplete, unreadable, or wrong-environment data exports never
mean no match. Stop and follow the selected export workflow's diagnostics and
retry policy. Validate retained dates as well as supplied dates; do not replace
an invalid or missing exported `DateTo` with the create default.

For an update, verify that the native FSM metadata supports identifying and
updating the matched record with this task's allowed CSV columns. Do not invent
an operation column, REST mutation, or undocumented import key. If the native
contract cannot represent the exact update, stop with a catalog/metadata
blocker. Existing system-controlled values must satisfy the required defaults
and derived name, and `Language`/`Name` must be blank under this package contract;
otherwise stop rather than overwrite unrelated existing configuration.

Include each row's create/update classification, matched-row reference, current
and resulting values, and export process/artifact references in validation and
the loader preview, subject to the repository data policy. Keep only sanitized
references in durable project records. Matching selects the operation and exact
edit context; advisory uniqueness still compares submitted rows only. If Apply
changes Country or Usage, repeat matching against the verified export and
rebuild resulting values before revalidation. If environment or export evidence
changes, reclassify and obtain a fresh loader preview and approval.

## Instruction-Based FSM Package Preparation

This section is the declared local preparation route for this task. Follow it
with standard local CSV/XML/ZIP tools; a dedicated builder script or new Core
adapter is not required. Preparation makes no Fusion calls and grants no upload
or import authority. Use the shared export and REST clients for the preceding
export and reference checks.

### Source and preflight

Use the native template/spec ZIP obtained through
`shared.setup-export.task-level-export` for the selected environment and
`BEN_MANAGE_LEGAL_ENTITY_INFORMATION`. A previously obtained template may be
reused when its task, environment and applicable schema are verified; refreshing
it uses the export workflow's own approval gate. Preserve the source ZIP.

Before writing a candidate, confirm the project has an active Run Book, all
four resolved values (including any create default or retained update To Date)
and LOV resolutions pass, data-export matching and native update identity are
verified, the required defaults are supported, and
recommendation decisions, revalidation and final warning review are complete.
Plan the member replacements, exact row count and destination first.

Open the ZIP without extracting arbitrary paths. Reject invalid ZIPs, duplicate
member names, absolute or traversing paths, and ambiguous CSV/metadata members.
Require exactly these two file members at the archive root:

- `ORA_BENEFIT_PROGRAM_LEGAL_ENTITY_DEFAULTS.csv`
- `ASM_SETUP_CSV_METADATA.xml`

Parse the metadata as XML without resolving external entities. Require its
`ObjectShortName` to be `BEN_MANAGE_LEGAL_ENTITY_INFORMATION`, `ObjectType` to be
`TASK`, `ProcessEnv` to match the selected environment, and its business-object
metadata to identify `ORA_BENEFIT_PROGRAM_LEGAL_ENTITY_DEFAULTS`. Require the
template CSV to have zero data rows and exactly the following unique columns;
retain the header order observed in that verified template:

```csv
"LegislationCode","ProductCd","AddAsgnTreatCd","AddPriAsgnTreatCd","BenefitRelationName","DateFrom","DateTo","MultiAssignmentFlag","Language","Name"
```

A changed member set, missing/extra/duplicate column, populated source CSV or
metadata mismatch is a `catalog_or_metadata_mismatch` blocker. Do not guess a
new schema, merge application rows or silently discard unknown members.

### Populate and assemble

Create exactly one CSV data row per final validated user-input row, in input
order, using only submitted creates and matched updates. Do not copy unrelated
exported rows into the candidate. Apply the earlier reference mapping and defaults:

| CSV column | Value |
|---|---|
| `LegislationCode` | Exact resolved `TerritoryCode` |
| `ProductCd` | Exact resolved `BEN_SYS_CODE` lookup code |
| `AddAsgnTreatCd` | `DEFAULT` |
| `AddPriAsgnTreatCd` | `Y` |
| `BenefitRelationName` | `DFLT` for `BEN_OAB`; `UNRST` for `BEN_UNRST` |
| `DateFrom` | Final normalized From Date, `YYYY-MM-DD` |
| `DateTo` | Final normalized To Date, `YYYY-MM-DD` |
| `MultiAssignmentFlag` | `N` |
| `Language` | Empty field |
| `Name` | Empty field |

`Language` and `Name` remain blank; do not request, derive or default them.
Use a CSV writer with UTF-8, comma delimiters, double-quote escaping and one
header row. Quote every field and preserve empty fields. Do not use spreadsheet
formatting, string concatenation, additional records or guessed values.

Write a new native ZIP containing the populated CSV under its original member
name and the original `ASM_SETUP_CSV_METADATA.xml` bytes unchanged. Preserve
metadata even when it describes the source export; do not rewrite process,
environment, task or business-object metadata as an import request. Never
overwrite the source or an existing candidate.

Select a destination allowed by the repository data policy before writing.
Customer data and sensitive values must not be stored in tracked files or under
`project/`; use an authorized local source location outside those areas when
needed. If no permitted destination is available, stop with a data-handling
blocker. This native source preparation does not authorize persistence of Core
Data Loader session snapshots, previews, approvals or generated payload copies.

### Verify and hand off

Reopen the candidate and verify ZIP integrity, the exact member set, unchanged
metadata bytes, retained CSV header order, exact submitted row count and every
mapped/default/blank field. Reparse dates and confirm they equal the final
normalized values, including retained update dates. Verify each classification
and matched identity against the data-export evidence. A verification or write failure blocks handoff; classify it
as `input_validation`, `catalog_or_metadata_mismatch` or `artifact_persistence`
as appropriate. Retain sanitized diagnostics and rebuild only after correction.
Local preparation never retries a Fusion export, upload or import.

Return the candidate source path as `prepared_fsm_package_ref`. Register only
permitted artifact references and sanitized validation/run evidence through the
existing project-management skills; record token usage without copying the
CSV rows or protected package contents into project artifacts.

Start Core Data Loader's standard persistent session from `core/data-loader`
using the candidate path, the selected project's canonical `task-context.json`,
exact task name `Configure Default Benefits Relationships` and its positive
task-context sequence. Core captures the native ZIP, performs its Task Hook
checks and presents its final preview. Follow Core's authoritative approval
workflow before upload/initiation; template-export approval and local package
preparation do not approve the data load. If inputs or the source change,
cancel the pending session, rebuild, revalidate and obtain a fresh preview.

## Recommendation Workflow and Read Order

After Task Hook's `data-load` route or `resolve-task-rules` selects this task,
load Core Data Loader's [task rule registry execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md).
Use the returned `registryPath` and validated task plan for
`BEN_MANAGE_LEGAL_ENTITY_INFORMATION`; confirm the exact task identity and
`readiness.status: ready` before starting at `start_node`. Handle any explicit
readiness override only through Core Data Loader's documented override workflow.
Read each reachable node's owning source file and anchor, verify its prerequisites
and `applies_when`, and follow only its declared outcome and transition. Stop on
missing sources or inconsistent graph definitions; do not repair or infer them
at runtime. Record node outcomes and sanitized evidence, then aggregate ordered
`ruleResults` per planned resource before `build-task-preview`. These rule
results do not authorize a data load; Core retains its separate approval gate.
Read the owning resources:

1. [Input validation and Apply revalidation](ora-resource/ora_input_validation.md).
2. [Best practices, presentation, decisions, and resume](ora-resource/ora_design_enforcement.md).
3. [Loader handoff and error handling](ora-resource/ora_error_handling.md).

The recommendation graph starts after the established input, reference lookup,
and required-default checks above. Check country/usage uniqueness only among
the rows submitted in the current user input, using their resolved country and
usage pairs. A single submitted row passes this check. Do not compare against
application configuration or exported setup-data rows for advisory uniqueness,
or issue an unverified-uniqueness warning. Country and usage LOV resolution
remains required for reference validation. The data export is mandatory for
create/update matching under the contract above; it does not expand the
input-only uniqueness rule. The separate template/spec export supplies the
empty package for preparation.
For edit, resolve the exact current row and merge unchanged values for evaluation
without silently expanding update fields. An ambiguous edit identity remains a
separate blocker. Delete and read-only operations skip these recommendations.

Complete recommendation decisions, Apply revalidation, and final warning
acknowledgement before passing final values to Core Data Loader. Rebuild a
changed CSV through the existing mapping and defaults. Persist the displayed
recommendation, exact proposal, decision, evidence, resulting values, and warning
acknowledgement in the invoking project's decision/run record, with sanitized
references under the repository's data policy. These decisions authorize only
staged input changes; Core Data Loader owns approval for the exact environment,
operation, and immutable import artifact. No direct REST mutation is introduced.

Use this task metadata when invoking those skills:

- Offering: `Benefits Configuration`
- Functional area / Setup Object: `Benefits General Configuration`
- Setup task name: `Configure Default Benefits Relationships`
- Setup task code: `BEN_MANAGE_LEGAL_ENTITY_INFORMATION`




## Inputs

- `country`
- `usage`
- `from_date`
- `to_date` (optional on create; defaults to `4712-12-31` when absent)

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `resolved_fsm_csv_row`
- `prepared_fsm_package_ref`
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
