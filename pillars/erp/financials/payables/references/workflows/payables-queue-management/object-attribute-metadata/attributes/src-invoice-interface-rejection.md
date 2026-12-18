# Invoice Interface Rejection

SRC object code: `InvoiceInterfaceRejection`. Registered display name: `Invoice Interface Rejection`.

Use this object only in the workflow scopes listed per field.

Synonyms are scoped to this object. An unqualified term that matches multiple objects or fields requires clarification. Flexfield aliases identify storage slots only; customer business labels require the deployed context mapping.

| Policy display name | Unambiguous synonyms | SRC spreadsheet display name (exact) | Registered SRC attribute display name | SRC attribute code | Type | Description and value handling | Workflows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Invoice Interface Rejection: Import Exception Category | Import Exception Category for Invoice Interface Rejection | Import Exception Category | Exception Category Code | exceptionCategoryCode | String | Import Exception Category for Invoice Interface Rejection. Resolve the target-environment display value to its stored value using ORA_AP_EXCEPTION_CATEGORY. Preserve active-date and organization filters. | Payables Queue Management |
