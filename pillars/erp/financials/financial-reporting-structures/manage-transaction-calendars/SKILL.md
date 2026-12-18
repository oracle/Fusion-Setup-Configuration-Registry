---
skill_id: "erp.financials.financial-reporting-structures.manage-transaction-calendars"
name: "Manage Transaction Calendars Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Transaction Calendars under the Financial Reporting Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_TRANSACTION_CALENDARS"
task_name: "Manage Transaction Calendars"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
depends_on:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-transaction-calendars/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-transaction-calendars/current/"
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
  - "Delegates approved task exports and FSM imports to shared export and core Data Loader services."
  - "Persists sanitized project validation and verification evidence."
required_privileges:
  - "Manage Transaction Calendars setup access and appropriate FSM export/import privileges"
  - "Read access to selected reference services; Data Loader privileges for imports"
---

# Manage Transaction Calendars Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transaction Calendars` under `Financial Reporting Structures`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_TRANSACTION_CALENDARS`
- task_name: `Manage Transaction Calendars`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Transaction Calendars` under `Financial Reporting Structures`.

## Setup Task Metadata

- Task name: `Manage Transaction Calendars`
- Task code: `GL_MANAGE_TRANSACTION_CALENDARS`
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
- Functional area / Setup Object: `Financial Reporting Structures`
- Setup task name: `Manage Transaction Calendars`
- Setup task code: `GL_MANAGE_TRANSACTION_CALENDARS`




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

Use the parent functional-area skill `erp.financials.financial-reporting-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Qualification Status

Qualified native shapes include definition creation for all 128 explicit
workweeks, explicit bounded date initialization, same-name description updates
and updates to dates with an established baseline. Both BOSS read contracts are
qualified for current names, parent fields and complete declared date scopes.
A fresh parent-only control had zero dates after native completion; explicitly
importing every intended date succeeded through FSM and an additional BOSS
readback matched the complete intended scope. Do not infer native generation
of unsubmitted date rows. Require explicit intended coverage or a qualified
application coverage contract and an explicit/qualified security policy.
Automatic application-range discovery, rename/delete and configured DFF
operations remain unqualified. Registry readiness describes these supported
rules, not unrestricted operation support, project readiness or authorization.

## Resource Read Order

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaulting](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling](ora-resource/ora_error_handling.md).

Load the framework task-node execution guide returned by the planner before
consuming the compiled registry. Markdown owns task rules; the generated
`ora_rule_registry.json` is an execution manifest, not independent product
authority.

## User Inputs and Scope

Collect the operation, unique calendar name, optional description, desired
business weekdays, intended date coverage and any explicit date exceptions. Omitted weekdays use the
documented standard workweek. Explain the selected defaults before submission.
When the user is unsure, show the seven weekday choices, let the user select,
and revalidate; never substitute a different workweek for an invalid input.

An update identifies one existing calendar and an explicit change set. Keep
omitted values unchanged, including holidays and all unrequested date rows.
Do not infer that “create” authorizes overwriting an existing definition.
An empty weekday selection is distinct from omission: clarify whether the user
means no business days. A confirmed all-days-off FSM request is supported with
seven explicit N flags. Do not replace a confirmed empty workweek with the
omitted-workweek default.

This task defines a calendar. It does not assign it to ledgers, enable average
balances, execute journals/payments, modify accounting calendars, or provision
user roles. Its definition-access security flag requires an approved policy;
do not infer a default from another record. Weekdays and holidays are business decisions;
calendar IDs, audit data and reference-export records are never reusable
defaults.

## Guided Create and Update Requests

Accept a plain-language request; the user does not need to prepare CSVs or know
technical column names. Collect only missing business decisions, show the
effective workweek and exceptions, and revalidate after each selection. If a
workweek is unclear, offer standard Monday–Friday, every day, selected weekdays,
or no business days, then collect the actual selection. These are fixed weekday
choices, not tenant LOV values. Never turn invalid input into an unannounced
default. Resolve mandatory technical/security values from qualified target
policy; if that policy is unknown, explain the missing decision instead of
copying a diagnostic value.

| User intent | Required handling |
|---|---|
| Create a basic calendar | Collect a unique name, optional description, explicit/qualified security policy and intended coverage. Apply the disclosed standard workweek only when omitted and serialize all seven flags. Complete duplicate/dependency/template/Task Hook gates. For a complete calendar, import every intended date with the parent or in a separate full initialization stage; confirm after reviewing native completion logs. A parent-only import is definition-only |
| Create with a custom weekend, one business day, every day or no business days | Translate the confirmed seven-day selection directly into seven explicit flags. All combinations are qualified; do not require an existing transaction calendar to copy |
| Create with holidays or working weekends | Collect actual dates and explicit Yes/No decisions, establish intended coverage and derive weekdays. Build the complete initialization date set with the exceptions applied. Definition creation and full initialization may be separate approved imports. Only after baseline dates exist may subsequent updates contain exceptions alone. Reuse a compatible pristine template, never another import's approval. Sparse child rows are not a complete new calendar |
| Change the description | Resolve the exact existing parent and current baseline, retain its flags/security and unrequested values, and import the description change. A header-only child member was qualified for this shape; confirm from the reviewed native logs; preserve the existing date/exception baseline in preparation |
| Add or change date exceptions later | Resolve the existing parent, date keys and preserved-value baseline. Import only the requested date changes with the required unchanged parent representation. Prepare the change against the complete required preservation baseline and confirm from the reviewed native logs; do not treat omitted dates as deletion instructions |
| Rename, delete, change saved weekly defaults, reverse overrides or repeat an import | Do not infer support from a successful description/date update. Apply the corresponding qualified contract only when established; otherwise explain the specific unsupported operation. Recheck actual state before any retry |

