# Enterprise and runtime dependencies

Amounts, dates, quantities and flags are typed values. Resolve entity identities only for the NER candidates listed below. These are attributes of Expense Item, not additional selectable SRC objects.

## Named-entity resolution contract

Use the selected workflow's authorized setup export or read-only service result, following [Enterprise setup retrieval](../flexfields/kff.md). This metadata does not implement a new API or authorize a live lookup. If no supported retrieval route exists, request the specific export/result described below.

For every resolution, retain environment, entity type, source artifact/service, retrieval date, exact label, canonical value/type, applicable scope and effective dates. Match within scope and require exactly one result. Ask for the missing disambiguator on zero/multiple matches; do not pick the first result or carry IDs across environments. Example phrases below are policy forms, not seeded customer values.

| SRC attribute | NER | Entity | Example policy phrase / alias | Canonical target value | Lookup and scope |
| --- | --- | --- | --- | --- | --- |
| `orgId` | Yes | Business unit | expenses for the named business unit | Target BusinessUnitId as Long; not an EBS org ID inferred from its number | Use the target business-unit setup export or approved read-only BU service result; match exact name, active dates and environment. Require one matching BU. |
| `personId` | Yes | Person / expense owner | expenses incurred by the named employee | Target personId as Long | Use an authorized target person/assignment result with person number and effective dates. Resolve duplicate names using person number and employer scope; do not use the submitter or preparer ID. |
| `preparerId` | Yes | Person / preparer | expenses prepared by the named person | Target preparer person ID as Long | Use an authorized target person result with person number and effective dates, then confirm the preparer relationship on the transaction. Do not substitute the expense owner. |
| `receiptCurrencyCode` | Yes | Currency | receipts in US dollars; USD receipts | Active receipt currency code as String | Use target currency setup or an approved currency export; resolve a currency name to its exact code. Confirm amount/currency pairing; a currency lookup does not convert the amount. |
| `reimbursementCurrencyCode` | Yes | Currency | reimbursement in US dollars; USD reimbursement | Active reimbursement currency code as String | Use target currency setup or an approved currency export and confirm reimbursement currency on the transaction. Do not substitute receipt or functional currency. |
| `empDefaultCostCenter` | Yes | Cost-center segment value | employee default cost center named in the policy | Stored default cost-center value as String | Use the deployed accounting structure and cost-center value-set export for the employee assignment and applicable ledger/BU. Resolve label to stored segment value, not a full account combination. |
| `pjcProjectId` | Yes | Project | expenses charged to the named project | Target project ID as Long | Use authorized target project setup/export; resolve project number/name within the project business unit and effective dates. Require a unique project. |
| `pjcTaskId` | Yes | Project task | expenses charged to the named project task | Target project task ID as Long | Resolve the project first, then match task number/name in that project using its task export/result. A task name alone is insufficient. |
| `pjcContractId` | Yes | Project contract | expenses charged to the named project contract | Target contract ID as Long | Use target project-contract setup/export with contract number, organization and effective dates. Confirm the relevant project/contract relationship. |
| `expenseTypeName` | Yes | Expense type | expenses of the named expense type | Exact ExpenseTypeName String exposed on the transaction | Use Manage Expense Report Templates target setup/export; resolve type name within the applicable BU/template and effective dates. This binding expects the name, not ExpenseTypeId; compare a known transaction. |

## Typed and derived values — not named entities

| Object / field | NER | Handling |
| --- | --- | --- |
| Expense Item / `funcCurrencyAmount` | No | BigDecimal in functional currency; preserve sign and currency context. No name/ID lookup. |
| Expense Item / `personalReceiptAmount` | No | BigDecimal personal portion in receipt currency; no master-data lookup. |
| Expense Item / `personalAmtPaidFlag` | No | Unavailable runtime binding. String indicator with unverified stored domain; never treat as money or infer Y/N. |
| Expense Item / `autoPersonalFlag` | No | Transaction classification indicator. Check the stored domain and population; not a person or setup ID. |
| Expense Item / `employeeIsActive` | No | Derived Y/N from owner/user/assignment/service relationships and current date; see the attribute dictionary. |
| Expense Item / `empActiveAndNotInAuditList` | No | Derived Y/N with an owner-correlation concern in the inspected source. Keep unavailable for rule generation pending target validation. |
| Expense Item / `businessExpIdentifiedBySysAsPersonal` | No | Derived Y/N from AUTO_PERSONAL_FLAG and EXPENSE_CATEGORY_CODE; no entity lookup. |
| Expense Item / `expensesNotChargedToProjects` | No | Derived Y/N from distribution project/task/contract IDs; validate multiple-distribution semantics. |
| Expense Attendees / `employeeFlag` | No | Attendee String indicator; validate actual stored values, not an employee-name/ID lookup. |

Enumerated lookups such as YES_NO and EXM_EXPENSE_SOURCE resolve allowed codes, not named master-data identities. Keep the exact stored/display-value behavior and enabled/date filters from the registered lookup; do not assume all flags use the same representation.

All remaining attributes have an explicit NER classification in their object dictionary. Generic DFF slots are No until a deployed segment definition establishes an entity-bearing value set; record that customer-specific classification with context and resolver evidence.

The employee default cost center is a segment value, not a full account combination. Workflow submitter, expense owner, preparer, creator and last updater are distinct identities. Do not substitute them or introduce a Task fact absent from the selected template.
