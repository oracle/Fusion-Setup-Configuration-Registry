# Purchase Order Schedule Additional Attributes

Purchasing-owned schedule or shipment context, including destination, match approval level and matched amount.

SRC object code: `PoScheduleIntegrationPVOSDO`. Owner: Purchasing. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Purchase Order Schedule Additional Attributes`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Purchase Order Destination Type | — | Purchase Order Destination Type | `destinationType` | Purchase Order Destination Type in the Purchase Order Schedule Additional Attributes context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Purchase Order Destination Type Lookup Code | — | Purchase Order Destination Type Lookup Code | `destinationTypeCode` | Purchase Order Destination Type Lookup Code identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Match Approval Level | PO Match Approval Level; Purchase Order Match Approval Level | Match Approval Level | `matchApprovalLevel` | Purchasing match approval level for the PO schedule; not an approver job level or hierarchy depth. |
| Purchase Order Matched Amount | — | Purchase Order Matched Amount | `matchedAmount` | Matched amount for the referenced PO schedule, not the total invoice amount. |
| PO Line Location ID | — | PO Line Location ID | `lineLocationId` | PO Line Location ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
