# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Invoice Line | Invoice Line | InvoiceLine | Product transaction object; interpret its attributes only at this object scope. | [Invoice Line](attributes/src-invoice-line.md) |
| Invoice Header | Invoice Header | InvoiceHeader | Product transaction object; interpret its attributes only at this object scope. | [Invoice Header](attributes/src-invoice-header.md) |
| Invoice Distribution | Invoice Distribution | InvoiceDistribution | Product transaction object; interpret its attributes only at this object scope. | Invoice Distribution |

## Workflows

- [User-Defined Holds](../policy-interpretation.md) — `FinApUserHolds`
