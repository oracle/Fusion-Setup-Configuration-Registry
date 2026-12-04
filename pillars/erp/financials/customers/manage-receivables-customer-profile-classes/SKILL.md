---
skill_id: "erp.financials.customers.manage-receivables-customer-profile-classes"
name: "Manage Receivables Customer Profile Classes Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Receivables Customer Profile Classes under the Customers functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customers"
functional_area_code: "ORA_EGP_CUSTOMER"
task_code: "AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES"
task_name: "Manage Receivables Customer Profile Classes"
parent_skill_id: "erp.financials.customers"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customers/manage-receivables-customer-profile-classes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customers/manage-receivables-customer-profile-classes/current/"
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

# Manage Receivables Customer Profile Classes Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Receivables Customer Profile Classes` under `Customers`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES`
- task_name: `Manage Receivables Customer Profile Classes`
- parent_skill_id: `erp.financials.customers`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customers`
- functional_area_code: `ORA_EGP_CUSTOMER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Receivables Customer Profile Classes` under `Customers`.

## Setup Task Metadata

- Task name: `Manage Receivables Customer Profile Classes`
- Task code: `AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES`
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

   For 26.10 maintenance, obtain the template and baseline from the target environment and verify their task identity, release and schema before building the FSM ZIP. Follow the maintenance Data Loader's persisted preflight and Task Hook approval workflow for that exact ZIP. The recorded 27A source and sandbox runs provide historical evidence. Qualification on 26.10 requires a target-release export and reconciliation.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customers`
- Setup task name: `Manage Receivables Customer Profile Classes`
- Setup task code: `AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES`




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

