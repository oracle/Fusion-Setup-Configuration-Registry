# Enterprise and runtime dependencies

Resolve the invoice business unit, supplier/site, ledger, legal entity, currency, payment terms and eligible active hold definitions. This template does not expose an arbitrary GL account-combination fact. Do not offer account-segment rules that its attribute dictionaries do not contain.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Invoice Line | Project Expenditure Item Date | PJCEXPENDITUREITEMDATE | Treat as a date value. Validate the date format supported by the template and compare dates using the configured rule condition.|
| Invoice Line | Project Name | PJCPROJECTNAME | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Line | Project Organization Name | PJCORGANIZATIONNAME | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Line | Project Type Name | projectTypeName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Supplier Type | supplierType | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Legal Entity Name | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Legal Entity ID | legalEntityId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Ledger ID | setOfBooksId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Invoice Currency Code | invoiceCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Business Unit Name | buName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Business Unit ID | orgId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Ledger Name | ledgerName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Payment Currency Code | paymentCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
