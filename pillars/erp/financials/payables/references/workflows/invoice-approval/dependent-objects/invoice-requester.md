# Invoice Requester attributes

HCM assignment and manager context of the invoice requester; not necessarily the invoice creator.

SRC object code: `RequesterHCMDetails`. Owner: HCM / identity. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Invoice Requester`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Assignment Name | — | Assignment Name | `assignmentName` | Assignment Name from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Assignment Number | — | Assignment Number | `assignmentNumber` | Assignment Number from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Assignment Type | — | Assignment Type | `assignmentType` | Assignment Type from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Grade Code | — | Grade Code | `gradeCode` | Grade Code from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Grade Name | — | Grade Name | `gradeName` | Grade Name from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Job Code | — | Job Code | `jobCode` | Job Code from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Job Level | — | Job Level | `jobLevel` | Job Level from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Job Name | — | Job Name | `jobName` | Job Name from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Manager Type | — | Manager Type | `managerType` | Manager Type of the invoice requester's effective HCM manager assignment; confirm manager type and effective date. |
| Manager User Name | — | Manager User Name | `managerUname` | Manager User Name of the invoice requester's effective HCM manager assignment; confirm manager type and effective date. |
| Manager Job Code | — | Manager Job Code | `mgrJobCode` | Manager Job Code of the invoice requester's effective HCM manager assignment; confirm manager type and effective date. |
| Manager Job Level | — | Manager Job Level | `mgrJobLevel` | Manager Job Level of the invoice requester's effective HCM manager assignment; confirm manager type and effective date. |
| Organization ID | — | Organization ID | `organizationId` | Organization ID from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| HR Organization Name | — | HR Organization Name | `organizationName` | HR Organization Name from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Position ID | — | Position ID | `positionId` | Position ID from the invoice requester's effective HCM assignment; qualify by assignment and date. |
| Position Name | — | Position Name | `positionName` | Position Name from the invoice requester's effective HCM assignment; qualify by assignment and date. |
