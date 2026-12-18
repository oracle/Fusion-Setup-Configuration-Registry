---
skill_id: "erp.financials.general-ledger.manage-accounting-and-reporting-sequences"
name: "Manage Accounting and Reporting Sequences Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Accounting and Reporting Sequences under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_ACCOUNTING_AND_REPORTING_SEQUENCES"
task_name: "Manage Accounting and Reporting Sequences"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.1"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-accounting-and-reporting-sequences/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-accounting-and-reporting-sequences/current/"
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

# Manage Accounting and Reporting Sequences Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Accounting and Reporting Sequences` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_ACCOUNTING_AND_REPORTING_SEQUENCES`
- task_name: `Manage Accounting and Reporting Sequences`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Accounting and Reporting Sequences` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Accounting and Reporting Sequences`
- Task code: `GL_MANAGE_ACCOUNTING_AND_REPORTING_SEQUENCES`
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
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Accounting and Reporting Sequences`
- Setup task code: `GL_MANAGE_ACCOUNTING_AND_REPORTING_SEQUENCES`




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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

Use the six resources in order: [input validation](ora-resource/ora_input_validation.md), [reference resolution](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaulting](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [error handling](ora-resource/ora_error_handling.md).

- The declared FSM CSV alternate key identifies a package row. It is independent of the import hook's actual matching criteria. Context Name is an environment-scoped package alias, not a portable business name. Resolve the customer's table/event/ledger/legal-entity context against the fresh target export and preserve that target alias. The task runtime rejects a duplicate or wrong-context actual match before candidate generation; it never takes the first result. A distinct CSV alternate key does not prove that an assignment create is safe when the actual matcher would update another row.

- Create and matching update are task-supported with explicit per-field ownership and source validators. These are FSM import capabilities, not a complete inventory of Fusion UI operations. Assignment end-dating and the two distinct Disable actions require the route qualification below. Renaming, moving or changing an import-match field is not an in-place update contract. Normal assignment status and derived control structure are system owned. Disabled-context retirement/reactivation and physical deletion are outside the qualified reconciliation path; missing exported rows do not prove persisted retirement.

- Version and assignment packages carry their declared full parent rows. Existing parents preserve fresh target business values, while explicit same-context changes are carried consistently in both XML groups. A new business parent is never invented. Direct child blueprints without the required parent rows are rejected.

- Both context CSV representations map to the same SeqContextEO. Conflicting mirrored requests stop. Reconciliation verifies the expected mirrored requested values and protects every other baseline value. Preserve partial XML-group commits, import warnings, skipped rows and exact process identity; completion of a process alone is insufficient.

- Enforce the exact adapter-declared field length ceilings before creating a candidate: sequence and version names 120 characters, description 240, mapped context codes 30, selected assignment control values 150, and flags 1. These are necessary character-count ceilings derived from documented storage sizes, independent of unknown database BYTE/CHAR semantics. Never truncate values or apply stored source/category-name sizes to different FSM key aliases. Oracle byte, reference-domain and state checks remain authoritative. No additional field or operation becomes writable.

- For new assignments, default omitted BalanceType to A, AccountingEventType to All and DocumentCategory to All on both assignment CSV representations, as requested in SRC-USER-SEQ-DEFAULTS-20261203. Preserve explicit user values and blanks as supplied input; do not apply create defaults to omitted update fields. Record each applied default in the immutable preview. Retain exact FSM keys, field write eligibility and reference/application validation; All is not an inferred null or wildcard. The owning rules are in [defaulting](ora-resource/ora_defaulting_rules.md).

- Use the verified static non-ledger LOV code/label mapping and eight exact TableName/EventCode/DateType/SortOption tuples in [reference resolution](ora-resource/ora_reference_lookups.md#verified-static-non-ledger-lov-values). General Ledger permits Posting or Period Close; Subledger permits Subledger Accounting (COMPLETION) or Period Close. Both dates are dependent choices; a valid code in the wrong tuple must stop. Prepare canonical FSM codes from the observed English labels. This source-corroborated static list requires no implementor SQL access and does not change Ledger resolution, application/context coupling or FSM keys. Source SRC-SQL-SEQ-LOVS-20261202.

- Resolve friendly Ledger, Legal Entity, Journal Source and Journal Category names through the declared read-only REST LoVs using core.fusion-api.rest-api-client. The adapter plans requests and interprets captured responses; it owns no HTTP or OAuth transport. Require complete pagination, exact name and locale, unique matches and the selected environment/baseline binding. Ledger Name maps to LedgerName; legal-entity Name maps to LegalEntityIdentifier. Journal display names map first to REST internal names and then through fresh same-target source/category FSM exports to JeSourceKey/JeCategoryKey or their link aliases. Never copy display labels or REST IDs into FSM key fields. Preserve explicit keys; stop on conflicts, missing bridges or retargeting. Existing canonical-FSM inputs retain their confirmed import-validation fallback.

- Run Book owns inputs and orchestration. Delegate payload processing, preview, candidate-bound approval, submission and status handling to the active core.data-loader contract. This skill grants no live approval and introduces no direct SQL or internal-VO execution route. Use ASM_SETUP_CSV_METADATA.xml ObjectShortName and exact headers; leave the generated Data Loader businessObject empty for FSM.

- Source: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 label 261201.1800.S. Source review establishes declared behavior; it does not prove deployed behavior. Product concepts are documented in Oracle Financials26D [overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/overview-of-accounting-and-reporting-sequences.html) and [manual sequence setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-to-define-journal-sequences-manually.html). The reviewed task exports identify release11.13.27.04.0. Exact source rule and code/label evidence remains task bound.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: GL_ACCOUNTING_SEQ_OPT::ApplicationShortName, GL_ACCOUNTING_SEQ_OPT::ContextType, GL_ACCOUNTING_SEQ_OPT::DateType, GL_ACCOUNTING_SEQ_OPT::EventCode, GL_ACCOUNTING_SEQ_OPT::LedgerName, GL_ACCOUNTING_SEQ_OPT::LegalEntityIdentifier, GL_ACCOUNTING_SEQ_OPT::Name, GL_ACCOUNTING_SEQ_OPT::ObsoleteFlag, GL_ACCOUNTING_SEQ_OPT::RequireAssignFlag, GL_ACCOUNTING_SEQ_OPT::SortOption, GL_ACCOUNTING_SEQ_OPT::TableName, ORA_GL_ACCOUNTING_SEQ_HDR::Description, ORA_GL_ACCOUNTING_SEQ_HDR::HeaderName, ORA_GL_ACCOUNTING_SEQ_HDR::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::ApplicationShortName, ORA_GL_ACCOUNTING_SEQ_PARENT::ContextType, ORA_GL_ACCOUNTING_SEQ_PARENT::DateType, ORA_GL_ACCOUNTING_SEQ_PARENT::EventCode, ORA_GL_ACCOUNTING_SEQ_PARENT::LedgerName, ORA_GL_ACCOUNTING_SEQ_PARENT::LegalEntityIdentifier, ORA_GL_ACCOUNTING_SEQ_PARENT::Name, ORA_GL_ACCOUNTING_SEQ_PARENT::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::RequireAssignFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::SortOption, ORA_GL_ACCOUNTING_SEQ_PARENT::TableName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::AccountingEntryType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::AccountingEventType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::BalanceType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::DocumentCategory, ORA_GL_ACC_SEQ_ASSIGN_PARENT::EndDate, ORA_GL_ACC_SEQ_ASSIGN_PARENT::EventCode, ORA_GL_ACC_SEQ_ASSIGN_PARENT::HeaderName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::JeCategoryKey, ORA_GL_ACC_SEQ_ASSIGN_PARENT::JeSourceKey, ORA_GL_ACC_SEQ_ASSIGN_PARENT::LedgerName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::LegalEntityIdentifier, ORA_GL_ACC_SEQ_ASSIGN_PARENT::ORA_GL_ACCOUNTING_SEQ_PARENT.Name, ORA_GL_ACC_SEQ_ASSIGN_PARENT::Priority, ORA_GL_ACC_SEQ_ASSIGN_PARENT::StartDate, ORA_GL_ACC_SEQ_ASSIGN_PARENT::TableName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::Type, ORA_GL_SEQUENCE_VERSION::EndDate, ORA_GL_SEQUENCE_VERSION::HeaderName, ORA_GL_SEQUENCE_VERSION::InitialValue, ORA_GL_SEQUENCE_VERSION::ORA_GL_ACCOUNTING_SEQ_HDR.HeaderName, ORA_GL_SEQUENCE_VERSION::StartDate, ORA_GL_SEQUENCE_VERSION::VersionName, ORA_GL_SEQ_ASSIGNMENT::AccountingEntryType, ORA_GL_SEQ_ASSIGNMENT::AccountingEventType, ORA_GL_SEQ_ASSIGNMENT::BalanceType, ORA_GL_SEQ_ASSIGNMENT::DocumentCategory, ORA_GL_SEQ_ASSIGNMENT::EndDate, ORA_GL_SEQ_ASSIGNMENT::EventCode, ORA_GL_SEQ_ASSIGNMENT::GL_ACCOUNTING_SEQ_OPT.Name, ORA_GL_SEQ_ASSIGNMENT::HeaderName, ORA_GL_SEQ_ASSIGNMENT::JeCategoryKey, ORA_GL_SEQ_ASSIGNMENT::JeSourceKey, ORA_GL_SEQ_ASSIGNMENT::LedgerName, ORA_GL_SEQ_ASSIGNMENT::LinkContextType, ORA_GL_SEQ_ASSIGNMENT::LinkEndDate, ORA_GL_SEQ_ASSIGNMENT::LinkHeaderName, ORA_GL_SEQ_ASSIGNMENT::LinkJeCategoryKey, ORA_GL_SEQ_ASSIGNMENT::LinkJeSourceKey, ORA_GL_SEQ_ASSIGNMENT::LinkStartDate, ORA_GL_SEQ_ASSIGNMENT::Priority, ORA_GL_SEQ_ASSIGNMENT::StartDate, ORA_GL_SEQ_ASSIGNMENT::TableName, ORA_GL_SEQ_ASSIGNMENT::Type -->
<!-- fscr-update-fields: GL_ACCOUNTING_SEQ_OPT::DateType, GL_ACCOUNTING_SEQ_OPT::RequireAssignFlag, GL_ACCOUNTING_SEQ_OPT::SortOption, ORA_GL_ACCOUNTING_SEQ_HDR::Description, ORA_GL_ACCOUNTING_SEQ_HDR::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::DateType, ORA_GL_ACCOUNTING_SEQ_PARENT::RequireAssignFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::SortOption, ORA_GL_SEQUENCE_VERSION::EndDate, ORA_GL_SEQUENCE_VERSION::InitialValue, ORA_GL_SEQUENCE_VERSION::StartDate, ORA_GL_SEQ_ASSIGNMENT::AccountingEntryType, ORA_GL_SEQ_ASSIGNMENT::AccountingEventType, ORA_GL_SEQ_ASSIGNMENT::DocumentCategory -->

## Assignment end-dating and Disable requests

Recognize these as assignment lifecycle requests. Resolve whether Disable means the entire ledger/event sequencing setup or one sequence association; do not substitute one for the other. See the source trace and execution boundaries in [design enforcement](ora-resource/ora_design_enforcement.md#assignment-lifecycle-source-trace).

Fusion supports editing an association End Date in its UI. However, the reviewed FSM import uses that same input EndDate in its lookup and allocates a new AssignmentId when no match is found. Removing the CSV key guard would therefore permit an unintended insert rather than establish an in-place update. Keep that guard until an execution service independently binds the existing assignment identity and the new date.

The native setup-level Disable action sets SeqContext.ObsoleteFlag to Y and commits. The sequence-row Disable action is different: its UI and AM require UseStatusCode USED. A NEW row is ineligible for that row action. Directly importing UseStatusCode is not the native Disable operation.

For FSCR-only execution, require a qualified Core maintenance or registered Data Loader operation and persisted-state verification. The legacy Core Task REST route is unavailable on 26.10.main. If no qualified route exists, report the exact missing service contract and retain a blocked lifecycle request; do not execute native UI, direct SQL, internal AM calls or an invented REST endpoint as a substitute. An end-date-then-disable request must stop before Disable if end-dating cannot complete and be verified. This is a route limitation, not a statement that Fusion lacks the product feature.

## REST name preparation

For user-facing names, invoke the task runtime `plan-reference-names` with the design, exact sequencing baseline, selected environment/base URL and observed locale. Have the active workflow execute its fixed GET requests through core.fusion-api.rest-api-client and retain all pages. For journal source/category names, obtain fresh current-data exports through the respective owning setup tasks and shared.setup-export.task-level-export; a source/category LoV does not supply the FSM business key. Invoke `resolve-reference-names` with the matching capture envelope. Persist its `design` through the public artifact services, then use the existing normalize/build/validate flow. The name-resolution proof is carried into the immutable preview warnings. These preparation commands emit JSON and make no network request, write or approval decision. See ora_reference_lookups.md for the exact inputs and capture contract.
