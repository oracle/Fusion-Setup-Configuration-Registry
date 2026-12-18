# Invoice Holds

SRC object code: `InvoicesHolds`. Registered display name: `Invoices Holds`.

Use this object only in the workflow scopes listed per field.

Synonyms are scoped to this object. An unqualified term that matches multiple objects or fields requires clarification. Flexfield aliases identify storage slots only; customer business labels require the deployed context mapping.

| Policy display name | Unambiguous synonyms | SRC spreadsheet display name (exact) | Registered SRC attribute display name | SRC attribute code | Type | Description and value handling | Workflows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Invoice Holds: Hold Exception Category | Hold Exception Category for Invoice Holds | Hold Exception Category | Exception Category Code | exceptionCategoryCode | String | Hold Exception Category for Invoice Holds. Resolve the target-environment display value to its stored value using ORA_AP_EXCEPTION_CATEGORY. Preserve active-date and organization filters. | Payables Queue Management |
