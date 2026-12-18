---
skill_id: "erp.financials.cash-management.manage-bank-accounts"
name: "Manage Bank Accounts Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Accounts under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_ACCOUNTS"
task_name: "Manage Bank Accounts"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-accounts/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-accounts/current/"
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

# Manage Bank Accounts Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bank Accounts` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_ACCOUNTS`
- task_name: `Manage Bank Accounts`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Accounts` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Bank Accounts`
- Task code: `CE_MANAGE_BANK_ACCOUNTS`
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
- Setup task name: `Manage Bank Accounts`
- Setup task code: `CE_MANAGE_BANK_ACCOUNTS`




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

## Task boundary and read order

Manage internal bank accounts and their account uses, GL assignments, payment
documents, document checkbooks, transaction-creation-rule assignments, security
grants and payment-document-category assignments through this one FSM task.
An exported child entity is not another setup task. Cross-listed catalog entries
do not authorize duplicate task implementations.

Read the six task resources before normalizing business input:

1. [Input validation](ora-resource/ora_input_validation.md), including complete
   field permissions, portable keys and the application-validation inventory.
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
3. [Reference lookups](ora-resource/ora_reference_lookups.md).
4. [Defaults](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Errors and execution boundaries](ora-resource/ora_error_handling.md).

Load the exact-task compiled registry and verify its reachable source anchors,
task identity and readiness before following the declared graph. Missing or
inconsistent task resources stop preparation; do not repair the graph at runtime.
The task-local offline protocol is described by [the functional descriptor](e2e-adapter.json)
and implemented by [the adapter](scripts/fsm_task_adapter.py) and
[bank-account rules](scripts/bank_account_rules.py). It does not authenticate,
submit an import or grant approval. The active Run Book/Data Loader/Task Hook
contracts own package handoff, preview, approval and live writes.

## Supported business operations

Create and update exact internal bank-account identities, including atomic
bulk and mixed requests. Lifecycle changes use a source-qualified account end
date or payment-document status update. Physical deletion and portable-key
renames have no qualified CSV contract. Bank/branch/currency insert-only values
cannot be changed through ordinary updates. Other explicitly unresolved fields
retain their evidence status and the governed exact-field application-validation
choice; uncertainty is not a blanket product prohibition.

Root identity is BankAccountName alone. Verify bank/country/branch, legal owner
and primary ledger as safety scope. Obtain every complete child key from the
input resource. A grandchild's physical BU-name context must resolve to exactly
one logical parent; do not discard EnterpriseId or choose the first match.
Do not accept an audit field or a resolver-owned numeric ID as business input.
Grant and category creates can consist entirely of their source-backed keys.

## Source-Backed Task Behavior

- Identity: BankAccountName is the root portable key. Bank/country/branch,
  owner and primary ledger are verified safety scope. Child keys retain every
  component; ambiguous physical parent contexts stop preparation.
- Required inputs: use the exact per-entity create requirements and conditional
  document requirements. Key-only grant/category creates remain valid.
- Cash GL Account is optional on each new bank account. For a supplied
  combination, verify the accounting context and include the corresponding GL
  account row under the exact business-unit use in the normalized design.
  For a bank-account-only create with blank Cash GL Account, omit Payables
  enablement and business-unit use. Fusion 26.10 rejected the nested
  Payables-use payload when that business unit had no GL child. If Payables
  use is required, resolve an explicit GL child for the exact business unit.
- Defaults: apply only the declared source-backed create defaults. Derive
  aliases and ValidateCountrySpecific=Y programmatically; preserve existing
  values on update. Do not invent a StartDate from workstation time.
- Operations: create and update are supported independently per field/entity.
  End-date/status are lifecycle updates. Ordinary bank/branch/currency changes,
  key renames and physical CSV deletion are excluded by their exact contracts.
- Preservation: protect every unrequested independent target value and
  unrelated baseline row; carry unchanged ancestors for child-only requests.
- Propagation: show source-proven AP/AR changes to existing BU-use rows as
  explicit operations before confirming the complete atomic design.
- References: use exact source-matched keys and unique eligibility. Do not
  invent prerequisites or treat an unavailable optional public GET as proof
  that an independently qualified FSM import resolver is unsupported.
- Flexfields: require the selected deployment's exact context, physical
  storage mapping, value-set limits/domain and hash-bound evidence. Other
  unqualified contexts stay conditional for the affected fields.
