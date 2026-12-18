# Purchase Order Header Additional Attributes

Purchasing-owned order-header terms and aggregate matched amount.

SRC object code: `PoHeadersIntegrationPVOSDO`. Owner: Purchasing. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Purchase Order Header Additional Attributes`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Freight Terms | — | Freight Terms | `freightTermsLookupCode` | Freight Terms for this object; resolve the target lookup code and meaning before comparing a policy value. |
| Total Purchase Order Matched Amount | — | Total Purchase Order Matched Amount | `matchedAmount` | Matched amount at PO-header scope; do not substitute the schedule matched amount or invoice amount. |
