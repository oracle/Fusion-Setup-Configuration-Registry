---
skill_id: "erp.financials.cash-management.manage-parse-rule-sets"
name: "Manage Parse Rule Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Parse Rule Sets under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_PARSE_RULE_SETS"
task_name: "Manage Parse Rule Sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-parse-rule-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-parse-rule-sets/current/"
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
    - "26.10 package structure; 27A source behavior reviewed; live qualification required"
side_effects: []
required_privileges:
  - "Current environment-bound evidence of effective FSM export/import and task access; verify exact privilege through core.diagnostics.role-access-check"
---

# Manage Parse Rule Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Parse Rule Sets` under `Cash Management`. Parse rules guide bank-statement import by extracting content from a selected source field into a selected target field according to the rule expression. Both field choices are lookup-based; a column in CE_STATEMENT_LINES does not establish that it is available to parse rules in a particular release.

This 26.10 package uses the 26.10 source/target lookup domains. The seven additions documented for the 27A statement-import enhancement are excluded from candidate input. See [parse-field release compatibility](references/parse-field-release-compatibility.md) for the exact exclusions and the migration requirement for 27.01-maintenance and main (27.04). Do not add seed values, substitute another field or submit an unavailable choice for application discovery.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_PARSE_RULE_SETS`
- task_name: `Manage Parse Rule Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Parse Rule Sets` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Parse Rule Sets`
- Task code: `CE_MANAGE_PARSE_RULE_SETS`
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
- Setup task name: `Manage Parse Rule Sets`
- Setup task code: `CE_MANAGE_PARSE_RULE_SETS`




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

## Reviewed Task Contract

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_STMT_PARSE_RULE::ActiveFlag, CE_BANK_STMT_PARSE_RULE::ORA_CE_BANK_STMT_PARSE_RULE_SET.ParsingRuleSetName, CE_BANK_STMT_PARSE_RULE::OverwriteFlag, CE_BANK_STMT_PARSE_RULE::ParseRule, CE_BANK_STMT_PARSE_RULE::SequenceNum, CE_BANK_STMT_PARSE_RULE::SourceField, CE_BANK_STMT_PARSE_RULE::TargetField, CE_BANK_STMT_PARSE_RULE::TrxCode, ORA_CE_BANK_STMT_PARSE_RULE_SET::ActiveFlag, ORA_CE_BANK_STMT_PARSE_RULE_SET::Description, ORA_CE_BANK_STMT_PARSE_RULE_SET::ParsingRuleSetName -->
<!-- fscr-update-fields: CE_BANK_STMT_PARSE_RULE::ActiveFlag, CE_BANK_STMT_PARSE_RULE::OverwriteFlag, CE_BANK_STMT_PARSE_RULE::SequenceNum, ORA_CE_BANK_STMT_PARSE_RULE_SET::ActiveFlag, ORA_CE_BANK_STMT_PARSE_RULE_SET::Description -->

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md, then the compiled registry and task execution guide. The descriptor and task-local adapter implement offline preparation only. All Fusion writes use the active Run Book and core.data-loader.

Parent identity is exact ParsingRuleSetName. Child identity is parent name plus ParseRule, SourceField, TargetField and TrxCode; SequenceNum is ordering, not identity. A set requires at least one child. The task has no BU, reference-data-set, ledger or bank-account key. Bank-account assignment and execution of bank-statement parsing are separate scope.

Create parent and child rules, update parent Description/ActiveFlag, and update child SequenceNum/ActiveFlag/OverwriteFlag using the complete unchanged identity. Accept bulk and mixed requests only after whole-request preflight. ActiveFlag supports the evidenced status change; there is no end-date column. Identity-changing updates and blank transaction-code mutation/export visibility remain evidence-unresolved. Do not relabel all updates as unsupported or silently create a replacement identity.

Use exact same-task current exports and templates bound to the selected environment and release. The reviewed 26.10 package proves shape only; the separately captured 27A template corroborates headers, not 26.10 behavior. Public Help/EDM reviewed at 26D and implementation at the captured 27A source revision are source-bounded. Revalidate behavior on the deployment release. No live import, maximum volume, FSM physical-delete cleanup or parse execution outcome is qualified here.

Clarify missing overwrite choice and sequence before create. Apply only the evidenced entity-owned ActiveFlag default. Preserve all unrequested business values and unrelated rows; service owns audit fields. Never invent transaction-code prerequisites, DFF meanings, lookup labels or a complete parse-expression grammar. Consult the owning lookup contract before mapping labels to CSV codes.

For live handoff retain the parent's effective-entitlement gate. Obtain current access evidence for the approved executor and target environment; a successful API call proves only that call. Use shared.setup-export.task-level-export for source and verification exports. Require terminal import success, zero failed rows, no unresolved warnings and fresh exported-state reconciliation after every mutation and cleanup. Partial failures are enabled in the reviewed import hook; preflight does not promise transactional persistence. Unknown outcomes stop before any retry.

