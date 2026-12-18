---
skill_id: "erp.financials.predictive-cash-forecasting.review-predictive-cash-forecasting-data-extraction-options"
name: "Review Predictive Cash Forecasting Data Extraction Options Setup Task Guidance"
description: "Provides task-specific setup guidance for Review Predictive Cash Forecasting Data Extraction Options under the Predictive Cash Forecasting functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Predictive Cash Forecasting"
functional_area_code: "ORA_CE_PREDICTIVE_CASH_FORECASTING"
task_code: "ORA_CE_PCF_REVIEW_CASH_FORECASTING_DATA_EXTRACTION_OPTIONS"
task_name: "Review Predictive Cash Forecasting Data Extraction Options"
parent_skill_id: "erp.financials.predictive-cash-forecasting"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/predictive-cash-forecasting/review-predictive-cash-forecasting-data-extraction-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/predictive-cash-forecasting/review-predictive-cash-forecasting-data-extraction-options/current/"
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

# Review Predictive Cash Forecasting Data Extraction Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Review Predictive Cash Forecasting Data Extraction Options` under `Predictive Cash Forecasting`.

## Setup Task Skill Contract

- task_code: `ORA_CE_PCF_REVIEW_CASH_FORECASTING_DATA_EXTRACTION_OPTIONS`
- task_name: `Review Predictive Cash Forecasting Data Extraction Options`
- parent_skill_id: `erp.financials.predictive-cash-forecasting`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Predictive Cash Forecasting`
- functional_area_code: `ORA_CE_PREDICTIVE_CASH_FORECASTING`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Review Predictive Cash Forecasting Data Extraction Options` under `Predictive Cash Forecasting`.

## Setup Task Metadata

- Task name: `Review Predictive Cash Forecasting Data Extraction Options`
- Task code: `ORA_CE_PCF_REVIEW_CASH_FORECASTING_DATA_EXTRACTION_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Task selection and catalog coverage

Select this installed task by its exact task name/code and retain its declared
Financials / Predictive Cash Forecasting context. The shared task export route
resolves the installed task metadata and uses task-code-scoped current-data and
template exports. Run Book and Data Loader task-context resolution use the flat
task identity and installed skill; the hierarchy browser's placement is not their
execution identity. Do not substitute an offering-wide or functional-area-wide
export for this exact-task workflow.

The current central hierarchy does not list Predictive Cash Forecasting beneath
Financials. This limits hierarchy browsing and catalog-validated regeneration;
it does not by itself disable this installed task's offline adapter or exact-task
routing. These local resolution contracts do not prove environment privileges,
active Run Book state, initial project scoping, dependency sequencing or live
import success. If an upstream workflow cannot resolve its required scope or
sequence, stop at that gate and report the catalog dependency. Do not fabricate a
sequence, rename the task/area, install a local catalog substitute or bypass the
router, Run Book or Data Loader. Request a separately owned catalog correction.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Predictive Cash Forecasting`
- Setup task name: `Review Predictive Cash Forecasting Data Extraction Options`
- Setup task code: `ORA_CE_PCF_REVIEW_CASH_FORECASTING_DATA_EXTRACTION_OPTIONS`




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

Use the parent functional-area skill `erp.financials.predictive-cash-forecasting` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Source-backed task boundary


This task maintains one PCF configuration identified by PcfSetupFlag=Y. The migration hook replaces an existing PCF row using a complete row; it is not a partial field patch. Read the exact current baseline before an update, apply only explicit business intent, and verify preservation after import. CpOptionId and audit/history fields are service-owned. Never infer an initial import key from the UI's initialization value. Framework key allocation is conditional on migration-entity metadata; initial creation remains unqualified because reliable absence detection, key generation and task-specific persistence are separate requirements. It is not declared product-unsupported.

Business inputs are extraction duration, closing balance and weekly calendar intent. WeeklyExtractFlag is derived only for an explicit calendar change and otherwise preserved. No raw service-owned field is a business input. Require explicit balance intent when initial creation is eventually qualified: public Help and UI source disagree on the initial default.

Calendar name resolution alone does not prove weekly frequency or extraction-period coverage. Calendar clearing and physical deletion remain unqualified. The export view joins to calendars, so an empty export does not establish absence of a PCF setup row. No status/end-date lifecycle field exists in this exact package. Do not infer bulk/mixed identity or maximum-volume support.

## Task resource read order

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_reference_lookups.md
3. ora-resource/ora_dependency_readiness.md
4. ora-resource/ora_defaulting_rules.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

The generated ora-resource/ora_rule_registry.json is derived from these tables. A reachable incomplete contract blocks the validation plan and downstream candidate handoff. Do not bypass readiness.

## Execution and completion

