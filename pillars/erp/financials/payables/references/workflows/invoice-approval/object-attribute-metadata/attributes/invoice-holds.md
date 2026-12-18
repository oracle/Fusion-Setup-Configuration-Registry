# Invoices Holds attributes

Holds recorded against an invoice, with hold, release and notification context; not an approval decision.

SRC object code: `InvoicesHolds`. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Invoice Holds`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Descriptive Flexfield Attribute1 | — | Descriptive Flexfield Attribute1 | `attribute1` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute10 | — | Descriptive Flexfield Attribute10 | `attribute10` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute11 | — | Descriptive Flexfield Attribute11 | `attribute11` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute12 | — | Descriptive Flexfield Attribute12 | `attribute12` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute13 | — | Descriptive Flexfield Attribute13 | `attribute13` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute14 | — | Descriptive Flexfield Attribute14 | `attribute14` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute15 | — | Descriptive Flexfield Attribute15 | `attribute15` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute2 | — | Descriptive Flexfield Attribute2 | `attribute2` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute3 | — | Descriptive Flexfield Attribute3 | `attribute3` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute4 | — | Descriptive Flexfield Attribute4 | `attribute4` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute5 | — | Descriptive Flexfield Attribute5 | `attribute5` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute6 | — | Descriptive Flexfield Attribute6 | `attribute6` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute7 | — | Descriptive Flexfield Attribute7 | `attribute7` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute8 | — | Descriptive Flexfield Attribute8 | `attribute8` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Descriptive Flexfield Attribute9 | — | Descriptive Flexfield Attribute9 | `attribute9` | Flexfield storage slot; obtain the segment label, context, value set and stored-value mapping from customer setup. The slot name has no fixed business meaning. |
| Attribute Category | — | Attribute Category | `attributeCategory` | Context/category discriminator for the corresponding flexfield family; interpret its slots within that context. |
| Created By | — | Created By | `createdBy` | Created By in the Invoices Holds context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Creation Date | — | Creation Date | `creationDate` | Creation Date for this object; use the policy effective date/time basis. |
| Held By | — | Held By | `heldBy` | Held By recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Date | — | Hold Date | `holdDate` | Hold Date recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Details | — | Hold Details | `holdDetails` | Hold Details recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold ID | — | Hold ID | `holdId` | Hold ID recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Lookup Code | — | Hold Lookup Code | `holdLookupCode` | Hold Lookup Code recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Name | — | Hold Name | `holdName` | Hold Name recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Notification Assignment Name | — | Hold Notification Assignment Name | `holdNotificationAssignmentName` | Hold Notification Assignment Name recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Hold Reason | — | Hold Reason | `holdReason` | Hold Reason recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Invoice ID | — | Invoice ID | `invoiceId` | Invoice ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Last Updated Date | — | Last Updated Date | `lastUpdateDate` | Last Updated Date for this object; use the policy effective date/time basis. |
| Last Updated By | — | Last Updated By | `lastUpdatedBy` | Last Updated By in the Invoices Holds context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Last Updated Login | — | Last Updated Login | `lastUpdateLogin` | Last Updated Login in the Invoices Holds context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Line Location ID | — | Line Location ID | `lineLocationId` | Line Location ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Line Number | — | Line Number | `lineNumber` | Line Number identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Business Unit ID | — | Business Unit ID | `orgId` | Business Unit ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| PO Line Type for Hold | — | PO Line Type for Hold | `poLineType` | PO Line Type for Hold for this object; resolve the target lookup code and meaning before comparing a policy value. |
| PO Ordered Amount for Hold | — | PO Ordered Amount for Hold | `poOrderedAmount` | PO Ordered Amount for Hold in the referenced purchasing/hold context; retain currency and scope. |
| PO Received Amount for Hold | — | PO Received Amount for Hold | `poReceivedAmount` | PO Received Amount for Hold in the referenced purchasing/hold context; retain currency and scope. |
| Receiving Transaction ID | — | Receiving Transaction ID | `rcvTransactionId` | Receiving Transaction ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Release Lookup Code | — | Release Lookup Code | `releaseLookupCode` | Release Lookup Code recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Release Reason | — | Release Reason | `releaseReason` | Release Reason recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Release Reason for Notification | — | Release Reason for Notification | `releaseReasonForNotify` | Release Reason for Notification recorded for the invoice hold; distinguish a hold/release value from an invoice approval outcome. |
| Days Before Reminding | — | Days Before Reminding | `reminderDays` | Days Before Reminding for hold notification or reminder timing; preserve the day unit and policy time basis. |
| Responsibility ID | — | Responsibility ID | `responsibilityId` | Responsibility ID identifying or classifying the referenced business object; keep identifiers distinct from display names. |
| Wait Days Before Notifying | — | Wait Days Before Notifying | `waitBeforeNotifyDays` | Wait Days Before Notifying for hold notification or reminder timing; preserve the day unit and policy time basis. |
| Workflow Status | — | Workflow Status | `wfStatus` | Workflow Status for this object; resolve the target lookup code and meaning before comparing a policy value. |