- Accounting: use a deliberately selected existing combination and verified
  physical COA mapping. Serialize 30 LF-terminated slots including trailing
  blanks. Do not create accounting prerequisites to fill missing inputs.
- Documents: first available must be positive; last number must exceed first;
  PRENUMBERED requires last number and a remittance stub needs positive lines.
  Initial LastIssuedDocumentNumber derives first available minus one.
- Lifecycle: document Status N derives a database-date InactiveDate and Y
  clears it. Require verified application-date evidence and fresh-export proof;
  independent issuance/date edits retain their unresolved operation boundary.
- Validation: known deterministic rules, exact code domains, audit controls
  and GB's 18-character secondary-reference limit run before application
  validation. Unknown precision units and feature/country rules remain explicit.
- Application-validation choice: only an explicitly eligible evidence-unresolved
  update field may use the governed exact-field acknowledgement. It cannot
  waive key/audit/entity ownership, known invalid input or approval controls.
- Bulk/mixed requests: preflight all rows atomically, reject conflicting
  operations, bind baseline/environment/release and reject drift. No-op updates
  produce no package. No authoritative numeric product maximum is claimed.
- Restoration: restore only qualified updated fields after verifying the
  forward result against the immediate current export. Mixed creates remain
  explicitly inventoried with baselineRestored=false; prior absence is not
  restored and no physical cleanup route is invented.
- Execution: the offline task adapter never imports. The active Run Book,
  Data Loader and Task Hook own preview, candidate-bound approval, single
  submission and monitoring. Failed/unknown candidates are not resubmitted.
- Verification: require terminal import success, zero failed rows, resolved
  warnings and fresh requested/preservation reconciliation. Exports do not
  fully prove hidden cash-CCID state or access-enforcement effectiveness.
- Release qualification: matching 26.10/newer package structure is structural
  evidence only. Runtime behavior is qualified in the actual selected release.

## Governed business-input workflow

1. Preserve the actual user prompt/document and use the selected task scope.
   Extract requested changes from narrative, spreadsheets or documents through
   the active input-processing workflow. Keep unrelated tasks separate. Ask
   bounded questions for missing mandatory/conditional inputs or ambiguity.
2. Obtain exact-task current-data and template evidence through the shared
   export route. Verify task, environment, release, metadata, eight CSV members,
   column order/width and physical parent context. Keep sensitive exports in the
   current project workspace and out of the contribution.
3. Resolve existing prerequisites using the exact field-specific mechanisms.
   Do not select an arbitrary cash combination, invent a default bank/owner/BU,
   or create bank, accounting, flexfield or user master prerequisites here.
4. Normalize the complete atomic design. The adapter binds scope to the exact
   baseline hash and derives source-proven create aliases, the protected country
   validation control, dependent AP/AR effects and document issuance state.
   Accounting combinations use all 30 physical LF-terminated segment slots.
   Environment-specific flexfields require context/storage/value-set evidence
   bound to that environment/release; names alone do not establish eligibility.
5. Present every operation, business value, source default, derived/propagated
   effect, prerequisite, preservation assertion and limitation for design
   confirmation. No candidate while material input remains unresolved.
6. Prepare and independently validate a deterministic package from that design.
   Preserve baseline metadata bytes. A child-only request carries unchanged
   ancestor context and the protected root validation control. No-op updates
   produce no candidate. All row-level checks pass before package creation.
7. Use the active Data Loader preview and candidate-bound approval contract.
   A changed design, baseline, scope or candidate invalidates earlier approval.
   Submit once. Stop after failed or unknown initiation/import; preserve the
   attempt and reconcile partial persistence before considering a new attempt.
8. Require terminal import success with zero failed rows and no unresolved
   warnings. Obtain a fresh exact-task export, verify every requested value,
   derived effect and unrequested value/row. UI evidence can supplement this
   proof but cannot establish complete persistence by itself.

## Preservation, restoration and limitations

Updates retain all unrequested independent values and unrelated baseline rows.
AP/AR changes include affected BU-use flags explicitly in the normalized design.
Document Status changes derive InactiveDate; a deactivation needs verified
application-date evidence for reconciliation, never a workstation-date guess.
StartDate's database-date expression is application-owned defaulting intent,
not an invented client date. Check the actual fresh-export default.