Use the parent functional-area skill `erp.financials.customers` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task-specific behavior

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_CUSTOMER_PROFILE_CLASS::Attribute1, AR_CUSTOMER_PROFILE_CLASS::Attribute10, AR_CUSTOMER_PROFILE_CLASS::Attribute11, AR_CUSTOMER_PROFILE_CLASS::Attribute12, AR_CUSTOMER_PROFILE_CLASS::Attribute13, AR_CUSTOMER_PROFILE_CLASS::Attribute14, AR_CUSTOMER_PROFILE_CLASS::Attribute15, AR_CUSTOMER_PROFILE_CLASS::Attribute2, AR_CUSTOMER_PROFILE_CLASS::Attribute3, AR_CUSTOMER_PROFILE_CLASS::Attribute4, AR_CUSTOMER_PROFILE_CLASS::Attribute5, AR_CUSTOMER_PROFILE_CLASS::Attribute6, AR_CUSTOMER_PROFILE_CLASS::Attribute7, AR_CUSTOMER_PROFILE_CLASS::Attribute8, AR_CUSTOMER_PROFILE_CLASS::Attribute9, AR_CUSTOMER_PROFILE_CLASS::AttributeCategory, AR_CUSTOMER_PROFILE_CLASS::AutoRecInclDisputedFlag, AR_CUSTOMER_PROFILE_CLASS::AutocashHierarchyName, AR_CUSTOMER_PROFILE_CLASS::AutocashHierarchyNameForAdr, AR_CUSTOMER_PROFILE_CLASS::AutomatchRuleName, AR_CUSTOMER_PROFILE_CLASS::ChargeBeginDate, AR_CUSTOMER_PROFILE_CLASS::ChargeOnFinanceChargeFlag, AR_CUSTOMER_PROFILE_CLASS::CollectorName, AR_CUSTOMER_PROFILE_CLASS::CollectorSetCode, AR_CUSTOMER_PROFILE_CLASS::CombineDunningLetters, AR_CUSTOMER_PROFILE_CLASS::ConsBillLevel, AR_CUSTOMER_PROFILE_CLASS::ConsInvFlag, AR_CUSTOMER_PROFILE_CLASS::ConsInvType, AR_CUSTOMER_PROFILE_CLASS::ConsolidatedBillTermName, AR_CUSTOMER_PROFILE_CLASS::CreditAnalyst, AR_CUSTOMER_PROFILE_CLASS::CreditBalanceStatements, AR_CUSTOMER_PROFILE_CLASS::CreditChecking, AR_CUSTOMER_PROFILE_CLASS::CreditClassification, AR_CUSTOMER_PROFILE_CLASS::CreditCurrencyCode, AR_CUSTOMER_PROFILE_CLASS::CreditItemsFlag, AR_CUSTOMER_PROFILE_CLASS::CreditLimit, AR_CUSTOMER_PROFILE_CLASS::CreditReviewCycle, AR_CUSTOMER_PROFILE_CLASS::Description, AR_CUSTOMER_PROFILE_CLASS::DiscountGraceDays, AR_CUSTOMER_PROFILE_CLASS::DiscountTerms, AR_CUSTOMER_PROFILE_CLASS::DisputedTransactionsFlag, AR_CUSTOMER_PROFILE_CLASS::DraftBillReviewReqFlag, AR_CUSTOMER_PROFILE_CLASS::DunningLetters, AR_CUSTOMER_PROFILE_CLASS::EnableConsBillingFlag, AR_CUSTOMER_PROFILE_CLASS::ExceptionAdjReasonCode, AR_CUSTOMER_PROFILE_CLASS::ExceptionRuleName, AR_CUSTOMER_PROFILE_CLASS::ExceptionRuleSetCode, AR_CUSTOMER_PROFILE_CLASS::ExchangeRateType, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute1, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute10, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute11, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute12, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute13, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute14, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute15, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute16, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute17, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute18, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute19, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute2, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute20, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute3, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute4, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute5, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute6, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute7, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute8, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute9, AR_CUSTOMER_PROFILE_CLASS::GlobalAttributeCategory, AR_CUSTOMER_PROFILE_CLASS::GroupingRuleName, AR_CUSTOMER_PROFILE_CLASS::HoldChargedInvoicesFlag, AR_CUSTOMER_PROFILE_CLASS::InterestCalculationPeriod, AR_CUSTOMER_PROFILE_CLASS::InterestCharges, AR_CUSTOMER_PROFILE_CLASS::InterestPeriodDays, AR_CUSTOMER_PROFILE_CLASS::LateChargeCalculationTrx, AR_CUSTOMER_PROFILE_CLASS::LateChargeTermName, AR_CUSTOMER_PROFILE_CLASS::LateChargeTermSetCode, AR_CUSTOMER_PROFILE_CLASS::LateChargeType, AR_CUSTOMER_PROFILE_CLASS::LockboxMatchingOption, AR_CUSTOMER_PROFILE_CLASS::MatchByAutoupdateFlag, AR_CUSTOMER_PROFILE_CLASS::MultipleInterestRatesFlag, AR_CUSTOMER_PROFILE_CLASS::Name, AR_CUSTOMER_PROFILE_CLASS::OffsetDays, AR_CUSTOMER_PROFILE_CLASS::OrderAmountLimit, AR_CUSTOMER_PROFILE_CLASS::OutsideReporting, AR_CUSTOMER_PROFILE_CLASS::OverrideTerms, AR_CUSTOMER_PROFILE_CLASS::PaymentGraceDays, AR_CUSTOMER_PROFILE_CLASS::PrefContactMethod, AR_CUSTOMER_PROFILE_CLASS::ProfClassNegId, AR_CUSTOMER_PROFILE_CLASS::ReviewCycle, AR_CUSTOMER_PROFILE_CLASS::ReviewCycleDays, AR_CUSTOMER_PROFILE_CLASS::StandardTermName, AR_CUSTOMER_PROFILE_CLASS::StandardTermSetCode, AR_CUSTOMER_PROFILE_CLASS::StandardTextName, AR_CUSTOMER_PROFILE_CLASS::StatementCycleName, AR_CUSTOMER_PROFILE_CLASS::Statements, AR_CUSTOMER_PROFILE_CLASS::Status, AR_CUSTOMER_PROFILE_CLASS::StmtDeliveryMethod, AR_CUSTOMER_PROFILE_CLASS::TaxPrintingOption, AR_CUSTOMER_PROFILE_CLASS::Tolerance, AR_CUSTOMER_PROFILE_CLASS_AMT::AR_CUSTOMER_PROFILE_CLASS.Name, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute1, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute10, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute11, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute12, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute13, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute14, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute15, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute2, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute3, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute4, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute5, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute6, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute7, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute8, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute9, AR_CUSTOMER_PROFILE_CLASS_AMT::AttributeCategory, AR_CUSTOMER_PROFILE_CLASS_AMT::AutoRecMinReceiptAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::AutocashToleranceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::CurrencyCode, AR_CUSTOMER_PROFILE_CLASS_AMT::ExpirationDate, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestFixedAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestRate, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestScheduleName, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestType, AR_CUSTOMER_PROFILE_CLASS_AMT::MaxInterestCharge, AR_CUSTOMER_PROFILE_CLASS_AMT::MinDunningAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinDunningInvoiceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalanceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalanceOverdueType, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalancePercent, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoiceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoiceOverdueType, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoicePercent, AR_CUSTOMER_PROFILE_CLASS_AMT::MinInterestCharge, AR_CUSTOMER_PROFILE_CLASS_AMT::MinStatementAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::OverallCreditLimit, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyFixedAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyRate, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyScheduleName, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyType, AR_CUSTOMER_PROFILE_CLASS_AMT::TrxCreditLimit, AR_CUSTOMER_PROFILE_CLASS_AMT::UserConversionType -->
<!-- fscr-update-fields: AR_CUSTOMER_PROFILE_CLASS::Attribute1, AR_CUSTOMER_PROFILE_CLASS::Attribute10, AR_CUSTOMER_PROFILE_CLASS::Attribute11, AR_CUSTOMER_PROFILE_CLASS::Attribute12, AR_CUSTOMER_PROFILE_CLASS::Attribute13, AR_CUSTOMER_PROFILE_CLASS::Attribute14, AR_CUSTOMER_PROFILE_CLASS::Attribute15, AR_CUSTOMER_PROFILE_CLASS::Attribute2, AR_CUSTOMER_PROFILE_CLASS::Attribute3, AR_CUSTOMER_PROFILE_CLASS::Attribute4, AR_CUSTOMER_PROFILE_CLASS::Attribute5, AR_CUSTOMER_PROFILE_CLASS::Attribute6, AR_CUSTOMER_PROFILE_CLASS::Attribute7, AR_CUSTOMER_PROFILE_CLASS::Attribute8, AR_CUSTOMER_PROFILE_CLASS::Attribute9, AR_CUSTOMER_PROFILE_CLASS::AttributeCategory, AR_CUSTOMER_PROFILE_CLASS::AutoRecInclDisputedFlag, AR_CUSTOMER_PROFILE_CLASS::AutocashHierarchyName, AR_CUSTOMER_PROFILE_CLASS::AutocashHierarchyNameForAdr, AR_CUSTOMER_PROFILE_CLASS::AutomatchRuleName, AR_CUSTOMER_PROFILE_CLASS::ChargeBeginDate, AR_CUSTOMER_PROFILE_CLASS::ChargeOnFinanceChargeFlag, AR_CUSTOMER_PROFILE_CLASS::CollectorName, AR_CUSTOMER_PROFILE_CLASS::CollectorSetCode, AR_CUSTOMER_PROFILE_CLASS::CombineDunningLetters, AR_CUSTOMER_PROFILE_CLASS::ConsBillLevel, AR_CUSTOMER_PROFILE_CLASS::ConsInvFlag, AR_CUSTOMER_PROFILE_CLASS::ConsInvType, AR_CUSTOMER_PROFILE_CLASS::ConsolidatedBillTermName, AR_CUSTOMER_PROFILE_CLASS::CreditAnalyst, AR_CUSTOMER_PROFILE_CLASS::CreditBalanceStatements, AR_CUSTOMER_PROFILE_CLASS::CreditChecking, AR_CUSTOMER_PROFILE_CLASS::CreditClassification, AR_CUSTOMER_PROFILE_CLASS::CreditCurrencyCode, AR_CUSTOMER_PROFILE_CLASS::CreditItemsFlag, AR_CUSTOMER_PROFILE_CLASS::CreditLimit, AR_CUSTOMER_PROFILE_CLASS::CreditReviewCycle, AR_CUSTOMER_PROFILE_CLASS::Description, AR_CUSTOMER_PROFILE_CLASS::DiscountGraceDays, AR_CUSTOMER_PROFILE_CLASS::DiscountTerms, AR_CUSTOMER_PROFILE_CLASS::DisputedTransactionsFlag, AR_CUSTOMER_PROFILE_CLASS::DraftBillReviewReqFlag, AR_CUSTOMER_PROFILE_CLASS::DunningLetters, AR_CUSTOMER_PROFILE_CLASS::EnableConsBillingFlag, AR_CUSTOMER_PROFILE_CLASS::ExceptionAdjReasonCode, AR_CUSTOMER_PROFILE_CLASS::ExceptionRuleName, AR_CUSTOMER_PROFILE_CLASS::ExceptionRuleSetCode, AR_CUSTOMER_PROFILE_CLASS::ExchangeRateType, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute1, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute10, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute11, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute12, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute13, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute14, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute15, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute16, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute17, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute18, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute19, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute2, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute20, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute3, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute4, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute5, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute6, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute7, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute8, AR_CUSTOMER_PROFILE_CLASS::GlobalAttribute9, AR_CUSTOMER_PROFILE_CLASS::GlobalAttributeCategory, AR_CUSTOMER_PROFILE_CLASS::GroupingRuleName, AR_CUSTOMER_PROFILE_CLASS::HoldChargedInvoicesFlag, AR_CUSTOMER_PROFILE_CLASS::InterestCalculationPeriod, AR_CUSTOMER_PROFILE_CLASS::InterestCharges, AR_CUSTOMER_PROFILE_CLASS::InterestPeriodDays, AR_CUSTOMER_PROFILE_CLASS::LateChargeCalculationTrx, AR_CUSTOMER_PROFILE_CLASS::LateChargeTermName, AR_CUSTOMER_PROFILE_CLASS::LateChargeTermSetCode, AR_CUSTOMER_PROFILE_CLASS::LateChargeType, AR_CUSTOMER_PROFILE_CLASS::LockboxMatchingOption, AR_CUSTOMER_PROFILE_CLASS::MatchByAutoupdateFlag, AR_CUSTOMER_PROFILE_CLASS::MultipleInterestRatesFlag, AR_CUSTOMER_PROFILE_CLASS::OffsetDays, AR_CUSTOMER_PROFILE_CLASS::OrderAmountLimit, AR_CUSTOMER_PROFILE_CLASS::OutsideReporting, AR_CUSTOMER_PROFILE_CLASS::OverrideTerms, AR_CUSTOMER_PROFILE_CLASS::PaymentGraceDays, AR_CUSTOMER_PROFILE_CLASS::PrefContactMethod, AR_CUSTOMER_PROFILE_CLASS::ProfClassNegId, AR_CUSTOMER_PROFILE_CLASS::ReviewCycle, AR_CUSTOMER_PROFILE_CLASS::ReviewCycleDays, AR_CUSTOMER_PROFILE_CLASS::StandardTermName, AR_CUSTOMER_PROFILE_CLASS::StandardTermSetCode, AR_CUSTOMER_PROFILE_CLASS::StandardTextName, AR_CUSTOMER_PROFILE_CLASS::StatementCycleName, AR_CUSTOMER_PROFILE_CLASS::Statements, AR_CUSTOMER_PROFILE_CLASS::Status, AR_CUSTOMER_PROFILE_CLASS::StmtDeliveryMethod, AR_CUSTOMER_PROFILE_CLASS::TaxPrintingOption, AR_CUSTOMER_PROFILE_CLASS::Tolerance, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute1, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute10, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute11, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute12, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute13, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute14, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute15, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute2, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute3, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute4, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute5, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute6, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute7, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute8, AR_CUSTOMER_PROFILE_CLASS_AMT::Attribute9, AR_CUSTOMER_PROFILE_CLASS_AMT::AttributeCategory, AR_CUSTOMER_PROFILE_CLASS_AMT::AutoRecMinReceiptAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::AutocashToleranceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::ExpirationDate, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestFixedAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestRate, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestScheduleName, AR_CUSTOMER_PROFILE_CLASS_AMT::InterestType, AR_CUSTOMER_PROFILE_CLASS_AMT::MaxInterestCharge, AR_CUSTOMER_PROFILE_CLASS_AMT::MinDunningAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinDunningInvoiceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalanceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalanceOverdueType, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcBalancePercent, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoiceAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoiceOverdueType, AR_CUSTOMER_PROFILE_CLASS_AMT::MinFcInvoicePercent, AR_CUSTOMER_PROFILE_CLASS_AMT::MinInterestCharge, AR_CUSTOMER_PROFILE_CLASS_AMT::MinStatementAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::OverallCreditLimit, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyFixedAmount, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyRate, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyScheduleName, AR_CUSTOMER_PROFILE_CLASS_AMT::PenaltyType, AR_CUSTOMER_PROFILE_CLASS_AMT::TrxCreditLimit, AR_CUSTOMER_PROFILE_CLASS_AMT::UserConversionType -->

