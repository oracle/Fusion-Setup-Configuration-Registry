# Enterprise and runtime dependencies

Resolve employee account ownership, account-holder name, bank and branch codes/names, account type and target user/role identities. Bank account number, bank code, IBAN and branch number are separate identifiers. This template exposes no GL account-segment conditions.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| External Bank Account Change | External Bank Account Change Id | ExtBankAccountChangeId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| External Bank Account Change | Bank Name | BankName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| External Bank Account Change | Bank Code | BankCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| External Bank Account Change | Branch Name | BranchName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| External Bank Account Change | Branch Number | BranchNumber | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| External Bank Account | External Bank Account Id | ExternalBankAccountId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
