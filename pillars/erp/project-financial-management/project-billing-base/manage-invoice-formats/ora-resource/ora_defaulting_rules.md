# Manage Invoice Formats Defaulting Rules

## Standard Defaults
| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| InvoiceFormatType | LABOR | Create omits Format Type | No | resolve_invoice_format_type |
| StartDateActive | Current date | Create omits start date | No | |
| CustomerInvoiceFlag | Y | Create omits flag | No | |
| InternalInvoiceFlag | N | Create omits flag | No | |
| FixedFormatFlag | N | Create omits flag | No | |
| RightJustifyFlag | N | Detail omits flag | No | |

## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.DEFAULTS | step | 60 | apply_default | applied->PJBIF.DESIGN;issues->PJBIF.ISSUES | PJBIF.GROUP_COLUMN | stop | Valid request |