Create and update customer profile classes and their nested currency amounts through FSM. Parent identity is Name; amount identity is the exact parent Name plus CurrencyCode. Do not use numeric reference IDs as portable keys. Physical deletion, renaming, class version/end-date and propagation require further evidence.

## Source-Backed Task Behavior

- Create and update are source-backed operations for both class and currency-amount entities; field support is independently constrained by the exact allowlists. Sources: SRC-CODE-MIGRATOR and the reviewed insert/update service tests.
- Match a class by Name and an amount by parent Name plus CurrencyCode; preserve parent linkage and all unspecified records and fields. Sources: SRC-CODE-CLASS-EO, SRC-CODE-AMOUNT-EO, SRC-PACKAGE-TEMPLATE.
- Preserve the exact same-task metadata and CSV schema. Audit fields are system-owned; surrogate/reference IDs are not portable business inputs. Sources: SRC-CODE-MIGRATOR and SRC-PACKAGE-CURRENT.
- Apply only source-declared EO defaults to omitted create values. UI initialization requires explicit confirmed serialization and never supplies portable numeric reference IDs. Sources: SRC-CODE-CLASS-EO and SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML.
- Validate source-backed lengths, scalar types, closed domains, numeric limits and related statement, discount, billing, credit and late-charge values before handling an evidence uncertainty. Sources: SRC-CODE-CLASS-EO, SRC-CODE-AMOUNT-EO and their reviewed implementation classes.
- Resolve requested reference values in the exact target context. Native resolution uses the reviewed source mechanism; current target values still need exact context. Parent ExchangeRateType, CreditCurrencyCode, CreditReviewCycle and StmtDeliveryMethod require public preflight; analyst prefix matching and ACCOUNT invoice-type checking need independent exact evidence. Configured flexfields use exact current deployed metadata and native supplied-value validators, with mandatory requiredness and contextual value checks. Unsupported storage, unconfigured fields and unrepresented required context fields stop requested changes; unchanged data is preserved.
- The 19 portable reference fields support guarded create/update through the common import mapping. Require complete current native-domain proof for each requested group, reject explicit reference clears on update, and preserve untouched groups. No eligible source-uncertain update field remains; an uncertainty override cannot replace this proof.
- Physical deletion, in-place rekeying, class end-date/version behavior and propagation are unqualified. Status values and amount ExpirationDate do not prove those lifecycle actions.
- Run Book owns orchestration and core.data-loader owns preview, approval and Fusion writes. The task runtime is offline. A process result must be reconciled against a fresh exact-task export before claiming persisted success.

