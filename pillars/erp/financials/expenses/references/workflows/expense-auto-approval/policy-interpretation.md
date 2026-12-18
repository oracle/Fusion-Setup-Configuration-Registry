# Automatic Approvals for Touchless Expenses

Workflow code: `FinExmWorkflowExpAutoApproval`. FSM task: `EXM_MANAGE_EXPENSES_SYSTEM_OPTIONS`.

Evaluate individual eligible expense items for Auto Approve. This template does not configure the full expense-report supervisory hierarchy: its only routing value is Auto Approve and its priority is Medium. Matching items receive AUTO_APPROVED; evaluated nonmatching items receive FAIL and must follow the applicable expense exception flow. Aggregation is partitioned by person and uses the expense end date to determine the period; do not combine different employees or use submission date instead.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Expenses Approval Rules | Approval Routing | routing | Auto Approve | Required |
| Expenses Approval Rules | Rule Priority | rulePriority | Medium | Required |

Use only Auto Approve and Medium for this supplied template. Its Workflow Configuration has Data Sets Feature Enabled=false, Lists Feature Enabled=true, Add Blocks Feature Enabled=false and Group By In Aggregate Enabled=false. Dataset actions/tests are not applicable; do not emit `$` dataset references, add-block structures or group-by aggregations. Reassess these capabilities only against a newer verified target template; list support does not imply dataset support.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Expense Item | ExpenseItem | Expenses Approval Rules: Yes | Yes |
| Expense Attendees | ExpenseAttendees | Expenses Approval Rules: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| ExpensesApprovalStage | ExpenseItem | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Runtime mappings requiring validation

The 182 configured workflow attributes are represented in the two dictionaries (146 Expense Item, 36 Expense Attendees). Static source comparison found 170 exact-name bindings, four binding-name mismatches and eight absent attributes. An exact-name match does not prove business semantics, population or target-release compatibility.

### Four binding-name mismatches

These are source-backed correction candidates for FinExmWorkflowExpAutoApprovalConfig.xml, not changes implemented by this metadata ZIP. Preserve registered SRC codes and workbook labels. Keep the affected rules blocked until the target product binding is corrected and validated with a known transaction.

| SRC code | Current configured runtime name | Candidate ExpenseVO attribute | VO alias |
| --- | --- | --- | --- |
| `rcptMissingThresholdFlag` | `RcptMissingThresholdFlag` | `ReceiptMssngThresholdFlag` | `RCPT_MISSING_THRESHOLD_FLAG` |
| `validationStatusCode` | `ValidationStatusCode` | `ValidationStatus` | `VALIDATION_STATUS_CODE` |
| `countryofSupply` | `CountryofSupply` | `CountryOfSupply` | `COUNTRY_OF_SUPPLY` |
| `licensePlateNUmber` | `LicensePlateNUmber` | `LicensePlateNumber` | `LICENSE_PLATE_NUMBER` |

### Eight attributes absent from the configured evaluation views

| Object | SRC code | Configured runtime attribute | Status |
| --- | --- | --- | --- |
| ExpenseItem | `trxnAvailableDate` | `TrxnAvailableDate` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `ccPaymentDueDate` | `CcPaymentDueDate` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `toAddressCity` | `ToAddressCity` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `roundtripFlag` | `RoundtripFlag` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `personalAmtPaidFlag` | `PersonalAmtPaidFlag` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `taxProductCategoryCode` | `TaxProductCategoryCode` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseItem | `ccMerchantCategoryCode` | `CcMerchantCategoryCode` | Unavailable in reviewed VO; exposure and population not verified. |
| ExpenseAttendees | `emailAddress` | `EmailAddress` | Unavailable in reviewed VO; exposure and population not verified. |

Do not emit these fields until the product supplies supported runtime exposure and a target transaction demonstrates the intended value. Database or entity presence alone is insufficient. RoundtripFlag must not be substituted with DeductRoundTripFlag; they are not established equivalents.

### Additional derivation validation

`empActiveAndNotInAuditList` has an exact-name binding, but the inspected active-assignment EXISTS is not correlated to ExpenseEO.person_id, while its audit-list NOT EXISTS is correlated. Keep rules using this field blocked pending product review and owner-specific active/inactive and audit-list tests. This is separate from the 12 binding issues; this ZIP does not repair product SQL.

For `expensesForDefaultCostCenter` and `expensesNotChargedToProjects`, validate multiple distributions and null behavior before asserting all-distributions semantics. The attribute dictionaries describe the inspected calculations rather than inventing a direct database column.

### Evidence and scope

Verify these mappings in the selected template and target environment.

Automatic approval uses expense-item and attendee facts. The local [expense-item dictionary](object-attribute-metadata/attributes/src-expense-item.md) and [attendee dictionary](object-attribute-metadata/attributes/src-expense-attendees.md) include exact registered codes, configured runtime attributes, candidate corrections and unavailable mappings. Do not substitute a candidate for the configured value or treat source inspection as successful target evaluation.

Product sign-off remains pending runtime fixes/exposure, semantic verification and end-to-end evidence. A corrected metadata package does not establish a deployed product fix.

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, template capability flags, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Expense Item](object-attribute-metadata/attributes/src-expense-item.md) (`ExpenseItem`)
- [Expense Attendees](object-attribute-metadata/attributes/src-expense-attendees.md) (`ExpenseAttendees`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/AutomaticApprovalRulesforTouchlessExpensesTemplate-Basic.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
