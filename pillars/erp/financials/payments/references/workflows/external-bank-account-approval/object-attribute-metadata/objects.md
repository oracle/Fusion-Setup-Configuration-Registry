# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| External Bank Account Change | External Bank Account Change | ExternalBankAccountChange | Product transaction object; interpret its attributes only at this object scope. | [External Bank Account Change](attributes/src-external-bank-account-change.md) |
| External Bank Account Owner | External Bank Account Owner | ExternalBankAccountOwner | Product transaction object; interpret its attributes only at this object scope. | [External Bank Account Owner](attributes/src-external-bank-account-owner.md) |
| External Bank Account | External Bank Account | ExternalBankAccount | Product transaction object; interpret its attributes only at this object scope. | [External Bank Account](attributes/src-external-bank-account.md) |

## Workflows

- [External Bank Account Approval](../policy-interpretation.md) — `FinPmtExtBankAccountApproval`
