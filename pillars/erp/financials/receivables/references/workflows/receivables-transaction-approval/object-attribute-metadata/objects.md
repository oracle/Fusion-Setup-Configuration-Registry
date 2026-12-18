# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Transaction Header | Transaction Header | TransactionHeader | Product transaction object; interpret its attributes only at this object scope. | [Transaction Header](attributes/src-transaction-header.md) |

## Workflows

- [Receivables Transaction Approval Rules](../policy-interpretation.md) — `FinArTransactionApproval`
