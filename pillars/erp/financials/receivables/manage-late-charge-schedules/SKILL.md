---
skill_id: "erp.financials.receivables.manage-late-charge-schedules"
name: "Manage Late Charge Schedules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Late Charge Schedules under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_LATE_CHARGE_SCHEDULES"
task_name: "Manage Late Charge Schedules"
parent_skill_id: "erp.financials.receivables"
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
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-late-charge-schedules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-late-charge-schedules/current/"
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

# Manage Late Charge Schedules Setup Task Guidance

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULES::ScheduleName, AR_CHARGE_SCHEDULE_HEADER::BucketName, AR_CHARGE_SCHEDULE_HEADER::EndDate, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::SetCode, AR_CHARGE_SCHEDULE_HEADER::StartDate, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_HEADER::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::BucketName, AR_CHARGE_SCHEDULE_LINE::BucketSequenceNum, AR_CHARGE_SCHEDULE_LINE::Rate, AR_CHARGE_SCHEDULE_LINE::SetCode, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.StartDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.EndDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.BucketName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.SetCode -->
<!-- fscr-update-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::Rate -->

## Purpose

Create and maintain late charge schedules that assign an amount or percentage to existing interest-tier levels. The model is a named schedule, its effective headers, and the header's tier lines. This task does not create interest tiers, assign customer/profile currencies, calculate late charges, or submit invoices.

## Read Order and Readiness

1. Read [input validation](ora-resource/ora_input_validation.md).
2. Read [dependency readiness](ora-resource/ora_dependency_readiness.md) and the named definitions in [reference lookups](ora-resource/ora_reference_lookups.md).
3. Read [defaulting rules](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), then [error handling](ora-resource/ora_error_handling.md).
4. Select the exact task entry in [the compiled registry](ora-resource/ora_rule_registry.json). Use the repository rule planner and task-node execution guide; an incomplete or blocked plan is not permission to prepare an executable import.

Source review supports task-level create and update. Field support is independent: the markers above list reviewed inputs, not proof that every candidate is ready. Required values, identity, dependencies and known validations still apply. Evaluate reference requirements only for the selected operation. Root-only non-DFF work does not require a child reference. Child work requires qualified evidence for every imported reference, including unchanged ancestor context; missing authority stops that work.

## Source-Backed Task Behavior

- The setup has a named schedule, effective headers and tier lines. Create and update support is field-specific. There are 13 own business create fields, six derived ancestor selectors and five non-key update fields. Ancestor selectors carry selected parent identity and are not independent business inputs. (SRC-CS-AM-XML, SRC-CS-ROOT-VO, SRC-CS-HDR-VO, SRC-CS-LINE-VO, SRC-CS-BO-REFERENCE-SEED)
- A root-description update selects ScheduleName only. Header updates require the complete header identity; line updates require the complete parent and tier identity. Preserve every unrequested business value and sibling row from the fresh baseline; service-owned audit effects remain separate. (SRC-CS-ROOT-EO, SRC-CS-HDR-EO, SRC-CS-LINE-EO, CODE-HOOK-CANDIDATE)
- Effective dates participate in header matching, including a blank optional EndDate. The task-specific runtime retains the full one/five/eight-component root/header/line identity. An explicit blank EndDate retains the source null alternate-key component; missing properties and JSON null are rejected. Do not invent a sentinel or infer an in-place date-key update. (SRC-CS-HDR-EO, SRC-CS-LATE-CHARGE-BO-SEED, CODE-HOOK-CANDIDATE, SRC-CS-MIGRATOR-HELPER-FSCORE-1225)
- Input validation owns date ordering, rate lower-bound checks and audit-input rejection. A nonnegative Rate validator is evidenced; the same Amount validator is not established. Do not invent a rate ceiling, Amount restriction, import default or decimal scale. (SRC-CS-HDR-EO, SRC-CS-LINE-EO, SRC-CS-ROOT-VO, SRC-CS-HDR-VO, SRC-CS-LINE-VO)
- Design enforcement owns overlap checks across all active headers under the same schedule. Preserve its exact duplicate-start/open-end/strict-interior behavior; do not invent an inclusive-boundary overlap rule. (SRC-CS-HDR-IMPL)
- The task UI requires Rate for RATE and Amount for AMOUNT. This establishes UI behavior; it does not prove that the import server rejects both supplied columns or supplies a missing value. (SRC-UI-INTEREST-TIER-MANAGE)
- UI and import channels differ: ScheduleHeaderType is editable only during insertion in the UI VO. The update fields above describe the reviewed FSM service path; do not offer a UI method update or treat a service attribute as proof of UI editability. (SRC-UI-CHARGE-SCHEDULE-HEADER-VO, SRC-CS-HDR-VO, SRC-CS-HDR-EO)
- The UI checkbox maps true to A and false/null to I, and the UI VO defaults Status to I. Serialize an explicitly selected Status code for import; neither UI fact proves an import default or the complete accepted status domain. (SRC-UI-CHARGE-SCHEDULE-HEADER-ROW, SRC-UI-CHARGE-SCHEDULE-HEADER-VO)
- Reference-set, interest-tier and tier-level import mechanics are source-bounded. Exact remaining source and current-population gaps, method/status mapping and deployed DFF requirements remain in the named reference definitions. Evaluate approved-workflow evidence locally; the task declares no callable lookup endpoint. An active-bucket validation view does not establish an additional bucket-type restriction. (CODE-HOOK-CANDIDATE, SRC-CS-HDR-EO, SRC-CS-INTEREST-TIERS-VVO-EXCERPT, SRC-CS-MIGRATOR-HELPER-FSCORE-1225)
- Audit fields are service-owned and cannot be supplied as business inputs. Reject audit inputs and preserve every unrequested business value, including DFFs. Baseline rows with incomplete reference identity remain unrequested opaque records: preserve their complete business values and multiplicity without manufacturing target keys. (SRC-CS-ROOT-VO, SRC-CS-HDR-VO, SRC-CS-LINE-VO)
- Task-local guidance and offline helpers do not authorize Fusion writes. Retain the active Run Book, Task Hook and Data Loader gates, one submission and separate fresh-export verification. No physical deletion, cleanup lifecycle, rename or reparenting is qualified. (SRC-CS-AM-XML, CODE-HOOK-CANDIDATE)
- Authoring evidence is supplemental; 26.10 live qualification remains pending. A passing guard or static test is not evidence of a successful package/import/reconciliation business flow. (SRC-FSM-PACKAGE)

