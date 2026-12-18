# Purchase Order Line Additional Attributes

Purchasing-owned order-line identity, category and purchase basis. Preserve the seeded spelling of the object code.

SRC object code: `PoLinesIntergrationPVOSDO`. Owner: Purchasing. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Purchase Order Line Additional Attributes`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Purchase Order Line Category Name | — | Purchase Order Line Category Name | `categoryName` | Purchase Order Line Category Name in this object context. Resolve the corresponding identity when names are duplicated. |
| PO Line ID | — | PO Line ID | `poLineId` | PO Line ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Purchase Basis | — | Purchase Basis | `purchaseBasisDisplayedField` | Purchasing basis of the PO line. Resolve target lookup values rather than infer a code from a label. |
