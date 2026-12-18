# Invoice Header attributes

One invoice and its document-wide amount, supplier, requester, currency and business-unit context.

SRC object code: `InvoiceHeader`. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Invoice Header`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Amount Applicable for Discount Calculation | — | Amount Applicable for Discount Calculation | `amountApplicableToDiscount` | Amount of invoice applicable to a discount |
| Withholding Tax Amount | — | Withholding Tax Amount | `amountWithheld` | Withholding tax amount associated with the invoice; not the invoice gross amount. |
| Amount Due to Credit Card Company | — | Amount Due to Credit Card Company | `amtDueCcardCompany` | Amount that is due to credit card company |
| Amount Due to Employee | — | Amount Due to Employee | `amtDueEmployee` | Amount that is due to an employee. |
| Application ID | — | Application ID | `applicationId` | Unique identifier that identifies the application from where the invoice originated. |
| Approval Description | — | Approval Description | `approvalDescription` | Description of manual authorization invoice approval (used for reference purposes only). |
| Approval Iteration | — | Approval Iteration | `approvalIteration` | Count of times invoice has passed through the Invoice Approval Workflow process |
| Approval Status | — | Approval Status | `approvalStatus` | Manual approval-status context; distinguish from Workflow Approval Status. |
| Approval Status Lookup Code | — | Approval Status Lookup Code | `approvalStatusLookupCode` | Indicates whether invoice is ready for the Invoice Approval Workflow process (Y or N) |
| Approved Amount | — | Approved Amount | `approvedAmount` | Invoice amount approved through manual authorization for payment (used for reference purposes only). |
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
| Automatic Numbering | — | Automatic Numbering | `automaticNumbering` | Automatic Numbering in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Available Prepayments | — | Available Prepayments | `availablePrepayments` | Available Prepayments in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Bank Charge Bearer | — | Bank Charge Bearer | `bankChargeBearer` | Bearer of bank charge cost. Bank charge bearers are defined as the lookup IBY_BANK_CHARGE_BEARER |
| Base Amount | — | Base Amount | `baseAmount` | When the Calculate User Exchange Rate option is enabled and when the exchange rate type is User, the user can enter a value for BASE_AMOUNT so the system can calculate the exchange rate. |
| Batch Name | — | Batch Name | `batchName` | Batch Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Business Unit Name | Invoice Business Unit Name; Invoice BU Name | Business Unit Name | `buName` | Business Unit Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Canceled Amount | — | Canceled Amount | `cancelledAmount` | Original amount of canceled invoice. |
| Canceled By | — | Canceled By | `cancelledBy` | User ID of person who canceled an invoice. |
| Canceled Date | — | Canceled Date | `cancelledDate` | Date when the invoice was canceled. |
| Check Vat Amount Paid | — | Check Vat Amount Paid | `checkVatAmountPaid` | Indicator used to determine if a partially paid purchase transaction is reportable for tax. Used for tax reporting in eastern and central Europe. |
| Control Amount | — | Control Amount | `controlAmount` | User-enterable value to ensure that the calculated tax will be the same as on the physical document. |
| Correction Period | — | Correction Period | `correctionPeriod` | The tax declaration period of a purchase transaction that is being corrected. |
| Correction Year | — | Correction Year | `correctionYear` | The tax declaration year of a purchase transaction that is being corrected. |
| Created By | — | Created By | `createdBy` | Who column: indicates the user who created the row. |
| Creation Date | Header Creation Date; Invoice Creation Date | Creation Date | `creationDate` | Who column: indicates the date and time of the creation of the row. |
| Creator ID | — | Creator ID | `creatorId` | Identity of the invoice creator; distinct from the invoice requester or person submitting workflow. |
| Credited Invoice ID | — | Credited Invoice ID | `creditedInvoiceId` | Identifier for invoice to be fully reversed by a Credit or Debit Memo |
| Customer Registration Code | — | Customer Registration Code | `custRegistrationCode` | Customer legal registration code |
| Customer Registration Number | — | Customer Registration Number | `custRegistrationNumber` | Customer legal registration number |
| Delivery Channel Code | — | Delivery Channel Code | `deliveryChannelCode` | Text on electronic payment that instructs the bank about the execution of payment. For example, print a check and hold it for collection by the payee. |
| Description | Header Description; Invoice Description | Description | `description` | Statement that describes the invoice. |
| Discount Amount Taken | — | Discount Amount Taken | `discountAmountTaken` | Discount amount on an invoice. |
| Distribution Set Name | — | Distribution Set Name | `distributionSetName` | Distribution Set Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Document Category Code | — | Document Category Code | `docCategoryCode` | Sequential Numbering (voucher number) document category |
| Document Category Name | — | Document Category Name | `docCategoryName` | Document Category Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Document Sequence Value | — | Document Sequence Value | `docSequenceValue` | Voucher number (Sequential Numbering) for invoice |
| Document Subtype | — | Document Subtype | `documentSubType` | Classification to categorize a document associated with a transaction for tax. This affects the taxability of the transaction. |
| Document Subtype Name | — | Document Subtype Name | `documentSubTypeName` | Document Subtype Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Earliest Settlement Date | — | Earliest Settlement Date | `earliestSettlementDate` | Date associated with a prepayment after which you can apply the prepayment against invoices. Only used for temporary prepayments. Column is null for permanent prepayments and other invoice types |
| Encumbered Indicator | — | Encumbered Indicator | `encumberedFlag` | Encumbered Indicator in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Conversion Date | — | Conversion Date | `exchangeDate` | Date when a conversion rate is used to convert an amount into another currency for an invoice. |
| Conversion Rate | — | Conversion Rate | `exchangeRate` | Ratio at which the principal unit of one currency is converted into another currency for an invoice. |
| Conversion Rate Name | — | Conversion Rate Name | `exchangeRateDsp` | Conversion Rate Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Conversion Rate Type | — | Conversion Rate Type | `exchangeRateType` | Source of currency conversion rate for an invoice. For example, user defined, spot, or corporate. |
| Exclude Freight from Discount | — | Exclude Freight from Discount | `excludeFreightFromDiscount` | Flag that indicates whether the freight amount is excluded from the discountable amount when calculating the discount (Y or N) |
| External Bank Account ID | — | External Bank Account ID | `externalBankAccountId` | External bank account identifier |
| First Party Tax Registration Id | — | First Party Tax Registration Id | `firstPartyRegistrationId` | First party tax registration identifier. |
| First Party Tax Registration Number | — | First Party Tax Registration Number | `firstPartyRegNum` | First Party Tax Registration Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Force Revalidation Indicator | — | Force Revalidation Indicator | `forceRevalidationFlag` | Indicator to enable revalidation of the invoice. |
| Freight Amount | — | Freight Amount | `freightAmount` | Total freight amount for an invoice. |
| GL Date | — | GL Date | `glDate` | Accounting date to default to invoice distributions |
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
| Goods Received Date | — | Goods Received Date | `goodsReceivedDate` | Date when goods on the invoice were received. |
| Import Document Date | — | Import Document Date | `importDocumentDate` | Import declaration date associated with the import document number. |
| Import Document Number | — | Import Document Number | `importDocumentNumber` | Import declaration number or import manifest number provided by Customs when goods are imported. In countries, such as Israel, the common business practice is to report the details of the import invoice when the payable tax is demanded for the tax paid on the invoice that was obtained from the Customs Agent. The VAT percentage that is included in the invoice from the Customs Agent varies and consequently cannot be calculated from the total amount on the invoice. The Bill of Lading and Import Manifest represent the Import Declaration document which will include the name and legal entity number of the importer and the supplier and an unequivocal description of the goods including their four digit classification code. This field is used for VAT Tax reporting. |
| Intercompany Indicator | — | Intercompany Indicator | `intercompanyFlag` | Intercompany flag added to incorporate FUN team's intercompany feature. |
| Internal Contact Email | — | Internal Contact Email | `internalContactEmail` | Email address of possible internal contact |
| Inverse Conversion Rate | — | Inverse Conversion Rate | `inverseExchangeRate` | Inverse Conversion Rate in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Invoice Amount | Header Amount; Invoice Total Amount | Invoice Amount | `invoiceAmount` | Total invoice amount. Keep transaction currency and amount sign; do not substitute base, paid, approved or line amount. |
| Invoice Amount Limit | — | Invoice Amount Limit | `invoiceAmountLimit` | Invoice Amount Limit in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Invoice Currency Code | Invoice Currency | Invoice Currency Code | `invoiceCurrencyCode` | Currency code used on the invoice. |
| Invoice Date | — | Invoice Date | `invoiceDate` | Date when an event will occur or occurred. |
| Invoice ID | — | Invoice ID | `invoiceId` | Unique invoice identifier. |
| Invoice Number | Invoice Document Number | Invoice Number | `invoiceNum` | Unique number for supplier invoice. |
| Invoice Received Date | — | Invoice Received Date | `invoiceReceivedDate` | Date when the invoice was received. This is used to calculate when the invoice is due. |
| Invoice Type Lookup Code | — | Invoice Type Lookup Code | `invoiceTypeLookupCode` | Invoice category, such as standard, credit memo, or prepayment. |
| Invoice Saved In Database | — | Invoice Saved In Database | `isDbRecord` | Invoice Saved In Database in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Invoice Canceled | — | Invoice Canceled | `isInvoiceCancelled` | Invoice Canceled in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Is Line Updatable | — | Is Line Updatable | `isLineUpdatable` | Is Line Updatable in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Is Matched | — | Is Matched | `isMatched` | Header-level match indicator. Its relation to mixed matched/unmatched lines must be confirmed for the policy; do not infer it from PO-number presence. |
| Last Updated Date | — | Last Updated Date | `lastUpdateDate` | Who column: indicates the date and time of the last update of the row. |
| Last Updated By | — | Last Updated By | `lastUpdatedBy` | Who column: indicates the user who last updated the row. |
| Last Updated Login | — | Last Updated Login | `lastUpdateLogin` | Who column: indicates the session login associated to the user who last updated the row. |
| Legal Entity ID | — | Legal Entity ID | `legalEntityId` | Unique identifier of the legal entity. |
| Legal Entity Name | — | Legal Entity Name | `legalEntityName` | Legal Entity Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Invoice Line Total | — | Invoice Line Total | `lineTotal` | Total of invoice lines; do not substitute the document total without checking tax and charge treatment. |
| Module ID | — | Module ID | `moduleId` | Module ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| MRC Base Amount | — | MRC Base Amount | `mrcBaseAmount` | Multiple Reporting Currencies only: Concatenated string of reporting set of books ID and invoice amount in the reporting currency pairs |
| MRC Exchange Date | — | MRC Exchange Date | `mrcExchangeDate` | Multiple Reporting Currencies only: Concatenated string of reporting set of books ID and currency conversion date pairs |
| MRC Exchange Rate | — | MRC Exchange Rate | `mrcExchangeRate` | Multiple Reporting Currencies only: Concatenated string of reporting set of books ID and currency conversion rate pairs |
| MRC Exchange Rate Type | — | MRC Exchange Rate Type | `mrcExchangeRateType` | Multiple Reporting Currencies only: Concatenated string of reporting set of books ID and currency conversion rate type pairs |
| MRC Posting Status | — | MRC Posting Status | `mrcPostingStatus` | Multiple Reporting Currencies only: Concatenated string of reporting set of books ID |
| Need Tax Synchronization | — | Need Tax Synchronization | `needTaxSynch` | Need Tax Synchronization in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Net of Retainage Account Indicator | — | Net of Retainage Account Indicator | `netOfRetainageFlag` | Flag to indicate invoice amount is net of retainage |
| Notes Source Type | — | Notes Source Type | `notesSourceType` | Notes Source Type in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Old GL Date | — | Old GL Date | `oldGlDate` | Old GL Date for this object; use the policy effective date/time basis. |
| Business Unit ID | — | Business Unit ID | `orgId` | Indicates the identifier of the business unit associated to the row. |
| Paid On Behalf Employee ID | — | Paid On Behalf Employee ID | `paidOnBehalfEmployeeId` | When an expense report gets split in Both Pay scenario, the new expense report's paid_on_behalf_employee_id gets populated with the original expense report's employee_id. |
| Party ID | — | Party ID | `partyId` | An entity that can enter into business relationships with other entities and that submits invoices or other requests for payment. In some cases, goods or services or both are provided in return for payment. |
| Party Name | — | Party Name | `partyName` | Party Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Party Number | — | Party Number | `partyNumber` | Party Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Party Site | — | Party Site | `partySite` | Party Site in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Party Site Id | — | Party Site Id | `partySiteId` | Unique identity of the party site. |
| Payment Currency Invoice Amount | — | Payment Currency Invoice Amount | `payCurrInvoiceAmount` | Invoice amount in the payment currency |
| Pay Date Basis Lookup Code | — | Pay Date Basis Lookup Code | `payDateBasisLookupcode` | Pay Date Basis Lookup Code identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Pay Group Lookup Code | — | Pay Group Lookup Code | `payGroupLookupCode` | Groups a category of suppliers or invoices for single pay run. For example, employees, merchandise, nonmerchandise, government, domestic, and international. |
| Payment Amount Total | — | Payment Amount Total | `paymentAmountTotal` | Amount of invoice that has been paid |
| Payment Cross Currency Conversion Rate | — | Payment Cross Currency Conversion Rate | `paymentCrossRate` | Exchange rate between invoice and payment; in Release 11 the value is always 1 unless they are associated fixed-rate currencies |
| Payment Cross Currency Conversion Rate Date | — | Payment Cross Currency Conversion Rate Date | `paymentCrossRateDate` | Cross currency payment rate date |
| Payment Cross Currency Conversion Rate Type | — | Payment Cross Currency Conversion Rate Type | `paymentCrossRateType` | Cross currency payment rate type (only valid value in this release is EMU Fixed) |
| Payment Currency Code | — | Payment Currency Code | `paymentCurrencyCode` | Currency code of payment (must be same as INVOICE_CURRENCY_CODE or have a fixed rate relationship) |
| Payment Function | — | Payment Function | `paymentFunction` | The function or purpose of the payment |
| Payment Method Code | — | Payment Method Code | `paymentMethodCode` | Indicates the payment method, such as check, cash, or credit. |
| Payment Method Lookup Code | — | Payment Method Lookup Code | `paymentMethodLookupCode` | Indicates the payment method of the invoice. |
| Payment Priority | — | Payment Priority | `paymentPriority` | Payment Priority in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Payment Reason Code | — | Payment Reason Code | `paymentReasonCode` | Codes provided by the government or central bank of a country. These codes provide the payment system or bank with additional details about the reason for the payment and are used for regulatory reporting purposes. |
| Payment Status Indicator | — | Payment Status Indicator | `paymentStatusFlag` | Flag that indicates if invoice has been paid (Y, N, or P) |
| Payment Terms | — | Payment Terms | `paymentTerms` | Payment Terms in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Payment Processing Transaction Type Code | — | Payables Procurement Transaction Type Code | `payProcTrxnTypeCode` | Type of payment processing transaction or document |
| Tax Effective Date | — | Tax Effective Date | `PEtaxEffectiveDate` | Tax Effective Date for this object; use the policy effective date/time basis. |
| PO Buyer | — | PO Buyer | `poBuyer` | PO Buyer in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| PO Header ID | — | PO Header ID | `poHeaderId` | the PO number the invoice is matched to. |
| PO Number | — | PO Number | `poNumber` | PO Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Port of Entry Code | — | Port of Entry Code | `portOfEntryCode` | Code that identifies the location or port through which the invoiced goods entered the country. |
| Posting Indicator | — | Posting Indicator | `postingFlag` | Posting Indicator in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Posting Status | — | Posting Status | `postingStatus` | Status that indicates if invoice can be posted (either Available or N - column is populated, but not used) |
| Prepayment Amount Applied | — | Prepayment Amount Applied | `prepayAmountApplied` | Prepayment Amount Applied in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Prepayment Account Code Combination ID | — | Prepayment Account Code Combination ID | `prepayCCID` | Prepayment Account Code Combination ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Prepayment Type Lookup Code | — | Prepayment Type Lookup Code | `prepaymentTypeLookupCode` | Prepayment Type Lookup Code identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Prepayment Withholding Amount | — | Prepayment Withholding Amount | `preWithholdingAmount` | Reserved for future use |
| Quick Credit | — | Quick Credit | `quickCredit` | Indicates whether a Credit or Debit Memo was created as a Quick Credit |
| Quick PO Header ID | — | Quick PO Header ID | `quickPoHeaderId` | PO Number ID is used for QuickMatch and to default values from the purchase order to the invoice header. |
| Quick PO Number | — | Quick PO Number | `quickPoNumber` | Quick PO Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Recalculate Payment Schedules | — | Recalculate Payment Schedules | `recalculatePaymentSchedules` | Recalculate Payment Schedules in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Reference1 | — | Reference1 | `reference1` | Reference information from Oracle Projects expense reports |
| Reference2 | — | Reference2 | `reference2` | Reference information from Oracle Projects expense reports |
| Reference Key1 | — | Reference Key1 | `referenceKey1` | Primary key information that will uniquely identify a record in other products view |
| Reference Key2 | — | Reference Key2 | `referenceKey2` | Primary key information that will uniquely identify a record in other products view |
| Reference Key3 | — | Reference Key3 | `referenceKey3` | Primary key information that will uniquely identify a record in other products view |
| Reference Key4 | — | Reference Key4 | `referenceKey4` | Primary key information that will uniquely identify a record in other products view |
| Reference Key5 | — | Reference Key5 | `referenceKey5` | Primary key information that will uniquely identify a record in other products view |
| Release Amount net of Tax | — | Release Amount net of Tax | `releaseAmountNetOfTax` | Invoice amount net of tax for retainage release invoices |
| Remittance Message1 | — | Remittance Message1 | `remittanceMessage1` | Remittance message for use in payment processing |
| Remittance Message2 | — | Remittance Message2 | `remittanceMessage2` | Remittance message for use in payment processing |
| Remittance Message3 | — | Remittance Message3 | `remittanceMessage3` | Remittance message for use in payment processing |
| Requester ID | — | Requester ID | `requesterId` | Requester of invoice is used by the Invoice Approval Workflow process to generate the list of approvers |
| Requester Name | Header Requester Name; Invoice Requester Name | Requester Name | `requesterName` | Name of the invoice requester, distinct from invoice creator and workflow submitter. |
| Routing Attribute1 | — | Routing Attribute1 | `routingAttribute1` | Captures additional attributes information that may have been used for routing payables invoice images. |
| Routing Attribute2 | — | Routing Attribute2 | `routingAttribute2` | Captures additional attributes information that may have been used for routing payables invoice images. |
| Routing Attribute3 | — | Routing Attribute3 | `routingAttribute3` | Captures additional attributes information that may have been used for routing payables invoice images. |
| Routing Attribute4 | — | Routing Attribute4 | `routingAttribute4` | Captures additional attributes information that may have been used for routing payables invoice images. |
| Routing Attribute5 | — | Routing Attribute5 | `routingAttribute5` | Captures additional attributes information that may have been used for routing payables invoice images. |
| Account Coding Status | — | Account Coding Status | `routingStatusLookupCode` | This value indicates the routing status of the invoice. The invoice can be in the process of routing or complete. |
| Selected for Payment Indicator | — | Selected for Payment Indicator | `selectedForPaymentFlag` | Selected for Payment Indicator in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Self Assessed Tax Amount | — | Self Assessed Tax Amount | `selfAssessedTaxAmount` | Total self-assessed tax amount on the invoice. |
| Sequence Number | — | Sequence Number | `seqNumber` | Sequence Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Set ID | — | Set ID | `setId` | Set ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Ledger ID | — | Ledger ID | `setOfBooksId` | Ledger identifier of the invoice. |
| Settlement Priority | — | Settlement Priority | `settlementPriority` | The priority with which the financial institution or payment system should settle payment for this document. The available values for this column come from the FND lookup IBY_SETTLEMENT_PRIORITY |
| Source | Header Source; Invoice Source | Source | `source` | Feeder system from which an invoice is imported. |
| Supplier Name | — | Supplier Name | `supplierName` | Third party supplier |
| Supplier Number | — | Supplier Number | `supplierNumber` | Supplier Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Supplier Tax Invoice Conversion Rate | — | Supplier Tax Invoice Conversion Rate | `supplierTaxExchangeRate` | Conversion rate for taxes on a supplier invoice. |
| Supplier Tax Invoice Date | — | Supplier Tax Invoice Date | `supplierTaxInvoiceDate` | Date when the supplier charged tax, as shown on the purchase order. |
| Supplier Tax Invoice Number | — | Supplier Tax Invoice Number | `supplierTaxInvoiceNumber` | Invoice supplier tax invoice number. |
| Supplier Type | — | Supplier Type | `supplierType` | Supplier Type in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Taxation Country | — | Taxation Country | `taxationCountry` | Country in which the transaction occurred. Oracle Fusion tax sets the context of other tax drivers, such as Product Fiscal Classification based on this value. |
| Taxation Country Name | — | Taxation Country Name | `taxationCountryName` | Taxation Country Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Tax Invoice Internal Sequence | — | Tax Invoice Internal Sequence | `taxInvoiceInternalSeq` | Invoice internal sequence number. |
| Tax Invoice Recording Date | — | Tax Invoice Recording Date | `taxInvoiceRecordingDate` | Date when the invoice was recorded. |
| Tax Related Invoice ID | — | Tax Related Invoice ID | `taxRelatedInvoiceId` | Tax related to an invoice. |
| Temporary Canceled Amount | — | Temporary Canceled Amount | `tempCancelledAmount` | Column for recording the original amount of an invoice until cancellation completes successfully |
| Terms Date | — | Terms Date | `termsDate` | Date used with payment terms to calculate scheduled payment of an invoice |
| Terms Date Basis | — | Terms Date Basis | `termsDateBasis` | Terms Date Basis in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Total Tax Amount | — | Total Tax Amount | `totalTaxAmount` | Total tax charged on an invoice. |
| Transaction Business Category | — | Transaction Business Category | `trxBusinessCategory` | Identifies the taxable nature of a transaction based on the business. |
| Unique Remittance Identifier | — | Unique Remittance Identifier | `uniqueRemittanceIdentifier` | Unique remittance identifier provided by the payee |
| Unposted Distributions | — | Unposted Distributions | `unpostedDists` | Unposted Distributions in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Unposted Void Payment Indicator | — | Unposted Void Payment Indicator | `unpostedVoidPaymentFlag` | Unposted Void Payment Indicator in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Unique Remittance Identifier Check Digit | — | Unique Remittance Identifier Check Digit | `uriCheckDigit` | Unique remittance identifier check digit |
| User Conversion Type | — | User Conversion Type | `userConversionType` | User Conversion Type in the Invoice Header context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| User-Defined Fiscal Classification | — | User-Defined Fiscal Classification | `userDefinedFiscClass` | User Defined Fiscal Classification |
| US Standard General Ledger Transaction Code | — | US Standard General Ledger Transaction Code | `ussglTransactionCode` | Default transaction code for creating US Standard General Ledger journal entries (Oracle Public Sector Payables) |
| US Standard General Ledger Transaction Code Context | — | US Standard General Ledger Transaction Code Context | `ussglTrxCodeContext` | USSGL Transaction Code Descriptive Flexfield context column |
| Validated Tax Amount | — | Validated Tax Amount | `validatedTaxAmount` | Total tax amount excluded from the discountable amount |
| Supplier Contact ID | — | Supplier Contact ID | `vendorContactId` | Foreign Key to PO_VENDOR_CONTACTS |
| Supplier ID | — | Supplier ID | `vendorId` | Invoice supplier identifier. |
| Temporary Supplier Name | — | Temporary Supplier Name | `vendorNameTemp` | Temporary Supplier Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Supplier Site Code | — | Supplier Site Code | `vendorSiteCode` | Supplier Site Code identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Supplier Site ID | — | Supplier Site ID | `vendorSiteId` | Physical location of the supplier. |
| Voucher Number | — | Voucher Number | `voucherNum` | Voucher number; validated (Sequential Numbering enabled) or non-validated (Sequential Numbering not enabled) |
| Displayed Voucher Number | — | Displayed Voucher Number | `voucherNumDsp` | Displayed Voucher Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Workflow Approval Status | — | Workflow Approval Status | `wfapprovalStatus` | Workflow approval state of the invoice; distinct from manual approval status and readiness flags. |