Use the active Run Book for task input/orchestration and core.data-loader for immutable package validation, preview, approval and import. Shared exact-task export remains the source of current setup evidence. A source reference or offline helper never authorizes an external call. Recheck active privileges and runtime compatibility at execution.

Require terminal success with zero failed rows and no unresolved warnings, then a fresh exact-task export that reconciles every requested change and preserves unrequested values and unrelated data. Unknown outcomes stop before retry. Restoration requires its own fresh baseline and approved candidate; it does not establish deletion support. Report import, persisted-state verification and Run Book synchronization separately. Only the human completion decision establishes task completion.

The offline adapter requires `preserveOtherValues` and `preserveUnspecifiedRows` to be true for every update; these controls cannot waive the PCF preservation contract. Reconciliation rejects packages from another environment or release and any schema fingerprint outside the task contract. The invoking workflow still owns fresh-export collection and source authenticity.

For duration or calendar rollback, collect fresh Accounting Calendars evidence for the restored calendar and duration against the current export. Supply its receipt array with `rollback --prerequisites <receipts.json>` alongside `--current`. Forward receipts cannot be reused or have their hashes relabeled as fresh evidence. Balance-only rollback needs no new calendar receipt. Missing or mismatched rollback evidence stops before any rollback artifact is written. Rollback approval remains with the active workflow and core Data Loader.

An already-satisfied update produces `NO_OP` without a candidate ZIP. Build, rollback and determinism commands treat this as a successful offline no-op; no import should be submitted. Determinism compares the two structured no-op results without claiming candidate byte hashes.

Only the exact qualified export status `COMPLETED` is accepted; unknown, partial and error-bearing status values stop before candidate generation. Reconciliation validates the complete candidate, including unrequested rows and baseline metadata provenance, before any operation requirement can pass. Its `candidateValidationErrors` identifies candidate failures; this does not change the separate policy for concurrent unrelated rows in the fresh export.

The CLI preflights all file outputs together, including `--report`, before writing command artifacts. Output destinations must be fresh, distinct and separate from inputs. Report persistence failures return structured stderr diagnostics and are never retried against the same failed destination.

### CLI input and failure contract

| Command | Required boundary checks |
| --- | --- |
| `manifest` | Exact task ZIP inventory, successful export status and qualified schema; a populated package cannot be labeled template-only. The source environment is reported separately from the caller's environment label. |
| `normalize` | Typed design structure and strict JSON, qualified baseline schema, current identity/audit/business values, supported operation and applicable prerequisites. |
| `build` | Compatible template/baseline schemas before either no-op suppression or candidate generation; exact deterministic requirements and full candidate validation. |
| `validate` | Complete candidate/schema/metadata and requirement checks. A semantic failure is a JSON result with exit code 2. |
| `determinism` | The same source checks as build; compare two candidate byte hashes or two matching structured no-op results. |
| `rollback` | Qualified before/current/template schemas, stable physical identity and fresh receipts when restoration changes duration/calendar. Already-restored values need no new change receipt or import. |
| `reconcile` | Compatible environment/release/schema, valid complete candidate and requested/preserved-value checks against the fresh export. |

All commands reject missing/non-file inputs and invalid output ancestors before command writes. JSON inputs must be finite UTF-8 JSON without duplicate properties or unpaired surrogates, within the 10 MiB tool input limit. ZIPs are read in memory without extraction, with a 100 MiB archive/expanded limit and 10 MiB per-member limit; unsupported compression, special-file entries and malformed XML/CSV stop processing. These are adapter resource limits, not product volume claims.

The CLI stages command artifacts privately and publishes them only after preparation and staging cleanup succeed. Publication uses exclusive creation; on failure it removes only files whose filesystem identity matches those created by this invocation. Cleanup failures report the remaining artifact paths for operator action. Filesystem races and later I/O failures cannot be ruled out by preflight; no success result is returned for them. The invoking project workflow still owns approved-root containment, source/contract authenticity and import approval.

Successful commands and qualified no-ops return exit code 0. Input, semantic and artifact-persistence failures return 2 with JSON diagnostics or a semantic validation result. Argument usage errors and help retain conventional argparse output and exit codes 2 and 0. This offline adapter never submits an import.

## Evidence and release boundaries

Exact task Help: https://docs.oracle.com/en/cloud/saas/planning-budgeting-cloud/casha/erp_cash_review_predictive_cash_forecasting_data_extraction_options.html

Calendar prerequisite Help: https://docs.oracle.com/en/cloud/saas/planning-budgeting-cloud/casha/erp_cash_manage_accounting_calendars.html

