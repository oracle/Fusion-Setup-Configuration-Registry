# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Bill Transaction | Bill Transaction | BillTransaction | Product transaction object; interpret its attributes only at this object scope. | [Bill Transaction](attributes/src-bill-transaction.md) |

## Workflows

- [Bill Transaction Initial Status Derivation](../policy-interpretation.md) — `PrjPjbBillTxnInitialStsDrv`