The customer adapter is non-mutating and must work without developer noship files. Runtime preparation uses scripts/fsm_task_adapter.py with the registered scripts/parse_rule_set_semantics.py checks. Never hand a candidate to Data Loader without both generic structural/semantic validation and task-specific relationship validation.

## Source Register

| Source ID | Source | Release / Revision | Authority Boundary |
|---|---|---|---|
| SRC-RELEASE-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/index.html | 26D | The unversioned Financials index redirects to 26D. Public documentation release only; does not establish the environment or 26.10 branch release. |
| SRC-HELP-26D-PARSE | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/overview-of-parse-rule-sets.html | 26D | Business purpose, documented rule components and parse syntax. Not authority for CSV keys, defaults, per-field mutability or FSM import operations. |
| SRC-EDM-26D-SETS | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrulesets-11399.html | 26D | Reached through the current EDM book Cash Management > Tables navigation and reviewed in the authenticated computer browser. Establishes persistence columns, lengths, primary key and child reference. Does not prove portable import identity or string-length unit. |
| SRC-EDM-26D-RULES | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrules-11402.html | 26D | Reached through current EDM book navigation and reviewed in browser. Establishes schema, parent foreign key, sequence column and persisted field sizes; not import defaults, enum codes or writable-operation authority. |
| SRC-ADE-07EF40E3B4 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleSetVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-226B7A1BCB | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/entity/BankStatementParsingRuleEO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-25BD8BFAAC | fusionapps/fin/components/payables/ce/bankStmtSetup/service/src/oracle/apps/financials/cashManagement/bankStmtSetup/parsingRuleService/applicationModule/ParsingRulesAMImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-2825D8590E | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/applicationModule/ParsingRulesAM.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-32C7FE7285 | fusionapps/fin/components/payables/ce/bankStmtSetup/service/src/oracle/apps/financials/cashManagement/bankStmtSetup/parsingRuleService/view/BankStatementParsingRuleVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-41DB74F589 | fusionapps/fin/components/payables/ce/bankStmtSetup/service/src/oracle/apps/financials/cashManagement/bankStmtSetup/parsingRuleService/applicationModule/ParsingRulesAM.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-4EE4BE1CFB | fusionapps/fin/components/payables/ce/bankStmtSetup/ui/public_html/oracle/apps/financials/cashManagement/bankStmtSetup/ui/page/ManageParseRuleSetPage.jsff | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-591292223E | fusionapps/fin/components/payables/ce/bankStmtSetup/ui/public_html/oracle/apps/financials/cashManagement/bankStmtSetup/ui/page/CreateEditParseRuleSet.jsff | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-5C7DF774A9 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/link/BankStatementParsingRuleSetVOToBankStatementParsingRuleVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-601EE43B0E | fusionapps/fin/components/payables/ce/bankStmtSetup/ui/src/oracle/apps/financials/cashManagement/bankStmtSetup/ui/bean/DNDListenerBean.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-7241845459 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/entity/BankStatementParsingRuleEOImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-75F1BB5A14 | fusionapps/fin/components/payables/ce/bankStmtSetup/service/src/oracle/apps/financials/cashManagement/bankStmtSetup/parsingRuleService/view/BankStatementParsingRuleSetVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-82C04B5A99 | fusionapps/fin/components/payables/ce/bankStmtSetup/dbSchema/database/fusionDB/FUSION/ce_parsing_rule_sets.table | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-AA2EF6FD62 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-C3520511E6 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/entity/BankStatementParsingRuleSetEO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-E64F3FE9D5 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/applicationModule/ParsingRulesAMImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-EF9489B13A | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/entity/BankStatementParsingRuleSetEOImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-041F5E4807 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/view/TargetFieldVVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-1739F04006 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleSetVOImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-1F1D8FDDEC | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleVORowImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-21553298B1 | fusionapps/fin/ce/db/data/FinCeSharedSetup/CeLookupTypeSD.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-3038B01AAA | fusionapps/fin/components/payables/ce/sharedSetup/publicView/src/oracle/apps/financials/cashManagement/sharedSetup/publicView/CeLookupPVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-65EBE7470B | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleSetVORowImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-8D39A56312 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/uiModel/view/BankStatementParsingRuleVOImpl.java | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-8EF6F7AA72 | fusionapps/fin/components/payables/ce/bankStmtSetup/dbSchema/database/fusionDB/FUSION/ce_parsing_rules.table | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-B575B1959E | fusionapps/fin/components/payables/ce/sharedSetup/publicEntity/src/oracle/apps/financials/cashManagement/sharedSetup/publicEntity/CeLookupPEO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-BAD0B09B55 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/entity/BankTransactionCodesEO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-BE7B7D3F45 | fusionapps/fin/components/payables/ce/bankStmtSetup/service/src/oracle/apps/financials/cashManagement/bankStmtSetup/transactionCodeService/view/BankTransactionCodesVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-ADE-C0252CD321 | fusionapps/fin/components/payables/ce/bankStmtSetup/model/src/oracle/apps/financials/cashManagement/bankStmtSetup/model/view/SourceFieldVVO.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Reviewed source declarations and methods only; view is 27A. 26.10 package shape is independently proven; import behavior remains live-unqualified. No environment-specific business values are supplied by this source. |
| SRC-SEED-SETUPBUSINESSOBJECTSD | fusionapps/fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Only captured same-task records reviewed; task/BO mapping, service, XML node and alternate-key/update flags. Seed UpdateEnabled does not alone prove in-place identity changes. |
| SRC-SEED-SETUPTASKBUSINESSOBJECTSD | fusionapps/fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Only captured same-task records reviewed; task/BO mapping, service, XML node and alternate-key/update flags. Seed UpdateEnabled does not alone prove in-place identity changes. |
| SRC-SEED-SETUPBOREFERENCEATTRIBUTESD | fusionapps/fin/fun/db/data/FinFunShared/SetupBOReferenceAttributeSD.xml | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261122.0600.S | Only captured same-task records reviewed; task/BO mapping, service, XML node and alternate-key/update flags. Seed UpdateEnabled does not alone prove in-place identity changes. |