## Resource read order

1. Use the invoking validator's task-node execution discipline and confirm this exact task identity.
2. Read ora-resource/ora_input_validation.md for field contracts and source provenance.
3. Read ora-resource/ora_defaulting_rules.md, ora_reference_lookups.md and ora_dependency_readiness.md.
4. Read ora-resource/ora_design_enforcement.md and ora_error_handling.md.
5. Read ora-resource/ora_rule_registry.json and its source anchors; unresolved reachable nodes block execution readiness. Return the exact missing facts to the invoking validator instead of executing an incomplete graph.

## Implementation handoff

The invoking workflow selects and validates explicit canonical output paths inside the approved project workspace. Business documents and blueprints must not select filesystem destinations. All offline outputs, including reports, require new distinct paths and must not alias inputs. The runtime refuses traversal and linked paths, creates files exclusively through no-follow directory handles, and fails closed when the host lacks that facility. It never overwrites an existing output; choose a new artifact version through the owning workflow.

Run Book owns requirement intake and orchestration. The offline task runtime supports exact-schema preparation, validation, deterministic packaging and reconciliation; it performs no Fusion network calls. Export through shared.setup-export.task-level-export and import only through core.data-loader using the metadata ObjectShortName, not the setup task code. Keep the generated FSM mode and empty businessObject configuration.