The rollback command restores qualified update fields from the original export
only when the immediate current export still matches the forward result. For a
mixed request, it explicitly inventories retained creates and reports partial
restoration with baselineRestored=false. It does not restore their prior absence,
delete records, or overwrite intervening changes. Full deletion or a separate
UI operation must never be invented as cleanup.

For an existing account, omitting a Description or EndDate edit preserves its
fresh value. Explicitly clearing either nullable field is a separate requested
change. Confirm that intent when missing or blank customer input is ambiguous;
do not infer it from an empty document cell. The normalized update carries an
exact empty scalar value for the requested clear. The EndDate exception applies
only to this root field on update; key, create-date and other date validation
remain strict. A reverse update may restore its exact original blank value.
Preserve all other independent values, children and unrelated rows, and verify
the resulting clear through a fresh exact-task export. The captured FSM source
supports explicit-null transport; it does not establish live clearing success
or identical deployed binaries. See the nullable-field contract and source IDs
in `ora-resource/ora_input_validation.md`.

Additional DFF contexts need their own deployed mappings and validation evidence.
No numeric product maximum volume is established. ADF precision without a known
unit does not imply a byte/character constraint. Known deterministic rules are
checked before relying on application validation; country, feature/profile,
security and unresolved integration behavior remain application authoritative.
Multi-cash reconciliation can rebuild hidden cash-CCID state not fully exposed
in this task's exports. Disclose the exact effect and verification limitation
before a requested change; exported rows alone do not prove hidden-state safety.