A multi-stage request completes only after every requested stage has a terminal
native outcome and reviewed error-free logs, with all intended rows processed. If the parent succeeds but the
exception update fails, report the existing parent and outstanding exceptions
separately; reconcile before generating a corrected subset. Keep environment,
names, immutable packages and external request IDs in project evidence only.

## Confirmation Policy

Never use the task UI or browser for duplicate checks, import verification or
reconciliation, including diagnostic/fallback flows. All writes use core Data
Loader/FSM. Check native completion and read the parent/child import logs and
error details first. Terminal success with all intended rows processed and no
errors is valid confirmation and does not require a separate BOSS readback.
BOSS is used for pre-import checks and for user-requested additional readback
or unresolved/failed/partial outcomes. A successful complete full-data export
is the read fallback. If the permitted evidence cannot establish the required
result, report the gap; never replace it with UI inspection.

## Framework Execution

1. Enter through the implementation router and the selected project. Resolve
   target identity, authentication, exact task catalog match and CSV support.
   Complete the project's readiness choice and Run Book gates before imports;
   delegate execution to core services. Keep exports under the project's
   `exports/` tree and test/evidence artifacts outside tracked skill resources.
2. Obtain current-state evidence through the lookup resource. Public ADF GET
   comes first where complete, then a qualified supported BOSS GET. When those
   reads are unavailable or insufficient, use the authorized full task data
   export fallback. Do not treat a 403 as an empty result. A successful complete
   header-only export is empty; failed export status blocks the dependent import.
3. Resolve the accounting-calendar prerequisite and intended date coverage.
   Display filters are not create-coverage parameters. Do not hardcode a year, infer total dates from visible rows,
   or select another transaction calendar as a template. Public period LOV
   extrema did not match the observed generated start boundary in qualification;
   do not silently substitute them for the missing application range contract.
   Collect explicitly approved intended coverage or stop that initialization.
4. Acquire a fresh same-target **template-only** task export unless explicit,
   compatible pristine-template provenance is retained in the current context.
   Record source success, target/task/release/schema, acquisition identity and
   checksums in a sanitized project receipt. Reuse is allowed only after those
   checks; it never reuses duplicate evidence or import approval. Keep the
   original metadata member unchanged and fill only verified CSV attributes in
   a separate working package.
5. Compile and plan task resources using the framework resource-authoring
   scripts. Stop on unresolved CSV contracts or lookup readiness findings.
   Run setup-data/reference validation and the Data Loader Task Hook against the
   exact immutable package. Present the business changes and evidence through
   core's preview/approval flow. Core owns preview, approval and validation
   envelopes; follow its current persistence and integrity contract. Never
   reconstruct these outputs or copy them into task resources or prose logs.
6. Submit through `core.data-loader` with FSM routing and the exact task code.
   Preserve the uploaded artifact and request receipt. Observe core's separate
   initiation/status lifecycle; do not poll inside an initiation operation.
   Continue the user's requested verification through the declared status step.
7. Wait for terminal Data Loader/FSM completion, retrieve and read the parent
   and child ProcessLogs and error details, then confirm only when all intended
   rows were processed with no errors. This native result is valid confirmation;
   no separate BOSS readback is mandatory. Label native object/row units
   accurately. Use API/export reads for explicitly requested additional readback
   or unresolved/failed/partial outcomes, and never use task UI verification.
8. Reconcile failures before retry. Preserve actionable native errors and
   request/process identifiers only in project evidence. Never retry an
   uncertain create or import blindly.

## Data Model and Source Boundaries

| Object | Documented relationship | Execution implication |
|---|---|---|
| GL_TRANSACTION_CALENDAR | Parent key TRANSACTION_CALENDAR_ID; unique NAME; seven weekday flags, description and definition-security flag | Resolve identity by verified task contract. SQL column names and lengths do not establish CSV headers or native serialization |
| GL_TRANSACTION_DATES | Composite key TRANSACTION_CALENDAR_ID and TRANSACTION_DATE; parent FK; DAY_OF_WEEK and BUSINESS_DAY_FLAG | Validate the complete intended date collection before import; confirm using reviewed native logs, and compare stored keys/flags only for an additional requested or issue-driven readback |
| GL_LEDGERS | TRANSACTION_CALENDAR_ID references the calendar | Ledger assignment and posting controls belong to their own setup tasks |

