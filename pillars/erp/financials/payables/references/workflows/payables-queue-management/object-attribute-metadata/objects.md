# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Invoice Line | Invoice Line | InvoiceLine | Product transaction object; interpret its attributes only at this object scope. | [Invoice Line](attributes/src-invoice-line.md) |
| Invoice Holds | Invoices Holds | InvoicesHolds | Product transaction object; interpret its attributes only at this object scope. | [Invoice Holds](attributes/src-invoices-holds.md) |
| Invoice Header | Invoice Header | InvoiceHeader | Product transaction object; interpret its attributes only at this object scope. | [Invoice Header](attributes/src-invoice-header.md) |
| Invoice Interface Line | Invoice Interface Line | InvoiceInterfaceLine | Product transaction object; interpret its attributes only at this object scope. | [Invoice Interface Line](attributes/src-invoice-interface-line.md) |
| Invoice Interface Header | Invoice Interface Header | InvoiceInterfaceHeader | Product transaction object; interpret its attributes only at this object scope. | [Invoice Interface Header](attributes/src-invoice-interface-header.md) |
| Invoice Interface Rejection | Invoice Interface Rejection | InvoiceInterfaceRejection | Product transaction object; interpret its attributes only at this object scope. | [Invoice Interface Rejection](attributes/src-invoice-interface-rejection.md) |
| Invoice Distribution | Invoice Distribution | InvoiceDistribution | Product transaction object; interpret its attributes only at this object scope. | Invoice Distribution |

## Workflows

- [Payables Queue Management](../policy-interpretation.md) — `FinApInvoiceExceptions`