The 26.10 task template and newer retained source/export evidence have matching
package structure. This does not establish identical server behavior across
releases. Always bind runtime artifacts to the selected environment's own
matching template/current release and verify actual operations there.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_ACCOUNT_CHECKBOOK::AttachedRemittanceStubFlag, CE_BANK_ACCOUNT_CHECKBOOK::Attribute1, CE_BANK_ACCOUNT_CHECKBOOK::Attribute10, CE_BANK_ACCOUNT_CHECKBOOK::Attribute11, CE_BANK_ACCOUNT_CHECKBOOK::Attribute12, CE_BANK_ACCOUNT_CHECKBOOK::Attribute13, CE_BANK_ACCOUNT_CHECKBOOK::Attribute14, CE_BANK_ACCOUNT_CHECKBOOK::Attribute15, CE_BANK_ACCOUNT_CHECKBOOK::Attribute2, CE_BANK_ACCOUNT_CHECKBOOK::Attribute3, CE_BANK_ACCOUNT_CHECKBOOK::Attribute4, CE_BANK_ACCOUNT_CHECKBOOK::Attribute5, CE_BANK_ACCOUNT_CHECKBOOK::Attribute6, CE_BANK_ACCOUNT_CHECKBOOK::Attribute7, CE_BANK_ACCOUNT_CHECKBOOK::Attribute8, CE_BANK_ACCOUNT_CHECKBOOK::Attribute9, CE_BANK_ACCOUNT_CHECKBOOK::AttributeCategory, CE_BANK_ACCOUNT_CHECKBOOK::BankAccountName, CE_BANK_ACCOUNT_CHECKBOOK::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, CE_BANK_ACCOUNT_CHECKBOOK::FirstAvailableDocumentNum, CE_BANK_ACCOUNT_CHECKBOOK::FormatCode, CE_BANK_ACCOUNT_CHECKBOOK::LastAvailableDocumentNumber, CE_BANK_ACCOUNT_CHECKBOOK::LastIssuedDocumentNumber, CE_BANK_ACCOUNT_CHECKBOOK::ManualPaymentsOnlyFlag, CE_BANK_ACCOUNT_CHECKBOOK::NumberOfLinesPerRemitStub, CE_BANK_ACCOUNT_CHECKBOOK::NumberOfSetupDocuments, CE_BANK_ACCOUNT_CHECKBOOK::PaperStockType, CE_BANK_ACCOUNT_CHECKBOOK::PaymentDocCategory, CE_BANK_ACCOUNT_CHECKBOOK::PaymentDocumentName, CE_BANK_ACCOUNT_CHECKBOOK::Status, CE_BANK_ACCOUNT_GL_ACCOUNT::ArShortTermDepositSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::AssetSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankChargesSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankInterestExpenseSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankInterestIncomeSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrFactorSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrRemittanceSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrShortTermDepositSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, CE_BANK_ACCOUNT_GL_ACCOUNT::CE_BANK_ACCOUNT_USE.BuName, CE_BANK_ACCOUNT_GL_ACCOUNT::CashClearingSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::FactorSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::GainSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::LossSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::Name, CE_BANK_ACCOUNT_GL_ACCOUNT::OnAccountSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::ReceiptClearingSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::RemittanceSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::UnappliedSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::UnidentifiedSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::XtrAssetSegments, CE_BANK_ACCOUNT_INFORMATION::AccountClassification, CE_BANK_ACCOUNT_INFORMATION::AccountHolderName, CE_BANK_ACCOUNT_INFORMATION::AccountHolderNameAlt, CE_BANK_ACCOUNT_INFORMATION::AccountSuffix, CE_BANK_ACCOUNT_INFORMATION::AgencyLocationCode, CE_BANK_ACCOUNT_INFORMATION::ApUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::ArUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::AssetSegments, CE_BANK_ACCOUNT_INFORMATION::Attribute1, CE_BANK_ACCOUNT_INFORMATION::Attribute10, CE_BANK_ACCOUNT_INFORMATION::Attribute11, CE_BANK_ACCOUNT_INFORMATION::Attribute12, CE_BANK_ACCOUNT_INFORMATION::Attribute13, CE_BANK_ACCOUNT_INFORMATION::Attribute14, CE_BANK_ACCOUNT_INFORMATION::Attribute15, CE_BANK_ACCOUNT_INFORMATION::Attribute2, CE_BANK_ACCOUNT_INFORMATION::Attribute3, CE_BANK_ACCOUNT_INFORMATION::Attribute4, CE_BANK_ACCOUNT_INFORMATION::Attribute5, CE_BANK_ACCOUNT_INFORMATION::Attribute6, CE_BANK_ACCOUNT_INFORMATION::Attribute7, CE_BANK_ACCOUNT_INFORMATION::Attribute8, CE_BANK_ACCOUNT_INFORMATION::Attribute9, CE_BANK_ACCOUNT_INFORMATION::AttributeCategory, CE_BANK_ACCOUNT_INFORMATION::AttributeDate1, CE_BANK_ACCOUNT_INFORMATION::AttributeDate2, CE_BANK_ACCOUNT_INFORMATION::AttributeDate3, CE_BANK_ACCOUNT_INFORMATION::AttributeDate4, CE_BANK_ACCOUNT_INFORMATION::AttributeDate5, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber1, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber2, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber3, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber4, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber5, CE_BANK_ACCOUNT_INFORMATION::BankAccountName, CE_BANK_ACCOUNT_INFORMATION::BankAccountNameAlt, CE_BANK_ACCOUNT_INFORMATION::BankAccountNum, CE_BANK_ACCOUNT_INFORMATION::BankAccountNumElectronic, CE_BANK_ACCOUNT_INFORMATION::BankAccountType, CE_BANK_ACCOUNT_INFORMATION::BankBranchName, CE_BANK_ACCOUNT_INFORMATION::BankBranchNameT, CE_BANK_ACCOUNT_INFORMATION::BankChargesSegments, CE_BANK_ACCOUNT_INFORMATION::BankExchangeRateType, CE_BANK_ACCOUNT_INFORMATION::BankHomeCountry, CE_BANK_ACCOUNT_INFORMATION::BankName, CE_BANK_ACCOUNT_INFORMATION::BranchNumber, CE_BANK_ACCOUNT_INFORMATION::CashCcidFixedSegments, CE_BANK_ACCOUNT_INFORMATION::CashClearingSegments, CE_BANK_ACCOUNT_INFORMATION::CashpoolMinPaymentAmt, CE_BANK_ACCOUNT_INFORMATION::CashpoolMinReceiptAmt, CE_BANK_ACCOUNT_INFORMATION::CheckDigits, CE_BANK_ACCOUNT_INFORMATION::CountryCodeT, CE_BANK_ACCOUNT_INFORMATION::CurrencyCode, CE_BANK_ACCOUNT_INFORMATION::DataSecurityFlag, CE_BANK_ACCOUNT_INFORMATION::Description, CE_BANK_ACCOUNT_INFORMATION::EftUserNum, CE_BANK_ACCOUNT_INFORMATION::EndDate, CE_BANK_ACCOUNT_INFORMATION::FxChargeSegments, CE_BANK_ACCOUNT_INFORMATION::GlCurExcRateType, CE_BANK_ACCOUNT_INFORMATION::GlReconStartDate, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute1, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute10, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute11, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute12, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute13, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute14, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute15, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute16, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute17, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute18, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute19, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute2, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute20, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute3, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute4, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute5, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute6, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute7, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute8, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute9, CE_BANK_ACCOUNT_INFORMATION::GlobalAttributeCategory, CE_BANK_ACCOUNT_INFORMATION::IbanNumber, CE_BANK_ACCOUNT_INFORMATION::LedgerName, CE_BANK_ACCOUNT_INFORMATION::LegalEntityNameT, CE_BANK_ACCOUNT_INFORMATION::MaxCheckAmount, CE_BANK_ACCOUNT_INFORMATION::MaxOutlay, CE_BANK_ACCOUNT_INFORMATION::MinCheckAmount, CE_BANK_ACCOUNT_INFORMATION::MultiCashReconEnabledFlag, CE_BANK_ACCOUNT_INFORMATION::MultiCurrencyAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::Name, CE_BANK_ACCOUNT_INFORMATION::Name1, CE_BANK_ACCOUNT_INFORMATION::NettingAcctFlag, CE_BANK_ACCOUNT_INFORMATION::ParsingRuleSetName, CE_BANK_ACCOUNT_INFORMATION::PayUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::PoolBankChargeBearerCode, CE_BANK_ACCOUNT_INFORMATION::PoolPaymentReasonComments, CE_BANK_ACCOUNT_INFORMATION::PooledFlag, CE_BANK_ACCOUNT_INFORMATION::ReconDiffSegments, CE_BANK_ACCOUNT_INFORMATION::ReconStartDate, CE_BANK_ACCOUNT_INFORMATION::RevProcessCode, CE_BANK_ACCOUNT_INFORMATION::RulesetName, CE_BANK_ACCOUNT_INFORMATION::SecondaryAccountReference, CE_BANK_ACCOUNT_INFORMATION::ShortAccountName, CE_BANK_ACCOUNT_INFORMATION::StartDate, CE_BANK_ACCOUNT_INFORMATION::TargetBalance, CE_BANK_ACCOUNT_INFORMATION::ToleranceRuleName, CE_BANK_ACCOUNT_INFORMATION::ValidateCountrySpecific, CE_BANK_ACCOUNT_INFORMATION::VoidRejectedPaymentsFlag, CE_BANK_ACCOUNT_INFORMATION::XtrBankAccountReference, CE_BANK_ACCOUNT_INFORMATION::XtrUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::ZeroAmountAllowed, CE_BANK_ACCOUNT_TRX_CREAT_RULE::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, CE_BANK_ACCOUNT_TRX_CREAT_RULE::RuleName, CE_BANK_ACCOUNT_TRX_CREAT_RULE::SequenceNumber, CE_BANK_ACCOUNT_USE::ApUseEnableFlag, CE_BANK_ACCOUNT_USE::ArUseEnableFlag, CE_BANK_ACCOUNT_USE::Attribute1, CE_BANK_ACCOUNT_USE::Attribute10, CE_BANK_ACCOUNT_USE::Attribute11, CE_BANK_ACCOUNT_USE::Attribute12, CE_BANK_ACCOUNT_USE::Attribute13, CE_BANK_ACCOUNT_USE::Attribute14, CE_BANK_ACCOUNT_USE::Attribute15, CE_BANK_ACCOUNT_USE::Attribute2, CE_BANK_ACCOUNT_USE::Attribute3, CE_BANK_ACCOUNT_USE::Attribute4, CE_BANK_ACCOUNT_USE::Attribute5, CE_BANK_ACCOUNT_USE::Attribute6, CE_BANK_ACCOUNT_USE::Attribute7, CE_BANK_ACCOUNT_USE::Attribute8, CE_BANK_ACCOUNT_USE::Attribute9, CE_BANK_ACCOUNT_USE::AttributeCategory, CE_BANK_ACCOUNT_USE::AuthorizedFlag, CE_BANK_ACCOUNT_USE::BuName, CE_BANK_ACCOUNT_USE::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, CE_BANK_ACCOUNT_USE::DefaultAccountFlag, CE_BANK_ACCOUNT_USE::EdiscReceivablesTrxId, CE_BANK_ACCOUNT_USE::EndDate, CE_BANK_ACCOUNT_USE::EnterpriseId, CE_BANK_ACCOUNT_USE::LegalEntityName, CE_BANK_ACCOUNT_USE::PayUseEnableFlag, CE_BANK_ACCOUNT_USE::PooledFlag, CE_BANK_ACCOUNT_USE::PrimaryFlag, CE_BANK_ACCOUNT_USE::XtrBankAccountReference, CE_BANK_ACCOUNT_USE::XtrDefaultSettlementFlag, CE_BANK_ACCOUNT_USE::XtrUseEnableFlag, ORA_CE_BANK_ACCOUNT_CHKBOOK::CE_BANK_ACCOUNT_CHECKBOOK.PaymentDocumentName, ORA_CE_BANK_ACCOUNT_CHKBOOK::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, ORA_CE_BANK_ACCOUNT_CHKBOOK::CheckbookName, ORA_CE_BANK_ACCOUNT_CHKBOOK::DateReceived, ORA_CE_BANK_ACCOUNT_CHKBOOK::EndNumber, ORA_CE_BANK_ACCOUNT_CHKBOOK::Prefix, ORA_CE_BANK_ACCOUNT_CHKBOOK::StartNumber, ORA_CE_BANK_ACCOUNT_GRANT::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, ORA_CE_BANK_ACCOUNT_GRANT::EndDate, ORA_CE_BANK_ACCOUNT_GRANT::GranteeType, ORA_CE_BANK_ACCOUNT_GRANT::StartDate, ORA_CE_BANK_ACCOUNT_GRANT::UserRoleName, ORA_CE_BANK_ACCOUNT_PAY_DOC_CAT::CE_BANK_ACCOUNT_INFORMATION.BankAccountName, ORA_CE_BANK_ACCOUNT_PAY_DOC_CAT::CE_BANK_ACCOUNT_USE.BuName, ORA_CE_BANK_ACCOUNT_PAY_DOC_CAT::PaymentDocCategory, ORA_CE_BANK_ACCOUNT_PAY_DOC_CAT::PaymentMethodCode -->
<!-- fscr-update-fields: CE_BANK_ACCOUNT_CHECKBOOK::AttachedRemittanceStubFlag, CE_BANK_ACCOUNT_CHECKBOOK::Attribute1, CE_BANK_ACCOUNT_CHECKBOOK::Attribute10, CE_BANK_ACCOUNT_CHECKBOOK::Attribute11, CE_BANK_ACCOUNT_CHECKBOOK::Attribute12, CE_BANK_ACCOUNT_CHECKBOOK::Attribute13, CE_BANK_ACCOUNT_CHECKBOOK::Attribute14, CE_BANK_ACCOUNT_CHECKBOOK::Attribute15, CE_BANK_ACCOUNT_CHECKBOOK::Attribute2, CE_BANK_ACCOUNT_CHECKBOOK::Attribute3, CE_BANK_ACCOUNT_CHECKBOOK::Attribute4, CE_BANK_ACCOUNT_CHECKBOOK::Attribute5, CE_BANK_ACCOUNT_CHECKBOOK::Attribute6, CE_BANK_ACCOUNT_CHECKBOOK::Attribute7, CE_BANK_ACCOUNT_CHECKBOOK::Attribute8, CE_BANK_ACCOUNT_CHECKBOOK::Attribute9, CE_BANK_ACCOUNT_CHECKBOOK::AttributeCategory, CE_BANK_ACCOUNT_CHECKBOOK::FirstAvailableDocumentNum, CE_BANK_ACCOUNT_CHECKBOOK::FormatCode, CE_BANK_ACCOUNT_CHECKBOOK::LastAvailableDocumentNumber, CE_BANK_ACCOUNT_CHECKBOOK::ManualPaymentsOnlyFlag, CE_BANK_ACCOUNT_CHECKBOOK::NumberOfLinesPerRemitStub, CE_BANK_ACCOUNT_CHECKBOOK::NumberOfSetupDocuments, CE_BANK_ACCOUNT_CHECKBOOK::PaperStockType, CE_BANK_ACCOUNT_CHECKBOOK::PaymentDocCategory, CE_BANK_ACCOUNT_CHECKBOOK::Status, CE_BANK_ACCOUNT_GL_ACCOUNT::ArShortTermDepositSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::AssetSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankChargesSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankInterestExpenseSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BankInterestIncomeSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrFactorSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrRemittanceSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::BrShortTermDepositSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::CashClearingSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::FactorSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::GainSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::LossSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::OnAccountSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::ReceiptClearingSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::RemittanceSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::UnappliedSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::UnidentifiedSegments, CE_BANK_ACCOUNT_GL_ACCOUNT::XtrAssetSegments, CE_BANK_ACCOUNT_INFORMATION::AccountHolderName, CE_BANK_ACCOUNT_INFORMATION::AccountHolderNameAlt, CE_BANK_ACCOUNT_INFORMATION::AccountSuffix, CE_BANK_ACCOUNT_INFORMATION::AgencyLocationCode, CE_BANK_ACCOUNT_INFORMATION::ApUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::ArUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::AssetSegments, CE_BANK_ACCOUNT_INFORMATION::Attribute1, CE_BANK_ACCOUNT_INFORMATION::Attribute10, CE_BANK_ACCOUNT_INFORMATION::Attribute11, CE_BANK_ACCOUNT_INFORMATION::Attribute12, CE_BANK_ACCOUNT_INFORMATION::Attribute13, CE_BANK_ACCOUNT_INFORMATION::Attribute14, CE_BANK_ACCOUNT_INFORMATION::Attribute15, CE_BANK_ACCOUNT_INFORMATION::Attribute2, CE_BANK_ACCOUNT_INFORMATION::Attribute3, CE_BANK_ACCOUNT_INFORMATION::Attribute4, CE_BANK_ACCOUNT_INFORMATION::Attribute5, CE_BANK_ACCOUNT_INFORMATION::Attribute6, CE_BANK_ACCOUNT_INFORMATION::Attribute7, CE_BANK_ACCOUNT_INFORMATION::Attribute8, CE_BANK_ACCOUNT_INFORMATION::Attribute9, CE_BANK_ACCOUNT_INFORMATION::AttributeCategory, CE_BANK_ACCOUNT_INFORMATION::AttributeDate1, CE_BANK_ACCOUNT_INFORMATION::AttributeDate2, CE_BANK_ACCOUNT_INFORMATION::AttributeDate3, CE_BANK_ACCOUNT_INFORMATION::AttributeDate4, CE_BANK_ACCOUNT_INFORMATION::AttributeDate5, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber1, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber2, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber3, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber4, CE_BANK_ACCOUNT_INFORMATION::AttributeNumber5, CE_BANK_ACCOUNT_INFORMATION::BankAccountNameAlt, CE_BANK_ACCOUNT_INFORMATION::BankAccountNum, CE_BANK_ACCOUNT_INFORMATION::BankAccountNumElectronic, CE_BANK_ACCOUNT_INFORMATION::BankAccountType, CE_BANK_ACCOUNT_INFORMATION::BankChargesSegments, CE_BANK_ACCOUNT_INFORMATION::BankExchangeRateType, CE_BANK_ACCOUNT_INFORMATION::CashCcidFixedSegments, CE_BANK_ACCOUNT_INFORMATION::CashClearingSegments, CE_BANK_ACCOUNT_INFORMATION::CashpoolMinPaymentAmt, CE_BANK_ACCOUNT_INFORMATION::CashpoolMinReceiptAmt, CE_BANK_ACCOUNT_INFORMATION::CheckDigits, CE_BANK_ACCOUNT_INFORMATION::DataSecurityFlag, CE_BANK_ACCOUNT_INFORMATION::Description, CE_BANK_ACCOUNT_INFORMATION::EftUserNum, CE_BANK_ACCOUNT_INFORMATION::EndDate, CE_BANK_ACCOUNT_INFORMATION::FxChargeSegments, CE_BANK_ACCOUNT_INFORMATION::GlCurExcRateType, CE_BANK_ACCOUNT_INFORMATION::GlReconStartDate, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute1, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute10, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute11, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute12, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute13, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute14, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute15, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute16, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute17, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute18, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute19, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute2, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute20, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute3, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute4, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute5, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute6, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute7, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute8, CE_BANK_ACCOUNT_INFORMATION::GlobalAttribute9, CE_BANK_ACCOUNT_INFORMATION::GlobalAttributeCategory, CE_BANK_ACCOUNT_INFORMATION::IbanNumber, CE_BANK_ACCOUNT_INFORMATION::MaxCheckAmount, CE_BANK_ACCOUNT_INFORMATION::MaxOutlay, CE_BANK_ACCOUNT_INFORMATION::MinCheckAmount, CE_BANK_ACCOUNT_INFORMATION::MultiCashReconEnabledFlag, CE_BANK_ACCOUNT_INFORMATION::MultiCurrencyAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::Name1, CE_BANK_ACCOUNT_INFORMATION::NettingAcctFlag, CE_BANK_ACCOUNT_INFORMATION::ParsingRuleSetName, CE_BANK_ACCOUNT_INFORMATION::PayUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::PoolBankChargeBearerCode, CE_BANK_ACCOUNT_INFORMATION::PoolPaymentReasonComments, CE_BANK_ACCOUNT_INFORMATION::PooledFlag, CE_BANK_ACCOUNT_INFORMATION::ReconDiffSegments, CE_BANK_ACCOUNT_INFORMATION::ReconStartDate, CE_BANK_ACCOUNT_INFORMATION::RevProcessCode, CE_BANK_ACCOUNT_INFORMATION::RulesetName, CE_BANK_ACCOUNT_INFORMATION::SecondaryAccountReference, CE_BANK_ACCOUNT_INFORMATION::ShortAccountName, CE_BANK_ACCOUNT_INFORMATION::StartDate, CE_BANK_ACCOUNT_INFORMATION::TargetBalance, CE_BANK_ACCOUNT_INFORMATION::ToleranceRuleName, CE_BANK_ACCOUNT_INFORMATION::VoidRejectedPaymentsFlag, CE_BANK_ACCOUNT_INFORMATION::XtrBankAccountReference, CE_BANK_ACCOUNT_INFORMATION::XtrUseAllowedFlag, CE_BANK_ACCOUNT_INFORMATION::ZeroAmountAllowed, CE_BANK_ACCOUNT_TRX_CREAT_RULE::SequenceNumber, CE_BANK_ACCOUNT_USE::ApUseEnableFlag, CE_BANK_ACCOUNT_USE::ArUseEnableFlag, CE_BANK_ACCOUNT_USE::Attribute1, CE_BANK_ACCOUNT_USE::Attribute10, CE_BANK_ACCOUNT_USE::Attribute11, CE_BANK_ACCOUNT_USE::Attribute12, CE_BANK_ACCOUNT_USE::Attribute13, CE_BANK_ACCOUNT_USE::Attribute14, CE_BANK_ACCOUNT_USE::Attribute15, CE_BANK_ACCOUNT_USE::Attribute2, CE_BANK_ACCOUNT_USE::Attribute3, CE_BANK_ACCOUNT_USE::Attribute4, CE_BANK_ACCOUNT_USE::Attribute5, CE_BANK_ACCOUNT_USE::Attribute6, CE_BANK_ACCOUNT_USE::Attribute7, CE_BANK_ACCOUNT_USE::Attribute8, CE_BANK_ACCOUNT_USE::Attribute9, CE_BANK_ACCOUNT_USE::AttributeCategory, CE_BANK_ACCOUNT_USE::EdiscReceivablesTrxId, CE_BANK_ACCOUNT_USE::EndDate, CE_BANK_ACCOUNT_USE::PayUseEnableFlag, CE_BANK_ACCOUNT_USE::PooledFlag, CE_BANK_ACCOUNT_USE::PrimaryFlag, CE_BANK_ACCOUNT_USE::XtrBankAccountReference, CE_BANK_ACCOUNT_USE::XtrDefaultSettlementFlag, CE_BANK_ACCOUNT_USE::XtrUseEnableFlag, ORA_CE_BANK_ACCOUNT_CHKBOOK::CheckbookName, ORA_CE_BANK_ACCOUNT_CHKBOOK::DateReceived, ORA_CE_BANK_ACCOUNT_CHKBOOK::Prefix, ORA_CE_BANK_ACCOUNT_GRANT::EndDate, ORA_CE_BANK_ACCOUNT_GRANT::StartDate -->