Package authority: same-task 11.13.26.10.0 CSV export; 7 parent and 118 child rows were inspected, not reusable business defaults. Exact CSV headers and node paths are in e2e-adapter.json. Never include the populated export in customer packaging.

## Source-Backed Task Behavior

- Scope is Manage Parse Rule Sets, CE_MANAGE_PARSE_RULE_SETS, Financials / Cash Management, using FSM with an empty Data Loader businessObject. No BU, set, ledger, bank or bank-account selector is invented.
- Parent identity is exact ParsingRuleSetName. Child identity is parent name, ParseRule, SourceField, TargetField and TrxCode. SequenceNum controls ordering and is not part of that identity.
- A new set requires at least one complete child rule. Resolve the expression, source, target, transaction-code decision, explicit order and overwrite choice before constructing a candidate; ask bounded follow-up questions for missing material input.
- Source-backed static operations are parent/child create, parent Description/ActiveFlag update, and child SequenceNum/ActiveFlag/OverwriteFlag update. This declaration is not a successful live import or proof of every deployed release's behavior.
- Identity-changing updates remain evidence-unresolved; key and audit fields cannot enter the ordinary update allowlist or an uncertainty override. Do not silently implement rekeying as a replacement create or describe all updates as unsupported.
- The only declared create default is entity-owned ActiveFlag=Y when omitted. OverwriteFlag has no reviewed EO default. An EO/UI sequence expression does not prove the same omission behavior through FSM; obtain explicit intended order.
- Validate the whole bulk or mixed request before candidate creation. Preserve unrequested values and unrelated rows; service-owned audit values are cleared from candidate rows and may change in Fusion. Atomic preflight does not promise atomic import persistence.
- Child rules require an existing exact parent or an explicitly requested parent create in the same complete design. Nonblank transaction codes use target-environment evidence or the reviewed authoritative FSM resolution path; no public lookup endpoint or related setup creation is invented.
- Flag, source and target values use their separate reviewed seeded code/label domains. ATTRIBUTE codes do not establish environment-specific flexfield meanings or values; obtain current configuration evidence when those meanings are material.
- Apply source-backed type, length, lookup and relationship checks locally. Do not invent a complete parse-expression grammar from the reviewed no-op EO validator. Fusion remains authoritative for application validation and actual parsing results.
- ActiveFlag is the evidenced business status operation. End dates have no column in this task package. Physical FSM deletion and cleanup are unqualified; a status change is not physical deletion. No supported maximum volume is established.
- Blank transaction-code mutation/export visibility remains unqualified because nullable EO/resolver behavior and the service VO inner join require further qualification. Nullable identity comparison alone does not authorize that mutation.
- The supplied 26.10 export proves package structure. Reviewed 27A implementation/template/lab evidence and 26D public documentation retain their own provenance. Matching shape and offline tests do not qualify 26.10 live behavior.
- Use the active Run Book, effective executor/target access evidence and core.data-loader validation, immutable preview and approval. No task-local runtime performs a Fusion mutation, and an unknown or failed outcome never authorizes automatic resubmission.
- After any authorized successful mutation or cleanup, require terminal success, zero failed rows, no unresolved warnings and a fresh exact-task export reconciling every requested value and preservation requirement. Simulated offline exports are not persisted-state evidence. Any retained create data requires a separate explicit test disposition.
