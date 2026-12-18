# Enterprise and runtime dependencies

Resolve the invoice or interface business unit, supplier/site, ledger, legal entity, currency and payment terms, together with the enabled target invoice-owner user identity. Keep interface load-request scope separate from persisted invoice scope. This template does not expose an arbitrary GL account-combination fact. Do not offer account-segment rules that its attribute dictionaries do not contain.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Invoice Header | Supplier Type | supplierType | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Legal Entity Name | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Legal Entity ID | legalEntityId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Ledger ID | setOfBooksId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Invoice Currency Code | invoiceCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Business Unit Name | buName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Business Unit ID | orgId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Header | Ledger Name | ledgerName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Interface Header | Payment Currency | paymentCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Interface Header | Legal Entity Name | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Interface Header | Legal Entity ID | legalEntityId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Interface Header | Invoice Currency | invoiceCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Invoice Interface Header | Business Unit | operatingUnit | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