The maintained EPM guide is F79895-17 without a quarterly release identifier; 26D is the documentation review context, not its edition. The exact accountingCalendarsLOV REST topic was reviewed using a documented 26C fallback after the 26D topic was inaccessible. Source branch, export release and target repository release are separate evidence contexts; no deployed equivalence is inferred. Each rule's owning resource links its implementation evidence and retained gaps.


## Source-Backed Task Behavior

- Identify this task's configuration by the fixed portable key PcfSetupFlag=Y. Do not expose a different flag or a physical identifier as an implementor target. Source: SRC-CS-EO, SRC-CS-VO, SRC-CS-AMIMPL.
- Existing configuration updates replace the singleton using a complete fresh baseline. Only explicit business changes enter the design; preserve unrequested business values and independently verify the result. Source: SRC-CS-AMIMPL.
- Preserve CpOptionId exactly from the matched current-export row as system-derived replacement context. Reject missing/invalid source keys, user-entered IDs, candidate key changes and persisted key drift. Preserve the exact source values for mandatory LastUpdateDate, LastUpdatedBy, CreationDate and CreatedBy. Only optional LastUpdateLogin is blank under this package policy. HistoryColumn ownership does not waive IsNotNull=true. Conditional framework allocation is not a PCF default. Source: SRC-CS-EO, SRC-CS-AMIMPL, SRC-FSCORE-PK-CONDITIONAL-20261203.
- ExtractionDuration uses the five reviewed seeded duration codes. BalanceCode uses CLAV or CLBD. Validate those domains offline; neither requires an invented public lookup endpoint. Source: SRC-CS-DURATION-SEED, SRC-CS-UIVO, SRC-CS-BALANCE.
- Preserve an unrequested closing balance. Require explicit balance intent when initial creation is later qualified because Help and the UI initializer disagree on its default. Source: SRC-HELP-EXACT, SRC-CS-UIMODEL.
- A requested calendar must resolve by exact case-sensitive portable name. No or multiple matches stop the candidate; severe logging in the import hook does not prove rejection. Source: SRC-CS-CALENDAR, SRC-CS-AMIMPL.
- Duration/calendar changes require verified same-environment weekly frequency and an unambiguous full start date covering the extraction period. The active workflow collects read-only Accounting Calendars UI evidence; the offline helper validates its structured context and baseline binding, and cannot authenticate the original Oracle observation itself. Source: SRC-CS-UIMODEL, SRC-CS-CALENDAR, SRC-CAL-PREREQ-UI.
- WeeklyExtractFlag is not a raw business input. Preserve it for a balance-only or duration-only update. A changed nonblank calendar derives Y in the UI; this helper permits that change only when the fresh baseline flag is already Y, so the correct derived value is preserved. A required N-to-Y repair needs separately qualified serialization; do not call that implementation limitation product-unsupported. Source: SRC-CS-BEAN, SRC-CS-AMIMPL.
- Initial creation remains unqualified; the reviewed migration entity has no established key-allocation default, and an empty joined export alone cannot prove absence. Known-backup incident restoration follows its separately qualified contract and does not enable ordinary create, missing-target update or reverse update. Source: SRC-CS-EO, SRC-CS-VO, SRC-FSCORE-PK-CONDITIONAL-20261203; ora-resource/ora_design_enforcement.md.
- Calendar clearing remains unqualified because it can change export visibility. No status/end-date field exists in this exact task package/UI, and physical deletion is not established. Source: SRC-CS-VO, SRC-CS-EO, SRC-CS-UI.
- Independent bulk PCF identities cannot be formed from the fixed Y alternate-key domain. Multiple conflicting requests for that same identity must fail atomic preflight; no arbitrary volume limit is asserted. Source: SRC-CS-EO, SRC-CS-VO.
- Route writes only through the active Run Book and core Data Loader. Require terminal zero-failure success, fresh exact-task export, requested/preserved-value reconciliation and a human completion decision. An offline scenario or simulated persisted state does not establish live success.

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create -->
<!-- fscr-update-fields: ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::BalanceCode, ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::ExtractionDuration, ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::UserPeriodSetName -->

Rollback derives its scope from the actual forward delta against the before export. A field named in the forward request whose value was already unchanged is excluded from restoration, preserving any later change to that field. An entirely unchanged forward request returns `NO_OP` without rollback artifacts; current source identity/audit/domain and compatible template checks still apply.

Malformed LZMA streams and unsupported XML encoding declarations are classified as package input failures. They produce structured CLI diagnostics and, when requested at a valid destination, a failure report; no success artifacts are published.

Package metadata must identify exactly one process row. Process identity/status/environment/release fields and business-object contract fields are read only as direct scalar children of their owning rows; duplicate declarations are rejected even when equal. Invalid UTF-8 ZIP filenames are classified as structured package input failures before candidate publication.
