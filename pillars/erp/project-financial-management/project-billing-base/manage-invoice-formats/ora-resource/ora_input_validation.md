# Manage Invoice Formats Input Validation

## Required Groups
| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request context | Operation, project context, environment, approved setup-data artifact | Return MISSING_CONTEXT | Obtain routed context | Every request | |
| Header | Name, InvoiceFormatType, StartDateActive, CustomerInvoiceFlag, InternalInvoiceFlag, FixedFormatFlag, InvoiceGroupName | Return MISSING_HEADER | Ask for missing value | Create or update | resolve_invoice_format_type |
| Detail collection | One or more detail rows with InvoiceGroupColumnName | Return MISSING_DETAIL | Ask for complete detail row | Create or update | resolve_invoice_group_column |

## Field Validation
| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Operation | Accept only create or update | Every request | |
| Name | Require nonblank value up to 30 characters; resolve exact current header before update | Create or update | resolve_existing_invoice_format |
| InvoiceFormatType | Require exact EVENTS, INVOICES, LABOR, or NON LABOR code | Create or update | resolve_invoice_format_type |
| Dates | Require StartDateActive; EndDateActive cannot precede it | Create or update | |
| Invoice flags | CustomerInvoiceFlag, InternalInvoiceFlag and FixedFormatFlag accept only Y or N; customer or internal must be Y | Create or update | |
| Detail positions | Nonexcluded non-INVOICES rows require integer positions 1 through 240 with start not greater than end | Detail row | |
| Detail text | Require Text only for TEXT grouping column | Detail row | resolve_invoice_group_column |

## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.VALIDATE | step | 10 | validate_input | valid->PJBIF.DEPENDENCIES;issues->PJBIF.ISSUES | none | stop | Every request |