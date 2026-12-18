# Invoice Distribution attributes

One accounting allocation of an invoice line; supplies account, cost-center and project conditions.

SRC object code: `InvoiceDistribution`. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Invoice Distribution`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

The seeded Project Funding Allocation ID label has two attribute codes. Resolve the selected workflow binding before using either.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Accounting Date | — | Accounting Date | `accountingDate` | Date when the invoice distribution is to be accounted. |
| Accounting Event ID | — | Accounting Event ID | `accountingEventId` | Accounting event identifier. Refers to the accounting event that accounted for the distribution |
| Account Segment | Distribution Account Segment | Account Segment | `accountSegment` | Account-segment value derived from the distribution account. Resolve its meaning within the selected chart of accounts. |
| Account Type | — | Account Type | `accountType` | Account Type for this object; resolve the target lookup code and meaning before comparing a policy value. |
| Adjustment Reason | — | Adjustment Reason | `adjustmentReason` | Reason for adjustment on the invoice distribution. |
| Already Reversed | — | Already Reversed | `alreadyReversed` | Already Reversed in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Amount | Distribution Amount; Invoice Distribution Amount | Amount | `amount` | Amount on invoice distribution. |
| Amount at Prepayment Payment Exchange Rate | — | Amount at Prepayment Payment Exchange Rate | `amountAtPrepayPayXrate` | Invoice distribution amount in functional currency at prepayment payment exchange rate. Populated for PREPAY type distributions on foreign currency invoices |
| Amount at Prepayment Invoice Exchange Rate | — | Amount at Prepayment Invoice Exchange Rate | `amountAtPrepayXrate` | Invoice distribution amount in functional currency at prepayment invoice exchange rate. Populated for PREPAY type distributions on foreign currency invoices |
| Variance Amount | — | Variance Amount | `amountVariance` | Amount variance in entered currency for invoice distributions matched to service shipment or receipt |
| Asset Book Type Code | — | Asset Book Type Code | `assetBookTypeCode` | Asset Book. Defaults from invoice line for newly created distributions or distributions that have changed ASSETS_TRACKING_FLAG from N to Y |
| Asset Book Type Name | — | Asset Book Type Name | `assetBookTypeName` | Asset Book Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Asset Category ID | — | Asset Category ID | `assetCategoryId` | Asset Category. Defaults from invoice line for newly created distributions or distributions that have changed ASSETS_TRACKING_FLAG from N to Y |
| Assets Addition Indicator | — | Assets Addition Indicator | `assetsAdditionFlag` | Flag that indicates if distribution has been transferred into Oracle Assets (U, Y, or N) |
| Assets Tracking Indicator | — | Assets Tracking Indicator | `assetsTrackingFlag` | Flag that indicates if distribution is tracked in Oracle Assets. Possible values are Y or N |
| Descriptive Flexfield Attribute1 | — | Descriptive Flexfield Attribute1 | `attribute1` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute10 | — | Descriptive Flexfield Attribute10 | `attribute10` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute11 | — | Descriptive Flexfield Attribute11 | `attribute11` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute12 | — | Descriptive Flexfield Attribute12 | `attribute12` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute13 | — | Descriptive Flexfield Attribute13 | `attribute13` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute14 | — | Descriptive Flexfield Attribute14 | `attribute14` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute15 | — | Descriptive Flexfield Attribute15 | `attribute15` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute2 | — | Descriptive Flexfield Attribute2 | `attribute2` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute3 | — | Descriptive Flexfield Attribute3 | `attribute3` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute4 | — | Descriptive Flexfield Attribute4 | `attribute4` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute5 | — | Descriptive Flexfield Attribute5 | `attribute5` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute6 | — | Descriptive Flexfield Attribute6 | `attribute6` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute7 | — | Descriptive Flexfield Attribute7 | `attribute7` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute8 | — | Descriptive Flexfield Attribute8 | `attribute8` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Descriptive Flexfield Attribute9 | — | Descriptive Flexfield Attribute9 | `attribute9` | Descriptive Flexfield: segment of the user descriptive flexfield. |
| Attribute Category | — | Attribute Category | `attributeCategory` | Descriptive Flexfield: structure definition of the user descriptive flexfield. |
| Award ID | — | Award ID | `awardId` | If Oracle Grants Accounting is installed, the award ID is used with data in project columns to track grant information |
| Award Owning Business Unit Name | — | Award Owning Business Unit Name | `awardOwningBUName` | Award Owning Business Unit Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Award Purpose Name | — | Award Purpose Name | `awardPurposeName` | Award Purpose Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Award Type Name | — | Award Type Name | `awardTypeName` | Award Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Withholding Tax Indicator | — | Withholding Tax Indicator | `awtFlag` | Flag to determine if distribution is subject to withholding tax (Y, N, null) |
| Withholding Tax Gross Amount | — | Withholding Tax Gross Amount | `awtGrossAmount` | Amount subject to withholding tax |
| Withholding Tax Group ID | — | Withholding Tax Group ID | `awtGroupId` | Withholding tax group identifier |
| Withholding Tax Invoice ID | — | Withholding Tax Invoice ID | `awtInvoiceId` | Refers to the withholding tax invoice created from this distribution |
| Withholding Tax Invoice Payment ID | — | Withholding Tax Invoice Payment ID | `awtInvoicePaymentId` | Refers to the parent invoice payment. This column is populated only for automatically created withholding tax distributions at payment time |
| Withholding Tax Origin Group ID | — | Withholding Tax Origin Group ID | `awtOriginGroupId` | Foreign key to AP_AWT_GROUPS; refers to the parent withholding tax group; this column is only populated for automatically created withholding tax distributions |
| Withholding Tax Related Distribution ID | — | Withholding Tax Related Distribution ID | `awtRelatedId` | Identifier linking related distributions. Used for linking related Invoice Distribution for this Withholding Distribution. Populated from INVOICE_DISTRIBUTION_ID of the related distribution. |
| Withholding Tax Rate ID | — | Withholding Tax Rate ID | `awtTaxRateId` | Withholding tax rate identifier |
| Balancing Segment | — | Balancing Segment | `balancingSegment` | Balancing segment of the distribution account, interpreted using the selected chart-of-accounts structure. |
| Base Amount | — | Base Amount | `baseAmount` | Amount of invoice in functional currency, only used for foreign currency invoices |
| Base Amount Includes Rounding | — | Base Amount Includes Rounding | `baseAmountIncludesRounding` | Base Amount Includes Rounding in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Base Amount Variance | — | Base Amount Variance | `baseAmountVariance` | Amount variance in functional currency for invoice distributions matched to service shipment or receipt |
| Base Quantity Variance | — | Base Quantity Variance | `baseQuantityVariance` | Variance on quantity of the invoice distribution. |
| Batch ID | — | Batch ID | `batchId` | Unique invoice group identifier used for invoice distribution. |
| Encumbrance Accounting Event ID | — | Encumbrance Accounting Event ID | `bcEventId` | Identifier of Accounting Event raised for Encumbrance accounting |
| Cancellation Indicator | — | Cancellation Indicator | `cancellationFlag` | A value of Y indicates that the distribution line has been created during the Invoice Cancel. |
| Cash Basis Final Application Rounding | — | Cash Basis Final Application Rounding | `cashBasisFinalAppRounding` | Rounding amount to relieve the prepaid expense completely when the accounting method used is cash basis. This is calculated during final application of a foreign currency prepayment, and is added to the PREPAY distribution on the invoice that the prepayment is applied to that has the same account as the prepayment distribution that has an outstanding balance to relieve |
| Credit Card Reversal Indicator | — | Credit Card Reversal Indicator | `ccReversalFlag` | Invoice ID when this line is an prepaid credit card transaction |
| Charge Applicable to Distribution ID | — | Charge Applicable to Distribution ID | `chargeApplicableToDistId` | Invoice distribution to which 100% of current charge is applied |
| Charge Applicable To Distribution Number | — | Charge Applicable To Distribution Number | `chargeApplicableToDistNum` | Charge Applicable To Distribution Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Charge Applicable to Line Number | — | Charge Applicable to Line Number | `chargeApplicableToLineNum` | Charge Applicable to Line Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Company Prepaid Invoice ID | — | Company Prepaid Invoice ID | `companyPrepaidInvoiceId` | Invoice ID when this line is an prepaid credit card transaction |
| Contract Name | — | Contract Name | `contractName` | Contract Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Contract Number | — | Contract Number | `contractNumber` | Contract Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Corrected | — | Unresolved; retrieve target metadata | Unresolved; retrieve target metadata | The source label is incomplete or ambiguous; resolve the intended correction field before interpreting a policy. |
| Corrected Quantity | — | Corrected Quantity | `correctedQuantity` | Quantity corrected via price, quantity, or invoice line correction. Column populated for correcting distribution |
| Cost Center Segment | Distribution Cost Center Segment | Cost Center Segment | `costCenterSegment` | Cost-center segment derived from the distribution account; segment position and value set are customer-specific. |
| Country of Supply | — | Country of Supply | `countryOfSupply` | Country where services or goods were originated. Used for Expense Reports |
| Created By | — | Created By | `createdBy` | Who column: indicates the user who created the row. |
| Creation Date | — | Creation Date | `creationDate` | Who column: indicates the date and time of the creation of the row. |
| Credit Card Transaction ID | — | Credit Card Transaction ID | `creditCardTrxId` | Credit card transaction identifier |
| Daily Amount | — | Daily Amount | `dailyAmount` | Daily expense amount. Used for Expense Reports |
| Description | — | Description | `description` | Statement that describes the distribution. |
| Destination Type Code | — | Destination Type Code | `destinationTypeCode` | Destination Type Code for this object; resolve the target lookup code and meaning before comparing a policy value. |
| Detailed Tax Distribution ID | — | Detailed Tax Distribution ID | `detailTaxDistId` | Cross reference to E-Business Tax repository. |
| Distribution Code Combination ID | — | Distribution Code Combination ID | `distCodeCombinationId` | Accounting Flexfield identifier for account associated with a distribution |
| Distribution Match Type | — | Distribution Match Type | `distMatchType` | Indicates whether an invoice matched a PO or a receipt of material. |
| Distribution Class | — | Distribution Class | `distributionClass` | Flag that indicates whether this distribution is permanent or built in candidate mode for display to the user. Validated against AP_LOOKUP_CODES with lookup type as DISTRIBUTION CLASS |
| Distribution Line Number | — | Distribution Line Number | `distributionLineNumber` | Invoice line number associated with the invoice distribution. |
| Encumbered | — | Encumbered | `encumbered` | Encumbered in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Encumbered Indicator | — | Encumbered Indicator | `encumberedFlag` | Flag indicating encumbrance status of distribution |
| Encumbered Tax Line Exists | — | Encumbered Tax Line Exists | `encumTaxLineExists` | Encumbered Tax Line Exists in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Expense End Date | — | Expense End Date | `endExpenseDate` | Date when incurred expense ended. Used for Expense Reports |
| Conversion Date | — | Conversion Date | `exchangeDate` | Date when a conversion rate is used to convert an amount into another currency for invoice distribution. |
| Conversion Rate | — | Conversion Rate | `exchangeRate` | Ratio at which the principal unit of one currency is converted into another currency for invoice distribution. |
| Conversion Rate Type | — | Conversion Rate Type | `exchangeRateType` | Source of currency conversion rate for invoice distribution. For example, user defined, spot, or corporate. |
| Expenditure Item Date | — | Expenditure Item Date | `expenditureItemDate` | Date for project expenditure item used to build Accounting Flexfield for project-related distribution |
| Expenditure Organization ID | — | Expenditure Organization ID | `expenditureOrganizationId` | Identifier for project organization used to build Accounting Flexfield for project-related distribution |
| Expenditure Organization Name | — | Expenditure Organization Name | `expenditureOrganizationName` | Expenditure Organization Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Expenditure Type | — | Expenditure Type | `expenditureType` | Project expenditure type used to build Accounting Flexfield for project-related distribution |
| Expenditure Type Name | — | Expenditure Type Name | `expenditureTypeName` | Expenditure Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Expense Group | — | Expense Group | `expenseGroup` | Expense group associated with the invoice distribution. |
| Extra Purchase Order Conversion Rate Variance | — | Extra Purchase Order Conversion Rate Variance | `extraPoErv` | ERV value for receipt matched distributions, based on the receipt and PO conversion rates. Used to simplify encumbrance code. |
| Final Application Rounding | — | Final Application Rounding | `finalApplicationRounding` | Rounding amount to relieve the prepaid expense completely. This is calculated during final application of a prepayment, and is added to the PREPAY distribution on the invoice that the prepayment is applied to that has the same account as the prepayment distribution with an outstanding balance to relieve |
| Final Matched | — | Final Matched | `finalMatched` | Final Matched in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Final Match Indicator | — | Final Match Indicator | `finalMatchFlag` | Final match indicator for distribution matched to a purchase order |
| Final Payment Rounding | — | Final Payment Rounding | `finalPaymentRounding` | Rounding amount to relieve the invoice liability completely for foreign currency invoices paid with more than one prepayment application or payment. This is calculated when the invoice becomes fully paid by a prepayment application. This amount is added to the largest PREPAY distribution on the invoice |
| Final Release Rounding | — | Final Release Rounding | `finalReleaseRounding` | Rounding amount due to final release of an invoice with retainage |
| Fully Paid and Accounted Indicator | — | Fully Paid and Accounted Indicator | `fullyPaidAcctdFlag` | This column is used internally by Payables accounting engine and populated only for Federal customers. A value of Y represents fully paid and accounted invoice or NULL. |
| Funding Source Name | — | Funding Source Name | `fundingSourceName` | Funding Source Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Funding Source Number | — | Funding Source Number | `fundingSourceNumber` | Funding Source Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Global Descriptive Flexfield1 | — | Global Descriptive Flexfield1 | `globalAttribute1` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield10 | — | Global Descriptive Flexfield10 | `globalAttribute10` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield11 | — | Global Descriptive Flexfield11 | `globalAttribute11` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield12 | — | Global Descriptive Flexfield12 | `globalAttribute12` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield13 | — | Global Descriptive Flexfield13 | `globalAttribute13` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield14 | — | Global Descriptive Flexfield14 | `globalAttribute14` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield15 | — | Global Descriptive Flexfield15 | `globalAttribute15` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield16 | — | Global Descriptive Flexfield16 | `globalAttribute16` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield17 | — | Global Descriptive Flexfield17 | `globalAttribute17` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield18 | — | Global Descriptive Flexfield18 | `globalAttribute18` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield19 | — | Global Descriptive Flexfield19 | `globalAttribute19` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield2 | — | Global Descriptive Flexfield2 | `globalAttribute2` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield20 | — | Global Descriptive Flexfield20 | `globalAttribute20` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield3 | — | Global Descriptive Flexfield3 | `globalAttribute3` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield4 | — | Global Descriptive Flexfield4 | `globalAttribute4` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield5 | — | Global Descriptive Flexfield5 | `globalAttribute5` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield6 | — | Global Descriptive Flexfield6 | `globalAttribute6` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield7 | — | Global Descriptive Flexfield7 | `globalAttribute7` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield8 | — | Global Descriptive Flexfield8 | `globalAttribute8` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Descriptive Flexfield9 | — | Global Descriptive Flexfield9 | `globalAttribute9` | Global Descriptive Flexfield: segment of the global descriptive flexfield. |
| Global Attribute Category | — | Global Attribute Category | `globalAttributeCategory` | Global Descriptive Flexfield: structure definition of the global descriptive flexfield. |
| GMS Burdened Raw Cost | — | GMS Burdened Raw Cost | `gmsBurdenableRawCost` | Burdenable Raw Cost |
| Historical Indicator | — | Historical Indicator | `historicalFlag` | Flag to represents whether the document / invoice has been upgraded from a prior release or whether it has been newly created. |
| Income Tax Region | — | Income Tax Region | `incomeTaxRegion` | Reporting region for distribution for 1099 supplier |
| Intended Use | — | Intended Use | `intendedUse` | Tax Driver: Intended use of product |
| Inventory Transfer Status | — | Inventory Transfer Status | `inventoryTransferStatus` | Inventory transfer status indicates whether the invoice distribution has been processed by the transfer invoice variance program. A value of 'N' indicates that the distribution has not been transferred. A value of NULL indicates that either the distribution was transferred or is not eligible for transfer to inventory valuation. The default value of this column at the time of distribution creation is 'N' |
| Invoice ID | — | Invoice ID | `invoiceId` | Unique invoice distribution identifier. |
| Invoice Includes Prepayment Indicator | — | Invoice Includes Prepayment Indicator | `invoiceIncludesPrepayFlag` | Indicates whether prepayment amount is included in the invoice amount. |
| Invoice Line Number | — | Invoice Line Number | `invoiceLineNumber` | Invoice line number for parent line |
| Justification | — | Justification | `justification` | Reason, fact, circumstance, or explanation that justifies or defends. |
| Last Updated Date | — | Last Updated Date | `lastUpdateDate` | Who column: indicates the date and time of the last update of the row. |
| Last Updated By | — | Last Updated By | `lastUpdatedBy` | Who column: indicates the user who last updated the row. |
| Last Updated Login | — | Last Updated Login | `lastUpdateLogin` | Who column: indicates the session login associated to the user who last updated the row. |
| Line Type Lookup Code | — | Line Type Lookup Code | `lineTypeLookupCode` | Distribution type. Validated against AP_LOOKUP_CODES. Lookup type is INVOICE DISTRIBUTION TYPE |
| Matched UOM Lookup Code | — | Matched UOM Lookup Code | `matchedUomLookupCode` | UOM used for the quantity invoiced during matching of this distributions |
| Match Status Indicator | — | Match Status Indicator | `matchStatusFlag` | Indicates whether the invoice distribution is generated for a purchase order matched line. |
| Merchant Document Number | — | Merchant Document Number | `merchantDocumentNumber` | Third party document number. Used for Expense Reports |
| Merchant Name | — | Merchant Name | `merchantName` | Third party name. Used for Expense Reports |
| Merchant Reference | — | Merchant Reference | `merchantReference` | Third party reference. Used for Expense Reports |
| Merchant Tax Payer ID | — | Merchant Tax Payer ID | `merchantTaxpayerId` | Third party tax identification number. Used for Expense Reports |
| Merchant Tax Registration Number | — | Merchant Tax Registration Number | `merchantTaxRegNumber` | Third party tax registration number. Used for Expense Reports |
| Multiple Tax Allocation Exist | — | Multiple Tax Allocation Exist | `multTaxAllocationsExist` | Multiple Tax Allocation Exist in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Old Accounting Date | — | Old Accounting Date | `oldAccountingDate` | Old Accounting Date for this object; use the policy effective date/time basis. |
| Old Distribution Number | — | Old Distribution Number | `oldDistLineNumber` | Old invoice distribution line number. |
| Old Distribution ID | — | Old Distribution ID | `oldDistributionId` | Distribution identifier from old table |
| Business Unit ID | — | Business Unit ID | `orgId` | Indicates the identifier of the business unit associated to the row. |
| Overall Posted Indicator | — | Overall Posted Indicator | `overallPostedFlag` | Overall Posted Indicator in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Distribution Transferred to Projects Indicator | — | Distribution Transferred to Projects Indicator | `paAdditionFlag` | Flag that indicates if project related invoice distributions have been transferred into Oracle Projects |
| Projects Committed Cost Transfer Indicator | — | Projects Committed Cost Transfer Indicator | `paCmtXfaceFlag` | Flag that indicates if project related invoice distributions have been interfaced into Oracle Projects as committed cost. |
| Project Item Quantity | — | Project Item Quantity | `paQuantity` | Project item quantity used to build Accounting Flexfield for project-related distribution |
| Parent Invoice ID | — | Parent Invoice ID | `parentInvoiceId` | Identifier for invoice matched to a credit or debit memo |
| Period Name | — | Period Name | `periodName` | Period name for the invoice distribution. |
| Project Billable Indicator | — | Project Billable Indicator | `PJCBILLABLEFLAG` | Flag that indicates if a project related item is available to be billed to customers. |
| Project Capitalizable Indicator | — | Project Capitalizable Indicator | `PJCCAPITALIZABLEFLAG` | Flag that indicates if a project related item is eligible for capitalization. |
| Project Context Category | — | Project Context Category | `PJCCONTEXTCATEGORY` | Segment used to identify the descriptive flexfield application context for project related standardized code collection. |
| Project Contract ID | — | Project Contract ID | `PJCCONTRACTID` | Contract Identified.Used when Oracle Contract Billing or Oracle Grants Accounting is installed. |
| Project Contract Line ID | — | Project Contract Line ID | `PJCCONTRACTLINEID` | Tracks contract line information. Used when Oracle Contract Billing or Oracle Grants Accounting is installed. |
| Project Expenditure Item Date | — | Project Expenditure Item Date | `PJCEXPENDITUREITEMDATE` | Date on which a project related transaction is incurred. |
| Project Expenditure Type ID | — | Project Expenditure Type ID | `PJCEXPENDITURETYPEID` | Identifier of the expenditure used to build the transaction descriptive flexfield for project related transaction distributions. |
| Project Funding Allocation ID | — | Project Funding Allocation ID | Ambiguous: `PJCFUNDINGALLOCATIONID`, `PJC_FUNDING_ALLOCATION_ID` | Specifies the name of the project funding override |
| Project Organization ID | — | Project Organization ID | `PJCORGANIZATIONID` | Organization identifier used to build the transaction descriptive flexfield for project related transaction distributions. |
| Project ID | Distribution Project ID | Project ID | `PJCPROJECTID` | Identifier of the project used to build the transaction descriptive flexfield for project related transaction distributions |
| Projects Reserved Attribute1 | — | Projects Reserved Attribute1 | `PJCRESERVEDATTRIBUTE1` | Reserved for future project-related functionality |
| Projects Reserved Attribute10 | — | Unresolved; retrieve target metadata | Unresolved; retrieve target metadata | Reserved for future project-related functionality |
| Projects Reserved Attribute2 | — | Projects Reserved Attribute2 | `PJCRESERVEDATTRIBUTE2` | Reserved for future project-related functionality |
| Projects Reserved Attribute3 | — | Projects Reserved Attribute3 | `PJCRESERVEDATTRIBUTE3` | Reserved for future project-related functionality |
| Projects Reserved Attribute4 | — | Projects Reserved Attribute4 | `PJCRESERVEDATTRIBUTE4` | Reserved for future project-related functionality |
| Projects Reserved Attribute5 | — | Projects Reserved Attribute5 | `PJCRESERVEDATTRIBUTE5` | Reserved for future project-related functionality |
| Projects Reserved Attribute6 | — | Projects Reserved Attribute6 | `PJCRESERVEDATTRIBUTE6` | Reserved for future project-related functionality |
| Projects Reserved Attribute7 | — | Projects Reserved Attribute7 | `PJCRESERVEDATTRIBUTE7` | Reserved for future project-related functionality |
| Projects Reserved Attribute8 | — | Projects Reserved Attribute8 | `PJCRESERVEDATTRIBUTE8` | Reserved for future project-related functionality |
| Projects Reserved Attribute9 | — | Projects Reserved Attribute9 | `PJCRESERVEDATTRIBUTE9` | Reserved for future project-related functionality |
| Project Task ID | — | Project Task ID | `PJCTASKID` | Identifier of the task used to build the transaction descriptive flexfield for project related transaction distributions. |
| Project User Defined Attribute1 | — | Project User Defined Attribute1 | `PJCUSERDEFATTRIBUTE1` | Reserved for user definable project information |
| Project User Defined Attribute10 | — | Project User Defined Attribute10 | `PJCUSERDEFATTRIBUTE10` | Reserved for user definable project information |
| Project User Defined Attribute2 | — | Project User Defined Attribute2 | `PJCUSERDEFATTRIBUTE2` | Reserved for user definable project information |
| Project User Defined Attribute3 | — | Project User Defined Attribute3 | `PJCUSERDEFATTRIBUTE3` | Reserved for user definable project information |
| Project User Defined Attribute4 | — | Project User Defined Attribute4 | `PJCUSERDEFATTRIBUTE4` | Reserved for user definable project information |
| Project User Defined Attribute5 | — | Project User Defined Attribute5 | `PJCUSERDEFATTRIBUTE5` | Reserved for user definable project information |
| Project User Defined Attribute6 | — | Project User Defined Attribute6 | `PJCUSERDEFATTRIBUTE6` | Reserved for user definable project information |
| Project User Defined Attribute7 | — | Project User Defined Attribute7 | `PJCUSERDEFATTRIBUTE7` | Reserved for user definable project information |
| Project User Defined Attribute8 | — | Project User Defined Attribute8 | `PJCUSERDEFATTRIBUTE8` | Reserved for user definable project information |
| Project User Defined Attribute9 | — | Project User Defined Attribute9 | `PJCUSERDEFATTRIBUTE9` | Reserved for user definable project information |
| Project Work Type ID | — | Project Work Type ID | `PJCWORKTYPEID` | Identifier for project related classification of the worked performed. |
| PO Accrue On Receipt Indicator | — | PO Accrue On Receipt Indicator | `poAccrueOnReceiptFlag` | PO Accrue On Receipt Indicator in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| PO Distribution ID | — | PO Distribution ID | `poDistributionId` | Purchase order distribution identifier for purchase order or receipt matched invoice distributions |
| PO Matched | — | PO Matched | `poMatched` | PO Matched in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Posted Indicator | — | Posted Indicator | `postedFlag` | Flag that indicates if invoice distribution line has been accounted |
| Posted Status | — | Posted Status | `postedStatus` | Posted Status for this object; resolve the target lookup code and meaning before comparing a policy value. |
| Prepayment Distribution ID | — | Prepayment Distribution ID | `prepayDistributionId` | Invoice distribution identifier for the distribution on the prepayment that originated the prepayment application represented by the current distribution |
| Person Name of Principal Investigator | — | Person Name of Principal Investigator | `principalInvestigatorName` | Person Name of Principal Investigator for the referenced business object; resolve its effective person and workflow user in the owning product. |
| Person Number of Principal Investigator | — | Person Number of Principal Investigator | `principalInvestigatorNumber` | Person Number of Principal Investigator for the referenced business object; resolve its effective person and workflow user in the owning product. |
| Program Update Date | — | Program Update Date | `programUpdateDate` | Concurrent Program who column - date when a program last updated this row). |
| Person Name of Project Manager | — | Person Name of Project Manager | `projectManagerName` | Person Name of Project Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Person Number of the Project Manager | — | Person Number of the Project Manager | `projectManagerNumber` | Person Number of the Project Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Project Name | — | Project Name | `projectName` | Project Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Number | — | Project Number | `projectNumber` | Project Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Project Owning Business Unit Name | — | Project Owning Business Unit Name | `projectOwningBUName` | Project Owning Business Unit Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Type Name | — | Project Type Name | `projectTypeName` | Project Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Quantity Invoiced | — | Quantity Invoiced | `quantityInvoiced` | Quantity billed for purchase order or receipt matched invoice distributions |
| Quantity Variance | — | Quantity Variance | `quantityVariance` | Quantity variance on the distribution. |
| Receiving Charge Addition Indicator | — | Receiving Charge Addition Indicator | `rcvChargeAdditionFlag` | Indicates if a distribution has been created. |
| Receiving Transaction ID | — | Receiving Transaction ID | `rcvTransactionId` | Receipt identifier for receipt matched invoice distributions |
| Receipt Conversion Rate | — | Receipt Conversion Rate | `receiptConversionRate` | Exchange rate for currency of receipt. Used for Expense Reports |
| Receipt Currency Amount | — | Receipt Currency Amount | `receiptCurrencyAmount` | Amount in receipt currency. Used for Expense Reports |
| Receipt Currency Code | — | Receipt Currency Code | `receiptCurrencyCode` | Currency code of receipt. Used for Expense Reports |
| Receipt Nonrecoverable Rate | — | Receipt Nonrecoverable Rate | `recNrecRate` | Indicates whether a tax rate is recoverable or nonrecoverable. |
| Recovery Rate Code | — | Recovery Rate Code | `recoveryRateCode` | Rate at which tax is recoverable for a line when you record recoverable tax. |
| Recovery Rate Name | — | Recovery Rate Name | `recoveryRateName` | Recovery rate name |
| Recovery Type Code | — | Recovery Type Code | `recoveryTypeCode` | Mechanism to administer the recovery process for a specific tax. |
| Reference1 | — | Reference1 | `reference1` | Reference information from Oracle Projects expense reports or other external source invoice loading program |
| Reference2 | — | Reference2 | `reference2` | Reference information from Oracle Projects expense reports or other external source invoice loading program |
| Retainage Release | — | Unresolved; retrieve target metadata | Unresolved; retrieve target metadata | The source label does not identify one verified SRC attribute; resolve the exact retainage-release meaning. |
| Retained Amount Remaining | — | Retained Amount Remaining | `retainedAmountRemaining` | Retained amount available for release |
| Reversal Indicator | — | Reversal Indicator | `reversalFlag` | Flag that indicates if distribution is part of a reversal pair |
| Rounding Amount | — | Rounding Amount | `roundingAmt` | Amount corresponding to rounding included in BASE_AMOUNT if any |
| Code Combination Segment 1 | — | Code Combination Segment 1 | `segment1` | Stored account-combination segment 1. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 2 | — | Code Combination Segment 2 | `segment2` | Stored account-combination segment 2. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 3 | — | Code Combination Segment 3 | `segment3` | Stored account-combination segment 3. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 4 | — | Code Combination Segment 4 | `segment4` | Stored account-combination segment 4. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 5 | — | Code Combination Segment 5 | `segment5` | Stored account-combination segment 5. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 6 | — | Code Combination Segment 6 | `segment6` | Stored account-combination segment 6. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Code Combination Segment 7 | — | Code Combination Segment 7 | `segment7` | Stored account-combination segment 7. Discover its customer-specific label, qualifier and value set; do not assign a universal meaning. |
| Ledger ID | — | Ledger ID | `setOfBooksId` | Ledger identifier of the invoice distribution. |
| Expense Start Date | — | Expense Start Date | `startExpenseDate` | Date when incurred expense started. Used for Expense Reports |
| Statistical Amount | — | Statistical Amount | `statAmount` | Amount associated with a distribution for measuring statistical quantities |
| Status | — | Status | `status` | Status for this object; resolve the target lookup code and meaning before comparing a policy value. |
| Summary Tax Line ID | — | Summary Tax Line ID | `summaryTaxLineId` | Cross reference to E-Business Tax repository. |
| Task ID | — | Task ID | `taskId` | Identifier for project task used to build Accounting Flexfield for project-related distribution |
| Task Name | — | Task Name | `taskName` | Task Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Task Number | — | Task Number | `taskNumber` | Task Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Taxable Amount | — | Taxable Amount | `taxableAmount` | Taxable amount for the distribution. This column is used during upgrade and is intended for internal use only. |
| Taxable Base Amount | — | Taxable Base Amount | `taxableBaseAmount` | Taxable amount in ledger currency for the distribution. This column is used during upgrade and is intended for internal use only. |
| Tax Already Distributed Indicator | — | Tax Already Distributed Indicator | `taxAlreadyDistributedFlag` | Internal processing indicator for Oracle Fusion Payables, indicating whether tax was distributed. |
| Tax Code ID | — | Tax Code ID | `taxCodeId` | The tax code that was used on this distribution for the invoice date |
| Tax Line Encumbered PO Matched | — | Tax Line Encumbered PO Matched | `taxLineEncumbdPoMatchd` | Tax Line Encumbered PO Matched in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Tax Recoverable Indicator | — | Tax Recoverable Indicator | `taxRecoverableFlag` | Indicates whether this tax line is recoverable or not. Used for tax lines |
| Total Distribution Amount | — | Total Distribution Amount | `totalDistAmount` | Sum Total of Amounts related to this distribution including variance amounts from related Invoice distributions. |
| Total Distribution Base Amount | — | Total Distribution Base Amount | `totalDistBaseAmount` | Sum Total of Amounts related to this distribution including variance amounts from related Invoice distributions in Base Currency. |
| Income Tax Type 1099 | — | Income Tax Type 1099 | `type1099` | Payments of type 1099 made to a supplier. A 1099 supplier may receive payments of more than one type. |
| Unit Price | — | Unit Price | `unitPrice` | Unit price for purchase order, receipt matched invoice distributions, and price or quantity corrections |
| Update Projects Indicator | — | Update Projects Indicator | `updatePaFlag` | Update Projects Indicator in the Invoice Distribution context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Upgrade Base Posted Amount | — | Upgrade Base Posted Amount | `upgradeBasePostedAmt` | This column is only used during the upgrade t create accounting entries for Cash basis accounting |
| Upgrade Posted Amount | — | Upgrade Posted Amount | `upgradePostedAmt` | This column is only used during the upgrade t create accounting entries for Cash basis accounting |