## Requested Business Values

Ask for the intended create or update operation and exact schedule. For a new effective header obtain the business start date, any end date, charge method, status and existing interest-tier/set context. Obtain the requested amount or rate for each exact existing tier sequence; do not invent an amount, rate, date, reference set, bucket, sequence or status.

For updates, select the exact identity of the entity being changed and preserve all unrequested business values and sibling rows; service-owned audit effects remain separate. A root ScheduleDescription update needs ScheduleName only; retain its children from the fresh baseline without asking the caller to select an unrelated header or line. A header target needs its root, bucket/set and both effective dates; the underlying alternative key is ScheduleId, AgingBucketId, EndDate, StartDate. A line target needs the complete parent identity plus the resolved tier level. Preserve a blank optional end date as blank; do not drop it from identity, replace it with a sentinel or infer an old-key/new-key update mechanism.

Header-only and line-only candidates carry the necessary qualified ancestor rows with unchanged business values and cleared audits. Missing or ambiguous parents stop the candidate. A new parent requires an explicit requested create. Candidate validation rejects additional rows, changed dependency values and unrequested business cells on new rows.

Ordinary supported updates concern ScheduleDescription, ScheduleHeaderType, Status, Amount or Rate in their owning entities. Rename, date-key change, reparenting, set/bucket/sequence change, end-dating and physical deletion are not qualified operations. They cannot use an unresolved-field override to bypass identity protection. A writable service attribute or a service delete flag does not establish an FSM lifecycle operation.

Audit inputs are read-only. DFF storage is exposed, but deployed context, segment requiredness and value sets are unresolved. Preserve existing DFF values; do not invent contexts, segment values or defaults.

## Governed Workflow

Begin the implementation journey with the canonical implementation router and active Run Book. Keep task scope, user intent and selected environment in that workflow. This skill owns product guidance and validation; Run Book owns orchestration and Data Loader owns package processing, immutable preview, approval and Fusion writes.

Obtain the exact same-task template and fresh current export through the declared shared export route. Validate task identity, three-member CSV hierarchy, exact header order, metadata and row widths, including trailing empty fields. Preserve fresh baseline metadata and unrequested setup. Never hand-build a Fusion import request or substitute a table/extract/read model for a supported write route.

Apply known deterministic checks first. Require complete unambiguous identity. Keep incomplete reference checks non-executable; do not invent a GET endpoint or substitute stale exported values for selected-environment reference validation. An unresolved business field can enter governed application validation only when the active adapter explicitly permits it for the exact operation/field and the implementor accepts the disclosed uncertainty. This never waives keys, audits, known invalid values, registry readiness, environment authority or candidate-specific approval.

Return the exact missing facts and one next action when blocked. Once all gates pass, route validation and immutable preview through core.data-loader, obtain its required separate confirmation/approval, and submit once through its active contract. Changed input requires a new preview and approval. An uncertain or rejected import does not authorize retry. Verify through a fresh exact-task export and report Fusion result, persisted-state verification and Run Book progress independently.

## Evidence and Qualification Boundary

The reviewed source model and exact-task supplemental export establish authoring evidence. They do not qualify the maintenance release at runtime. Public Financials guidance used for authoring is 26D; 26.10 live qualification remains pending. Source IDs in resources refer to the external authoring evidence register, not bundled source files or a live reference service.

Official guidance: [late charges using interest tiers](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/how-late-charges-are-calculated-using-interest-tiers.html). It explains Amount/Percentage business concepts; package-code normalization and import rejection behavior remain separate source requirements.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_LATE_CHARGE_SCHEDULES`
- task_name: `Manage Late Charge Schedules`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Late Charge Schedules` under `Receivables`.

## Setup Task Metadata

- Task name: `Manage Late Charge Schedules`
- Task code: `AR_MANAGE_LATE_CHARGE_SCHEDULES`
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
- Functional area / Setup Object: `Receivables`
- Setup task name: `Manage Late Charge Schedules`
- Setup task code: `AR_MANAGE_LATE_CHARGE_SCHEDULES`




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

Use the parent functional-area skill `erp.financials.receivables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