Validate known deterministic rules and bind exact current reference and flexfield evidence to the actual candidate before core preview. Follow the guarded reference-write contract in ora_input_validation.md. Keys, audit fields, known invalid values, unsupported task behavior and missing or ambiguous reference evidence cannot be overridden. Current Data Loader approval remains authoritative.

Preserve all unspecified rows and values. Reconcile each requested value and preservation assertion against a fresh exact-task export. A completed process is not verification. Stop on partial success or an uncertain result and follow the owning workflow recovery contract before retrying.

## Evidence and readiness

Reviewed source establishes intended create/update support, 208 exported attribute contracts and the child parent-link column. Refer to the input resource for evidence IDs and reviewed source references. Captured dependency helper semantics and deployed flexfield attribute validators are explicit; source and metadata qualification do not prove successful live import. No live import is claimed. Preserve task input, decisions, validation and sanitized run records under the project paths in this manifest, and register artifacts and token usage through the declared core services.

### Flexfield preflight

Before every create, read complete current global and selected-context definitions for the applicable AR and regional usages, even when no optional flexfield value is requested. Before a DFF update, resolve its exact current assignment and dependencies. Use the configured-flexfield execution contract in ora_reference_lookups.md and the structured prerequisite described in ora_input_validation.md. Missing or ambiguous evidence cannot be waived. During core handoff, recheck the actual captured candidate and preserve live evidence only in active-session memory.
