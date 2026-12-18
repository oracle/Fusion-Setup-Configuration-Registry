# Cost Center Total attributes

A derived cost-center group within an invoice; its amounts are totals for that group.

SRC object code: `CostCenterTotal`. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Cost Center Total`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Cost Center | — | Cost Center | `costCenter` | Stored cost-center value for the invoice group; qualify by ledger, chart of accounts and value set. |
| Cost Center Manager ID | — | Cost Center Manager ID | `costCenterManagerId` | Manager identifier supplied for the cost-center group; a valid segment alone does not establish a manager. |
| Cost Center Manager Name | Invoice Cost Center Manager Name | Cost Center Manager Name | `costCenterManagerName` | Display name of the manager supplied for the cost-center group; resolve a unique active user before routing. |
| Cost Center Name | — | Cost Center Name | `costCenterName` | Display name of the cost center for this group; resolve duplicate names using the account context. |
| Invoice ID | — | Invoice ID | `invoiceId` | Invoice ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Invoice Number | — | Invoice Number | `invoiceNum` | Invoice Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Total Amount | Cost Center Total Amount | Total Amount | `totalAmount` | Sum for the invoice cost-center group in the applicable transaction-currency basis. Establish included allocations and sign. |
| Total Base Amount | Cost Center Total in Ledger Currency | Total Base Amount | `totalBaseAmount` | Sum for the invoice cost-center group in ledger/base currency. Do not compare with a foreign-currency threshold without conversion context. |
