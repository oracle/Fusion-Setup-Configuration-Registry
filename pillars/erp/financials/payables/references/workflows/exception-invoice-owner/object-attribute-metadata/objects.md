# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Invoice Header | Invoice Header | InvoiceHeader | Product transaction object; interpret its attributes only at this object scope. | [Invoice Header](attributes/src-invoice-header.md) |
| Invoice Interface Header | Invoice Interface Header | InvoiceInterfaceHeader | Product transaction object; interpret its attributes only at this object scope. | [Invoice Interface Header](attributes/src-invoice-interface-header.md) |

## Workflows

- [Exception Invoice Owner](../policy-interpretation.md) — `FinApInvoiceExceptionsOwner`
