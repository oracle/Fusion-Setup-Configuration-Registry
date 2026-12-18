# Enterprise and runtime dependencies

Resolve the subledger entry ledger and its GL chart of accounts before interpreting line account-segment values. Keep application, ledger, source, category and accounting period scope. Do not infer segment labels from segment position or use a source-environment account-combination ID after migration.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Maximum Amount Subledger Entry Header | Subledger Entry Journal Header Id | aeHeaderId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Header | Ledger Enabled for Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Header | Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Header | Accounted Currency | ledgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Header | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Line | Entered Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Line | Accounted Currency | currencyCode1 | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Line | Currency Conversion Rate | conversionRate | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Line | Ledger Enabled for Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Line | Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Line | Accounted Currency | ledgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Line | Ledger ID | ledgerId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Subledger Entry Line | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Header | Accounted Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Header | Subledger Entry Description | description | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Header | Ledger ID | ledgerId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Header | Legal Entity | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Header | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Accounted Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Ledger Enabled for Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Ledger ID | ledgerId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Ledger | Primary Ledger Currency | primaryLedgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Creator | Organization ID | organizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Creator | HR Organization Name | organizationName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Approval Requestor | Organization ID | organizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Subledger Entry Approval Requestor | HR Organization Name | organizationName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
