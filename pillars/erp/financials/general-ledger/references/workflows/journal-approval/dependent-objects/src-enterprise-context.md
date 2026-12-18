# Enterprise and runtime dependencies

Resolve the ledger chart-of-accounts structure instance, segment order, segment labels, value sets, allowed values and full account combination. Journal Line account-segment values are scoped by the ledger chart of accounts; concatenatedStorage is the configured account-combination binding. Never assume segment1 is balancing company or segment2 is cost center. Resolve debit/credit and entered/accounted amounts in the correct currency.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Maximum Amount Journal | Ledger Enabled for Journal Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal | Journal Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal | Accounted Currency | ledgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Line | Entered Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Line | Accounted Currency | currencyCode1 | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal Line | Ledger Enabled for Journal Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal Line | Journal Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal Line | Ledger ID | ledgerId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal Line | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Maximum Amount Journal Line | Accounted Currency | ledgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Accounted Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Journal from Subledger Indicator | jeFromSlaFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Ledger ID | ledgerId1 | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Ledger Name | name1 | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Entered Currency | journalCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Header | Legal Entity | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Accounted Currency | currencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Ledger Enabled for Journal Approvals Indicator | enableJeApprovalFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Ledger Category Code | ledgerCategoryCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Ledger ID | ledgerId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Ledger Name | name | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Ledger | Primary Ledger Currency | primaryLedgerCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Creator | Organization ID | organizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Creator | HR Organization Name | organizationName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Approval Requestor | Organization ID | organizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Journal Batch Approval Requestor | HR Organization Name | organizationName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
