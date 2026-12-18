# Enterprise and runtime dependencies

Resolve business unit, legal entity, transaction source, transaction type, invoice/credit-memo class and currency. The supplied transaction-approval template has no chart-of-accounts segment condition. A receivables accounting combination or transaction DFF existing in the application does not make it a selectable approval attribute.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Transaction Header | Legal Entity Name | LegalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Transaction Header | Business Unit | BusinessUnit | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Transaction Header | Currency Code | CurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