The fresh task template establishes GL_TRANSACTION_CALENDAR.csv and
ORA_GL_TRANSACTION_CALENDAR_DATE.csv, linked by the child column
GL_TRANSACTION_CALENDAR.Name. TransactionDate identifies each date within that
parent. The template exposes no surrogate calendar ID column. Preserve its exact
headers and metadata. Native parent-only definitions accepted all 128 explicit Y/N
workweeks, including all N, with blank audit/DFF values and no submitted date records.
Blank weekday/security cells failed; both explicit SecurityFlag Y and N were
accepted, without establishing a universal security default or equivalent
permission behavior. Child dates accepted ISO YYYY-MM-DD, matching uppercase
three-letter English weekdays and Y/N business flags. New parents with sparse
date rows exposed only those dates: do not treat that shape as complete coverage.
Parent-only completion does not establish date creation. Import the complete
intended initialization collection, with any requested exceptions. Later
exceptions-only updates require a verified existing date baseline.
Same-name description and date updates were verified within a declared annual scope; rename/delete and unrestricted historical preservation remain
unqualified. A metadata-only full-data ZIP caused by an oversized intermediate
XML is incomplete even when its overall status is completed with warnings.

Qualified BOSS read resources are transactionCalendarsView and
transactionCalendarDatesView under General Ledger Setup. Their exact fields,
flat calendar-ID linkage, boolean types, filters and paging are in the lookup
resource. Exact-name filtering is case-sensitive; create checks must compare
the complete current-name set case-insensitively locally. Use full-data export
only when these supported reads are unavailable or insufficient.

Sources: [26D transaction calendar product behavior](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/set-up-average-balance-processing.html),
[26D Financials REST index](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html),
[26D accounting periods GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountingperiodslov-get.html),
[26A parent table](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/gltransactioncalendar-16918.html),
and [26A date table](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/gltransactiondates-28240.html).
The accessible product/REST sources are 26D; a newer 27A product topic was not
available during research. Exact 26D table topics were not resolved, so the
older 26A table references are explicitly limited to model corroboration.
Resolve the latest available topic and actual target release at execution;
the REST path version is not a quarterly Fusion release.

## Scenario Qualification

Keep concrete test inputs, names, environment, requests and comparisons in the
active project. Run one new value at a time until the native contract is proven.
Record source validation, native completion/log confirmation and any requested
additional API/export readback separately. Do not perform UI verification.

| Partition | Meaningful cases | Current evidence |
|---|---|---|
| Required fields and identity | Blank name, unique name, duplicate current name, name length boundary, whitespace and former-name conflict | Enforce required Name and published name/description limits. Native tests accepted name 25 and description 240. BOSS current-name checks compare case-insensitively locally. Other identity cases remain gated |
| Workweek | Omitted standard weekdays, seven days, one day, alternate weekend, explicit empty and each seven-flag combination where a contract supports it | All 128 explicit Y/N combinations succeeded in separate native imports; all parent flags matched BOSS and additional scoped date comparisons were retained. Each individual blank flag and all seven blank failed. Apply business defaults before serialization; an explicitly empty workweek differs from omission |
| Date exceptions | Weekday holiday, working weekend, multiple exceptions, invalid date, leap date, conflicting duplicate, out-of-coverage date | All four weekday/weekend Y/N pairings imported accurately. Sparse populated creates exposed only supplied dates. A complete annual create and a staged two-date update matched the complete checked annual scope. Invalid/leap/out-of-coverage native cases remain unqualified |
| Creates | Definition-only versus explicit date initialization; preserve a service-only control | Parent values and text boundaries were accepted. A fresh definition had zero BOSS dates after native completion using the qualified service reads; explicit bounded date initialization then matched every intended date through BOSS alone. Never claim parent-only import generates complete dates |
| Updates | Description-only, add/modify/revert one date override, preserve other dates, additive separate import, idempotent repeat | Separate same-name description and two-date exception updates succeeded through Data Loader/FSM, retained parent defaults/description and preserved every other date in the checked annual window. General rename/delete, weekly-default changes, idempotent repeat, override reversal and all-year history remain unqualified |
| Read contracts and failures | Exact/case-variant/absent names, quoted literals, parent/date filters, stable paging, BOSS forbidden and export size failure | After read permission was granted, both BOSS views returned 200 and complete parent/scoped-date paging was qualified. Exact-name filtering is case-sensitive. Earlier 403 and metadata-only oversized-export failures were retained. No empty result is inferred from either failure |
| Native outcomes | Successful parent/date import, partial failure, status timeout, post-import mismatch | Successful creates/updates and required-attribute failures were observed. Sparse date creates were natively successful but incomplete for full-calendar intent. UI verification is not a permitted workflow. Native object counts are not date counts. Partial success, all-year storage coverage and direct database read-back remain unverified |

Do not claim universal coverage from representative tests. Weekly flags form a
finite cross-product; names, descriptions and dates require boundary and
equivalence partitions. A locally blocked input is not a native Fusion rejection.
