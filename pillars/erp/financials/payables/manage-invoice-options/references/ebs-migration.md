# EBS Payables Options migration

Before processing this migration, read and apply the
[Common EBS Migration Rules](../../SKILL.md#common-ebs-migration-rules).

## Source XML structure

Read records within the nested XML tags `PayablesOptionAM` →
`SystemParametersVO` → `SystemParametersVO`. The outer `SystemParametersVO` tag
is a collection; each inner `SystemParametersVO` tag represents one record.

## XML tag-to-CSV mapping

`scripts/ebs_options_mapping.json` assigns each registered XML tag
exactly one disposition. Unknown fields block the handoff. New extracts may
omit optional fields; absence does not invent a value or authorize a clear.
For updates, blank XML values are omitted and existing target values preserved.
Creates still require the existing target adapter's required fields and explicit
default handling.

### Shared Invoice/Payment Options — `AP_SYSTEM_PARAMETER.csv`

| EBS XML tag | Fusion CSV field | Treatment |
| --- | --- | --- |
| `OrgName` | `BuName` | Use the resolved target business unit. |
| `SetOfBooksName` | `SOBName` | Use the resolved target primary ledger. |
| `AccountingMethodOption` | `AccountingMethodOption` | Same-name mapping; existing target validation applies. |
| `AddDaysSettlementDate` | `AddDaysSettlementDate` | Same-name mapping; existing target validation applies. |
| `AllowAwtFlag` | `AllowAwtFlag` | Same-name mapping; existing target validation applies. |
| `AllowAwtOverride` | `AllowAwtOverride` | Same-name mapping; existing target validation applies. |
| `AllowFinalMatchFlag` | `AllowFinalMatchFlag` | Same-name mapping; existing target validation applies. |
| `AllowFlexOverrideFlag` | `AllowFlexOverrideFlag` | Same-name mapping; existing target validation applies. |
| `AllowForceApprovalFlag` | `AllowForceApprovalFlag` | Same-name mapping; existing target validation applies. |
| `AllowPaidInvoiceAdjust` | `AllowPaidInvoiceAdjust` | Same-name mapping; existing target validation applies. |
| `AllowSupplierBankOverride` | `AllowSupplierBankOverride` | Same-name mapping; existing target validation applies. |
| `AlwaysTakeDiscFlag` | `AlwaysTakeDiscFlag` | Same-name mapping; existing target validation applies. |
| `ApprovalTiming` | `ApprovalTiming` | Same-name mapping; existing target validation applies. |
| `ApprovalWorkflowFlag` | `ApprovalWorkflowFlag` | Same-name mapping; existing target validation applies. |
| `AutoCalculateInterestFlag` | `AutoCalculateInterestFlag` | Same-name mapping; existing target validation applies. |
| `AutoCreateFreightFlag` | `AutoCreateFreightFlag` | Same-name mapping; existing target validation applies. |
| `AwtIncludeDiscountAmt` | `AwtIncludeDiscountAmt` | Same-name mapping; existing target validation applies. |
| `AwtIncludeTaxAmt` | `AwtIncludeTaxAmt` | Same-name mapping; existing target validation applies. |
| `BankChargeBearer` | `BankChargeBearer` | Same-name mapping; existing target validation applies. |
| `BaseCurrencyCode` | `BaseCurrencyCode` | Use the resolved target ledger currency; do not reassign it from EBS. |
| `BuildPrepaymentAccountsFlag` | `BuildPrepaymentAccountsFlag` | Same-name mapping; existing target validation applies. |
| `CombinedFilingFlag` | `CombinedFilingFlag` | Same-name mapping; existing target validation applies. |
| `CreateAwtDistsType` | `CreateAwtDistsType` | Same-name mapping; existing target validation applies. |
| `CreateAwtInvoicesType` | `CreateAwtInvoicesType` | Same-name mapping; existing target validation applies. |
| `DaysBetweenCheckCycles` | `DaysBetweenCheckCycles` | Same-name mapping; existing target validation applies. |
| `DefaultAwtGroupName` | `AwtName` | Resolve the supplied reference name under the existing target lookup rules. |
| `DiscIsInvLessTaxFlag` | `DiscIsInvLessTaxFlag` | Same-name mapping; existing target validation applies. |
| `DiscountDistributionMethod` | `DiscountDistributionMethod` | Same-name mapping; existing target validation applies. |
| `EftUserNumber` | `EftUserNumber` | Same-name mapping; existing target validation applies. |
| `EmployeePayGroupLookupCode` | `EmployeePayGroupLookupCode` | Same-name mapping; existing target validation applies. |
| `EmployeePaymentPriority` | `EmployeePaymentPriority` | Same-name mapping; existing target validation applies. |
| `EmployeeTermsName` | `EmployeeTermName` | Resolve the supplied reference name under the existing target lookup rules. |
| `Enable1099OnAwtFlag` | `Enable1099OnAwtFlag` | Same-name mapping; existing target validation applies. |
| `FederalIdentificationNum` | `FederalIdentificationNum` | Same-name mapping; existing target validation applies. |
| `FutureDatedPmtLiabRelief` | `FutureDatedPmtLiabRelief` | Same-name mapping; existing target validation applies. |
| `GainLossCalcLevel` | `GainLossCalcLevel` | Same-name mapping; existing target validation applies. |
| `GlDateFromReceiptFlag` | `GlDateFromReceiptFlag` | Same-name mapping; existing target validation applies. |
| `GlTransferAllowOverride` | `GlTransferAllowOverride` | Same-name mapping; existing target validation applies. |
| `GlTransferMode` | `GlTransferMode` | Same-name mapping; existing target validation applies. |
| `GlTransferSubmitJournalImp` | `GlTransferSubmitJournalImp` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute1` | `GlobalAttribute1` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute10` | `GlobalAttribute10` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute11` | `GlobalAttribute11` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute12` | `GlobalAttribute12` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute13` | `GlobalAttribute13` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute14` | `GlobalAttribute14` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute15` | `GlobalAttribute15` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute16` | `GlobalAttribute16` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute17` | `GlobalAttribute17` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute18` | `GlobalAttribute18` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute19` | `GlobalAttribute19` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute2` | `GlobalAttribute2` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute20` | `GlobalAttribute20` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute3` | `GlobalAttribute3` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute4` | `GlobalAttribute4` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute5` | `GlobalAttribute5` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute6` | `GlobalAttribute6` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute7` | `GlobalAttribute7` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute8` | `GlobalAttribute8` | Same-name mapping; existing target validation applies. |
| `GlobalAttribute9` | `GlobalAttribute9` | Same-name mapping; existing target validation applies. |
| `GlobalAttributeCategory` | `GlobalAttributeCategory` | Same-name mapping; existing target validation applies. |
| `IncludeReportingSob` | `IncludeReportingSob` | Same-name mapping; existing target validation applies. |
| `IncomeTaxRegion` | `IncomeTaxRegion` | Same-name mapping; existing target validation applies. |
| `IncomeTaxRegionFlag` | `IncomeTaxRegionFlag` | Same-name mapping; existing target validation applies. |
| `InterestCodeCombinationConcat` | `InterestSegments` | Use reviewed interest-expense segment mapping and ledger-bound validation. |
| `InterestToleranceAmount` | `InterestToleranceAmount` | Same-name mapping; existing target validation applies. |
| `InvDocCategoryOverride` | `InvDocCategoryOverride` | Same-name mapping; existing target validation applies. |
| `InvoiceCurrencyCode` | `InvoiceCurrencyCode` | Same-name mapping; existing target validation applies. |
| `MaxOutlay` | `MaxOutlay` | Same-name mapping; existing target validation applies. |
| `MrcBaseCurrencyCode` | `MrcBaseCurrencyCode` | Same-name mapping; existing target validation applies. |
| `OnlinePrintFlag` | `OnlinePrintFlag` | Same-name mapping; existing target validation applies. |
| `PayDateBasisLookupCode` | `PayDateBasisLookupCode` | Same-name mapping; existing target validation applies. |
| `PayDocCategoryOverride` | `PayDocCategoryOverride` | Same-name mapping; existing target validation applies. |
| `PaymentCurrencyCode` | `PaymentCurrencyCode` | Same-name mapping; existing target validation applies. |
| `PostDatedPaymentsFlag` | `PostDatedPaymentsFlag` | Same-name mapping; existing target validation applies. |
| `PrepaymentTermsName` | `PrepaymentTermName` | Resolve the supplied reference name under the existing target lookup rules. |
| `ProrateIntInvAcrossDists` | `ProrateIntInvAcrossDists` | Apply the agreed carry-forward exception and current interest-option validation. |
| `RecalcPayScheduleFlag` | `RecalcPayScheduleFlag` | Same-name mapping; existing target validation applies. |
| `ReceiptAcceptanceDays` | `ReceiptAcceptanceDays` | Same-name mapping; existing target validation applies. |
| `RequireTaxEntryFlag` | `RequireTaxEntryFlag` | Same-name mapping; existing target validation applies. |
| `SecondaryAccountingMethod` | `SecondaryAccountingMethod` | Same-name mapping; existing target validation applies. |
| `ServiceToleranceName` | `ServicesToleranceName` | Resolve the supplied reference name under the existing target lookup rules. |
| `TermsDateBasis` | `TermsDateBasis` | Same-name mapping; existing target validation applies. |
| `TermsName` | `TermName` | Resolve the supplied reference name under the existing target lookup rules. |
| `ToleranceName` | `ToleranceName` | Same-name mapping; existing target validation applies. |
| `TransferDescFlexFlag` | `TransferDescFlexFlag` | Same-name mapping; existing target validation applies. |
| `UpdatePaySiteFlag` | `UpdatePaySiteFlag` | Same-name mapping; existing target validation applies. |
| `UseBankChargeFlag` | `UseBankChargeFlag` | Same-name mapping; existing target validation applies. |
| `UssglTransactionCode` | `UssglTransactionCode` | Same-name mapping; existing target validation applies. |
| `UssglTrxCodeContext` | `UssglTrxCodeContext` | Same-name mapping; existing target validation applies. |
| `ValidateBeforeApprovalFlag` | `ValidateBeforeApprovalFlag` | Same-name mapping; existing target validation applies. |
| `VendorAutoIntDefault` | `VendorAutoIntDefault` | Same-name mapping; existing target validation applies. |
| `VendorPayGroupLookupCode` | `VendorPayGroupLookupCode` | Same-name mapping; existing target validation applies. |
| `XmlPaymentsAutoConfirmFlag` | `XmlPaymentsAutoConfirmFlag` | Same-name mapping; existing target validation applies. |
| `WhenToAccountPmt` | `WhenToAccountPmt` | Review all three settings together; use the recorded user timing decision, not a separate direct conversion. |
| `ReconAccountingFlag` | `WhenToAccountPmt` | Review all three settings together; use the recorded user timing decision, not a separate direct conversion. |
| `WhenToAccountGainLoss` | `WhenToAccountPmt` | Review all three settings together; use the recorded user timing decision, not a separate direct conversion. |

## Excluded fields

| Source field / XML tag | Reason | Treatment or decision required |
| --- | --- | --- |
| `AllowDistMatchFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `AllowFuturePayFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `AmountIncludesTaxFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `AmountIncludesTaxOverride` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `ApprovalsOption` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `AutoTaxCalcFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `AutoTaxCalcOverride` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `AutomaticOffsetsChangeFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `BankAccountName` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `BatchControlFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `CalcUserXrate` | Legacy exchange-rate control. | Exclude, including populated values; no replacement or additional setup. |
| `CeBankAcctUseName` | Agreed bank-account source-field exclusion. | Exclude under the agreed policy; preserve original XML. |
| `CheckOverflowLookupCode` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `ConfirmDateAsInvNumFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `CostOfMoney` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `CreateEmployeeVendorFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `EnforceTaxFromAccount` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `ExpenseReportType` | Agreed Expenses-template source-field exclusion. | Exclude under the agreed policy; preserve original XML. |
| `FutureDatedPmtAcctSource` | EBS Bills Payable account-source selector. | Exclude, including populated values; do not map selector text to an account value. |
| `GlTransferProcessDays` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `InterestAcctsPayCcidConcat` | EBS Interest Liability Account. | Exclude, including populated values; do not substitute the Interest Expense Account mapping. |
| `LiabilityPostOption` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `MatchOnTaxFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `MrcSecondarySetOfBooksId` | Agreed secondary-ledger source-field exclusion. | Exclude under the agreed policy; preserve original XML. |
| `MultiCurrencyFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `ReplaceCheckFlag` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `RoundingErrorCcidConcat` | Agreed ledger-rounding source-field exclusion. | Exclude under the agreed policy; preserve original XML. |
| `RoundingErrorPostOption` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `SecondarySetOfBooksName` | Agreed secondary-ledger source-field exclusion. | Exclude under the agreed policy; preserve original XML. |
| `SortByAlternateField` | Legacy control not migrated by this workflow. | Do not load through this migration; preserve original XML. |
| `StopPrepayAcrossBalFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `SummaryJournalsDefault` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TakeVatBeforeDiscountFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromAccountFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromInvHeaderFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromPoFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromSystemFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromTemplateFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromVendorFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxFromVendorSiteFlag` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierAccount` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierInvoice` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierPoShipment` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierSystem` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierTemplate` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierVendor` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `TaxHierVendorSite` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |
| `UseMultipleSupplierBanks` | Excluded by the documented unused-field policy. | Do not load through this migration; preserve original XML. |

### Settings handled by other tasks

| Source field / XML tag | Reason | Treatment or decision required |
| --- | --- | --- |
| `ApplyAdvancesDefault` | Supported in a separate setup task, not this Invoice/Payment Options package. | Expenses cash-advance application policy — `Methods of Applying Advances`. Retain the existing handoff and approval rules. |
| `AutomaticOffsetsFlag` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `LiabilityPostLookupCode`. Retain the existing handoff and approval rules. |
| `FreightCodeCombinationConcat` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `FreightSegments`. Retain the existing handoff and approval rules. |
| `GainCodeCombinationConcat` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `GainSegments`. Retain the existing handoff and approval rules. |
| `HoldUnmatchedInvoicesFlag` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `HoldUnmatchedInvoicesFlag`. Retain the existing handoff and approval rules. |
| `LiabilityPostLookupCode` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `LiabilityPostLookupCode`. Retain the existing handoff and approval rules. |
| `LocationCode` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `InternalLocationCode`. Retain the existing handoff and approval rules. |
| `LossCodeCombinationConcat` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `LossSegments`. Retain the existing handoff and approval rules. |
| `MakeRateMandatoryFlag` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `MakeRateMandatoryFlag`. Retain the existing handoff and approval rules. |
| `MatchOption` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `MatchOption`. Retain the existing handoff and approval rules. |
| `PrepayTaxDiffSegments` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `PrepayTaxDiffSegments`. Retain the existing handoff and approval rules. |
| `TaxTolAmtRange` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Configuration Owner Tax Options (Transaction Tax) — `Tolerance Range Amount`. Retain the existing handoff and approval rules. |
| `TaxTolerance` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Configuration Owner Tax Options (Transaction Tax) — `Tolerance Percentage`. Retain the existing handoff and approval rules. |
| `UserConversionType` | Supported in a separate setup task, not this Invoice/Payment Options package. | Manage Common Options for Payables and Procurement — `UserConversionRateType`. Retain the existing handoff and approval rules. |

`BusinessGroupName` is retained as source context; it is not loaded as a numeric EnterpriseId.
`ProrateIntInvAcrossDists` is the existing carry-forward exception, not an excluded tag.

### Exclusions and remaining setup

Ignore `CalcUserXrate` / `CALC_USER_XRATE` for this EBS migration, including
populated values. Record an agreed exclusion, preserve the XML, and do not
request a mapping or add a setup/validation blocker for this field. Do not claim
that universal native back-calculation is verified or map the flag to a
transaction amount. The Bills Payable source and interest-liability exclusions
under [Excluded tags](../SKILL.md#excluded-tags) also apply. Neither the liability account nor the source selector
may populate the interest-expense account field.

The mapping registry also identifies excluded bank/secondary-ledger,
Expenses-template, ledger-rounding, unused and legacy-control fields. `ProrateIntInvAcrossDists`
is the explicit unused-field carry-forward exception, still subject to current
interest-option validation. Keep exclusions separate from unresolved mappings.

Tell the user to review and complete freight, exchange gain/loss, prepayment tax
difference, invoice match option, default rate type, hold unmatched invoices,
automatic offsets, bill-to location and conversion-rate-entry requirement in
**Manage Common Options for Payables and Procurement**. This step does not
configure those settings. `MakeRateMandatoryFlag` and `LiabilityPostLookupCode`
are routed there with the other related source fields; use the source offset
flag and method together, never load entity-derived flags as direct inputs.

Hand off `TaxTolerance` and `TaxTolAmtRange` with their original zero/blank
distinction to **Manage Configuration Owner Tax Options**, for Tolerance
Percentage and Tolerance Range Amount. Resolve owner, Payables event class and
effective dates in that task's own supported workflow. Hand off
`ApplyAdvancesDefault` to Expenses cash-advance application policy. Report these
as remaining setup, never as completed by this step. Tax/Expenses handoffs do
not authorize execution. Overall setup remains partially complete while
applicable remaining setup has not been performed and verified.

## Data transformations

The context JSON accepts:

- `organizationMappings`: source OU name to target `BuName` and `SOBName`, with
  optional explicitly resolved target `BaseCurrencyCode` and `EnterpriseId`.
  Existing BU/primary-ledger resolution remains authoritative. Keep the source
  ledger/business group separately; never use a group label as EnterpriseId.
- `blankOrganizationDecisions`: record ID (`EBS-0001`, etc.) to a user-selected
  target context and nonblank `decisionId`. A blank/whitespace OrgName requires
  this user decision. Null, blank or whitespace BuName cannot proceed.
- `referenceMappings`: target field to source-name/target-name crosswalk for
  terms, withholding groups and tolerances. Unchanged names are passed to the
  existing reference validators automatically; do not ask about routine field
  renaming or introduce migration-specific reference approval. The helper does
  not manufacture successful lookup receipts or treat names as validated IDs.
- `accountMappings`: source interest-expense string to an ordered array of 1–30
  target segment strings. Preserve leading zeros and empty positions. The helper
  serializes exactly 30 LF-terminated slots. Existing ledger-bound account
  validation still applies. It does not guess a chart or delimiter.
- `paymentTimingDecisions`: record ID to `decisionId`, `targetBuName`,
  `targetLedgerName`, target `value` (`PAYMENT
  ONLY`, `CLEARING ONLY`, `BOTH`) and the exact three `sourceValues` fields:
  `WhenToAccountPmt`, `ReconAccountingFlag`, `WhenToAccountGainLoss`.

### Bills Payable account-source mapping

In EBS, this field selects where to obtain the Bills Payable account: Payment
Document or Supplier Site. Fusion does not use this EBS source selector.
Manage Common Options for Payables and Procurement stores the default Bills
Payable **account value**, not a choice of account source. Fusion uses that
default unless a different Bills Payable distribution is specified on the
supplier Site Assignments. The assigned Subledger Accounting rules generate
the final accounting. Do not infer a bank-first fallback sequence or a need
for custom SLA rules from this exclusion.

This is a source-field exclusion for the EBS migration; it does not change
the supported target account fields, ordinary account validation, shared-row
preservation, or Data Loader approval requirements for other requested changes.
In particular, never map the selector text to `FutureDatedPaymentSegments`:
that Common Options field represents an account value.

References: [EBS R12.2 Bills Payable](https://docs.oracle.com/cd/E26401_01/doc.122/e48760/T295436T369088.htm),
[Fusion 26D default distributions](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/default-distributions.html),
and [Fusion 26D accounting](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/how-invoices-and-payments-are-accounted.html).

### Interest account mapping

`InterestAcctsPayCcidConcat` / `INTEREST_ACCTS_PAY_CCID` represents interest **liability**. Never map it to
`InterestSegments` or `INTEREST_CODE_COMBINATION_ID`, which represent interest
**expense**. The separate `InterestCodeCombinationConcat` expense mapping and
its existing account-validation requirements remain unchanged. Do not introduce
additional setup or liability-derivation checks because of this excluded field,
or infer a universal supplier-site liability-account derivation from this exclusion.

## Data validation

Show every affected source row and error before asking for corrections. The
existing validator requires Minimum Interest Amount (`InterestToleranceAmount`)
to be **greater than zero**. Explain: "Fusion requires Minimum Interest Amount
to be greater than zero. The supplied value is invalid. Please provide a positive
value to continue." Never replace, remove or default zero/negative values.

## User decisions and unresolved records

When invoice approval is disabled but validation before approval is enabled,
explain the conflict in user language: "Invoice approval is turned off, but this
record requires validation before approval. The current target validator rejects
these settings together. Would you like to keep approval off and turn off
validation before approval, or turn approval on and keep validation before
approval enabled?" Show each affected source OU/record and both current values.
Ask for the user's decision; do not choose either correction automatically.
A single answer may cover multiple listed records only when the user explicitly
chooses that scope. Record the choice against the affected records and apply it
to the migration candidate while preserving the original XML. Revalidate the
candidate and resolve any further errors before proceeding. Until the user
answers, keep the affected records blocked; a validation error alone does not
complete the user-decision step.

Show all three EBS payment-accounting settings together. The discussed
combination table is provisional; no automatic raw-field translation is qualified
yet. Until source verification establishes one, obtain a recorded user target
timing decision. In particular, `CLEARING ONLY` with `ReconAccountingFlag=N`
requires a user decision; do not infer/default it. Changes to any source timing
setting invalidate the recorded decision. This limitation is an implementation
boundary, not a claim that the other combinations have no valid equivalents.

Duplicate records and multiple source OUs mapping to one target BU require a
user decision, even if values are identical. Never merge or choose first/last
silently. A blocked record prevents an all-source design handoff; an explicitly
agreed smaller source scope must be separately assessed and disclosed.

## Import and verification

Run `scripts/ebs_options_migration.py --source <xml> --context <json>
--baseline <fresh-invoice-options-export.zip> --dry-run` from this task. For a
durable assessment, use a new project artifact path with `--output` instead of
`--dry-run`. The helper never authenticates, performs lookups, uploads, or imports.
It inventories every source field, proposes supported target values, and emits
one Invoice Options operation per resolved BU for subsequent target validation.
Missing baseline evidence produces assessment only, never an inferred create.

The assessment is not an import-ready package. Feed an unblocked `handoffDesign`
through the current Invoice Options lookup/preflight and normalize/build/validate
workflow with fresh exact-task target exports, context-bound receipts and both
Invoice/Payment field contracts. The original request and mapping evidence stay
outside the blueprint. One combined Invoice/Payment row has one Invoice Options
package writer; never produce a second competing full-row Payment package.
Payment-only requests retain their existing task-specific route.

Preserve unrelated target rows/values. Use the existing Run Book and Data Loader
immutable preview and approval gates. Reconcile the successful import with a
fresh same-target export and bound observations; assessment success, a file
comparison or a successful job alone does not prove saved-state verification.
