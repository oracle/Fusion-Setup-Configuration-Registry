# Invoice Line attributes

One invoice item, service or charge line; amounts and matching conditions apply to that line.

SRC object code: `InvoiceLine`. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Invoice Line`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Accounting Date | — | Accounting Date | `accountingDate` | Accounting date for invoice line. Used for defaulting to distributions |
| Account Segment | — | Account Segment | `accountSegment` | Account segment value for overlay in generation of accounting flexfield during distribution generation |
| Adjustment Reason | — | Adjustment Reason | `adjustmentReason` | Reason for adjustment on the invoice line. |
| Amount | Line Amount; Invoice Line Amount | Amount | `amount` | Line amount in invoice currency |
| Application ID | — | Application ID | `applicationId` | Unique identifier that identifies the application from where the invoice originated. |
| Assessable Value | — | Assessable Value | `assessableValue` | User-enterable amount to be used as taxable basis. |
| Asset Book Type Code | — | Asset Book Type Code | `assetBookTypeCode` | Asset Book. Defaults to the distributions candidate for transfer to Oracle Assets |
| Asset Category ID | — | Asset Category ID | `assetCategoryId` | Asset Category. Defaults to the distributions candidate for transfer to Oracle Assets |
| Assets Tracking Indicator | — | Assets Tracking Indicator | `assetsTrackingFlag` | Y indicates that the item should be treated as an asset |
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
| Balancing Segment | — | Balancing Segment | `balancingSegment` | Balancing segment value for overlay in generation of accounting flexfield during distribution generation |
| Base Amount | — | Base Amount | `baseAmount` | Line amount in functional currency |
| Canceled Indicator | — | Canceled Indicator | `cancelledFlag` | Indicates if invoice line is canceled. |
| Control Amount | — | Control Amount | `controlAmount` | Optional, user-enterable value to ensure that the calculated tax will be the same as on the physical document. |
| Corrected Line Number | — | Corrected Line Number | `correctedLineNumber` | Invoice line number for invoice line corrected via current line. For price, quantity, or invoice line corrections |
| Cost Center Segment | — | Cost Center Segment | `costCenterSegment` | Cost Center segment value for overlay in generation of accounting flexfield during distribution generation |
| Country of Supply | — | Country of Supply | `countryOfSupply` | Country where services or goods were originated. Used for expense reports |
| Created By | — | Created By | `createdBy` | Who column: indicates the user who created the row. |
| Creation Date | — | Creation Date | `creationDate` | Who column: indicates the date and time of the creation of the row. |
| Daily Amount | — | Daily Amount | `dailyAmount` | Daily expense amount. Used for expense reports |
| Deferred Expense Period End Date | — | Deferred Expense Period End Date | `defAcctgEndDate` | The end date of the deferred expense period |
| Deferred Expenses Number of Periods | — | Deferred Expenses Number of Periods | `defAcctgNumberOfPeriods` | Number of periods to generate deferred expenses. Used in combination with PERIOD_TYPE. Alternative to END_DATE |
| Deferred Accounting Period Type | — | Deferred Accounting Period Type | `defAcctgPeriodType` | Period type used in combination with NUMBER_OF_PERIODS to generate deferred expenses. Validated against XLA_LOOKUPS with lookup type XLA_DEFERRED_PERIOD_TYPE |
| Deferred Expense Period Start Date | — | Deferred Expense Period Start Date | `defAcctgStartDate` | The start date of the deferred expense period |
| Default Distribution Account Code Combination ID | — | Default Distribution Account Code Combination ID | `defaultDistCcid` | Account to be used for automatic generation of a single distribution |
| Deferred Accounting Indicator | — | Deferred Accounting Indicator | `deferredAcctgFlag` | Accounting date for invoice line. Used for defaulting to distributions |
| Description | Line Description; Invoice Line Description | Description | `description` | Description of the invoice line. |
| Discarded Status Indicator | — | Discarded Status Indicator | `discardedFlag` | A value of Y indicates that the line has been discarded. When a line is discarded all its distributions are reversed and the AMOUNT is set to 0 |
| Distribution Set Name | — | Distribution Set Name | `distributionSetName` | Distribution Set Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Expense End Date | — | Expense End Date | `endExpenseDate` | Date when incurred expense ended. Used for expense reports |
| Expenditure Item Date | — | Expenditure Item Date | `expenditureItemDate` | Expenditure item date for project related Invoice Lines |
| Expenditure Organization ID | — | Expenditure Organization ID | `expenditureOrganizationId` | Expenditure organization identifier for project related invoice lines |
| Expenditure Type | — | Expenditure Type | `expenditureType` | Expenditure type for project related invoice lines |
| Expense Group | — | Expense Group | `expenseGroup` | Expense group associated with the invoice line. |
| Final Match Indicator | — | Final Match Indicator | `finalMatchFlag` | Indicates if an invoice is the last one being matched to a PO, so that the PO is no longer available for matching. |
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
| Included Tax Amount | — | Included Tax Amount | `includedTaxAmount` | Included tax amount for taxable line of type inclusive. |
| Income Tax Region | — | Income Tax Region | `incomeTaxRegion` | Reporting region for invoice line for 1099 supplier. Defaults down to distributions |
| Inventory Item ID | — | Inventory Item ID | `inventoryItemId` | Inventory item identifier. Validated against EGP_SYSTEM_ITEMS.INVENTORY_ITEM_ID |
| Invoice ID | — | Invoice ID | `invoiceId` | Invoice line number associated with the event. |
| Item Description | — | Item Description | `itemDescription` | Description of the item in the invoice line. |
| Justification | — | Justification | `justification` | Reason, fact, circumstance, or explanation that justifies or defends. |
| Last Updated Date | — | Last Updated Date | `lastUpdateDate` | Who column: indicates the date and time of the last update of the row. |
| Last Updated By | — | Last Updated By | `lastUpdatedBy` | Who column: indicates the user who last updated the row. |
| Last Updated Login | — | Last Updated Login | `lastUpdateLogin` | Who column: indicates the session login associated to the user who last updated the row. |
| Line Group Number | — | Line Group Number | `lineGroupNumber` | Group number assigned to the line during the Open Interface Import process to be used for generation of allocation rules |
| Line Number | — | Line Number | `lineNumber` | Number of the invoice line. |
| Line Source | — | Line Source | `lineSource` | Source of the invoice line. Validated against AP_LOOKUP_CODES.LOOKUP_CODE for LOOKUP_TYPE LINE SOURCE |
| Line Type Lookup Code | Invoice Line Type Code | Line Type Lookup Code | `lineTypeLookupCode` | Type of invoice line. Valid values from INVOICE LINE TYPE lookup codes. |
| Manufacturer | — | Manufacturer | `manufacturer` | Manufacturer of an asset or item. |
| Match Type | — | Match Type | `matchType` | Indicates the type of match if any. Validated against AP_LOOKUP_CODES with lookup type as INVOICE LINE MATCH TYPE |
| Merchant Document Number | — | Merchant Document Number | `merchantDocumentNumber` | Third party document number. Used for expense reports |
| Merchant Name | — | Merchant Name | `merchantName` | Third party name. Used for expense reports |
| Merchant Reference | — | Merchant Reference | `merchantReference` | Third party reference. Used for expense reports |
| Merchant Tax Registration Number | — | Merchant Tax Registration Number | `merchantTaxRegNumber` | Third party tax registration number. Used for expense reports |
| Model Number | — | Model Number | `modelNumber` | Model number of the invoice line item. |
| Business Unit ID | — | Business Unit ID | `orgId` | Indicates the identifier of the business unit associated to the row. |
| Original Amount | — | Original Amount | `originalAmount` | Amount of the line before discarding of the line or cancellation of the invoice |
| Original Base Amount | — | Original Base Amount | `originalBaseAmount` | Base amount of the line before discarding of the line or cancellation of the invoice |
| Original Rounding Amount | — | Original Rounding Amount | `originalRoundingAmt` | Rounding amount of the line before discarding of the line or cancellation of the invoice |
| Projects Receivable Intercompany Invoice ID | — | Projects Receivable Intercompany Invoice ID | `paCcArInvoiceId` | For an intercompany invoice from Oracle Projects, this is the identifier of the corresponding receivable intercompany invoice in Oracle Receivables |
| Projects Receivable Intercompany | — | Unresolved; retrieve target metadata | Unresolved; retrieve target metadata | Incomplete source label; distinguish intercompany invoice identity from intercompany line number before binding. |
| Projects Invoice Processed Status | — | Projects Invoice Processed Status | `paCcProcessedCode` | The processing status of this invoice line by Oracle Projects in the receiver operating unit |
| Project Item Quantity | — | Project Item Quantity | `paQuantity` | Project item quantity for project related invoice lines |
| Period Name | — | Period Name | `periodName` | Accounting date for invoice line. Used for defaulting to distributions |
| Project ID | — | Project ID | `PJCPROJECTID` | Project identifier for project related invoice lines |
| PO Buyer | — | PO Buyer | `poBuyer` | PO Buyer in the Invoice Line context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| PO Distribution ID | — | PO Distribution ID | `poDistributionId` | Purchase order distribution line which indicates the accounting transactions for the goods or services. |
| PO Header ID | — | PO Header ID | `poHeaderId` | A commercial document that is used to request a seller to supply a product or service in return for payment. |
| PO Line ID | — | PO Line ID | `poLineId` | A line identifier for the line record on a transaction. The Purchase Order Line describes an item or service, with a price and quantity ordered. |
| PO Line Location ID | — | PO Line Location ID | `poLineLocationId` | Ship-to location for the purchase order schedule. |
| PO Release ID | — | PO Release ID | `poReleaseId` | Number of the purchase order release associated with the invoice correction |
| Prepayment Line Number | — | Prepayment Line Number | `prepayLineNumber` | Line number for Prepayment line applied via current invoice line |
| Primary Intended Use | — | Primary Intended Use | `primaryIntendedUse` | Tax Driver: The purpose for which a product may be used. The actual use will be stored at the distribution level. |
| Product Category | — | Product Category | `productCategory` | Identifies the taxable nature of a noninventory based item for tax determination or tax reporting. |
| Product Fiscal Classification | — | Product Fiscal Classification | `productFiscClassification` | Tax Driver: Product fiscal classification |
| Product Type | — | Product Type | `productType` | Tax Driver: Type of product. Possible values are: Goods, Service. This value will default from Inventory Item attributes. Otherwise, value will be entered by user. |
| Program ID | — | Program ID | `programId` | Who column: indicates the identifier of the row. |
| Program Update Date | — | Program Update Date | `programUpdateDate` | Who column: indicates the date and time of the creation of the row. |
| Person Name of Project Manager | — | Person Name of Project Manager | `projectManagerName` | Person Name of Project Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Person Number of the Project Manager | — | Person Number of the Project Manager | `projectManagerNumber` | Person Number of the Project Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Prorate Across All Items | — | Prorate Across All Items | `prorateAcrossAllItems` | A value of Y indicates that the Freight or Miscellaneous type line should be prorated across all Item type lines |
| Purchasing Category ID | — | Purchasing Category ID | `purchasingCategoryId` | Item category unique identifier |
| Quantity Invoiced | — | Quantity Invoiced | `quantityInvoiced` | Quantity invoiced. Quantity of items for matched invoice lines, price corrections, quantity corrections or unmatched invoice lines |
| Receiving Shipment Line ID | — | Receiving Shipment Line ID | `rcvShipmentLineId` | Receipt Shipment line unique identifier.Used for Receipt matching. |
| Receiving Transaction ID | — | Receiving Transaction ID | `rcvTransactionId` | Line on the shipment receipt. |
| Receipt Conversion Rate | — | Receipt Conversion Rate | `receiptConversionRate` | Exchange rate for currency of receipt. Used for expense reports |
| Receipt Currency Amount | — | Receipt Currency Amount | `receiptCurrencyAmount` | Amount in receipt currency. Used for expense reports |
| Receipt Currency Code | — | Receipt Currency Code | `receiptCurrencyCode` | Currency code of receipt. Used for expense reports |
| Reference1 | — | Reference1 | `reference1` | A reference to a record in another application |
| Reference2 | — | Reference2 | `reference2` | A reference to a record in another application |
| Reference Key1 | — | Reference Key1 | `referenceKey1` | Primary key information that will uniquely identify a record in other products view |
| Reference Key2 | — | Reference Key2 | `referenceKey2` | Primary key information that will uniquely identify a record in other products view |
| Reference Key3 | — | Reference Key3 | `referenceKey3` | Primary key information that will uniquely identify a record in other products view |
| Reference Key4 | — | Reference Key4 | `referenceKey4` | Primary key information that will uniquely identify a record in other products view |
| Reference Key5 | — | Reference Key5 | `referenceKey5` | Primary key information that will uniquely identify a record in other products view |
| Requester ID | — | Requester ID | `requesterId` | The name of the person who the requested items are intended for. |
| Requester Name | Line Requester Name | Requester Name | `requesterName` | Requester Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Retained Amount | — | Retained Amount | `retainedAmount` | Retained amount |
| Retained Amount Remaining | — | Retained Amount Remaining | `retainedAmountRemaining` | Retained amount available for release |
| Retained Line Number | — | Retained Line Number | `retainedLineNumber` | Retained invoice line number |
| Rounding Amount | — | Rounding Amount | `roundingAmt` | Amount corresponding to rounding amount included in BASE_AMOUNT if any |
| Serial Number | — | Serial Number | `serialNumber` | Number indicating place in a series, used for identification. |
| Ledger ID | — | Ledger ID | `setOfBooksId` | Ledger identifier of the invoice line. |
| Source Entity Code | — | Source Entity Code | `sourceEntityCode` | Entity code of the source document. |
| Source Event Class Code | — | Source Event Class Code | `sourceEventClassCode` | Source document event class code. |
| Source Transaction Level Type | — | Source Transaction Level Type | `sourceTrxLevelType` | Column to record the level at which the source document line identifier is stored. Possible values are LINE, SHIPMENT and FREIGHT. |
| Expense Start Date | — | Expense Start Date | `startExpenseDate` | Date when incurred expense started. Used for expense reports |
| Statistical Amount | — | Statistical Amount | `statAmount` | Amount associated with a distribution for measuring statistical quantities. Used only for transferring the information during Open Interface Import process |
| Task ID | — | Task ID | `taskId` | Task identifier for project related invoice lines |
| Tax Name | — | Tax Name | `tax` | A classification of a charge imposed by a government through a fiscal or tax authority. |
| Tax Already Calculated Indicator | — | Tax Already Calculated Indicator | `taxAlreadyCalculatedFlag` | Internal processing flag for Payables, indicating whether tax has already been calculated. |
| Tax Classification Code | — | Tax Classification Code | `taxClassificationCode` | Tax classification code used by Procure To Pay products. |
| Tax Jurisdiction Code | — | Tax Jurisdiction Code | `taxJurisdictionCode` | Internal ID of the Tax Jurisdiction. |
| Tax Rate | — | Tax Rate | `taxRate` | The rate specified for a tax status in effect for a period of time. |
| Tax Rate Code | — | Tax Rate Code | `taxRateCode` | Tax rate name associated with tax rate identifier. Tax_rate_id is unique while a tax_rate_code may have different tax rates based on date ranges. |
| Tax Regime Code | — | Tax Regime Code | `taxRegimeCode` | Tax Regime Code: The set of tax rules that determines the treatment of one or more taxes administered by a tax authority. e.g., VAT Regime in Argentina. |
| Tax Status Code | — | Tax Status Code | `taxStatusCode` | Tax status code. e.g., taxable standard rate, zero rated, exempt, non-taxable. |
| Total Nonrecoverable Tax Amount | — | Total Nonrecoverable Tax Amount | `totalNrecTaxAmount` | Total non-recoverable tax allocated to this taxable line. |
| Total Nonrecoverable Tax Amount Functional Currency | — | Total Nonrecoverable Tax Amount Functional Currency | `totalNrecTaxAmtFunclCurr` | Total non recoverable tax amount in functional currency. |
| Total Recoverable Tax Amount | — | Total Receivable Tax Amount | `totalRecTaxAmount` | Total recoverable tax allocated to this taxable line. |
| Total Recoverable Tax Amount Functional Currency | — | Total Receivable Tax Amount Functional Currency | `totalRecTaxAmtFunclCurr` | Total recoverable tax amount in functional currency. |
| Transaction Business Category | — | Transaction Business Category | `trxBusinessCategory` | Tax Driver: Transactions category assigned by user. |
| Income Tax Type 1099 | — | Income Tax Type 1099 | `type1099` | Indicates the category of the withholding tax rates. |
| Unit of Measure Lookup Code | — | Unit Measure Lookup Code | `unitMeasLookupCode` | Unit of measure for QUANTITY_INVOICED. Validated against INV_UNITS_OF_MEASURE.UNIT_OF_MEASURE |
| Unit Price | — | Unit Price | `unitPrice` | Price charged per unit of a good or service. |
| User-Defined Fiscal Classification | — | User-Defined Fiscal Classification | `userDefinedFiscClass` | Tax Driver: Fiscal Classification. |
| US Standard General Ledger Transaction Code | — | US Standard General Ledger Transaction Code | `ussglTransactionCode` | USSGL Transaction Code for creating U.S. Standard General Ledger journal entries (Oracle Public Sector Payables). Validated against GL_USSGL_TRANSACTION_CODES.USSGL_TRANSACTION_CODE |
| Warranty Number | — | Warranty Number | `warrantyNumber` | Warranty number of the item that is available for item lines. |
| Workflow Approval Status | — | Workflow Approval Status | `wfapprovalStatus` | Indicates if an invoice line has been approved. |
