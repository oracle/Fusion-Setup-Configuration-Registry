---
skill_id: "erp.financials.cash-management.specify-cash-positioning-and-forecasting-options"
name: "Specify Cash Positioning and Forecasting Options Setup Task Guidance"
description: "Provides task-specific setup guidance for Specify Cash Positioning and Forecasting Options under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION"
task_name: "Specify Cash Positioning and Forecasting Options"
parent_skill_id: "erp.financials.cash-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.2"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/specify-cash-positioning-and-forecasting-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/specify-cash-positioning-and-forecasting-options/current/"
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

# Specify Cash Positioning and Forecasting Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Specify Cash Positioning and Forecasting Options` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION`
- task_name: `Specify Cash Positioning and Forecasting Options`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Specify Cash Positioning and Forecasting Options` under `Cash Management`.

## Setup Task Metadata

- Task name: `Specify Cash Positioning and Forecasting Options`
- Task code: `ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Specify Cash Positioning and Forecasting Options`
- Setup task code: `ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION`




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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior


- This task configures the non-PCF cash positioning options singleton and its accounting-calendar associations. It does not configure weekly Predictive Cash Forecasting options, GL master calendars, currency master data, transaction grouping, cube creation or cube deletion.

- Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md in that order. The compiled ora_rule_registry.json owns the task-local validation graph. Run Book owns intake and orchestration; Data Loader owns import packaging handoff, immutable preview, approval and writes. The task-local script is an offline normalization/package/validation/reconciliation helper; it never authenticates or imports.

- Use fresh exact-task template and current-data exports from the selected environment. Keep template/current/persisted export headers exact and complete. Import candidates use only the exact entity-specific audit-column representations described below; no other sparse-header policy is permitted. Retain original metadata and one field per serialized header, including explicit optional-business blanks. There are two peer package roots: ORA_CE_CP_OPTION.csv and ORA_CE_CP_OPTION_TIME_DIM.csv. Their repeated NodeSequence 1 belongs to distinct service XML files, not an invented parent-child relation. Match the selected environment/release; qualify a new release rather than claiming source-label/repository compatibility proves import behavior.

- Options are a singleton: create requires an empty singleton baseline; update requires the original exact ExtractionDuration and ReportingCurrency plus its fresh baseline fingerprint. Those alternate keys are update-enabled in source. A change to either uses the task-specific replacementValues input and preserves the original exact target separately; ordinary values must not silently rename a key. Preserve all unchanged business values in the full replacement row. Dimension-only changes still require that preserved options dependency row. Reject multiple singleton rows, conflicting operations and stale evidence before a candidate.

- For a time-dimension create, targetKey contains the exact existing UserPeriodSetName and values is empty when no other business value exists. The serializer supplies technical LockFlag N; callers cannot set it. Existing associations/locks are preserved. Changing a calendar name identifies a different association and is not a rename or deletion of the original. Audit fields are never business inputs.

- Four dynamic reference fields require individual current-evidence contracts. Reporting currency, accounting calendar and balance code use their documented read-only paths; transaction-calendar names map to IDs through the owning General Ledger BOSS read contract, which requires separate boss_scope sign-in. Extraction duration is a local source-defined closed choice, not a dynamic reference lookup: only its five reviewed system-seeded codes/labels are accepted. Missing or unavailable reference evidence is not proof of invalid business data. Preserve any exact eligible ordinary-update application-validation acceptance under the active core workflow; it never waives identity, service ownership, proven-invalid constraints, package integrity, environment authorization or immutable candidate approval.

- Both source import hooks permit partial failure. Atomic all-row preflight is mandatory but does not promise server transaction atomicity. Never resubmit/reuse a failed candidate or retry after an unknown outcome. Preserve logs and obtain a fresh exact-task export before proposing a new attempt. Successful upload is not successful import; reconcile every requested value and preserved baseline business field after terminal success.

- There is no source-proven CSV delete/status/end-date operation. Reverse-update can restore options only through a new exact approved candidate with fresh state. New calendar associations have no qualified CSV removal path; disclose this limitation before a create. Cube deletion is a separate consequential task and is never automatic cleanup.

- Current capability boundaries: the authored contract supports conditional create/update, with source-supported business fields and explicit unresolved reference/lock/application behavior. Static validation does not establish live readiness. Do not present a candidate as executable while its applicable hard controls or required evidence remain unresolved.

## Candidate audit-column representation

For ORA_CE_CP_OPTION import candidates only, omit the five service-owned WHO columns CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin and LastUpdatedBy. Serialize exactly ExtractionDuration, ReportingCurrency, BalanceCode, BalanceDateThreshold and DefaultTransactionCalendar, in that order. Include optional business cells even when their preserved baseline value is blank. Keep the full source/template metadata and both package members unchanged. Source and verification exports must retain the original ten-column options schema; never accept projected data as a fresh export. A populated ORA_CE_CP_OPTION_TIME_DIM.csv candidate serializes exactly LockFlag,UserPeriodSetName, in that order, omitting the same five service-owned WHO headers and cells. An empty time-dimension member retains all seven original headers, preserving the ordinary options-only candidate format. Full template/current/persisted time-dimension exports always retain seven columns. A two-column empty member, any partial WHO set, or a full seven-column populated candidate is rejected. This create path remains unqualified until a fresh approved live attempt verifies persisted state.

The framework converter selects XML attributes from supplied CSV headers and enables explicit XML nulls for included null values. Omitted audit attributes therefore differ from included blank cells. Keep audit values inaccessible to callers; do not copy baseline audit values into candidates. Candidate validation requires the exact per-entity representation and reports its physical schema fingerprint separately from the full source schema. Each new association also receives a derived LockFlag=N verification requirement. Reconcile that technical value in both the candidate and full persisted export; Y, blank or missing values fail. This does not make LockFlag a caller input. Sources for technical N and service-owned history: SRC-UI-AM; SRC-TIME-EO. This source-backed representation avoids explicit audit-null assignments, but deployed import/default behavior must still be established by a fresh approved live attempt. Sources: SRC-FSCORE-CSV-EXPLICIT-NULL-15, SRC-FSCORE-MODEL-EXPLICIT-NULL-15, SRC-FSCORE-MIGRATOR-READ-15, SRC-OPTIONS-EO.

## Offline helper inputs

Supply structured business design through the standard normalize/build/validate/determinism/rollback/reconcile commands declared by e2e-adapter.json. Natural-language and document intake must first use the actual Implementation Router and Run Book; fixture normalization alone does not prove the NLP journey.

An options update uses action update, entity ORA_CE_CP_OPTION, the original exact pair in targetKey, and ordinary changed non-key fields in values. When changing an alternate-key business value, explicitly add replacementValues containing only ExtractionDuration and/or ReportingCurrency. The preview must show old target and replacement values. A calendar association create uses action create, entity ORA_CE_CP_OPTION_TIME_DIM, targetKey UserPeriodSetName and an empty values object. No hidden database identifier is accepted.

## Offline task-specific design inputs

Use the runtime's `normalize` command with the exact fresh baseline export, unchanged business request and a JSON design containing `operations`. Each operation requires `id`, explicit `action`, `entity`, complete original `targetKey` and an object `values`. Normalization emits a baseline SHA and environment/release binding; build, validation and reconciliation require that same baseline.

For an existing options singleton, ordinary `values` permits BalanceCode, BalanceDateThreshold and DefaultTransactionCalendar. An explicitly requested ExtractionDuration or ReportingCurrency change uses `replacementValues` with the original targetKey retained. These remain mutable business choices through the source-proven singleton replacement flow. A new calendar association is `create` on ORA_CE_CP_OPTION_TIME_DIM with its exact UserPeriodSetName target and empty values. No user LockFlag is accepted; the serializer supplies the source-supported N for a new association. Options creation requires an absent singleton and explicit ExtractionDuration, ReportingCurrency and BalanceCode. No business defaults are inferred.

For a new or changed dynamic reference, provide one `prerequisites` receipt containing entity, field, the declared resolver, normalized value, status `verified` or `satisfied`, baselineSha256, environment and nonempty evidence identifying a fresh unique match. Unchanged preserved references need no new receipt. ExtractionDuration is checked against its closed local domain and needs no lookup receipt; its cube-state requirement is unchanged. Multiple matches, stale evidence or a source contract alone do not qualify an environment value.

A cube-sensitive operation additionally needs `cubeStateEvidence` with state `unlocked`, baselineSha256, environment and nonempty current evidence. This applies to options creation, alternate-key replacement, transaction-calendar changes and calendar-association creation. A LockFlag of N does not establish cube state. The adapter verifies receipt consistency; the caller must establish the underlying read-only evidence through the documented owners.

When automatic reference evidence remains unavailable, an ordinary BalanceCode or DefaultTransactionCalendar update may carry `applicationValidationAcceptance`: an array of objects with operationId, exact fields, accepted true, baselineSha256, environment and a nonempty acknowledgement of the unresolved business validation. Keep the warning visible in the immutable preview. This does not verify the reference or authorize import. It cannot bypass a known balance exclusion, identity, keys, audit ownership, package integrity, unsupported operations or execution approval. Creates and alternate-key replacements require verified evidence.

The runtime prepares and checks offline artifacts. Route any live import through the active Run Book, Data Loader and Task Hook contracts. After any authorized mutation, obtain a fresh exact-task export and reconcile requested values and preserved rows. Calendar deletion and cleanup of created associations have no qualified CSV contract; do not invent an inverse. Options update reversal uses a fresh baseline, restores only touched values and stops on concurrent edits to those fields. Cube/reference evidence must be re-established when needed.

## Source evidence

Source IDs below establish only their stated authority. Internal implementation sources are from FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; the reviewed raw ADE revision is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253. Official product documentation uses current 26D. These are source contracts, not live import qualifications.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_CP_OPTION::ExtractionDuration, ORA_CE_CP_OPTION::ReportingCurrency, ORA_CE_CP_OPTION::BalanceCode, ORA_CE_CP_OPTION::BalanceDateThreshold, ORA_CE_CP_OPTION::DefaultTransactionCalendar, ORA_CE_CP_OPTION_TIME_DIM::UserPeriodSetName -->
<!-- fscr-update-fields: ORA_CE_CP_OPTION::BalanceCode, ORA_CE_CP_OPTION::BalanceDateThreshold, ORA_CE_CP_OPTION::DefaultTransactionCalendar -->

| Source ID | Source | Source reference | Revision |
|---|---|---|---|
| SRC-OPTIONS-AM | OptionsSetupServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/OptionsSetupServiceAMImpl.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-TIME-AM | TimeDimensionsOptionsSetupServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/TimeDimensionsOptionsSetupServiceAMImpl.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-OPTIONS-AM-DEF | OptionsSetupServiceAM.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/OptionsSetupServiceAM.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-OPTIONS-VO | CeCpOptionsVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/view/CeCpOptionsVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-OPTIONS-EO | CeCpOptionsEO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/entity/CeCpOptionsEO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-TIME-AM-DEF | TimeDimensionsOptionsSetupServiceAM.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/TimeDimensionsOptionsSetupServiceAM.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-TIME-VO | CeCpOptionTimeDimsVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/view/CeCpOptionTimeDimsVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-TIME-EO | CeCpOptionTimeDimsEO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/entity/CeCpOptionTimeDimsEO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-OPTIONS-XSD | CeCpOptions.xsd | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/CeCpOptions.xsd; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-TIME-XSD | CeCpOptionTimeDims.xsd | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/CeCpOptionTimeDims.xsd; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-UI-AM | OptionsAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/applicationModule/OptionsAMImpl.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-UI-VO | CashPositionOptionsVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/CashPositionOptionsVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-UI-EO | CashPositionOptionsEO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/entity/CashPositionOptionsEO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-UI-PAGE | ManageOptionsPage.jsff | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/public_html/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/page/ManageOptionsPage.jsff; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-EXTRACTION-LOOKUP | FndLookupsPVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/FndLookupsPVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-BALANCE-LOOKUP | BalanceCodePVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/BalanceCodePVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-TASK-BO-MAP | SetupTaskBusinessObjectSD.xml task mapping | Implementation source: fusionapps/fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml#6224; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-BO-DEFINITIONS | SetupBusinessObjectSD.xml task BO definitions | Implementation source: fusionapps/fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml#29949; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-RELEASE-INDEX | Oracle Financials 26D | https://docs.oracle.com/en/cloud/saas/financials/26d/index.html | 26D |
| SRC-HELP-26D | How You Set Up Cash Positioning and Forecasting | https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/how-you-set-up-cash-positioning-and-forecasting.html | 26D |
| SRC-CURRENCY-HELP-26D | Change cash reporting currency after cube creation | https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/how-can-i-change-the-reporting-currency-for-the-cash-management.html | 26D |
| SRC-CALENDAR-PVO | CalendarPVO.xml | Implementation source: fusionapps/fin/components/ledger/gl/calendars/accounting/publicView/src/oracle/apps/financials/generalLedger/calendars/accounting/publicView/CalendarPVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-TRANSACTION-CALENDAR-VO | GlTransactionCalendarVO.xml | Implementation source: fusionapps/fin/components/payables/ce/bankRelationships/model/src/oracle/apps/financials/cashManagement/bankRelationships/uiModel/view/GlTransactionCalendarVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CURRENCY-PVO | CurrencyPVO.xml | Implementation source: fusionapps/fin/components/ledger/gl/currencies/manageRate/publicView/src/oracle/apps/financials/generalLedger/currencies/manageRate/publicView/CurrencyPVO.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CURRENCY-PVO-IMPL | CurrencyPVOImpl.java | Implementation source: fusionapps/fin/components/ledger/gl/currencies/manageRate/publicView/src/oracle/apps/financials/generalLedger/currencies/manageRate/publicView/CurrencyPVOImpl.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-EDM-OPTIONS-26D | CE_CP_OPTIONS | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptions-11446.html | 26D |
| SRC-EDM-TIME-26D | CE_CP_OPTION_TIME_DIMS | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptiontimedims-11444.html | 26D |
| SRC-CALENDAR-REST-26D | Get all accounting calendars | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountingcalendarslov-get.html | 26D |
| SRC-CURRENCY-REST-26D | Get all preferred currencies | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-preferredcurrencieslov-get.html | 26D |
| SRC-SUPPLIED-31 | SetupTaskSD.xml#26329 | Implementation source: fusionapps/fin/fun/db/data/FinFunShared/SetupTaskSD.xml#26329; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-SUPPLIED-32 | SetupBOReferenceAttributeSD.xml#7045 | Implementation source: fusionapps/fin/fun/db/data/FinFunShared/SetupBOReferenceAttributeSD.xml#7045; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-SUPPLIED-33 | OptionsSetupService.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/OptionsSetupService.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-SUPPLIED-34 | ManageCashOptions.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/bean/ManageCashOptions.java; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-SUPPLIED-35 | overview-of-implementing-financials.html | https://docs.oracle.com/en/cloud/saas/financials/26d/facsf/overview-of-implementing-financials.html | 26D |
| SRC-SUPPLIED-36 | Financial_Application_Administrator_job_roles.html | https://docs.oracle.com/en/cloud/saas/financials/26d/oaahm/Financial_Application_Administrator_job_roles.html | 26D |
| SRC-EXTRACTION-SEED | CeLookupTypeSD.xml extraction-duration seed | Implementation source: fusionapps/fin/ce/db/data/FinCeSharedSetup/CeLookupTypeSD.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-BALANCE-SEED | StandardLookupTypeSD.xml internal-balance-code seed | Implementation source: fusionapps/fin/ce/db/data/FinCeSharedSetup/StandardLookupTypeSD.xml; full retrieval provenance retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.rdd/261201.2253 |
| SRC-BALANCE-STANDARD-REST-26D | Standard lookup codes public GET contract | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html | 26D |
| SRC-BALANCE-PREFLIGHT-01 | Read-only balance-code preflight | Environment-bound response retained in developer Source Register; future requests require fresh validation | observed environment |
| SRC-TRANSACTION-BOSS-OWNER | Owning General Ledger transaction calendar read contract | ../../financial-reporting-structures/manage-transaction-calendars/ora-resource/ora_reference_lookups.md (repository owner contract; selected-environment BOSS authorization still required) | approved repository base |
| SRC-TRANSACTION-BOSS-PREFLIGHT-01 | Read-only BOSS calendar coverage qualification | Complete nonproduction read retained in developer Source Register; historical mapping is not future candidate evidence | observed environment |

## Candidate audit representation source register

| Source ID | Primary implementation | Qualified fact and limitation |
|---|---|---|
| SRC-FSCORE-CSV-EXPLICIT-NULL-15 | FSCORE_MAIN_GENERIC / oracle.apps.setupHub.xml.transform.CSVXmlTransform | Actual headers select included XML attributes; included empty values enter staging; explicit-null mode is enabled before XML output. Current indexed source; deployed equivalence unproven. |
| SRC-FSCORE-MODEL-EXPLICIT-NULL-15 | FSCORE_MAIN_GENERIC / oracle.apps.setupHub.common.util.model.ModelUtil | markVOToUseXMLExplicitNull sets XML_EXPLICIT_NULL to true. |
| SRC-FSCORE-MIGRATOR-READ-15 | FSCORE_MAIN_GENERIC / oracle.apps.setupHub.remoteApp.publicModel.migrator.MigratorHelper | readXML delegates to task VO; missing globally unique primary keys are generated. Does not prove actual failed bind values. |
| SRC-FSCORE-CSV-AM-15 | FSCORE_MAIN_GENERIC / oracle.apps.setupHub.xml.model.applicationModule.XmlCSVAMImpl | CSV-to-XML route constructs the reviewed converter from BO metadata. |

## Offline verification outcomes

Source template, baseline and persisted-export packages must have exact ProcessStatus `COMPLETED`; partial, error and unknown states are not successful evidence. Create validation compares every non-audit business column with normalized intent, explicit defaults and source-derived values. Omitted create fields remain blank in the candidate; reconciliation checks them too. An unexpected server-populated value requires source/default review and cannot be silently certified as matching the design. This does not add a required business input or establish a new server default.

A dynamic reference must have one complete receipt binding its declared resolver, entity, field, exact value, baseline, environment, successful disposition and evidence. Different receipts cannot supply different parts of that fact. `NO_OP` means the requested state already persists: build and repeated-build checking return this successful outcome without writing or hashing a nonexistent candidate. Normal Data Loader approval and import controls remain unchanged.
